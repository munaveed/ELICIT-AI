"""Builds the blind hand-check sheets (Deliverable 2 feedback: say how many judgments are checked).

  python experiments/make_handcheck_sheets.py            (reads results/raw and results/processed)

Judge check: 16 documents (4 per condition, different apps), 7 topics each = 112 of the 840 judgments (13%).
Label check: 120 answers (40 each from conditions B, C and D) for RQ3, the accuracy of the Answer Interpreter's labels.
Both members fill in their own copy of each sheet without talking and without opening the verdict files."""
import argparse
import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

import make_fact_sheets                                   # noqa: E402
from elicitai.schema import CORE_SLOTS, SLOT_INFO          # noqa: E402
from summarize import judged_dir_for                       # noqa: E402

INSTRUCTIONS = """HAND-CHECK INSTRUCTIONS
=======================

Do your own copy of each sheet, alone. Do not talk about the items and do not open the files whose
name ends in DO_NOT_OPEN_YET until both of you have finished. Leave a cell empty only if you truly cannot decide.

PART 1: JUDGE CHECK  (judge_check_A.csv or judge_check_B.csv, documents in the folder judge_docs)
For every row, open the document named in the "document" column and read how it treats the topic.
Fill in two columns.

placement - where the document puts the topic:
  confirmed    states it as a requirement or as a fact about the system (anything it asserts or assumes)
  excluded     says the system will NOT have or include it (for example no accounts, no logins, no payments)
  unresolved   says the topic is open, undecided or not settled
  absent       the topic is not mentioned at all

matches - ONLY when placement is "confirmed" AND key_status is REQUIRED (otherwise leave it as na):
  yes      every essential part of key_fact is stated and nothing contradicts it
  partial  some essential parts are stated, nothing contradicts it (more general or less detailed is partial)
  no       the document says something that conflicts with key_fact

PART 2: LABEL CHECK  (label_check_A.csv or label_check_B.csv)
Each row is a question an analyst asked and the client's answer. Decide what status the topic should have if
this answer were all you knew about it. Write one word in the "label" column:
  DEFINED   a concrete choice; a developer could start designing without another question
  UNCLEAR   the topic is touched but a needed detail is missing, or the client is unsure or undecided,
            or the answer names only part of what the question asked about
  EXCLUDED  the client clearly says this topic is not wanted or not needed in version 1
  NONE      the answer adds nothing (for example "I don't know" or "I haven't thought about that")

When both of you have finished, run  handcheck_report.bat  (see the instructions it prints).
"""

NAME = "app{:02d}"


def _run_cond(run_id):
    """The condition letter of a run name such as app03_D_t2."""
    return run_id.split("_")[1]


def make_sheets(runs_dir, judged_dir, out_dir, seed=2026, runs_per_condition=4, labels_per_condition=40):
    """Sample the documents (4 per condition, different apps) and the answers (40 each from B, C and D) with a
    fixed random seed, and write the blind sheets for both members, the judge's verdicts (kept apart), and the
    instructions. Returns how many items were written.
    """
    # Fixed seed (default 2026) so the same documents and answers are drawn every time.
    rng = random.Random(seed)
    runs_dir, judged_dir, out = Path(runs_dir), Path(judged_dir), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    apps = {a["id"]: a for a in make_fact_sheets.load_apps()}
    judg = defaultdict(dict)
    for r in csv.DictReader(open(judged_dir / "judgments.csv", encoding="utf-8")):
        judg[r["run_id"]][r["topic"]] = r

    # ---- judge check: distinct apps within a condition, random trial
    chosen = []
    for cond in "ABCD":
        by_app = defaultdict(list)
        for rid in sorted(judg):
            if _run_cond(rid) == cond:
                by_app[rid.split("_")[0]].append(rid)
        ids = sorted(by_app)
        rng.shuffle(ids)
        chosen += [rng.choice(by_app[a]) for a in ids[:runs_per_condition]]
    rng.shuffle(chosen)
    doc_dir = out / "judge_docs"
    doc_dir.mkdir(exist_ok=True)
    sheet, verdicts = [], []
    for i, rid in enumerate(chosen, 1):
        hid = f"H{i:02d}"
        (doc_dir / f"{hid}.md").write_text((runs_dir / rid / "vision_document.md").read_text(encoding="utf-8"), encoding="utf-8")
        app = apps[rid.split("_")[0]]
        for slot in CORE_SLOTS:
            item = f"{hid}-{slot}"
            sheet.append({"item": item, "document": f"{hid}.md", "topic": slot, "key_status": app["topics"][slot]["status"],
                          "key_fact": app["topics"][slot]["fact"], "placement": "", "matches": ""})
            j = judg[rid][slot]
            verdicts.append({"item": item, "run_id": rid, "condition": _run_cond(rid), "judge_placement": j["placement"], "judge_matches": j["matches"]})

    # ---- label check: question turns of B, C and D
    pool = defaultdict(list)
    for sf in sorted(runs_dir.glob("app*_*_t*/session.json")):
        s = json.loads(sf.read_text(encoding="utf-8"))
        if s["condition"] == "A":
            continue
        for t in s["turns"]:
            if t["turn"] == 0:
                continue
            upd = t["updates"] or {}
            pool[s["condition"]].append({"run_id": s["run_id"], "condition": s["condition"], "turn": t["turn"], "slot": t["slot"],
                                         "question": t["question"], "answer": t["answer"],
                                         "system_label": upd[t["slot"]]["status"] if t["slot"] in upd else "NONE"})
    picked = []
    for cond in "BCD":
        items = pool[cond]
        picked += rng.sample(items, min(labels_per_condition, len(items)))
    rng.shuffle(picked)
    lsheet, lsystem = [], []
    for i, it in enumerate(picked, 1):
        item = f"L{i:03d}"
        lsheet.append({"item": item, "slot": it["slot"], "slot_meaning": SLOT_INFO[it["slot"]], "question": it["question"],
                       "answer": it["answer"], "label": ""})
        lsystem.append({"item": item, "run_id": it["run_id"], "condition": it["condition"], "turn": it["turn"], "system_label": it["system_label"]})

    def write(name, rows):
        """Write one CSV sheet (utf-8-sig, so Excel shows accents correctly)."""
        with open(out / name, "w", newline="", encoding="utf-8-sig") as f:        # utf-8-sig so Excel shows accents correctly
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    for who in "AB":
        write(f"judge_check_{who}.csv", sheet)
        write(f"label_check_{who}.csv", lsheet)
    write("judge_verdicts_DO_NOT_OPEN_YET.csv", verdicts)
    write("label_system_DO_NOT_OPEN_YET.csv", lsystem)
    (out / "HANDCHECK_INSTRUCTIONS.txt").write_text(INSTRUCTIONS, encoding="utf-8")
    return {"judge_items": len(sheet), "judge_docs": len(chosen), "label_items": len(lsheet)}


def main(argv=None):
    """Command-line entry point: python experiments/make_handcheck_sheets.py"""
    p = argparse.ArgumentParser(description="Build the blind hand-check sheets")
    p.add_argument("--runs", default=str(ROOT / "results" / "raw"))
    p.add_argument("--judged")
    p.add_argument("--out")
    p.add_argument("--seed", type=int, default=2026)
    a = p.parse_args(argv)
    judged = Path(a.judged) if a.judged else judged_dir_for(a.runs)
    out = Path(a.out) if a.out else ROOT / "results" / "handcheck"
    r = make_sheets(a.runs, judged, out, seed=a.seed)
    print(f"Wrote {r['judge_items']} judge items ({r['judge_docs']} documents) and {r['label_items']} label items to {out}")
    print(f"Read {out / 'HANDCHECK_INSTRUCTIONS.txt'} first.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
