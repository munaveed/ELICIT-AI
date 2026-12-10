"""Runs the experiment: every app x condition x trial. Resumable: finished runs are skipped.

  python experiments/run_experiment.py                 full experiment (10 apps x 4 conditions x 3 trials = 120 runs)
  python experiments/run_experiment.py --demo          small demo (the 2 demo apps x 4 conditions x 1 trial = 8 runs)
  python experiments/run_experiment.py --plan          show what would run, then exit
  options: --trials N  --apps app01,app02  --conditions A,B  --out DIR  --retry-failed  --allow-changes

The order of the conditions rotates from app to app and trial to trial, so no condition always
runs first. Every run is saved in its own folder (prompts, replies, log, document, session.json)."""
import argparse
import csv
import json
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

import make_fact_sheets                                            # noqa: E402
from elicitai.cli import make_llm                                   # noqa: E402
from elicitai.client_sim import SimulatedClient                     # noqa: E402
from elicitai.config import load_config, load_prompts, prompt_fingerprint   # noqa: E402
from elicitai.engine import Engine                                  # noqa: E402

COLUMNS = ["app_id", "condition", "trial", "run_id", "stop_reason", "questions_asked", "completeness",
           "critical_all_defined", "llm_calls", "input_tokens", "output_tokens", "seconds", "model",
           "prompt_fingerprint", "started"]


def build_plan(app_ids, conditions, trials):
    """The condition order rotates: trial t, app i starts at condition (i + t - 1) mod n."""
    plan = []
    for trial in range(1, trials + 1):
        for i, app_id in enumerate(app_ids):
            shift = (i + trial - 1) % len(conditions)
            for cond in conditions[shift:] + conditions[:shift]:
                plan.append((app_id, cond, trial))
    return plan


def run_name(app_id, cond, trial):
    """The folder name of a run, for example app03_D_t2."""
    return f"{app_id}_{cond}_t{trial}"


def read_session(run_dir):
    """Read a run's session.json, or None if the run has not finished."""
    f = Path(run_dir) / "session.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def append_summary(path, session, app_id, cond, trial):
    """Add one line for a finished run to runs_summary.csv (creates the file with its header on first use)."""
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        if new:
            w.writeheader()
        row = {k: session.get(k) for k in COLUMNS}
        row.update(app_id=app_id, condition=cond, trial=trial)
        w.writerow(row)


def main(argv=None, llm=None):
    """Command-line entry point: build the plan, check the frozen fingerprint, then run every planned run
    that is not finished yet. Returns 0 if all runs finished, 1 if some failed, 2 for a setup error.
    """
    p = argparse.ArgumentParser(description="Run the ElicitAI experiment")
    p.add_argument("--demo", action="store_true")
    p.add_argument("--plan", action="store_true")
    p.add_argument("--trials", type=int)
    p.add_argument("--apps")
    p.add_argument("--conditions", default="A,B,C,D")
    p.add_argument("--out")
    p.add_argument("--retry-failed", action="store_true")
    p.add_argument("--allow-changes", action="store_true", help="run even though the prompts differ from the frozen ones")
    args = p.parse_args(argv)

    all_apps = {a["id"]: a for a in make_fact_sheets.load_apps()}
    role = "demo" if args.demo else "test"
    app_ids = args.apps.split(",") if args.apps else [i for i, a in all_apps.items() if a.get("role", "test") == role]
    unknown = [a for a in app_ids if a not in all_apps]
    if unknown:
        print("ERROR: unknown app id(s):", ", ".join(unknown))
        return 2
    conditions = [c.strip().upper() for c in args.conditions.split(",")]
    trials = args.trials or (1 if args.demo else 3)
    out = Path(args.out) if args.out else ROOT / "results" / ("demo" if args.demo else "raw")
    plan = build_plan(app_ids, conditions, trials)
    print(f"{len(plan)} runs planned: {len(app_ids)} app(s) x {len(conditions)} condition(s) x {trials} trial(s). Output: {out}")
    if args.plan:
        for n, (a, c, t) in enumerate(plan, 1):
            print(f"  {n:3d}. {run_name(a, c, t)}")
        return 0

    fingerprint = prompt_fingerprint()
    frozen = ROOT / "config" / "frozen_fingerprint.txt"
    if frozen.exists() and frozen.read_text(encoding="utf-8").strip() != fingerprint and not args.allow_changes:
        print("ERROR: the prompts or settings changed since they were frozen "
              f"(frozen {frozen.read_text(encoding='utf-8').strip()}, now {fingerprint}).")
        print("Results from different prompts must not be mixed. Undo the change, or re-freeze on purpose.")
        return 2
    print(f"Prompt fingerprint {fingerprint} ({'frozen' if frozen.exists() else 'not frozen yet'})")

    cfg = load_config()
    if llm is None:
        if not cfg["api_key"]:
            print("ERROR: no API key found. Open the .env file and put your key after LLM_API_KEY=")
            return 2
        llm = make_llm(cfg)
    prompts = load_prompts()
    # Create the fact sheets the first time if they do not exist yet.
    make_fact_sheets.main() if not (make_fact_sheets.OUT_DIR / f"{app_ids[0]}.txt").exists() else None
    out.mkdir(parents=True, exist_ok=True)
    summary = out / "runs_summary.csv"

    done = skipped = failed = aborts_in_row = 0
    started = time.time()
    try:
        for n, (app_id, cond, trial) in enumerate(plan, 1):
            name = run_name(app_id, cond, trial)
            # Resume support: a finished run is never repeated (a failed run only with --retry-failed).
            existing = read_session(out / name)
            if existing is not None and not (existing["stop_reason"] == "api_failures" and args.retry_failed):
                skipped += 1
                failed += existing["stop_reason"] == "api_failures"
                continue
            if existing is not None:
                shutil.rmtree(out / name)
            facts = (make_fact_sheets.OUT_DIR / f"{app_id}.txt").read_text(encoding="utf-8")
            client = SimulatedClient(llm, prompts, cfg, facts)
            engine = Engine(llm, cfg, prompts, out_dir=out, run_id=name, verbose=False, condition=cond)
            session, _ = engine.run(all_apps[app_id]["idea"], lambda q, h: client.answer(q, h))
            append_summary(summary, session, app_id, cond, trial)
            done += 1
            elapsed = time.time() - started
            eta = elapsed / done * (len(plan) - n) / 60
            print(f"[{n:3d}/{len(plan)}] {name:14s} stop={session['stop_reason']:14s} q={session['questions_asked']:2d} "
                  f"{session['seconds']:5.1f}s   about {eta:.0f} min left")
            if session["stop_reason"] == "api_failures":
                failed += 1
                aborts_in_row += 1
                if aborts_in_row >= 3:
                    print("STOPPING: three runs in a row failed because the API did not answer. "
                          "Check your connection and balance, then run the same command again to resume.")
                    return 1
            else:
                aborts_in_row = 0
    except KeyboardInterrupt:
        print("\nInterrupted. Run the same command again to resume where it stopped.")
        return 130

    print(f"\nFinished: {done} run(s) done, {skipped} already finished, {failed} failed. "
          f"Results in {out}  (summary: {summary.name})")
    if failed:
        print("Some runs failed. Run again with --retry-failed to repeat them.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
