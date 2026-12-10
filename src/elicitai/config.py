"""Configuration: .env file, config/*.json, and prompt templates in prompts/*.txt."""
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_env(path=None):
    """Read KEY=VALUE lines from .env into os.environ (existing variables win)."""
    path = Path(path) if path else ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def load_config(root=ROOT):
    """Merge config/model_config.json and config/run_config.json, then add the API key, base URL and
    model name from the .env file or the environment. The key is never stored in a file that is shipped.
    """
    load_env(Path(root) / ".env")
    cfg = {}
    for name in ("model_config.json", "run_config.json"):
        with open(Path(root) / "config" / name, encoding="utf-8") as f:
            cfg.update(json.load(f))
    cfg["api_key"] = os.environ.get("LLM_API_KEY", "")
    cfg["base_url"] = os.environ.get("LLM_BASE_URL") or cfg["default_base_url"]
    cfg["model"] = os.environ.get("LLM_MODEL") or cfg["default_model"]
    return cfg


def load_prompts(root=ROOT):
    """Read every prompts/*.txt into a dictionary keyed by the file name without its extension."""
    prompts = {}
    for p in sorted((Path(root) / "prompts").glob("*.txt")):
        prompts[p.stem] = p.read_text(encoding="utf-8").strip()
    return prompts


def load_fixed_questions(root=ROOT):
    """The seven pre-written questions of condition B (config/fixed_questions.json)."""
    with open(Path(root) / "config" / "fixed_questions.json", encoding="utf-8") as f:
        return json.load(f)


def prompt_fingerprint(root=ROOT):
    """A short hash of every prompt and setting that must not change during the experiment
    (line endings are ignored, so the value is the same on Windows and Linux)."""
    h = hashlib.sha256()
    files = sorted((Path(root) / "prompts").glob("*.txt")) + [
        Path(root) / "config" / n for n in ("model_config.json", "run_config.json", "fixed_questions.json")]
    for f in files:
        h.update(f.name.encode("utf-8"))
        h.update(f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:12]
