"""Document Generator: the LLM writes prose for the confirmed slots; plain code checks it,
adds the Explicitly Excluded and Unresolved sections, and assembles the final document.

Unresolved topics are NEVER listed as excluded: only topics the user explicitly ruled out
(status EXCLUDED) appear under "Explicitly Excluded"."""
import re

from .schema import ALL_SLOTS, DEFINED, HEADINGS, MISSING, UNCLEAR


def section_headings(text):
    """All '##' headings of a text, in order (used to check the LLM's reply)."""
    return [h.strip() for h in re.findall(r"^##\s+(.+?)\s*$", text or "", re.M)]


def check_sections(text, matrix):
    """The reply is not empty and has exactly one '##' heading per DEFINED slot and none other."""
    if not text or not text.strip():
        return False, "empty reply"
    # This check looks at the headings only. It cannot tell whether the sentences under them are true.
    expected = sorted(HEADINGS[s].lower() for s in ALL_SLOTS if matrix.status(s) == DEFINED)
    got = sorted(h.lower() for h in section_headings(text))
    if got != expected:
        return False, f"headings {got} do not match the confirmed slots {expected}"
    return True, ""


def fallback_body(matrix):
    """Used when the LLM fails: the confirmed notes, unchanged, so no confirmed fact is lost."""
    return "\n\n".join(f"## {HEADINGS[s]}\n{matrix.value(s)}" for s in ALL_SLOTS if matrix.status(s) == DEFINED)


def build_document(idea, body, matrix):
    """Assemble the final document.

    The LLM's prose goes under 'Confirmed Requirements'. 'Explicitly Excluded' and 'Unresolved Requirements' are
    built by plain code from the matrix, so the LLM can never move a topic from one section to the other.
    """
    b = matrix.buckets()
    out = ["# System Vision Document", "", f"**Initial request:** {idea}", "",
           "## Confirmed Requirements", ""]
    if b["confirmed"]:
        out.append(re.sub(r"^## ", "### ", body.strip(), flags=re.M))
    else:
        out.append("_No requirement was confirmed._")
    out += ["", "## Explicitly Excluded", "",
            "_Topics the stakeholder clearly said are not wanted in this version._", ""]
    if b["excluded"]:
        out += [f"- **{i['heading']}**: {i['value'] or 'excluded by the stakeholder'}" for i in b["excluded"]]
    else:
        out.append("_None._")
    out += ["", "## Unresolved Requirements", "",
            "_These topics were not settled. They are open questions, not exclusions._", ""]
    if b["unresolved"]:
        for i in b["unresolved"]:
            if i["status"] == UNCLEAR:
                out.append(f"- **{i['heading']}** (partly specified): {i['value'] or 'no detail'}")
            else:
                out.append(f"- **{i['heading']}** (not discussed)")
    else:
        out.append("_None._")
    return "\n".join(out) + "\n"


class DocumentGenerator:
    """Writes the System Vision Document at the end of a session."""
    def __init__(self, llm, prompts, cfg, trace):
        """Keep the LLM client, the prompts, the settings and the trace writer."""
        self.llm, self.prompts, self.cfg, self.trace = llm, prompts, cfg, trace

    def generate(self, idea, matrix, use_llm=True):
        """Return (document, info).

        Asks the LLM for prose about the DEFINED topics only, checks the headings in code, and retries with a
        corrective hint up to `document_retries` more times. If every attempt fails (or use_llm is False because the
        API is down) the confirmed notes are written as they are, so no confirmed fact is lost.
        """
        info = {"llm_used": False, "attempts": 0, "fallback": False, "failures": []}
        defined = [s for s in ALL_SLOTS if matrix.status(s) == DEFINED]
        body = ""
        if defined and use_llm:
            system = self.prompts["document_generator_system"]
            user = self.prompts["document_generator_user"].format(
                idea=idea, facts="\n".join(f"{HEADINGS[s]}: {matrix.value(s)}" for s in defined))
            extra = ""
            for attempt in range(1, self.cfg["document_retries"] + 2):
                info["attempts"] = attempt
                self.trace.save_text(f"final_generator_prompt_a{attempt}.txt",
                                     "=== SYSTEM ===\n" + system + "\n\n=== USER ===\n" + user + extra)
                self.trace.log(f"Document Generator: sending request to LLM (attempt {attempt})")
                res = self.llm.complete("document_generator", system, user + extra,
                                        temperature=self.cfg["temperature"]["document_generator"],
                                        max_tokens=self.cfg["max_tokens"]["document_generator"])
                self.trace.save_text(f"final_generator_response_a{attempt}.txt",
                                     res.text if res.text else f"[no reply] {res.error}")
                ok, reason = check_sections(res.text, matrix)
                if ok:
                    body, info["llm_used"] = res.text, True
                    self.trace.log("Document Generator: sections checked, OK")
                    break
                info["failures"].append(reason)
                self.trace.log(f"Document Generator: reply rejected - {reason}")
                headings = ", ".join(HEADINGS[s] for s in defined)
                extra = (f"\n\nYour previous reply was rejected ({reason}). "
                         f"Use exactly these section headings and no others: {headings}.")
        if defined and not body:
            body, info["fallback"] = fallback_body(matrix), True
            self.trace.log("Document Generator: using the confirmed notes as plain sections")
        return build_document(idea, body, matrix), info
