"""Two read-only views of a finished run, built by plain code from the matrix and the document.
No LLM is used and nothing is invented: a section the client was never asked about says so.

  render_rup     the facts laid out like the IBM Rational Unified Process Vision template
  render_status  a checklist of all ten topics with status and what was said"""
import re

from .schema import ALL_SLOTS, CORE_SLOTS, DEFINED, EXCLUDED, HEADINGS, MISSING, TIER_OF, UNCLEAR

NOT_ELICITED = "_Not elicited in this session: the client was not asked about this, so nothing is written here._"
TIER_NAME = {"critical": "Critical", "important": "Important", "nice_to_have": "Nice-to-have"}
STOP_TEXT = {
    "complete": "all Critical topics were confirmed and at least 80% of the seven scored topics were resolved",
    "max_questions": "the limit of 12 questions was reached",
    "no_askable_slot": "every open topic had already been asked about twice",
    "api_failures": "the LLM could not be reached (partial record)",
    "confident": "the LLM reported 80% or more confidence (condition C)",
    "all_asked": "all seven fixed questions were asked (condition B)",
}


def confirmed_prose(document_md):
    """The LLM-written sentences of each confirmed topic, taken from the main document."""
    m = re.search(r"## Confirmed Requirements\n(.*?)\n## Explicitly Excluded", document_md or "", re.S)
    body = m.group(1) if m else ""
    return {h.strip(): " ".join(t.split()) for h, t in re.findall(r"^### (.+?)\n(.*?)(?=^### |\Z)", body, re.S | re.M)}


def item_line(slot, matrix, prose):
    """One bullet for a topic: its heading, its status in words, and the confirmed prose or the stored note."""
    status, value, head = matrix[slot]["status"], matrix[slot]["value"], HEADINGS[slot]
    if status == DEFINED:
        return f"- **{head}** (confirmed): {prose.get(head) or value}"
    if status == EXCLUDED:
        return f"- **{head}** (explicitly excluded by the client): {value or 'excluded by the client'}"
    if status == UNCLEAR:
        return f"- **{head}** (open, partly specified): {value or 'no detail'}"
    return f"- **{head}** (open, not discussed)"


def render_rup(session, document_md):
    """The facts of a run laid out like the IBM RUP Vision template. Pure rearrangement by code: sections
    the client was never asked about say so, and nothing is invented.
    """
    m, prose = session["final_matrix"], confirmed_prose(document_md)
    names = lambda st: ", ".join(HEADINGS[s] for s in ALL_SLOTS if m[s]["status"] in st) or "none"
    L = ["# System Vision Document", "",
         "_Layout of the IBM Rational Unified Process Vision template (small-project variant, plus its Constraints and "
         f"Precedence and Priority sections). Rearranged by code from elicitation run {session['run_id']}. Every item carries its "
         "status; sections the client was never asked about say so, and nothing is invented._", "",
         "## 1. Introduction", "", "### 1.1 Purpose", "", f"The system described here was requested as: \"{session['initial_idea']}\"", "",
         "### 1.2 Scope", "", "In scope: the confirmed features in section 5.", "",
         f"Explicitly excluded by the client: {names((EXCLUDED,))}.", "",
         f"Still open (not settled): {names((UNCLEAR, MISSING))}.", "",
         "## 2. Positioning", "", "### 2.1 Problem Statement", "", NOT_ELICITED, "",
         "### 2.2 Product Position Statement", "", NOT_ELICITED, "",
         "## 3. Stakeholder and User Descriptions", "", "### 3.1 User Summary", "", item_line("target_persona", m, prose), "",
         "### 3.2 User Environment", "", item_line("platform", m, prose), "",
         "## 4. Product Overview", "", "### 4.1 Assumptions and Dependencies", "",
         item_line("data_sources", m, prose), item_line("integration_needs", m, prose), "",
         "## 5. Product Features", "", item_line("core_functionality", m, prose), "",
         "## 6. Constraints", "", item_line("primary_constraints", m, prose), "",
         "## 7. Other Product Requirements", "", item_line("security_rules", m, prose),
         item_line("theming_preferences", m, prose), item_line("secondary_edge_cases", m, prose), item_line("future_features", m, prose), "",
         "## 8. Precedence and Priority", "", NOT_ELICITED, ""]
    return "\n".join(L)


def render_status(session):
    """The status sheet: how the run ended, how many topics were resolved, and a table of all ten topics."""
    m = session["final_matrix"]
    resolved = sum(m[s]["status"] in (DEFINED, EXCLUDED) for s in CORE_SLOTS)
    count = lambda st: sum(m[s]["status"] == st for s in ALL_SLOTS)
    opened = count(UNCLEAR) + count(MISSING)
    L = ["# Requirements status", "",
         f"Run {session['run_id']} (condition {session['condition']}), model {session['model']}.", "",
         f"- Questions asked: {session['questions_asked']}.",
         f"- The run stopped because {STOP_TEXT.get(session['stop_reason'], session['stop_reason'])}.",
         f"- Scored topics resolved: {resolved} of 7 ({resolved / 7:.0%}).",
         f"- All three Critical topics confirmed: {'yes' if session['critical_all_defined'] else 'no'}.",
         f"- Across all ten topics: {count(DEFINED)} confirmed, {count(EXCLUDED)} explicitly excluded, {opened} open.", ""]
    if count(DEFINED) == 0:
        L += ["**No requirement was confirmed in this session.**", ""]
    L += ["| Topic | Tier | Status | What was said |", "|---|---|---|---|"]
    for s in ALL_SLOTS:
        L.append(f"| {HEADINGS[s]} | {TIER_NAME[TIER_OF[s]]} | {m[s]['status']} | {m[s]['value'] or '-'} |")
    return "\n".join(L) + "\n"
