#!/usr/bin/env python3
"""STEP 5 - Check that every model answer is valid JSON with the required keys.

Nothing is thrown away: invalid answers are flagged, never deleted.
Raw answers are never edited; parsed copies go to outputs/parsed/.
"""
import csv
import json

from common import ROOT, setup_logging, load_config, resolve, read_jsonl, parse_model_json, validate_obj, log


def main():
    setup_logging(ROOT / "outputs" / "logs" / "05_validate.log")
    cfg = load_config()
    raw_path = resolve(cfg["paths"]["raw_dir"]) / "generations.jsonl"
    if not raw_path.exists():
        raise SystemExit("No outputs/raw/generations.jsonl yet. Run step 4 first.")
    parsed_dir = resolve(cfg["paths"]["parsed_dir"])
    parsed_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for r in read_jsonl(raw_path):
        obj, repaired, problems = None, False, []
        if r.get("error"):
            problems = ["api_error"]
        else:
            obj, repaired = parse_model_json(r["raw_response"])
            problems = ["not_valid_json"] if obj is None else validate_obj(obj)
        ok = obj is not None and not problems
        fname = f"{r['paper_id']}_{r['prompt_name']}_{r['mode']}_s{r['seed']}_r{r['run_index']}.json"
        (parsed_dir / fname).write_text(json.dumps({
            "run_id": r["run_id"], "invalid": not ok, "problems": problems,
            "repaired": repaired, "parsed": obj,
        }, indent=2, ensure_ascii=False), encoding="utf-8")
        rows.append({
            "paper_id": r["paper_id"], "source_filename": r["source_filename"],
            "condition": r["condition"], "prompt_name": r["prompt_name"], "mode": r["mode"],
            "run_index": r["run_index"], "seed": r["seed"],
            "valid_json": obj is not None, "repaired": repaired,
            "missing_keys": ";".join(problems), "finish_reason": r.get("finish_reason"),
            "output_tokens": r.get("output_tokens"), "truncated": r.get("truncated"),
        })

    if not rows:
        raise SystemExit("generations.jsonl is empty.")
    report = parsed_dir / "validation_report.csv"
    with open(report, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    n = len(rows)
    n_ok = sum(1 for r in rows if not r["missing_keys"])
    n_rep = sum(1 for r in rows if r["repaired"])
    n_trunc = sum(1 for r in rows if r["truncated"])
    log.info("Checked %d answers: %d fully valid, %d repaired, %d invalid, %d cut off.",
             n, n_ok, n_rep, n - n_ok, n_trunc)
    log.info("Report: %s", report)
    log.info("Next: python src/06_build_annotation_sheet.py (after the full run) "
             "or review the pilot answers first.")


if __name__ == "__main__":
    main()
