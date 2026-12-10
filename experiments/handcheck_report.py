"""Compares the two members' hand-check sheets with each other and with the judge / the Answer Interpreter.

  handcheck_report.py judge-merge   --a judge_check_A.csv --b judge_check_B.csv     (lists where you two disagree)
  handcheck_report.py judge-report  --merged judge_check_merged.csv                 (judge versus your agreed answers)
  handcheck_report.py label-merge   --a label_check_A.csv --b label_check_B.csv
  handcheck_report.py label-report  --merged label_check_merged.csv                 (RQ3: label accuracy)
After a merge, open the merged file, settle every row whose "agreed" is FALSE by discussion, and write the answer
in the final_ columns. Then run the matching report."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
from metrics import MATCHES, PLACEMENTS                     # noqa: E402
from stats import cohens_kappa, wilson_ci                   # noqa: E402

HC = ROOT / "results" / "handcheck"
LABELS = ("DEFINED", "UNCLEAR", "EXCLUDED", "NONE")


def read(path):
    """Read a CSV file into a list of dictionaries (utf-8-sig, so files saved by Excel work)."""
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


def write(path, rows):
    """Write a list of dictionaries as a CSV file that Excel opens correctly."""
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def norm_matches(key_status, placement, matches):
    """'matches' only means something for a confirmed topic whose key status is REQUIRED."""
    return "na" if placement != "confirmed" or key_status != "REQUIRED" else (matches or "").strip().lower()


def check_values(rows, col, allowed, who):
    """Stop with a clear message if a column has empty or illegal values in someone's sheet."""
    bad = [r["item"] for r in rows if (r[col] or "").strip().lower() not in {a.lower() for a in allowed}]
    if bad:
        raise SystemExit(f"ERROR: {who} has {len(bad)} empty or invalid '{col}' cell(s), for example {bad[:5]}. Allowed: {', '.join(allowed)}")


def pct(k, n):
    """Format 'k/n = percent' for printing."""
    return f"{k}/{n} = {k / n:.0%}" if n else "0/0"


def judge_merge(a_path, b_path, out_path):
    """Combine the two members' judge sheets and mark where they differ.

    WARNING: this REBUILDS the merged file. Any final_ columns already filled in are erased, so run it only
    once, before settling the differences.
    """
    A, B = read(a_path), read(b_path)
    check_values(A, "placement", PLACEMENTS, "sheet A")
    check_values(B, "placement", PLACEMENTS, "sheet B")
    rows = []
    for ra, rb in zip(A, B):
        assert ra["item"] == rb["item"], "the two sheets are not in the same order"
        pa, pb = ra["placement"].strip().lower(), rb["placement"].strip().lower()
        ma, mb = norm_matches(ra["key_status"], pa, ra["matches"]), norm_matches(rb["key_status"], pb, rb["matches"])
        agreed = pa == pb and ma == mb
        rows.append({"item": ra["item"], "document": ra["document"], "topic": ra["topic"], "key_status": ra["key_status"], "key_fact": ra["key_fact"],
                     "a_placement": pa, "a_matches": ma, "b_placement": pb, "b_matches": mb, "agreed": str(agreed).upper(),
                     "final_placement": pa if agreed else "", "final_matches": ma if agreed else ""})
    write(out_path, rows)
    ag = sum(r["agreed"] == "TRUE" for r in rows)
    kappa = cohens_kappa([r["a_placement"] for r in rows], [r["b_placement"] for r in rows])
    print(f"Between the two of you: {pct(ag, len(rows))} identical; placement kappa {kappa:.2f}.")
    print(f"{len(rows) - ag} item(s) to settle: open {out_path}, fill final_placement and final_matches where agreed is FALSE.")
    return rows


def judge_report(merged_path, verdicts_path, out_path=None):
    """Compare the judge with the members' settled answers (the final_ columns): agreement overall and per
    condition, kappa, a 95% Wilson interval, and a file listing every disagreement.
    """
    M, V = read(merged_path), {r["item"]: r for r in read(verdicts_path)}
    missing = [r["item"] for r in M if not r["final_placement"].strip()]
    if missing:
        raise SystemExit(f"ERROR: {len(missing)} item(s) still have no final_placement, for example {missing[:5]}.")
    placement_pairs, matches_pairs, per_cond, dis = [], [], defaultdict(lambda: [0, 0]), []
    for r in M:
        v = V[r["item"]]
        fp = r["final_placement"].strip().lower()
        fm = norm_matches(r["key_status"], fp, r["final_matches"])
        jp, jm = v["judge_placement"], norm_matches(r["key_status"], v["judge_placement"], v["judge_matches"])
        placement_pairs.append((fp, jp))
        per_cond[v["condition"]][1] += 1
        per_cond[v["condition"]][0] += fp == jp
        if fp == "confirmed" and r["key_status"] == "REQUIRED":
            matches_pairs.append((fm, jm if jp == "confirmed" else "n/a (judge did not confirm)"))
        if fp != jp or (fp == "confirmed" and r["key_status"] == "REQUIRED" and fm != jm):
            dis.append({"item": r["item"], "condition": v["condition"], "topic": r["topic"], "key_status": r["key_status"],
                        "human_placement": fp, "judge_placement": jp, "human_matches": fm, "judge_matches": jm})
    pa = sum(h == j for h, j in placement_pairs)
    ma = sum(h == j for h, j in matches_pairs)
    lo, hi = wilson_ci(pa, len(placement_pairs))
    print("JUDGE versus your agreed answers")
    print(f"  placement agreement: {pct(pa, len(placement_pairs))}  (95% CI {lo:.0%} to {hi:.0%}), kappa {cohens_kappa([h for h, _ in placement_pairs], [j for _, j in placement_pairs]):.2f}")
    print(f"  'matches' agreement (confirmed REQUIRED topics): {pct(ma, len(matches_pairs))}")
    for c in sorted(per_cond):
        print(f"  condition {c}: placement agreement {pct(*per_cond[c])}")
    print(f"  disagreements: {len(dis)} (file written)" if dis else "  no disagreements")
    if dis:
        write(out_path or Path(merged_path).with_name("judge_disagreements.csv"), dis)
    return {"placement_agreement": pa / len(placement_pairs), "matches_agreement": ma / len(matches_pairs) if matches_pairs else None, "disagreements": dis}


def label_merge(a_path, b_path, out_path):
    """Combine the two members' label sheets and mark where they differ.

    WARNING: this REBUILDS the merged file. Any final_label values already filled in are erased.
    """
    A, B = read(a_path), read(b_path)
    check_values(A, "label", LABELS, "sheet A")
    check_values(B, "label", LABELS, "sheet B")
    rows = []
    for ra, rb in zip(A, B):
        assert ra["item"] == rb["item"], "the two sheets are not in the same order"
        la, lb = ra["label"].strip().upper(), rb["label"].strip().upper()
        rows.append({"item": ra["item"], "slot": ra["slot"], "question": ra["question"], "answer": ra["answer"], "a_label": la, "b_label": lb,
                     "agreed": str(la == lb).upper(), "final_label": la if la == lb else ""})
    write(out_path, rows)
    ag = sum(r["agreed"] == "TRUE" for r in rows)
    print(f"Between the two of you: {pct(ag, len(rows))} identical; kappa {cohens_kappa([r['a_label'] for r in rows], [r['b_label'] for r in rows]):.2f}.")
    print(f"{len(rows) - ag} item(s) to settle: open {out_path}, fill final_label where agreed is FALSE.")
    return rows


def label_report(merged_path, system_path):
    """Compare the Answer Interpreter's labels with the members' settled labels (RQ3): accuracy, kappa,
    vague answers labelled DEFINED, clear answers labelled UNCLEAR, a confusion matrix and accuracy per condition.
    """
    M, S = read(merged_path), {r["item"]: r for r in read(system_path)}
    missing = [r["item"] for r in M if not r["final_label"].strip()]
    if missing:
        raise SystemExit(f"ERROR: {len(missing)} item(s) still have no final_label, for example {missing[:5]}.")
    pairs = [(r["final_label"].strip().upper(), S[r["item"]]["system_label"], S[r["item"]]["condition"]) for r in M]
    n = len(pairs)
    k = sum(h == s for h, s, _ in pairs)
    lo, hi = wilson_ci(k, n)
    not_defined = [(h, s) for h, s, _ in pairs if h != "DEFINED"]
    false_defined = sum(s == "DEFINED" for _, s in not_defined)
    defined = [(h, s) for h, s, _ in pairs if h == "DEFINED"]
    false_unclear = sum(s == "UNCLEAR" for _, s in defined)
    print("ANSWER INTERPRETER LABELS versus your agreed labels (RQ3)")
    print(f"  accuracy: {pct(k, n)}  (95% CI {lo:.0%} to {hi:.0%}), kappa {cohens_kappa([h for h, _, _ in pairs], [s for _, s, _ in pairs]):.2f}")
    flo, fhi = wilson_ci(false_defined, len(not_defined))
    print(f"  vague or non-answers labelled DEFINED: {pct(false_defined, len(not_defined))}  (95% CI {flo:.0%} to {fhi:.0%})")
    print(f"  clear answers labelled UNCLEAR: {pct(false_unclear, len(defined))}")
    conf = Counter((h, s) for h, s, _ in pairs)
    print("  rows = your label, columns = the system's label:")
    print("             " + " ".join(f"{c:>9s}" for c in LABELS))
    for h in LABELS:
        print(f"  {h:9s}  " + " ".join(f"{conf[(h, s)]:9d}" for s in LABELS))
    for c in "BCD":
        sub = [(h, s) for h, s, cc in pairs if cc == c]
        if sub:
            print(f"  condition {c}: accuracy {pct(sum(h == s for h, s in sub), len(sub))}")
    return {"accuracy": k / n, "false_defined": false_defined, "n_not_defined": len(not_defined), "confusion": dict(conf)}


def main(argv=None):
    """Command-line entry point with four commands: judge-merge, judge-report, label-merge, label-report."""
    p = argparse.ArgumentParser(description="Hand-check report")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, a, b in (("judge-merge", "judge_check_A.csv", "judge_check_B.csv"), ("label-merge", "label_check_A.csv", "label_check_B.csv")):
        s = sub.add_parser(name)
        s.add_argument("--a", default=str(HC / a))
        s.add_argument("--b", default=str(HC / b))
        s.add_argument("--out", default=str(HC / (name.split("-")[0] + "_check_merged.csv")))
    for name, v in (("judge-report", "judge_verdicts_DO_NOT_OPEN_YET.csv"), ("label-report", "label_system_DO_NOT_OPEN_YET.csv")):
        s = sub.add_parser(name)
        s.add_argument("--merged", default=str(HC / (name.split("-")[0] + "_check_merged.csv")))
        s.add_argument("--verdicts", default=str(HC / v))
    a = p.parse_args(argv)
    {"judge-merge": lambda: judge_merge(a.a, a.b, a.out), "label-merge": lambda: label_merge(a.a, a.b, a.out),
     "judge-report": lambda: judge_report(a.merged, a.verdicts), "label-report": lambda: label_report(a.merged, a.verdicts)}[a.cmd]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
