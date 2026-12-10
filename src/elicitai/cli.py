"""Command-line interface: python -m elicitai.cli --help"""
import argparse
import sys
from pathlib import Path

from .client_sim import SimulatedClient
from .config import load_config, load_prompts
from .engine import Engine
from .llm import LLMClient


def make_llm(cfg):
    """Build the LLM client from the settings: API key, base URL, model name, whether the model's
    'thinking' mode is switched off, and the timeout in seconds.
    """
    return LLMClient(cfg["api_key"], cfg["base_url"], cfg["model"],
                     cfg.get("disable_thinking", True), cfg.get("timeout_seconds", 60))


def check_connection(cfg):
    """Send one tiny request to test the API key, the base URL and the model name.

    Prints the result and returns 0 if the model answered, 1 if the call failed (used by the --check option).
    """
    llm = make_llm(cfg)
    res = llm.complete("check", "You are a connection test.", "Reply with the single word OK.", max_tokens=10)
    if res.error or not res.text:
        print(f"CONNECTION FAILED: {res.error or 'empty reply'}")
        print("Check LLM_API_KEY, LLM_BASE_URL and LLM_MODEL in the .env file.")
        return 1
    print(f"Connection OK. Model {cfg['model']} replied '{res.text}' in {res.seconds:.1f}s "
          f"({res.input_tokens} input / {res.output_tokens} output tokens).")
    return 0


def main(argv=None):
    """Entry point of the program.

    Reads the options, loads the settings and prompts, runs ONE elicitation session (condition D, the proposed
    system) and prints where the document and the trace were saved. With --sim a simulated client answers from a
    fact sheet; otherwise the questions are asked on the keyboard.

    Returns 0 on success, 2 if the API key or the idea is missing, 1 if the LLM could not be reached.
    """
    for stream in (sys.stdout, sys.stderr):                  # avoid Windows console encoding errors
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    p = argparse.ArgumentParser(prog="elicitai", description="Adaptive requirements elicitation")
    p.add_argument("--idea", help="the vague app idea (text)")
    p.add_argument("--idea-file", help="a text file containing the app idea")
    p.add_argument("--sim", metavar="FACT_SHEET", help="answer the questions automatically from a fact sheet")
    p.add_argument("--out", default="runs", help="folder for run output (default: runs)")
    p.add_argument("--check", action="store_true", help="test the LLM connection and exit")
    args = p.parse_args(argv)

    cfg = load_config()
    if not cfg["api_key"]:
        print("ERROR: no API key found. Open the .env file and put your key after LLM_API_KEY=")
        return 2
    if args.check:
        return check_connection(cfg)

    if args.idea_file:
        idea = Path(args.idea_file).read_text(encoding="utf-8").strip()
    else:
        idea = args.idea or input("Describe your app idea: ").strip()
    if not idea:
        print("ERROR: the app idea is empty.")
        return 2

    prompts = load_prompts()
    llm = make_llm(cfg)
    engine = Engine(llm, cfg, prompts, out_dir=args.out)
    if args.sim:
        facts = Path(args.sim).read_text(encoding="utf-8")
        client = SimulatedClient(llm, prompts, cfg, facts)
        # With --sim the answers come from the simulated client instead of a person.
        answer_fn = lambda q, history: client.answer(q, history)
    else:
        def answer_fn(q, history):
            """Ask the person at the keyboard (used when --sim is not given)."""
            print(f"\nQUESTION: {q}")
            return input("> ")
    session, _ = engine.run(idea, answer_fn)
    print(f"\nDone. Stop reason: {session['stop_reason']}; questions: {session['questions_asked']}; "
          f"completeness: {session['completeness']:.0%}")
    print(f"Document: {engine.run_dir / 'vision_document.md'}")
    print(f"Trace:    {engine.run_dir / 'trace'}")
    return 0 if session["stop_reason"] != "api_failures" else 1


if __name__ == "__main__":
    raise SystemExit(main())
