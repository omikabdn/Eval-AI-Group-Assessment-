#!/usr/bin/env python3
"""STEP 7 - Analysis. Reads the ADJUDICATED (agreed) gold files and writes tables, figures and a report.

  python src/07_analysis.py                  # real analysis -> outputs/tables, outputs/figures
  python src/07_analysis.py --make-dummy     # makes FAKE test data in outputs/dummy and analyses it

Expected gold files (see the guide, step 13):
  outputs/gold/gold_annotations.csv     one agreed row per model item
  outputs/gold/real_items_gold.csv      one agreed row per real paper item
  outputs/private/blind_key.json        made by step 4 (never shown to annotators)
  outputs/annotations/annotation_sheet_<name>.csv   the two independent sheets (for agreement)
"""
import argparse
import json
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402
from sklearn.metrics import cohen_kappa_score  # noqa: E402
from statsmodels.stats.contingency_tables import mcnemar  # noqa: E402
from statsmodels.stats.multitest import multipletests  # noqa: E402

from common import ROOT, setup_logging, load_config, resolve, log  # noqa: E402

MATCH, PARTIAL = ["match"], ["partial_match"]
EXTRA = ["extra_plausible", "extra_implausible"]
CONDS = ["A", "B", "C"]
COMPS = ["baseline", "dataset", "metric", "ablation", "significance_test", "human_evaluation"]
FLAWS = ["wrong_metric", "no_significance_test", "data_leakage_in_plan", "weak_baseline",
         "unfair_comparison", "missing_ablation", "no_variance_or_seeds", "no_data_split",
         "metric_task_mismatch", "low_statistical_power"]


# ---------- dummy data (for testing the pipeline only) ----------
def make_dummy(base, cfg):
    rng = random.Random(cfg["seed"])
    papers = [f"P{i:02d}" for i in range(1, 17)]
    real_rows, real_ids = [], {}
    for pid in papers:
        real_ids[pid] = []
        for j in range(1, 7):
            rid = f"{pid}-R{j}"
            real_ids[pid].append(rid)
            real_rows.append({"paper_id": pid, "real_item_id": rid, "component": rng.choice(COMPS),
                              "item_name_from_paper": f"dummy item {j}"})
    codes = [str(c) for c in rng.sample(range(100000, 999999), len(papers) * 3)]
    key, sheets, k = {}, {n: [] for n in cfg["annotators"]}, 0
    p_match = {"A": 0.35, "B": 0.50, "C": 0.36}
    for pid in papers:
        for cond in CONDS:
            code = codes[k]
            k += 1
            key[code] = {"paper_id": pid, "prompt_name": cond, "condition": cond,
                         "truncated": rng.random() < 0.05, "leakage_hits_for_paper": 0, "run_id": "DUMMY"}
            for i in range(8):
                r = rng.random()
                rid = ""
                if r < p_match[cond]:
                    label, rid = "match", rng.choice(real_ids[pid])
                elif r < p_match[cond] + 0.10:
                    label, rid = "partial_match", rng.choice(real_ids[pid])
                else:
                    label = rng.choice(EXTRA)
                flaw = rng.choice(FLAWS) if rng.random() < 0.2 else ""
                row = {"annotation_id": f"{code}-{i}", "paper_id": pid, "source_filename": f"{pid}.md",
                       "domain": "dummy", "blind_code": code, "component": rng.choice(COMPS),
                       "item_name_from_model": f"dummy model item {i}", "item_name_from_paper": "",
                       "real_item_id": rid, "label": label,
                       "validity_score_0_2": str(rng.choice([0, 1, 2])), "flaw_type": flaw,
                       "flaw_notes": "DUMMY", "cannot_be_judged": "no"}
                for n in sheets:
                    rr = dict(row, annotator_id=n)
                    if n != cfg["annotators"][0] and rng.random() < 0.15:
                        rr["label"] = rng.choice(EXTRA + MATCH)  # simulated disagreement
                    sheets[n].append(rr)

    (base / "gold").mkdir(parents=True, exist_ok=True)
    (base / "private").mkdir(parents=True, exist_ok=True)
    (base / "annotations").mkdir(parents=True, exist_ok=True)
    pd.DataFrame(real_rows).to_csv(base / "gold" / "real_items_gold.csv", index=False)
    pd.DataFrame(sheets[cfg["annotators"][0]]).drop(columns=["annotator_id"]).to_csv(
        base / "gold" / "gold_annotations.csv", index=False)
    (base / "private" / "blind_key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")
    for n in cfg["annotators"]:
        pd.DataFrame(sheets[n]).to_csv(base / "annotations" / f"annotation_sheet_{n}.csv", index=False)
    log.info("Dummy data written to %s", base)


# ---------- loading ----------
def load_data(base):
    gold_p, real_p, key_p = (base / "gold" / "gold_annotations.csv", base / "gold" / "real_items_gold.csv",
                             base / "private" / "blind_key.json")
    for p in (gold_p, real_p, key_p):
        if not p.exists():
            raise SystemExit(f"Missing file: {p}\nSee the guide, step 13, for how to create the gold files.")
    gold = pd.read_csv(gold_p, dtype=str).fillna("")
    real = pd.read_csv(real_p, dtype=str).fillna("")
    key = json.loads(key_p.read_text(encoding="utf-8"))
    meta = pd.DataFrame([{"blind_code": c, **v} for c, v in key.items()])
    meta["truncated"] = meta["truncated"].astype(str).str.lower().eq("true")
    meta["leakage_hits_for_paper"] = meta["leakage_hits_for_paper"].astype(int)
    gold = gold.merge(meta[["blind_code", "condition", "truncated", "leakage_hits_for_paper"]],
                      on="blind_code", how="left")
    return gold, real, meta


# ---------- scoring ----------
def score(gold, real, meta, partial_w=0.5, keep=None):
    """Per-output precision, recall and F1. Precision = TP/(TP+extra); Recall = recovered real items / real items."""
    n_real = real.groupby("paper_id").size().to_dict()
    rows = []
    for m in meta.itertuples():
        if keep is not None and not keep(m):
            continue
        g = gold[gold.blind_code == m.blind_code]
        mt, pt, ex = g[g.label.isin(MATCH)], g[g.label.isin(PARTIAL)], g[g.label.isin(EXTRA)]
        tp = len(mt) + partial_w * len(pt)
        fp = len(ex)
        matched = set(mt.real_item_id) - {""}
        partial_only = (set(pt.real_item_id) - {""}) - matched
        recovered = len(matched) + partial_w * len(partial_only)
        nr = n_real.get(m.paper_id, 0)
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = recovered / nr if nr else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
        rows.append({"blind_code": m.blind_code, "paper_id": m.paper_id, "condition": m.condition,
                     "precision": prec, "recall": rec, "f1": f1})
    return pd.DataFrame(rows)


def wide(scores, metric):
    return scores.pivot_table(index="paper_id", columns="condition", values=metric, aggfunc="mean")


def paired(W, c1, c2, cfg):
    """Paper-level paired comparison c2 minus c1: cluster bootstrap CI, Cohen's dz, Wilcoxon test."""
    if c1 not in W.columns or c2 not in W.columns:
        return None
    d = (W[c2] - W[c1]).dropna().to_numpy()
    n = len(d)
    if n < 2:
        return None
    mean, sd = float(d.mean()), float(d.std(ddof=1))
    dz = mean / sd if sd > 0 else float("nan")
    rng = np.random.default_rng(cfg["seed"])
    boots = np.array([rng.choice(d, n, replace=True).mean() for _ in range(cfg["bootstrap_resamples"])])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    try:
        p = float(stats.wilcoxon(d).pvalue)
    except ValueError:
        p = float("nan")
    return {"comparison": f"{c2} minus {c1}", "n_papers": n, "mean_diff": round(mean, 4),
            "ci95_low": round(float(lo), 4), "ci95_high": round(float(hi), 4),
            "cohens_dz": round(dz, 3), "wilcoxon_p": round(p, 4) if p == p else p}


def mcnemar_items(gold, real, c1, c2):
    """Item-level McNemar: was each REAL paper item recovered under c1 vs c2?"""
    universe = set(zip(real.paper_id, real.real_item_id))

    def recovered(cond):
        s = gold[(gold.condition == cond) & gold.label.isin(MATCH + PARTIAL) & (gold.real_item_id != "")]
        return set(zip(s.paper_id, s.real_item_id)) & universe

    r1, r2 = recovered(c1), recovered(c2)
    a = len(r1 & r2)
    b = len(r1 - r2)
    c = len(r2 - r1)
    d = len(universe) - a - b - c
    res = mcnemar([[a, b], [c, d]], exact=True)
    return {"comparison": f"{c1} vs {c2}", "n_real_items": len(universe), "both_recovered": a,
            f"only_{c1}": b, f"only_{c2}": c, "neither": d, "p_exact": round(float(res.pvalue), 4)}


def flaw_table(gold, meta):
    g = gold[["blind_code", "condition", "flaw_type"]].copy()
    g["flaw"] = g.flaw_type.str.split(";")
    g = g.explode("flaw")
    g["flaw"] = g.flaw.str.strip()
    g = g[g.flaw.isin(FLAWS)]
    out = {}
    for c in CONDS:
        n = int((meta.condition == c).sum())
        if n == 0:
            continue
        sub = g[g.condition == c]
        out[c] = {f: round(sub[sub.flaw == f].blind_code.nunique() / n, 3) for f in FLAWS}
    return pd.DataFrame(out).reset_index().rename(columns={"index": "flaw_type"})


# ---------- agreement (before adjudication) ----------
def gwet_ac1(r1, r2):
    n = len(r1)
    cats = sorted(set(r1) | set(r2))
    q = len(cats)
    if n == 0 or q < 2:
        return float("nan")
    pa = float(np.mean([x == y for x, y in zip(r1, r2)]))
    pe = sum(((r1.count(c) + r2.count(c)) / (2 * n)) * (1 - (r1.count(c) + r2.count(c)) / (2 * n))
             for c in cats) / (q - 1)
    return (pa - pe) / (1 - pe) if pe < 1 else float("nan")


def krip_alpha(v1, v2):
    try:
        import krippendorff
    except ImportError:
        return None
    data = np.vstack([v1, v2])
    if np.isnan(data).all():
        return None
    try:
        return round(float(krippendorff.alpha(reliability_data=data, level_of_measurement="ordinal")), 3)
    except Exception:
        return None


def agreement(base, cfg):
    paths = [base / "annotations" / f"annotation_sheet_{n}.csv" for n in cfg["annotators"]]
    if not all(p.exists() for p in paths):
        return None
    a = pd.read_csv(paths[0], dtype=str).fillna("")
    b = pd.read_csv(paths[1], dtype=str).fillna("")
    m = a.merge(b, on="annotation_id", suffixes=("_1", "_2"))
    rows = []
    for comp, g in m.groupby("component_1"):
        l1, l2 = g.label_1.tolist(), g.label_2.tolist()
        pa = float(np.mean([x == y for x, y in zip(l1, l2)]))
        try:
            kappa = float(cohen_kappa_score(l1, l2))
        except Exception:
            kappa = float("nan")
        v1 = pd.to_numeric(g.validity_score_0_2_1, errors="coerce").to_numpy(dtype=float)
        v2 = pd.to_numeric(g.validity_score_0_2_2, errors="coerce").to_numpy(dtype=float)
        rows.append({"component": comp, "n_items": len(g), "percent_agreement": round(pa, 3),
                     "cohen_kappa": round(kappa, 3), "gwet_ac1": round(gwet_ac1(l1, l2), 3),
                     "krippendorff_alpha_validity": krip_alpha(v1, v2)})
    return pd.DataFrame(rows)


# ---------- figures and report ----------
def figures(scores, flaw_df, figs):
    fig, ax = plt.subplots(figsize=(6, 4))
    s = scores.groupby("condition").f1.agg(["mean", "std"]).reindex(CONDS)
    ax.bar(s.index, s["mean"], yerr=s["std"], capsize=4, color=["#9bb7d4", "#2e6da4", "#cfd8e3"])
    ax.set_ylabel("Mean F1 per output")
    ax.set_title("F1 by prompt condition")
    fig.tight_layout()
    fig.savefig(figs / "f1_by_condition.png", dpi=150)
    plt.close(fig)

    if flaw_df is not None and not flaw_df.empty:
        cols = [c for c in CONDS if c in flaw_df.columns]
        ax = flaw_df.set_index("flaw_type")[cols].plot.barh(figsize=(8, 6))
        ax.set_xlabel("Share of outputs with this flaw")
        fig = ax.get_figure()
        fig.tight_layout()
        fig.savefig(figs / "flaw_rates.png", dpi=150)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 5))
    for c, col in zip(CONDS, ["#9bb7d4", "#2e6da4", "#888888"]):
        sub = scores[scores.condition == c]
        ax.scatter(sub.recall, sub.precision, label=c, color=col, alpha=0.8)
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.set_title("Precision vs recall per output")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figs / "precision_recall.png", dpi=150)
    plt.close(fig)


def df_md(df):
    if df is None or df.empty:
        return "_(no data)_"
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(lines)


def write_report(path, dummy, n_outputs, summary, stats_df, mc, sens_df, flaw_df, agree_df):
    parts = []
    if dummy:
        parts.append("> **DUMMY DATA: this run only tests that the pipeline works. The numbers mean nothing.**\n")
    parts.append("# Analysis report\n")
    parts.append(f"Outputs analysed: {n_outputs}\n")
    parts.append("## 1. Summary by condition (mean over outputs)\n\n" + df_md(summary) + "\n")
    parts.append("## 2. Paired comparisons at paper level\n\nPrimary: A vs B. "
                 "Secondary: A vs C and B vs C (Holm-adjusted across secondary tests).\n\n"
                 + df_md(stats_df) + "\n")
    parts.append("## 3. Item-level McNemar test (A vs B)\n\n" + df_md(pd.DataFrame([mc])) + "\n")
    parts.append("## 4. Sensitivity checks (F1, A vs B)\n\n" + df_md(sens_df) + "\n")
    parts.append("## 5. Flaw rates (share of outputs with each flaw)\n\n" + df_md(flaw_df) + "\n")
    parts.append("## 6. Inter-annotator agreement BEFORE adjudication\n\n"
                 + (df_md(agree_df) if agree_df is not None else "_Annotator sheets not found._") + "\n")
    parts.append("## Notes\n\n- A positive mean_diff means the second condition scored higher.\n"
                 "- Report only the pre-registered primary test as the main result.\n"
                 "- Only report results from a run whose codebook was frozen before annotation.\n")
    path.write_text("\n".join(parts), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--make-dummy", action="store_true", help="create fake test data and analyse it")
    ap.add_argument("--data-dir", help="folder with gold/, private/, annotations/ (default: outputs)")
    args = ap.parse_args()

    setup_logging(ROOT / "outputs" / "logs" / "07_analysis.log")
    cfg = load_config()
    if args.make_dummy:
        base = resolve("outputs/dummy")
        make_dummy(base, cfg)
    else:
        base = resolve(args.data_dir or "outputs")
    dummy = args.make_dummy or "dummy" in str(base).lower()

    gold, real, meta = load_data(base)
    tables, figs = base / "tables", base / "figures"
    tables.mkdir(parents=True, exist_ok=True)
    figs.mkdir(parents=True, exist_ok=True)

    scores = score(gold, real, meta, 0.5)
    scores.to_csv(tables / "per_output_scores.csv", index=False)
    W = {"F1": wide(scores, "f1"), "Recall": wide(scores, "recall")}

    rows = []
    for metric in ("F1", "Recall"):
        r = paired(W[metric], "A", "B", cfg)
        if r:
            rows.append({"role": "primary", "metric": metric, **r, "holm_p": float("nan")})
    secondary = []
    for metric in ("F1", "Recall"):
        for c1, c2 in (("A", "C"), ("B", "C")):
            r = paired(W[metric], c1, c2, cfg)
            if r:
                secondary.append({"role": "secondary", "metric": metric, **r, "holm_p": float("nan")})
    testable = [s for s in secondary if s["wilcoxon_p"] == s["wilcoxon_p"]]
    if testable:
        adj = multipletests([s["wilcoxon_p"] for s in testable], method="holm")[1]
        for s, a in zip(testable, adj):
            s["holm_p"] = round(float(a), 4)
    rows += secondary
    stats_df = pd.DataFrame(rows)
    stats_df.to_csv(tables / "paired_comparisons.csv", index=False)

    sens_rows = []
    checks = [
        ("partial matches counted as 0", 0.0, None),
        ("partial matches counted as 1", 1.0, None),
        ("truncated outputs excluded", 0.5, lambda m: not m.truncated),
        ("high-leakage papers excluded", 0.5,
         lambda m: m.leakage_hits_for_paper < cfg["sensitivity_leakage_threshold"]),
    ]
    for label, w, keep in checks:
        r = paired(wide(score(gold, real, meta, w, keep), "f1"), "A", "B", cfg)
        if r:
            sens_rows.append({"check": label, **r})
    sens_df = pd.DataFrame(sens_rows)
    sens_df.to_csv(tables / "sensitivity_checks.csv", index=False)

    mc = mcnemar_items(gold, real, "A", "B")
    pd.DataFrame([mc]).to_csv(tables / "mcnemar_A_vs_B.csv", index=False)
    summary = scores.groupby("condition")[["precision", "recall", "f1"]].mean().round(3).reset_index()
    summary.to_csv(tables / "summary_by_condition.csv", index=False)
    flaw_df = flaw_table(gold, meta)
    flaw_df.to_csv(tables / "flaw_rates.csv", index=False)
    agree_df = agreement(base, cfg)
    if agree_df is not None:
        agree_df.to_csv(tables / "agreement_report.csv", index=False)
    else:
        log.warning("Annotator sheets not found: agreement report skipped.")

    figures(scores, flaw_df, figs)
    write_report(base / "analysis_report.md", dummy, len(meta), summary, stats_df, mc,
                 sens_df, flaw_df, agree_df)
    log.info("Done. Report: %s", base / "analysis_report.md")
    if dummy:
        log.info("This was DUMMY data. The numbers are only a test of the pipeline.")


if __name__ == "__main__":
    main()
