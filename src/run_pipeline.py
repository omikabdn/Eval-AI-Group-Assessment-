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
import subprocess
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
ROOT_DIR = SRC_DIR.parent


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
    ap.add_argument("--with-analysis", action="store_true",
                    help="also run Step 7 at the end (only use if outputs/gold/ is already ready!)")
    ap.add_argument("--analyze-only", action="store_true",
                    help="skip Steps 4-6 and run only Step 7 (07_analysis.py)")
    args = ap.parse_args()

    if args.analyze_only:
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

    if args.with_analysis:
        run_step("07_analysis.py")
        print("\nAll steps (4 -> 5 -> 6 -> 7) finished!")
    else:
        print("\nSteps 4, 5, and 6 finished!")
        print("Next manual step: fill in outputs/annotations/ sheets and create outputs/gold/ CSVs,")
        print("then run: python src/run_pipeline.py --analyze-only")


if __name__ == "__main__":
    main()