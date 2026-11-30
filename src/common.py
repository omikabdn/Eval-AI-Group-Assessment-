"""Shared helpers used by every step. You do not run this file directly."""
import csv
import glob
import json
import logging
import os
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
log = logging.getLogger("study")

try:  # loads KRUTRIM_API_KEY from the .env file (needs python-dotenv)
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

REQUIRED_KEYS = {
    "baselines": list, "datasets": list, "metrics": list, "ablations": list,
    "human_evaluation": dict, "significance_tests": list,
    "leakage_risks": list, "variance_reporting": dict,
}


def setup_logging(log_file=None):
    handlers = [logging.StreamHandler()]
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=handlers, force=True)


def load_config():
    with open(ROOT / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def resolve(path):
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def paper_id_from_filename(filename):
    stem = Path(filename).stem
    return re.sub(r"(_method|_anonymised|_anonymized|_redacted)$", "", stem, flags=re.IGNORECASE)


def discover_papers(input_dir, pattern, expected):
    folder = resolve(input_dir)
    if not folder.is_dir():
        raise SystemExit(f"ERROR: input folder not found: {folder}\n"
                         "Create it and put your .md files inside (see the guide).")
    files = sorted(glob.glob(str(folder / pattern)))
    if len(files) != expected:
        names = "\n  ".join(os.path.basename(f) for f in files) or "(none)"
        raise SystemExit(f"ERROR: expected {expected} .md files in {folder}, found {len(files)}:\n  {names}")
    papers = []
    for f in files:
        text = Path(f).read_text(encoding="utf-8")
        if len(text.strip()) < 200:
            raise SystemExit(f"ERROR: {os.path.basename(f)} is almost empty. Check that file.")
        papers.append({"paper_id": paper_id_from_filename(f), "filename": os.path.basename(f), "text": text})
    return papers


def load_metadata(cfg):
    path = resolve(cfg["paths"]["papers_csv"])
    meta = {}
    if path.exists():
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                meta[row["paper_id"]] = row
    else:
        log.warning("No %s - domains will show as 'unknown'. Fill them in later.", path)
    return meta


def domain_of(meta, pid):
    return meta.get(pid, {}).get("domain") or "unknown"


def load_leakage(cfg):
    path = resolve(cfg["paths"]["redaction_log"])
    counts = {}
    if path.exists():
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                counts[row["paper_id"]] = counts.get(row["paper_id"], 0) + 1
    else:
        log.warning("No redaction log found - leakage hits recorded as 0.")
    return counts


def check_cutoff(cfg, meta):
    cutoff = cfg["model"]["cutoff_year"]
    if not isinstance(cutoff, int):
        log.warning("Model cutoff year not set yet (currently %r). Check the model card and update config.yaml.", cutoff)
        return
    for pid, row in meta.items():
        try:
            if int(row.get("year", "")) <= cutoff:
                log.warning("Paper %s (year %s) is not after the model cutoff (%s).", pid, row["year"], cutoff)
        except ValueError:
            pass


def count_tokens(text):
    try:
        import tiktoken
        enc = tiktoken.get_encoding("cl100k_base")
        return len(enc.encode(text)), "tiktoken (cl100k_base)"
    except Exception:
        return int(len(text.split()) * 1.3), "rough estimate (install tiktoken for exact counts)"


def system_prompt():
    return (ROOT / "prompts" / "system_json_only.txt").read_text(encoding="utf-8").strip()


def load_prompt(name):
    return (ROOT / "prompts" / f"condition_{name}.txt").read_text(encoding="utf-8").strip()


def build_user_prompt(name, method_text):
    schema = (ROOT / "prompts" / "output_schema.txt").read_text(encoding="utf-8").strip()
    return (load_prompt(name) + "\n\nOUTPUT SCHEMA:\n" + schema
            + "\n\n--- METHOD TEXT (MARKDOWN, REDACTED + ANONYMISED) ---\n\n"
            + method_text + "\n\n--- END METHOD TEXT ---\n\nOutput ONLY valid JSON.")


def parse_model_json(text):
    """Returns (object or None, repaired_flag). Repaired = we had to cut extra text away."""
    text = text or ""
    try:
        return json.loads(text), False
    except json.JSONDecodeError:
        pass
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start:end + 1]), True
        except json.JSONDecodeError:
            pass
    return None, False


def validate_obj(obj):
    if not isinstance(obj, dict):
        return ["not_a_json_object"]
    problems = []
    for key, typ in REQUIRED_KEYS.items():
        if key not in obj:
            problems.append(f"missing:{key}")
        elif not isinstance(obj[key], typ):
            problems.append(f"wrong_type:{key}")
    return problems
