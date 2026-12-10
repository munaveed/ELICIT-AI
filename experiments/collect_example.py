"""Copies one finished run into the examples/ folders so the inside of a run can be read.

  python experiments/collect_example.py            (uses the newest folder in runs/)
  python experiments/collect_example.py --run runs\\20261121_101500

Sorting rule (by file name in the run's trace folder):
  *_prompt*            -> examples/prompts         what was SENT to the LLM
  *_response*          -> examples/llm_responses   what the LLM sent BACK (raw, unprocessed)
  other *.json / *_fixed_question.txt
                       -> examples/intermediate    data handed from one component to the next
  run.log              -> examples/logs
  vision_document*.md, requirements_status.md, session.json -> examples/output

It also makes copies under the file names that the course specification asks for (sample_prompt.txt,
sample_llm_response.txt, module_A_to_B.json, sample_run.log, sample_output.md, sample_input.txt). They are copies of
the first idea followed through the system (turn 0: the idea is read; then the first question is chosen), see examples/README.md.
"""
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ("prompts", "llm_responses", "intermediate", "logs", "output")


def newest_run(runs_dir):
    """The most recently changed run folder that has a session.json, or None."""
    runs = [p for p in Path(runs_dir).glob("*") if p.is_dir() and (p / "session.json").exists()]
    return max(runs, key=lambda p: p.stat().st_mtime) if runs else None


# alias name -> file it is copied from; they follow the first idea through the system (turn 0, then the first question)
ALIASES = {
    "prompts/sample_prompt.txt": "prompts/t00_interpreter_prompt_a1.txt",
    "llm_responses/sample_llm_response.txt": "llm_responses/t00_interpreter_response_a1.txt",
    "intermediate/module_A_to_B.json": "intermediate/t00_interpreter_to_matrix.json",
    "intermediate/module_B_to_C.json": "intermediate/t00_stopping_decision.json",
    "intermediate/module_C_to_D.json": "intermediate/t01_selector_to_generator.json",
    "intermediate/module_D_to_user.json": "intermediate/t01_generator_to_user.json",
    "logs/sample_run.log": "logs/run.log",
    "output/sample_output.md": "output/vision_document.md",
    "input/sample_input.txt": "input/sample_idea.txt",
}

README = """EXAMPLES: one complete run, step by step
=========================================
Run: see SOURCE_RUN.txt. Input: input/sample_idea.txt (the first idea) and input/sample_fact_sheet.txt (what the
simulated client knows and answers). Every file of the run is kept under its trace name (t01_..., t02_..., ...).
The files with the plain names below follow the first idea through the system (turn 0 reads the idea, then the first
question is chosen), so a reader can find the main steps at once:

  input/sample_input.txt                  the idea that enters the system ("Build me an app like Uber Eats.")
  prompts/sample_prompt.txt               the exact prompt sent to the LLM (Answer Interpreter, turn 0)
  llm_responses/sample_llm_response.txt   the raw LLM reply to that prompt, before any processing
  intermediate/module_A_to_B.json         Answer Interpreter -> Requirements Matrix: the update after the validator checked it
  intermediate/module_B_to_C.json         Stopping Condition Checker after turn 0: continue or stop, and why
  intermediate/module_C_to_D.json         Slot Selector -> Question Generator (turn 1): the chosen topic and what is already known
  intermediate/module_D_to_user.json      Question Generator -> client (turn 1): the first question that was asked
  logs/sample_run.log                     time-stamped log of the whole run (same file as logs/run.log)
  output/sample_output.md                 the final Vision Document (same file as output/vision_document.md)

Flow: input -> prompt -> raw LLM reply -> parsing and validation -> matrix update -> stopping check -> slot choice ->
next prompt (t01_...) -> ... -> final document prompt -> final reply -> output. Later turns (t01 ... tNN) and the final document
(final_generator_prompt_a1.txt / final_generator_response_a1.txt) have the same structure.
REPRODUCIBILITY.md, section 5, explains which input and which prompts produced the output.
"""


def alias(examples_dir, counts=None):
    """Make the plain-named copies listed in ALIASES (skipping any whose source is missing) and write README.md."""
    for dst, src in ALIASES.items():
        sp, dp = examples_dir / src, examples_dir / dst
        if sp.exists():
            dp.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(sp, dp)
    (examples_dir / "README.md").write_text(README, encoding="utf-8")


def collect(run_dir, examples_dir):
    """Copy one run into the examples/ folders (sorted by the rules in the module docstring); returns the count per folder."""
    run_dir, examples_dir = Path(run_dir), Path(examples_dir)
    for f in FOLDERS:                                        # clear the old sample, keep the inputs
        d = examples_dir / f
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
    counts = dict.fromkeys(FOLDERS, 0)

    def put(src, folder):
        """Copy one file into its examples/ folder and count it."""
        shutil.copy2(src, examples_dir / folder / src.name)
        counts[folder] += 1

    for f in sorted((run_dir / "trace").glob("*")):
        if "_prompt" in f.name:
            put(f, "prompts")
        elif "_response" in f.name:
            put(f, "llm_responses")
        else:
            put(f, "intermediate")
    if (run_dir / "run.log").exists():
        put(run_dir / "run.log", "logs")
    for name in ("vision_document.md", "vision_document_rup.md", "requirements_status.md", "session.json"):
        if (run_dir / name).exists():
            put(run_dir / name, "output")
    alias(examples_dir, counts)
    (examples_dir / "SOURCE_RUN.txt").write_text(f"These example files were copied from the run folder {run_dir.name}\n",
                                                 encoding="utf-8")
    return counts


def main(argv=None):
    """Command-line entry point: copy the newest (or the named) run into examples/."""
    p = argparse.ArgumentParser()
    p.add_argument("--run")
    p.add_argument("--runs-dir", default=str(ROOT / "runs"))
    p.add_argument("--examples", default=str(ROOT / "examples"))
    a = p.parse_args(argv)
    run = Path(a.run) if a.run else newest_run(a.runs_dir)
    if not run or not run.exists():
        print("ERROR: no finished run found. Run run.bat first.")
        return 1
    counts = collect(run, a.examples)
    print(f"Copied run {run.name} into {a.examples}: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
