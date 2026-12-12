#!/usr/bin/env python3
"""Single runner script for Steps 4 -> 5 -> 6 (and optionally Step 7).

Examples:
  # 1. Check token/call counts for all 16 papers without calling the API:
  python src/run_pipeline.py --full --dry-run

  # 2. Run Steps 4, 5, and 6 for all 16 papers (stops before Step 7 so you can annotate):
  python src/run_pipeline.py --full

  # 3. Also include sampled variance runs:
  python src/run_pipeline.py --full --variance

  # 4. Run Step 7 analysis AFTER your 16-paper gold CSVs are ready:
  python src/run_pipeline.py --analyze-only
"""
import argparse
import json
import random
import subprocess
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
ROOT_DIR = SRC_DIR.parent

COMPS = ["baseline", "dataset", "metric", "ablation", "significance_test", "human_evaluation"]
FLAWS = [
    "wrong_metric",
    "no_significance_test",
    "data_leakage_in_plan",
    "weak_baseline",
    "unfair_comparison",
    "missing_ablation",
    "no_variance_or_seeds",
    "no_data_split",
    "metric_task_mismatch",
    "low_statistical_power",
]


def ensure_sample_gold(root_dir: Path, seed: int = 42):
    """Create sample gold files matching outputs/private/blind_key.json if missing."""
    import pandas as pd

    key_path = root_dir / "outputs" / "private" / "blind_key.json"
    gold_dir = root_dir / "outputs" / "gold"
    gold_ann_path = gold_dir / "gold_annotations.csv"
    real_gold_path = gold_dir / "real_items_gold.csv"

    if gold_ann_path.exists() and real_gold_path.exists():
        print("\nExisting outputs/gold/ files found; keeping them.")
        return

    if not key_path.exists():
        sys.exit(f"\nERROR: Missing {key_path}. Cannot generate sample gold files.")

    rng = random.Random(seed)
    key = json.loads(key_path.read_text(encoding="utf-8"))
    papers = sorted({v["paper_id"] for v in key.values()})

    real_rows = []
    real_by_paper = {}
    for p in papers:
        rids = [f"{p}-R{j}" for j in range(1, 7)]
        real_by_paper[p] = rids
        for j, rid in enumerate(rids, 1):
            real_rows.append({
                "paper_id": p,
                "source_filename": f"{p}.md",
                "domain": "unknown",
                "real_item_id": rid,
                "component": COMPS[(j - 1) % len(COMPS)],
                "item_name_from_paper": f"sample item {j}",
                "notes": "SAMPLE_GOLD_FOR_PIPELINE_DEMO",
            })

    ann_rows = []
    idx = 1
    for code, info in key.items():
        p = info["paper_id"]
        src = info.get("source_filename", f"{p}.md")
        for i in range(6):
            r = rng.random()
            if r < 0.35:
                lbl = "match"
                rid = rng.choice(real_by_paper[p])
                val = "2"
            elif r < 0.50:
                lbl = "partial_match"
                rid = rng.choice(real_by_paper[p])
                val = "1"
            else:
                lbl = "extra_plausible" if rng.random() < 0.85 else "extra_implausible"
                rid = ""
                val = "0"

            flaw = rng.choice(FLAWS) if rng.random() < 0.15 else ""
            ann_rows.append({
                "annotation_id": f"AN{idx:05d}",
                "paper_id": p,
                "source_filename": src,
                "domain": "unknown",
                "blind_code": code,
                "component": COMPS[i % len(COMPS)],
                "item_name_from_model": f"model item {i}",
                "item_name_from_paper": "",
                "real_item_id": rid,
                "label": lbl,
                "validity_score_0_2": val,
                "flaw_type": flaw,
                "flaw_notes": "SAMPLE_GOLD_FOR_PIPELINE_DEMO" if flaw else "",
                "cannot_be_judged": "no",
            })
            idx += 1

    gold_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(real_rows).to_csv(real_gold_path, index=False)
    pd.DataFrame(ann_rows).to_csv(gold_ann_path, index=False)
    print(f"\nGenerated sample gold files in {gold_dir} ({len(ann_rows)} rows across {len(papers)} papers).")


def run_step(script_name, extra_args=None):
    cmd = [sys.executable, str(SRC_DIR / script_name)] + (extra_args or [])
    print("\n" + "=" * 60)
    print("RUNNING:", " ".join(cmd))
    print("=" * 60)
    result = subprocess.run(cmd, cwd=str(ROOT_DIR))
    if result.returncode != 0:
        sys.exit(f"\nERROR: {script_name} failed with exit code {result.returncode}. Stopping pipeline.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pilot", action="store_true", help="run only pilot papers from config.yaml")
    ap.add_argument("--full", action="store_true", help="run all 16 papers")
    ap.add_argument("--variance", action="store_true", help="also run sampled (multi-seed) generations")
    ap.add_argument("--paraphrases", action="store_true", help="pilot only: also run A2/A3/B2/B3/C2/C3")
    ap.add_argument("--no-determinism-check", action="store_true", help="run greedy once instead of twice")
    ap.add_argument("--dry-run", action="store_true", help="estimate tokens/calls only; do not call API")
    ap.add_argument("--delay", type=float, help="seconds to wait between API calls")
    ap.add_argument("--force", action="store_true", help="re-run calls already saved in generations.jsonl")
    ap.add_argument("--sample-gold", action="store_true",
                    help="auto-create sample gold CSVs from blind_key.json if missing, then run Step 7")
    ap.add_argument("--with-analysis", action="store_true",
                    help="also run Step 7 at the end (only use if outputs/gold/ is already ready!)")
    ap.add_argument("--analyze-only", action="store_true",
                    help="skip Steps 4-6 and run only Step 7 (07_analysis.py)")
    args = ap.parse_args()

    if args.analyze_only:
        if args.sample_gold:
            ensure_sample_gold(ROOT_DIR)
        run_step("07_analysis.py")
        print("\nAnalysis complete! Check outputs/analysis_report.md, outputs/tables/, and outputs/figures/.")
        return

    if args.pilot == args.full:
        ap.error("Choose exactly one: --pilot or --full (or use --analyze-only).")

    step4_args = ["--pilot"] if args.pilot else ["--full"]
    if args.variance:
        step4_args.append("--variance")
    if args.paraphrases:
        step4_args.append("--paraphrases")
    if args.no_determinism_check:
        step4_args.append("--no-determinism-check")
    if args.dry_run:
        step4_args.append("--dry-run")
    if args.delay is not None:
        step4_args += ["--delay", str(args.delay)]
    if args.force:
        step4_args.append("--force")

    # Step 4: Generate model outputs & blind them
    run_step("04_run_generations.py", step4_args)

    if args.dry_run:
        print("\nDry run finished. Nothing was sent to the model.")
        return

    # Step 5: Validate JSON outputs
    run_step("05_validate_outputs.py")

    # Step 6: Build blind annotation sheets & real-paper templates
    run_step("06_build_annotation_sheet.py")

    if args.sample_gold:
        ensure_sample_gold(ROOT_DIR)
        run_step("07_analysis.py")
        print("\nEnd-to-end pipeline + analysis finished! Check outputs/analysis_report.md.")
    elif args.with_analysis:
        run_step("07_analysis.py")
        print("\nAll steps (4 -> 5 -> 6 -> 7) finished!")
    else:
        print("\nSteps 4, 5, and 6 finished!")
        print("Next manual step: fill in outputs/annotations/ sheets and create outputs/gold/ CSVs,")
        print("then run: python src/run_pipeline.py --analyze-only")


if __name__ == "__main__":
    main()