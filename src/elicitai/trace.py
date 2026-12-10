"""Writes the evidence of what happens inside a run: a timestamped log plus one file per
prompt, raw LLM reply and component-to-component hand-off."""
import json
import sys
from datetime import datetime
from pathlib import Path


class Trace:
    """Writes the evidence of a run into its folder: run.log and the trace/ folder."""
    def __init__(self, run_dir, verbose=True):
        """Create the run folder and its trace/ subfolder; `verbose` also prints the log lines on screen."""
        self.run_dir = Path(run_dir)
        self.trace_dir = self.run_dir / "trace"
        self.trace_dir.mkdir(parents=True, exist_ok=True)
        self.log_path = self.run_dir / "run.log"
        self.verbose = verbose

    def log(self, message):
        """Append one time-stamped line to run.log (and print it when verbose)."""
        line = f"[{datetime.now().strftime('%H:%M:%S')}] {message}"
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
        if self.verbose:
            print(line)

    def save_text(self, name, text):
        """Save a text file (for example a prompt or a raw LLM reply) in the trace/ folder."""
        (self.trace_dir / name).write_text(text, encoding="utf-8")

    def save_json(self, name, obj):
        """Save a data structure as a readable JSON file in the trace/ folder."""
        (self.trace_dir / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")
