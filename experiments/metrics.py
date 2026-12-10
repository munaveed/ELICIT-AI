"""Metric definitions, shared by the judge, the analysis and the tests.

For every topic the answer key gives a STATUS (REQUIRED / UNDECIDED / EXCLUDED) and the judge
gives the document's PLACEMENT (confirmed / excluded / unresolved / absent) and, for confirmed
topics, whether the content MATCHES the key (yes / partial / no)."""
from elicitai.schema import CORE_SLOTS, CRITICAL

REQUIRED, UNDECIDED, EXCLUDED = "REQUIRED", "UNDECIDED", "EXCLUDED"
PLACEMENTS = ("confirmed", "excluded", "unresolved", "absent")
MATCHES = ("yes", "partial", "no", "na")


def run_metrics(topics, stop_reason, condition):
    """topics: {slot: {"key": status, "placement": ..., "matches": ...}} for the seven topics."""
    t = topics
    required = [s for s in CORE_SLOTS if t[s]["key"] == REQUIRED]
    correct = [s for s in required if t[s]["placement"] == "confirmed" and t[s]["matches"] == "yes"]
    partial = [s for s in required if t[s]["placement"] == "confirmed" and t[s]["matches"] == "partial"]
    # something stated as fact that the client did not say: a topic they did not want or have not decided,
    # or content that contradicts the key
    wrong_confirmations = [s for s in CORE_SLOTS if t[s]["placement"] == "confirmed"
                           and (t[s]["key"] != REQUIRED or t[s]["matches"] == "no")]
    # the prof's measure: a topic put under "excluded" that the client did not exclude
    incorrect_exclusions = [s for s in CORE_SLOTS if t[s]["placement"] == "excluded" and t[s]["key"] != EXCLUDED]
    missed_exclusions = [s for s in CORE_SLOTS if t[s]["key"] == EXCLUDED and t[s]["placement"] in ("unresolved", "absent")]
    undecided_left_open = [s for s in CORE_SLOTS if t[s]["key"] == UNDECIDED and t[s]["placement"] == "unresolved"]
    critical_ok = all(t[s]["placement"] == "confirmed" and t[s]["matches"] == "yes" for s in CRITICAL)
    # SENSITIVITY ONLY (added after the first results were seen): a Critical topic counts as captured even if only partly
    critical_ok_lenient = all(t[s]["placement"] == "confirmed" and t[s]["matches"] in ("yes", "partial") for s in CRITICAL)
    premature = premature_lenient = None
    if condition in ("C", "D"):                       # only C and D decide for themselves when to stop
        stopped_by_itself = stop_reason in ("confident", "complete")
        premature = int(stopped_by_itself and not critical_ok)
        premature_lenient = int(stopped_by_itself and not critical_ok_lenient)
    return {
        "completeness": len(correct) / len(required),
        "completeness_partial_credit": (len(correct) + 0.5 * len(partial)) / len(required),
        "n_correct": len(correct), "n_required": len(required),
        "wrong_confirmations": len(wrong_confirmations),
        "incorrect_exclusions": len(incorrect_exclusions),
        "missed_exclusions": len(missed_exclusions),
        "undecided_left_open": len(undecided_left_open),
        "critical_ok": int(critical_ok),
        "premature_stop": premature,
        "premature_stop_lenient": premature_lenient,
        "n_critical_yes": sum(t[s]["placement"] == "confirmed" and t[s]["matches"] == "yes" for s in CRITICAL),
    }
