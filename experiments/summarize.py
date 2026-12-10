"""Prints a table of every run (stop reason, questions, judged metrics) and the mean per condition.
  python experiments/summarize.py --runs results/demo
  python experiments/summarize.py --runs results/raw
Needs runs_summary.csv (from run_experiment.py) and, for the metrics, judgments.csv (from judge.py)."""
import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))
from metrics import run_metrics                                   # noqa: E402


def judged_dir_for(runs):
    """Where the judgments of a runs folder live: results/processed for results/raw, otherwise <runs>_judged."""
    runs = Path(runs)
    return runs.parent / "processed" if runs.name == "raw" else runs.with_name(runs.name + "_judged")


def load(runs, judged):
    """Read runs_summary.csv and judgments.csv into dictionaries keyed by run name."""
    summary = {f"{r['app_id']}_{r['condition']}_t{r['trial']}": r
               for r in csv.DictReader(open(Path(runs) / "runs_summary.csv", encoding="utf-8"))}
    topics = {}
    jf = Path(judged) / "judgments.csv"
    if jf.exists():
        for r in csv.DictReader(open(jf, encoding="utf-8")):
            topics.setdefault(r["run_id"], {})[r["topic"]] = {"key": r["key_status"], "placement": r["placement"], "matches": r["matches"]}
    return summary, topics


def summarize(runs, judged=None):
    """Build the text table of every run and the mean per condition."""
    summary, topics = load(runs, judged or judged_dir_for(runs))
    lines = ["%-11s %-15s %2s %6s | %5s %5s %7s %6s %5s %5s" %
             ("run", "stop reason", "q", "resolv", "compl", "wrong", "inc.exc", "missed", "undec", "prem")]
    per_cond = {}
    for rid in sorted(summary):
        s = summary[rid]
        cond = rid.split("_")[1]
        if rid in topics:
            m = run_metrics(topics[rid], s["stop_reason"], cond)
            per_cond.setdefault(cond, []).append((m, int(s["questions_asked"])))
            lines.append("%-11s %-15s %2s %6s | %5.2f %5d %7d %6d %5d %5s" % (
                rid, s["stop_reason"], s["questions_asked"], s["completeness"] or "-", m["completeness"], m["wrong_confirmations"],
                m["incorrect_exclusions"], m["missed_exclusions"], m["undecided_left_open"], m["premature_stop"]))
        else:
            lines.append("%-11s %-15s %2s %6s | not judged yet" % (rid, s["stop_reason"], s["questions_asked"], s["completeness"] or "-"))
    if per_cond:
        lines += ["", "Mean per condition (judged runs only):",
                  "%-4s %4s %5s %5s %7s %5s %5s" % ("cond", "runs", "compl", "wrong", "inc.exc", "quest", "prem")]
        for cond in sorted(per_cond):
            ms = per_cond[cond]
            n = len(ms)
            prem = [m["premature_stop"] for m, _ in ms if m["premature_stop"] is not None]
            lines.append("%-4s %4d %5.2f %5.2f %7.2f %5.1f %5s" % (
                cond, n, sum(m["completeness"] for m, _ in ms) / n, sum(m["wrong_confirmations"] for m, _ in ms) / n,
                sum(m["incorrect_exclusions"] for m, _ in ms) / n, sum(q for _, q in ms) / n,
                f"{sum(prem) / len(prem):.2f}" if prem else "-"))
    return "\n".join(lines)


def main(argv=None):
    """Command-line entry point: python experiments/summarize.py --runs results/raw"""
    p = argparse.ArgumentParser(description="Summarize an experiment run folder")
    p.add_argument("--runs", default=str(ROOT / "results" / "raw"))
    p.add_argument("--judged")
    args = p.parse_args(argv)
    if not (Path(args.runs) / "runs_summary.csv").exists():
        print(f"ERROR: {Path(args.runs) / 'runs_summary.csv'} not found. Run the experiment first.")
        return 2
    print(summarize(args.runs, args.judged))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
