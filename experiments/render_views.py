"""Writes the two read-only views (IBM RUP layout and the status sheet) for runs that were made before the
views existed, or again after a change. They are built from session.json and vision_document.md only.
  python experiments/render_views.py --runs results/raw"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from elicitai.views import render_rup, render_status       # noqa: E402


def main(argv=None):
    """Write the two views for every finished run in --runs that has a matrix (condition A has none)."""
    p = argparse.ArgumentParser(description="Write the RUP-layout document and the status sheet for finished runs")
    p.add_argument("--runs", default=str(ROOT / "results" / "raw"))
    a = p.parse_args(argv)
    done = skipped = 0
    for d in sorted(Path(a.runs).glob("app*_*_t*")):
        sf, df = d / "session.json", d / "vision_document.md"
        if not (sf.exists() and df.exists()):
            continue
        session = json.loads(sf.read_text(encoding="utf-8"))
        if not session.get("final_matrix"):
            skipped += 1                                       # condition A: no matrix, nothing to arrange
            continue
        (d / "vision_document_rup.md").write_text(render_rup(session, df.read_text(encoding="utf-8")), encoding="utf-8")
        (d / "requirements_status.md").write_text(render_status(session), encoding="utf-8")
        done += 1
    print(f"Wrote the two views for {done} run(s); {skipped} run(s) have no matrix (condition A) and were skipped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
