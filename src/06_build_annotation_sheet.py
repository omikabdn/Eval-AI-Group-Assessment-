#!/usr/bin/env python3
"""STEP 6 - Build the blind annotation sheets for each annotator, plus the empty
real-paper template they fill in from the original papers.

The sheets contain NO condition names. Each model answer appears only as a blind code.
Shuffled order, so the rows cannot reveal which prompt produced them.
"""
import json
import random

import pandas as pd

from common import ROOT, setup_logging, load_config, resolve, load_metadata, domain_of, parse_model_json, log

COMPONENTS = [  # (key in the model JSON, component name, field that holds the item's name)
    ("baselines", "baseline", "name"),
    ("datasets", "dataset", "name"),
    ("metrics", "metric", "name"),
    ("ablations", "ablation", "name"),
    ("significance_tests", "significance_test", "test"),
]
COLUMNS = ["annotation_id", "paper_id", "source_filename", "domain", "blind_code", "annotator_id",
           "component", "item_name_from_model", "item_name_from_paper", "real_item_id", "label",
           "validity_score_0_2", "flaw_type", "flaw_notes", "cannot_be_judged"]
REAL_COLUMNS = ["paper_id", "source_filename", "domain", "real_item_id", "component",
                "item_name_from_paper", "annotator_id", "notes"]
REAL_SLOTS = 8  # empty slots per paper for real evaluation items; unused slots get deleted


def main():
    setup_logging(ROOT / "outputs" / "logs" / "06_annotation_sheet.log")
    cfg = load_config()
    meta = load_metadata(cfg)
    files = sorted(resolve(cfg["paths"]["blinded_dir"]).glob("*.json"))
    if not files:
        raise SystemExit("No blinded answers found. Run step 4 first.")

    rows, papers = [], {}
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        papers[d["paper_id"]] = d["source_filename"]
        base = {"paper_id": d["paper_id"], "source_filename": d["source_filename"],
                "domain": domain_of(meta, d["paper_id"]), "blind_code": d["blind_code"]}
        obj, _ = parse_model_json(d["raw_response"])
        if obj is None:
            rows.append({**base, "component": "parse_failure",
                         "item_name_from_model": "(answer was not valid JSON)"})
            continue
        for key, comp, field in COMPONENTS:
            for item in obj.get(key) or []:
                name = item.get(field, "") if isinstance(item, dict) else str(item)
                rows.append({**base, "component": comp, "item_name_from_model": str(name)})
        he = obj.get("human_evaluation") or {}
        rows.append({**base, "component": "human_evaluation",
                     "item_name_from_model": "needed" if he.get("needed") else "not needed"})

    random.Random(cfg["seed"]).shuffle(rows)
    for i, r in enumerate(rows, 1):
        r["annotation_id"] = f"AN{i:05d}"

    ann_dir = ROOT / "outputs" / "annotations"
    ann_dir.mkdir(parents=True, exist_ok=True)
    base_df = pd.DataFrame(rows).reindex(columns=COLUMNS).fillna("")
    base_df.to_csv(ann_dir / "annotation_sheet_blank.csv", index=False)
    for name in cfg["annotators"]:
        df = base_df.copy()
        df["annotator_id"] = name
        df.to_csv(ann_dir / f"annotation_sheet_{name}.csv", index=False)

        real_rows = []
        for pid, fname in sorted(papers.items()):
            for j in range(1, REAL_SLOTS + 1):
                real_rows.append({"paper_id": pid, "source_filename": fname, "domain": domain_of(meta, pid),
                                  "real_item_id": f"{pid}-R{j}", "component": "",
                                  "item_name_from_paper": "", "annotator_id": name, "notes": ""})
        pd.DataFrame(real_rows, columns=REAL_COLUMNS).to_csv(
            ann_dir / f"real_evaluation_template_{name}.csv", index=False)

    log.info("Wrote %d blind rows. Sheets for: %s", len(rows), ", ".join(cfg["annotators"]))
    log.info("Files are in %s. Annotators should do the REAL template first (see the guide).", ann_dir)


if __name__ == "__main__":
    main()
