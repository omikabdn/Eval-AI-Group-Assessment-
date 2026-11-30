#!/usr/bin/env python3
"""STEP 3 - Size and safety check. Changes no files and calls no model.

It tells you: how many tokens each paper and prompt uses, whether any paper is too
long, whether Condition C accidentally contains persona words, and whether any
author-identifying text may have survived the redaction in Step 2.
"""
import argparse
import re
import sys

from common import (ROOT, setup_logging, load_config, discover_papers, load_metadata,
                    check_cutoff, count_tokens, build_user_prompt, system_prompt, load_prompt, log)

LEAK_PATTERNS = {
    "arXiv mention": r"arxiv",
    "@ sign": r"@",
    "'et al.'": r"et al\.",
    "web link": r"https?://",
    "author-year citation": r"\(\s*[A-Z][a-z]+[^()]{0,40},?\s*(19|20)\d{2}\s*\)",
}
C_FORBIDDEN = ["reviewer", "sceptical", "skeptical", "careful", "leakage", "misleading"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input-dir", help="override the input folder in config.yaml")
    ap.add_argument("--allow-truncate", action="store_true", help="do not stop on papers that are too long")
    args = ap.parse_args()

    setup_logging(ROOT / "outputs" / "logs" / "03_token_check.log")
    cfg = load_config()
    papers = discover_papers(args.input_dir or cfg["paths"]["input_dir"], cfg["paths"]["input_glob"], cfg["papers_n"])
    meta = load_metadata(cfg)
    check_cutoff(cfg, meta)

    bad = [w for w in C_FORBIDDEN if w in load_prompt("C").lower()]
    if bad:
        log.warning("Condition C contains persona words %s. Remove them from prompts/condition_C.txt.", bad)
    else:
        log.info("Condition C wording check passed (no persona words).")

    print(f"\n{'paper':<7}{'file':<22}{'method':>8}{'A total':>10}{'B total':>10}{'C total':>10}  status")
    print("-" * 80)
    failures, counter = 0, ""
    for p in papers:
        method_tokens, counter = count_tokens(p["text"])
        totals = {}
        for c in ("A", "B", "C"):
            totals[c], counter = count_tokens(system_prompt() + "\n" + build_user_prompt(c, p["text"]))
        worst = max(totals.values())
        if worst > cfg["input_token_fail"]:
            status, failures = "FAIL (too long)", failures + 1
        elif worst > cfg["input_token_warn"]:
            status = "WARN (long)"
        else:
            status = "OK"
        print(f"{p['paper_id']:<7}{p['filename'][:21]:<22}{method_tokens:>8}"
              f"{totals['A']:>10}{totals['B']:>10}{totals['C']:>10}  {status}")
        for label, pat in LEAK_PATTERNS.items():
            hits = re.findall(pat, p["text"], flags=re.IGNORECASE)
            if hits:
                log.warning("%s: possible leftover '%s' (%d times). Check this file by hand. "
                            "This script will NOT edit it.", p["paper_id"], label, len(hits))
    print(f"\nToken counter used: {counter}")

    if failures and not args.allow_truncate:
        print(f"\nSTOP: {failures} paper(s) exceed {cfg['input_token_fail']} tokens. "
              "Shorten those files or rerun with --allow-truncate.")
        sys.exit(1)
    print("\nToken check finished. Next: python src/04_run_generations.py --pilot --dry-run")


if __name__ == "__main__":
    main()
