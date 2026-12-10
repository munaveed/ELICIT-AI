"""Analysis of the experiment (Deliverable 2, Part B, Sections 15-20).

  python experiments/analyze.py --runs results/raw            (judgments from results/processed)

Per-run metrics (metrics.py) are averaged over the three trials of each app, so every condition
has one value per app. The four CONFIRMATORY tests of the plan are paired exact signed-rank tests
of D against a baseline, each judged at 0.05/4 = 0.0125. Every other comparison is EXPLORATORY and
reported without correction."""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

from metrics import run_metrics                      # noqa: E402
from stats import compare, median, stdev                    # noqa: E402
from summarize import judged_dir_for                 # noqa: E402

CONDITIONS = "ABCD"
# Bonferroni correction: the four confirmatory tests share one 0.05 error budget.
ALPHA = 0.05 / 4
MEASURES = ["completeness", "completeness_partial_credit", "wrong_confirmations", "incorrect_exclusions",
            "missed_exclusions", "undecided_left_open", "questions", "premature_stop", "premature_stop_lenient"]
# id, research question, measure, baseline compared with D, higher is better?
CONFIRMATORY = [("T1", "RQ1", "completeness", "A", True), ("T2", "RQ1", "completeness", "B", True),
                ("T3", "RQ2", "premature_stop", "C", False), ("T4", "RQ2", "questions", "C", False)]
EXPLORATORY = [("E1", "RQ1", "completeness", "C", True)] + \
              [(f"E{i}", "RQ1", "completeness_partial_credit", b, True) for i, b in zip((2, 3, 4), "ABC")] + \
              [(f"E{i}", "safety", "wrong_confirmations", b, False) for i, b in zip((5, 6, 7), "ABC")] + \
              [(f"E{i}", "safety", "incorrect_exclusions", b, False) for i, b in zip((8, 9, 10), "ABC")] + \
              [("E11", "RQ2", "premature_stop_lenient", "C", False)]


def per_run(runs_dir, judged_dir):
    """One row of metrics per judged run (the judge's placements and matches turned into numbers by metrics.py).
    For condition C the confidence reported at the last stopping check is added.
    """
    runs_dir, judged_dir = Path(runs_dir), Path(judged_dir)
    topics = defaultdict(dict)
    for r in csv.DictReader(open(judged_dir / "judgments.csv", encoding="utf-8")):
        topics[r["run_id"]][r["topic"]] = {"key": r["key_status"], "placement": r["placement"], "matches": r["matches"]}
    out = []
    for r in csv.DictReader(open(runs_dir / "runs_summary.csv", encoding="utf-8")):
        rid = f"{r['app_id']}_{r['condition']}_t{r['trial']}"
        if rid not in topics:
            continue
        m = run_metrics(topics[rid], r["stop_reason"], r["condition"])
        m.update(questions=int(r["questions_asked"]), app_id=r["app_id"], condition=r["condition"], trial=int(r["trial"]),
                 run_id=rid, stop_reason=r["stop_reason"], confidence_at_stop=None)
        sf = runs_dir / rid / "session.json"
        if r["condition"] == "C" and sf.exists():
            decisions = json.loads(sf.read_text(encoding="utf-8")).get("stopping_decisions") or [{}]
            m["confidence_at_stop"] = decisions[-1].get("confidence")
        out.append(m)
    return out


def per_app_means(runs):
    """Average each measure over the three trials of an app: {(measure, condition): {app: mean}}.
    All tests then use one value per app.
    """
    acc = defaultdict(lambda: defaultdict(list))
    for r in runs:
        for k in MEASURES:
            if r.get(k) is not None:
                acc[(k, r["condition"])][r["app_id"]].append(r[k])
    return {key: {app: sum(v) / len(v) for app, v in apps.items()} for key, apps in acc.items()}


def descriptives(means, runs=None):
    """Mean, median, minimum and maximum over the apps, for each measure and condition."""
    rows = []
    for (measure, cond), apps in sorted(means.items()):
        v = list(apps.values())
        rows.append({"measure": measure, "condition": cond, "apps": len(v), "mean": sum(v) / len(v),
                     "median": median(v), "min": min(v), "max": max(v), "sd_apps": stdev(v)})
        if runs is not None:
            rv = [r[measure] for r in runs if r["condition"] == cond and r.get(measure) is not None]
            rows[-1]["sd_runs"] = stdev(rv)
            rows[-1]["runs"] = len(rv)
    return rows


def run_tests(means):
    """Run the planned comparisons of D against a baseline: the four confirmatory tests (T1 to T4) and the
    exploratory ones. Each row gets a verdict; the exploratory ones are never called significant.
    """
    rows = []
    for family, tests in (("confirmatory", CONFIRMATORY), ("exploratory", EXPLORATORY)):
        for tid, rq, measure, other, hib in tests:
            d, o = means.get((measure, "D")), means.get((measure, other))
            if not d or not o:
                continue
            c = compare(d, o, hib)
            if family == "confirmatory":
                verdict = ("significant at 0.0125" if c["p"] < ALPHA else
                           "cannot reach 0.0125 with so few differing apps" if c["min_p"] >= ALPHA else "not significant at 0.0125")
            else:
                verdict = "exploratory (not corrected)"
            rows.append({"id": tid, "family": family, "rq": rq, "measure": measure, "comparison": f"D vs {other}",
                         "higher_is_better": hib, "n_apps": c["n_apps"], "n_differing": c["n"], "median_diff": c["median_diff"],
                         "mean_diff": c["mean_diff"], "ci_low": c["ci_low"], "ci_high": c["ci_high"], "rank_biserial": c["rank_biserial"], "d_better": c["d_better"], "ties": c["ties"], "d_worse": c["d_worse"],
                         "w": c["w"], "p": c["p"], "min_p": c["min_p"], "verdict": verdict})
    return rows


def stop_tables(runs):
    """For each condition: how the runs stopped and how many stopped prematurely (strict and lenient)."""
    rows = []
    for cond in CONDITIONS:
        rs = [r for r in runs if r["condition"] == cond]
        if not rs:
            continue
        by_reason = defaultdict(int)
        for r in rs:
            by_reason[r["stop_reason"]] += 1
        self_stop = [r for r in rs if r["premature_stop"] is not None]
        rows.append({"condition": cond, "runs": len(rs), "stop_reasons": dict(by_reason),
                     "premature_strict": sum(r["premature_stop"] for r in self_stop) if self_stop else None,
                     "premature_lenient": sum(r["premature_stop_lenient"] for r in self_stop) if self_stop else None})
    return rows


def md_table(headers, rows):
    """A Markdown table from a list of headers and a list of rows."""
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def fmt(x, nd=3):
    """Format a number with `nd` decimals; '-' for None."""
    return "-" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def build_report(runs, means, desc, tests, stops):
    """The text of analysis_report.md: descriptives, stop reasons, confirmatory tests, exploratory comparisons."""
    napps = len({r["app_id"] for r in runs})
    L = [f"# Results of the experiment ({len(runs)} judged runs, {napps} apps)", "",
         "Each value below is first averaged over the three trials of an app, so every condition has one value per app.", "",
         "## Descriptive statistics (over apps)", ""]
    for measure in MEASURES:
        rows = [d for d in desc if d["measure"] == measure]
        if rows:
            L += [f"**{measure}**", "", md_table(["condition", "apps", "mean", "SD over apps", "SD over runs", "median", "min", "max"],
                  [[d["condition"], d["apps"], fmt(d["mean"]), fmt(d["sd_apps"]), fmt(d.get("sd_runs")), fmt(d["median"]), fmt(d["min"]), fmt(d["max"])] for d in rows]), ""]
    L += ["## How the runs stopped", "", md_table(["condition", "runs", "stop reasons", "premature (strict)", "premature (lenient, sensitivity)"],
          [[s["condition"], s["runs"], s["stop_reasons"], fmt(s["premature_strict"]), fmt(s["premature_lenient"])] for s in stops]), ""]
    for family, title in (("confirmatory", f"## Confirmatory tests (each judged at 0.05/4 = {ALPHA:.4f})"),
                          ("exploratory", "## Exploratory comparisons (no correction for multiple tests)")):
        rows = [t for t in tests if t["family"] == family]
        L += [title, "", md_table(["id", "RQ", "measure", "comparison", "apps differing", "median diff (D - other)", "mean diff [95% bootstrap CI]", "rank-biserial r", "D better / tie / worse",
                                   "W", "p", "smallest possible p", "verdict"],
              [[t["id"], t["rq"], t["measure"], t["comparison"], f"{t['n_differing']}/{t['n_apps']}", fmt(t["median_diff"]),
                f"{t['mean_diff']:+.3f} [{t['ci_low']:+.3f}, {t['ci_high']:+.3f}]", f"{t['rank_biserial']:+.2f}",
                f"{t['d_better']} / {t['ties']} / {t['d_worse']}", fmt(t["w"], 1), fmt(t["p"], 4), fmt(t["min_p"], 4), t["verdict"]] for t in rows]), ""]
    L += ["Notes: the test is an exact paired signed-rank test that stays valid with tied differences. Apps where two conditions score the same are "
          "dropped, which is why the smallest possible p depends on the number of differing apps. Fewer questions count as better for T4. The interval is a 95% percentile bootstrap interval "
          "(10,000 resamples of the apps, seed 1) of the mean paired difference; the effect size is the matched-pairs rank-biserial correlation "
          "(W+ minus W-, divided by their sum; +1 means D higher on every differing app). Both are computed on the same per-app values as the test.", ""]
    return "\n".join(L)


def figures(runs, means, out):
    """Draw Figure 1 (completeness per app and condition) and Figure 2 (confidence against what condition C had
    captured). Skipped, with a message, if matplotlib is not installed.
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed: figures skipped")
        return []
    made = []
    apps = sorted({a for (m, c), v in means.items() if m == "completeness" for a in v})
    fig, ax = plt.subplots(figsize=(11, 4.5))
    width, colors = 0.2, {"A": "#bbbbbb", "B": "#8fb4e8", "C": "#f2b27a", "D": "#3a5fcd"}
    for i, cond in enumerate(CONDITIONS):
        vals = [means.get(("completeness", cond), {}).get(a, 0) for a in apps]
        ax.bar([x + (i - 1.5) * width for x in range(len(apps))], vals, width, label=f"{cond}", color=colors[cond])
    ax.set_xticks(range(len(apps)))
    ax.set_xticklabels(apps)
    ax.set_ylabel("completeness (required topics correct)")
    ax.set_ylim(0, 1.05)
    ax.set_title("Figure 1: completeness per app and condition (mean of 3 trials)")
    ax.legend(title="condition", ncol=4)
    fig.tight_layout()
    fig.savefig(out / "fig1_completeness_by_app.png", dpi=160)
    plt.close(fig)
    made.append("fig1_completeness_by_app.png")
    cs = [r for r in runs if r["condition"] == "C" and r["confidence_at_stop"] is not None]
    if cs:
        import random
        rng = random.Random(1)
        fig, ax = plt.subplots(figsize=(6, 4.5))
        ax.scatter([r["confidence_at_stop"] + rng.uniform(-0.8, 0.8) for r in cs], [r["n_critical_yes"] + rng.uniform(-0.08, 0.08) for r in cs],
                   color="#f2b27a", edgecolor="#a65d1c")
        ax.set_xlabel("confidence the LLM reported when the run ended (0-100)")
        ax.set_ylabel("Critical topics captured correctly (0-3)")
        ax.set_yticks([0, 1, 2, 3])
        ax.set_title("Figure 2: condition C, confidence against what it had captured")
        fig.tight_layout()
        fig.savefig(out / "fig2_confidence_vs_critical.png", dpi=160)
        plt.close(fig)
        made.append("fig2_confidence_vs_critical.png")
    return made


def write_csv(path, rows):
    """Write a list of dictionaries as a CSV file (nothing if the list is empty)."""
    if rows:
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


def analyze(runs_dir, judged_dir, out_dir):
    """Do the whole analysis and write per_run_metrics.csv, descriptives.csv, tests.csv, analysis_report.md and
    the figures into out_dir. Returns the results as a dictionary (used by the tests).
    """
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    runs = per_run(runs_dir, judged_dir)
    means = per_app_means(runs)
    desc, tests, stops = descriptives(means, runs), run_tests(means), stop_tables(runs)
    write_csv(out / "per_run_metrics.csv", [{k: v for k, v in r.items()} for r in runs])
    write_csv(out / "descriptives.csv", desc)
    write_csv(out / "tests.csv", tests)
    (out / "analysis_report.md").write_text(build_report(runs, means, desc, tests, stops), encoding="utf-8")
    made = figures(runs, means, out)
    return {"runs": runs, "means": means, "desc": desc, "tests": tests, "stops": stops, "figures": made, "out": out}


def main(argv=None):
    """Command-line entry point: python experiments/analyze.py --runs results/raw"""
    p = argparse.ArgumentParser(description="Analyse the experiment results")
    p.add_argument("--runs", default=str(ROOT / "results" / "raw"))
    p.add_argument("--judged")
    p.add_argument("--out")
    a = p.parse_args(argv)
    judged = Path(a.judged) if a.judged else judged_dir_for(a.runs)
    if not (judged / "judgments.csv").exists():
        print(f"ERROR: {judged / 'judgments.csv'} not found. Run run_judge.bat first.")
        return 2
    res = analyze(a.runs, judged, a.out or judged / "analysis")
    print(f"{len(res['runs'])} runs analysed. Report: {res['out'] / 'analysis_report.md'}")
    print("\nConfirmatory tests:")
    for t in res["tests"]:
        if t["family"] == "confirmatory":
            print(f"  {t['id']} {t['measure']:15s} {t['comparison']}: median diff {t['median_diff']:+.3f}, D better/tie/worse "
                  f"{t['d_better']}/{t['ties']}/{t['d_worse']}, p={t['p']:.4f}  -> {t['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
