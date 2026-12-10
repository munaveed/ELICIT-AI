"""LLM judge: compares each run's document with the app's answer key.

  python experiments/judge.py --runs results/raw        judge every run not yet judged
  python experiments/judge.py --runs results/demo       judge the demo runs
  options: --out DIR  --model NAME  --rejudge  --limit N

Writes <out>/judgments.csv (one row per run and topic) and keeps the judge's prompt and raw
reply for every run in <out>/judge_raw/. The judge prompt (experiments/judge_prompt.txt) is NOT
part of the frozen system prompts: it may only be changed after the hand-check, and then every
run is judged again."""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

import make_fact_sheets                                      # noqa: E402
from elicitai.cli import make_llm                             # noqa: E402
from elicitai.config import load_config                       # noqa: E402
from elicitai.schema import CORE_SLOTS                        # noqa: E402
from metrics import MATCHES, PLACEMENTS                       # noqa: E402

PROMPT_FILE = ROOT / "experiments" / "judge_prompt.txt"
COLUMNS = ["run_id", "app_id", "condition", "trial", "topic", "key_status", "placement", "matches", "reason"]
NAME = re.compile(r"^(app\d+)_([ABCD])_t(\d+)$")


def key_text(app):
    """The answer key of an app as text for the judge prompt: one line per scored topic with its status and fact."""
    return "\n".join(f"{slot}: [{app['topics'][slot]['status']}] {app['topics'][slot]['fact']}" for slot in CORE_SLOTS)


def validate_judgment(raw, key_statuses):
    """Returns (True, {slot: {placement, matches, reason}}) or (False, reason).
    "matches" only matters for a confirmed topic the key marks REQUIRED; for every other topic it is stored as "na"."""
    try:
        data = json.loads(raw)
        topics = data["topics"]
    except (ValueError, KeyError, TypeError):
        return False, "not valid JSON with a 'topics' object"
    out = {}
    for slot in CORE_SLOTS:
        item = topics.get(slot) if isinstance(topics, dict) else None
        if not isinstance(item, dict):
            return False, f"topic '{slot}' is missing"
        placement, matches = item.get("placement"), item.get("matches", "na")
        if placement not in PLACEMENTS:
            return False, f"illegal placement for '{slot}'"
        if placement != "confirmed" or key_statuses[slot] != "REQUIRED":
            matches = "na"                                   # nothing to match against
        elif matches not in MATCHES or matches == "na":
            return False, f"a confirmed topic '{slot}' needs matches yes, partial or no"
        out[slot] = {"placement": placement, "matches": matches, "reason": str(item.get("reason", ""))[:200]}
    return True, out


def judge_one(llm, system, app, document, raw_dir, run_id, temperature=0.0):
    """Judge one document. Up to two attempts; every prompt and raw reply is saved in raw_dir.
    Returns (result, None) or (None, reason).
    """
    user = f"ANSWER KEY\n{key_text(app)}\n\nDOCUMENT\n{document}"
    last = "no reply"
    for attempt in (1, 2):
        (raw_dir / f"{run_id}_prompt_a{attempt}.txt").write_text("=== SYSTEM ===\n" + system + "\n\n=== USER ===\n" + user, encoding="utf-8")
        res = llm.complete("judge", system, user, json_mode=True, temperature=temperature, max_tokens=900)
        (raw_dir / f"{run_id}_response_a{attempt}.txt").write_text(res.text or f"[no reply] {res.error}", encoding="utf-8")
        ok, result = validate_judgment(res.text, {s: app["topics"][s]["status"] for s in CORE_SLOTS})
        if ok:
            return result, None
        last = result if not res.error else f"{result} ({res.error})"
    return None, last


def main(argv=None, llm=None):
    """Command-line entry point: judge every run that has no judgment yet (resumable)."""
    p = argparse.ArgumentParser(description="Judge documents against the answer keys")
    p.add_argument("--runs", default=str(ROOT / "results" / "raw"))
    p.add_argument("--out")
    p.add_argument("--model")
    p.add_argument("--rejudge", action="store_true")
    p.add_argument("--limit", type=int)
    args = p.parse_args(argv)

    runs = Path(args.runs)
    out = Path(args.out) if args.out else (runs.parent / "processed" if runs.name == "raw"
                                           else runs.with_name(runs.name + "_judged"))
    out.mkdir(parents=True, exist_ok=True)
    raw_dir = out / "judge_raw"
    raw_dir.mkdir(exist_ok=True)
    csv_path = out / "judgments.csv"
    if args.rejudge and csv_path.exists():
        csv_path.unlink()
    done = set()
    if csv_path.exists():
        with open(csv_path, encoding="utf-8") as f:
            done = {r["run_id"] for r in csv.DictReader(f)}

    cfg = load_config()
    if args.model:
        cfg["model"] = args.model
    if llm is None:
        if not cfg["api_key"]:
            print("ERROR: no API key found. Open the .env file and put your key after LLM_API_KEY=")
            return 2
        llm = make_llm(cfg)
    system = PROMPT_FILE.read_text(encoding="utf-8").strip()
    apps = {a["id"]: a for a in make_fact_sheets.load_apps()}

    todo = [d for d in sorted(runs.iterdir()) if d.is_dir() and NAME.match(d.name) and (d / "vision_document.md").exists()
            and d.name not in done]
    if args.limit:
        todo = todo[:args.limit]
    print(f"{len(todo)} run(s) to judge in {runs} ({len(done)} already judged). Output: {out}")
    new = not csv_path.exists()
    failed = 0
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        if new:
            w.writeheader()
        for n, d in enumerate(todo, 1):
            app_id, cond, trial = NAME.match(d.name).groups()
            document = (d / "vision_document.md").read_text(encoding="utf-8")
            result, problem = judge_one(llm, system, apps[app_id], document, raw_dir, d.name)
            if result is None:
                failed += 1
                print(f"[{n}/{len(todo)}] {d.name}: JUDGE FAILED ({problem})")
                continue
            for slot in CORE_SLOTS:
                w.writerow({"run_id": d.name, "app_id": app_id, "condition": cond, "trial": int(trial), "topic": slot,
                            "key_status": apps[app_id]["topics"][slot]["status"], **{k: result[slot][k] for k in ("placement", "matches", "reason")}})
            f.flush()
            print(f"[{n}/{len(todo)}] {d.name}: judged")
    print(f"Done. {len(todo) - failed} judged, {failed} failed. Output: {csv_path}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
