"""Builds the simulated client's fact sheet for every app from its answer key (apps.json).
The key is written first and the sheet is derived from it, so the two can never disagree.
Usage: python experiments/make_fact_sheets.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
APPS_FILE = HERE / "apps.json"
OUT_DIR = HERE / "fact_sheets"

TOPIC_LABEL = {
    "target_persona": "who will use it",
    "core_functionality": "what version 1 must do",
    "primary_constraints": "limits",
    "data_sources": "where the data comes from",
    "platform": "platform",
    "security_rules": "login and accounts",
    "integration_needs": "outside services such as payments, maps or email",
}
STATUS_WORD = {"REQUIRED": "REQUIRED", "UNDECIDED": "UNDECIDED", "EXCLUDED": "NOT WANTED"}


def load_apps():
    """Read the ten test apps and the demo apps with their answer keys from apps.json."""
    return json.loads(APPS_FILE.read_text(encoding="utf-8"))["apps"]


def render(app):
    """The fact sheet of one app: what the simulated client knows (first answer and details per topic)."""
    lines = [f"FACT SHEET for the simulated client: {app['name']}",
             "(generated from the answer key in apps.json by make_fact_sheets.py - do not edit by hand)",
             "REQUIRED topics have a definite answer, some with a vague first answer and a detail that is",
             "only given if the analyst asks a follow-up. UNDECIDED and NOT WANTED topics are as stated.", ""]
    for slot, label in TOPIC_LABEL.items():
        t = app["topics"][slot]
        lines.append(f"Topic: {label} ({STATUS_WORD[t['status']]})")
        if t["status"] == "REQUIRED":
            lines.append(f"First answer: {t.get('first_answer') or t['fact']}")
            if t.get("details"):
                lines.append(f"Details: {t['details']}")
        else:
            lines.append(f"Answer: {t['fact']}")
        lines.append("")
    return "\n".join(lines)


def render_keys(apps):
    """answer_keys.md: the key of every app as a table (status and correct content per topic)."""
    out = ["# Answer keys", "",
           "Written before any experiment run (generated from apps.json). REQUIRED = the client wants it and gave a",
           "definite answer; UNDECIDED = the client has not decided, so the right treatment is to leave it open;",
           "EXCLUDED = the client clearly does not want it in version 1.", ""]
    for app in apps:
        out += [f"## {app['id']} - {app['name']} ({app.get('role', 'test')} app)", "",
                f"Idea given to the system: \"{app['idea']}\"", "",
                "| Topic | Status | Correct content |", "|---|---|---|"]
        for slot, label in TOPIC_LABEL.items():
            t = app["topics"][slot]
            out.append(f"| {label} | {t['status']} | {t['fact']} |")
        out.append("")
    return "\n".join(out)


def main():
    """Write answer_keys.md and one fact sheet per app."""
    OUT_DIR.mkdir(exist_ok=True)
    apps = load_apps()
    (HERE / "answer_keys.md").write_text(render_keys(apps), encoding="utf-8")
    for app in apps:
        (OUT_DIR / f"{app['id']}.txt").write_text(render(app), encoding="utf-8")
    print(f"Wrote {len(apps)} fact sheets to {OUT_DIR}")


if __name__ == "__main__":
    main()
