#!/usr/bin/env python3
"""STEP 4 - Ask the model for an evaluation plan for every paper under every condition.

Every answer is appended as ONE line to outputs/raw/generations.jsonl and is never edited.
Safe to re-run: finished calls are skipped (unless --force). Failed calls are retried next time.

Examples:
  python src/04_run_generations.py --pilot --dry-run
  python src/04_run_generations.py --pilot --variance
  python src/04_run_generations.py --pilot --paraphrases
  python src/04_run_generations.py --full --variance
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import random
import sys
import time
import uuid

import openai
from openai import OpenAI

from common import (ROOT, setup_logging, load_config, resolve, discover_papers, load_metadata,
                    domain_of, load_leakage, check_cutoff, count_tokens, build_user_prompt,
                    system_prompt, read_jsonl, log)

PARAPHRASE_SUFFIXES = ("2", "3")
REFUSAL_HINTS = ("i can't", "i cannot", "i'm sorry", "i am sorry", "i won't", "i'm unable")


def sha(text):
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def looks_like_refusal(text):
    head = (text or "").strip().lower()[:200]
    return any(h in head for h in REFUSAL_HINTS)


def make_client(cfg):
    key = os.environ.get("KRUTRIM_API_KEY")
    if not key:
        sys.exit("ERROR: KRUTRIM_API_KEY is not set. Copy .env.example to .env and paste your key there.")
    # max_retries=0: our own retry loop below does the retrying, so retries are not doubled.
    return OpenAI(base_url=cfg["model"]["base_url"], api_key=key, max_retries=0)


def call_model(client, cfg, messages, params):
    """One call plus up to 3 retries (exponential backoff) on rate-limit and server errors."""
    last_err = None
    for attempt in range(4):
        try:
            resp = client.chat.completions.create(model=cfg["model"]["name"], messages=messages, **params)
            return resp, None
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as e:
            last_err = f"{type(e).__name__}: {e}"
            wait = 2 ** attempt
            log.warning("Temporary problem (%s). Waiting %ss, retry %d of 3.", last_err, wait, attempt + 1)
            time.sleep(wait)
        except openai.APIStatusError as e:
            return None, f"HTTP {e.status_code}: {e.message}"
    return None, f"gave up after 3 retries: {last_err}"


def make_job(paper, name, mode, run_index, params, do_sample):
    return {"paper": paper, "prompt_name": name, "condition": name[0], "mode": mode,
            "run_index": run_index, "params": params, "seed": params["seed"], "do_sample": do_sample}


def build_jobs(papers, conds, args, cfg):
    g, s, mt = cfg["greedy"], cfg["sampled"], cfg["max_tokens"]
    names = list(conds)
    if args.paraphrases:
        names += [f"{c}{k}" for c in conds for k in PARAPHRASE_SUFFIXES]
    greedy_runs = [1] if args.no_determinism_check else [1, 2]
    jobs = []
    for p in papers:
        for n in names:
            for ri in greedy_runs:
                params = {"temperature": g["temperature"], "top_p": g["top_p"],
                          "seed": g["seed"], "max_tokens": mt}
                jobs.append(make_job(p, n, "greedy", ri, params, g["do_sample"]))
        if args.variance:
            for n in conds:
                for sd in s["seeds"]:
                    params = {"temperature": s["temperature"], "top_p": s["top_p"],
                              "seed": sd, "max_tokens": mt}
                    jobs.append(make_job(p, n, "sampled", 1, params, s["do_sample"]))
    return jobs


def job_key(job):
    return (job["paper"]["paper_id"], job["prompt_name"], job["mode"], job["seed"], job["run_index"])


def load_existing(path):
    """Finished (error-free) calls, plus the first-run hash of each greedy case."""
    done, hashes = set(), {}
    if path.exists():
        for r in read_jsonl(path):
            if r.get("error"):
                continue  # failed calls are NOT marked done, so they get retried
            done.add((r["paper_id"], r["prompt_name"], r["mode"], r["seed"], r["run_index"]))
            if r["mode"] == "greedy" and r["run_index"] == 1 and r.get("determinism_check_hash"):
                hashes[(r["paper_id"], r["prompt_name"], r["mode"], r["seed"])] = r["determinism_check_hash"]
    return done, hashes


def run_one(client, cfg, job, meta, leak):
    p = job["paper"]
    pid = p["paper_id"]
    user_text = build_user_prompt(job["prompt_name"], p["text"])
    sys_text = system_prompt()
    method_tokens, counter = count_tokens(p["text"])
    over = method_tokens > cfg["input_token_warn"]
    if over:
        log.warning("%s: method text is %d tokens (over %d). Sent in full and flagged.",
                    pid, method_tokens, cfg["input_token_warn"])
    messages = [{"role": "system", "content": sys_text}, {"role": "user", "content": user_text}]
    resp, err = call_model(client, cfg, messages, job["params"])

    raw, finish, in_tok, out_tok, revision = "", None, None, None, None
    if resp is not None:
        choice = resp.choices[0]
        raw = choice.message.content or ""
        finish = choice.finish_reason
        if resp.usage:
            in_tok, out_tok = resp.usage.prompt_tokens, resp.usage.completion_tokens
        revision = getattr(resp, "system_fingerprint", None)
    if err is None and not raw:
        err = "empty response"

    return {
        "run_id": str(uuid.uuid4()),
        "paper_id": pid,
        "source_filename": p["filename"],
        "domain": domain_of(meta, pid),
        "condition": job["condition"],
        "prompt_name": job["prompt_name"],
        "prompt_version": "v1.0",
        "mode": job["mode"],
        "run_index": job["run_index"],
        "system_prompt": sys_text,
        "exact_rendered_prompt": user_text,
        "prompt_hash_sha256": sha(user_text),
        "method_tokens_precheck": method_tokens,
        "method_token_counter": counter,
        "truncated_input": over,
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "finish_reason": finish,
        "model": cfg["model"]["name"],
        "model_revision": revision,
        "quantisation": cfg["model"].get("quantisation"),
        "temperature": job["params"]["temperature"],
        "top_p": job["params"]["top_p"],
        "do_sample": job["do_sample"],
        "seed": job["params"]["seed"],
        "max_tokens": job["params"]["max_tokens"],
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "library_versions": {"openai": openai.__version__, "python": platform.python_version()},
        "hardware": f"{platform.system()} {platform.machine()}",
        "raw_response": raw,
        "truncated": finish == "length",
        "refusal": looks_like_refusal(raw),
        "error": err,
        "determinism_check_hash": sha(raw) if raw else None,
        "identical_to_run1": None,
        "leakage_hits_for_paper": leak.get(pid, 0),
    }


def dry_run(jobs, cfg):
    total_in = 0
    for j in jobs:
        n, _ = count_tokens(build_user_prompt(j["prompt_name"], j["paper"]["text"]))
        total_in += n
    print("\nDRY RUN - nothing was sent to the model.")
    print(f"API calls planned  : {len(jobs)}")
    print(f"Input tokens (est) : {total_in:,}")
    print(f"Output tokens, max : {len(jobs) * cfg['max_tokens']:,} (worst case)")
    print("Multiply these by your provider's price per token to estimate the cost.")


def build_blinding(cfg):
    """Creates outputs/blinded/<code>.json (no condition names) and outputs/private/blind_key.json."""
    raw_path = resolve(cfg["paths"]["raw_dir"]) / "generations.jsonl"
    latest = {}
    for r in read_jsonl(raw_path):
        if r["mode"] == "greedy" and r["run_index"] == 1 and not r["error"] \
                and r["prompt_name"] in cfg["conditions"]:
            latest[(r["paper_id"], r["prompt_name"])] = r  # last one wins after a --force re-run
    recs = sorted(latest.values(), key=lambda r: (r["paper_id"], r["prompt_name"]))
    if not recs:
        log.warning("No successful greedy answers to blind yet.")
        return
    rng = random.Random(cfg["seed"])
    rng.shuffle(recs)
    codes = rng.sample(range(100000, 999999), len(recs))
    blind_dir = resolve(cfg["paths"]["blinded_dir"])
    priv_dir = resolve(cfg["paths"]["private_dir"])
    blind_dir.mkdir(parents=True, exist_ok=True)
    priv_dir.mkdir(parents=True, exist_ok=True)
    for old in blind_dir.glob("*.json"):
        old.unlink()
    key = {}
    for r, code_num in zip(recs, codes):
        code = str(code_num)
        (blind_dir / f"{code}.json").write_text(json.dumps({
            "blind_code": code, "paper_id": r["paper_id"],
            "source_filename": r["source_filename"], "raw_response": r["raw_response"],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        key[code] = {"paper_id": r["paper_id"], "prompt_name": r["prompt_name"],
                     "condition": r["condition"], "truncated": r["truncated"],
                     "leakage_hits_for_paper": r["leakage_hits_for_paper"], "run_id": r["run_id"]}
    (priv_dir / "blind_key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")
    log.info("Blinded %d answers. The key is in %s - annotators must NOT open it.", len(recs), priv_dir)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pilot", action="store_true", help="only the pilot papers listed in config.yaml")
    ap.add_argument("--full", action="store_true", help="all papers")
    ap.add_argument("--conditions", default="A,B,C")
    ap.add_argument("--variance", action="store_true", help="also run the sampled (random) runs")
    ap.add_argument("--paraphrases", action="store_true", help="pilot only: also run the A2/A3/B2/B3/C2/C3 wordings")
    ap.add_argument("--no-determinism-check", action="store_true", help="run each greedy case once, not twice")
    ap.add_argument("--dry-run", action="store_true", help="count tokens and calls, call nothing")
    ap.add_argument("--input-dir", help="override the input folder in config.yaml")
    ap.add_argument("--delay", type=float, help="seconds to wait between calls")
    ap.add_argument("--force", action="store_true", help="re-run calls that are already saved")
    args = ap.parse_args()

    if args.pilot == args.full:
        ap.error("choose exactly one: --pilot or --full")
    if args.paraphrases and not args.pilot:
        ap.error("--paraphrases is only allowed with --pilot")

    setup_logging(ROOT / "outputs" / "logs" / "04_run_generations.log")
    cfg = load_config()
    conds = [c.strip().upper() for c in args.conditions.split(",")]
    bad = [c for c in conds if c not in cfg["conditions"]]
    if bad:
        ap.error(f"unknown condition(s): {bad}")

    papers = discover_papers(args.input_dir or cfg["paths"]["input_dir"], cfg["paths"]["input_glob"], cfg["papers_n"])
    if args.pilot:
        papers = [p for p in papers if p["paper_id"] in cfg["pilot_paper_ids"]]
        if not papers:
            sys.exit("ERROR: none of the pilot_paper_ids in config.yaml match your file names.")
    meta = load_metadata(cfg)
    leak = load_leakage(cfg)
    check_cutoff(cfg, meta)

    jobs = build_jobs(papers, conds, args, cfg)
    log.info("%d API calls planned for %d paper(s).", len(jobs), len(papers))
    if args.dry_run:
        dry_run(jobs, cfg)
        return

    client = make_client(cfg)
    raw_path = resolve(cfg["paths"]["raw_dir"]) / "generations.jsonl"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    done, first_hash = (set(), {}) if args.force else load_existing(raw_path)
    delay = args.delay if args.delay is not None else cfg["request_delay_seconds"]

    for i, job in enumerate(jobs, 1):
        if job_key(job) in done:
            continue
        pid, pn, mode, seed, ri = job_key(job)
        log.info("[%d/%d] %s %s %s seed=%s run=%d", i, len(jobs), pid, pn, mode, seed, ri)
        rec = run_one(client, cfg, job, meta, leak)
        base = (pid, pn, mode, seed)
        if mode == "greedy" and ri == 1 and rec["determinism_check_hash"]:
            first_hash[base] = rec["determinism_check_hash"]
        if mode == "greedy" and ri == 2 and base in first_hash and rec["determinism_check_hash"]:
            rec["identical_to_run1"] = rec["determinism_check_hash"] == first_hash[base]
            log.info("Determinism check: identical to run 1 = %s", rec["identical_to_run1"])
        with open(raw_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if rec["error"]:
            log.error("%s %s failed: %s", pid, pn, rec["error"])
        if rec["refusal"]:
            log.warning("%s %s looks like a refusal - check it by hand.", pid, pn)
        if rec["truncated"]:
            log.warning("%s %s was cut off at the token limit (finish_reason=length).", pid, pn)
        time.sleep(delay)

    build_blinding(cfg)
    log.info("Step 4 finished. Next: python src/05_validate_outputs.py")


if __name__ == "__main__":
    main()
