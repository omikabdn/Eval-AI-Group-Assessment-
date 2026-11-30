#!/usr/bin/env python3
"""STEP 8 - Power simulation. Helps justify using 16 papers.

Uses only random numbers, no real data. For each sample size and expected F1 difference it
simulates many studies and counts how often a real difference is detected (power).
Assumed SD of the paper-level differences: 0.15 (from the study design).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

from common import ROOT, setup_logging, load_config, log  # noqa: E402


def power(n, delta, sd, sims, rng, alpha):
    hits = 0
    for _ in range(sims):
        d = rng.normal(delta, sd, n)
        if stats.ttest_1samp(d, 0.0).pvalue < alpha and d.mean() > 0:
            hits += 1
    return hits / sims


def main():
    setup_logging(ROOT / "outputs" / "logs" / "08_power.log")
    cfg = load_config()
    rng = np.random.default_rng(cfg["seed"])
    ns, deltas, sd, sims = [8, 12, 16, 20, 24, 30], [0.10, 0.12, 0.15], 0.15, 2000
    rows = []
    for d in deltas:
        for n in ns:
            rows.append({"papers_n": n, "expected_F1_diff": d, "sd_of_diffs": sd,
                         "power": round(power(n, d, sd, sims, rng, cfg["alpha"]), 3)})
    df = pd.DataFrame(rows)
    tables = ROOT / "outputs" / "tables"
    figs = ROOT / "outputs" / "figures"
    tables.mkdir(parents=True, exist_ok=True)
    figs.mkdir(parents=True, exist_ok=True)
    df.to_csv(tables / "power_table.csv", index=False)
    print("\nPower (chance of detecting the difference), rows = number of papers:\n")
    print(df.pivot(index="papers_n", columns="expected_F1_diff", values="power").to_string())

    fig, ax = plt.subplots(figsize=(6, 4))
    for d in deltas:
        sub = df[df.expected_F1_diff == d]
        ax.plot(sub.papers_n, sub.power, marker="o", label=f"expected difference {d}")
    ax.axhline(0.8, ls="--", color="grey", label="80% power")
    ax.axvline(16, ls=":", color="grey", label="our 16 papers")
    ax.set_xlabel("Number of papers")
    ax.set_ylabel("Power")
    ax.set_title("Power curve (paired, alpha 0.05)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(figs / "power_curve.png", dpi=150)
    log.info("Saved power table and curve to outputs/tables and outputs/figures.")


if __name__ == "__main__":
    main()
