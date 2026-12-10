"""Freezes the prompts and settings before the real experiment, so every run is known to use the
same ones. run_experiment.py refuses to start if they change afterwards.
  python experiments/freeze_prompts.py            freeze the current prompts and settings
  python experiments/freeze_prompts.py --check    check them against the frozen value"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from elicitai.config import prompt_fingerprint   # noqa: E402

FROZEN = ROOT / "config" / "frozen_fingerprint.txt"


def main(argv=None):
    """Save the current fingerprint as the frozen one, or with --check compare the current one with it."""
    argv = sys.argv[1:] if argv is None else argv
    now = prompt_fingerprint()
    if "--check" in argv:
        if not FROZEN.exists():
            print("Not frozen yet. Run: python experiments/freeze_prompts.py")
            return 1
        frozen = FROZEN.read_text(encoding="utf-8").strip()
        print("OK: prompts and settings match the frozen ones." if frozen == now
              else f"CHANGED: frozen {frozen}, now {now}.")
        return 0 if frozen == now else 1
    FROZEN.write_text(now + "\n", encoding="utf-8")
    print(f"Frozen. Fingerprint {now} saved to {FROZEN}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
