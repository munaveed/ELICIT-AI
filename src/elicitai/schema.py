"""The Requirements Matrix: ten slots in three tiers, plus the conversation so far.

Statuses
  MISSING   nothing known yet (the starting state of every slot)
  UNCLEAR   mentioned but not specified enough, or the user is undecided
  DEFINED   a concrete confirmed requirement
  EXCLUDED  the user explicitly said it is NOT wanted / NOT needed in version 1

Only DEFINED and EXCLUDED count as "resolved". UNCLEAR and MISSING stay unresolved:
they are reported as open questions and are never treated as excluded.
"""
import copy

TIERS = {
    "critical": ["target_persona", "core_functionality", "primary_constraints"],
    "important": ["data_sources", "platform", "security_rules", "integration_needs"],
    "nice_to_have": ["theming_preferences", "secondary_edge_cases", "future_features"],
}
TIER_OF = {slot: tier for tier, slots in TIERS.items() for slot in slots}
ALL_SLOTS = [s for slots in TIERS.values() for s in slots]
CRITICAL = list(TIERS["critical"])
CORE_SLOTS = TIERS["critical"] + TIERS["important"]      # the seven scored slots

MISSING, UNCLEAR, DEFINED, EXCLUDED = "MISSING", "UNCLEAR", "DEFINED", "EXCLUDED"
ALL_STATUSES = (DEFINED, UNCLEAR, EXCLUDED, MISSING)
RESOLVED = (DEFINED, EXCLUDED)

SLOT_INFO = {
    "target_persona": "who will use the system (the types of users or roles)",
    "core_functionality": "what the first version must do (the main features)",
    "primary_constraints": "hard limits: timeline, budget, team size, required technology",
    "data_sources": "where the data the system needs comes from and who supplies it",
    "platform": "where it runs: web, mobile (iOS/Android), desktop",
    "security_rules": "login method, account types, permissions, privacy needs",
    "integration_needs": "outside services it must connect to (payments, maps, email, ...)",
    "theming_preferences": "look and feel of the interface",
    "secondary_edge_cases": "unusual situations the system should handle",
    "future_features": "features wanted later, not in the first version",
}
HEADINGS = {
    "target_persona": "Target Users",
    "core_functionality": "Core Functionality",
    "primary_constraints": "Primary Constraints",
    "data_sources": "Data Sources",
    "platform": "Platform",
    "security_rules": "Security Rules",
    "integration_needs": "Integrations",
    "theming_preferences": "Theming Preferences",
    "secondary_edge_cases": "Secondary Edge Cases",
    "future_features": "Future Features",
}


class Matrix:
    """Holds the checklist state and the conversation history."""

    def __init__(self):
        """Start with every slot MISSING and an empty conversation."""
        self.slots = {s: {"status": MISSING, "value": ""} for s in ALL_SLOTS}
        self.history = []                    # list of (speaker, text)

    # ---- conversation -------------------------------------------------
    def add_turn(self, speaker, text):
        """Append one line of the conversation (speaker, text)."""
        self.history.append((speaker, text))

    def history_text(self):
        """The conversation so far as plain text, one line per turn."""
        return "\n".join(f"{who}: {text}" for who, text in self.history)

    # ---- reading ------------------------------------------------------
    def status(self, slot):
        """The status (MISSING, UNCLEAR, DEFINED or EXCLUDED) of a slot."""
        return self.slots[slot]["status"]

    def value(self, slot):
        """The note stored for a slot (empty if nothing is known)."""
        return self.slots[slot]["value"]

    def checklist_text(self):
        """The ten slots with their status and note, as text for the LLM prompts."""
        lines = []
        for slot in ALL_SLOTS:
            s = self.slots[slot]
            note = f" - {s['value']}" if s["value"] else ""
            lines.append(f"{slot}: {s['status']}{note}")
        return "\n".join(lines)

    def snapshot(self):
        """A deep copy of the slots, stored in the trace so later changes cannot alter it."""
        return copy.deepcopy(self.slots)

    # ---- updating -----------------------------------------------------
    def apply_update(self, updates):
        """Write a validated update. A MISSING update carries no information and is ignored,
        so a reply can never erase something already known."""
        for slot, item in updates.items():
            if item["status"] == MISSING:
                continue
            # NOTE: a later answer REPLACES the stored note of the slot; it is not merged with the old one. This is a known
            # limitation (an earlier answer can be lost); see Future Work in the report.
            self.slots[slot] = {"status": item["status"], "value": " ".join(str(item.get("value", "")).split())}

    # ---- measures used by the stopping rule and the evaluation --------
    def resolved_count(self):
        """How many of the seven scored slots are resolved (DEFINED or EXCLUDED)."""
        return sum(self.status(s) in RESOLVED for s in CORE_SLOTS)

    def completeness(self):
        """Resolved scored slots divided by seven (0 to 1); this is what the stopping rule compares with the threshold."""
        return self.resolved_count() / len(CORE_SLOTS)

    def critical_all_defined(self):
        """True when all three Critical slots are DEFINED (EXCLUDED is not allowed for them)."""
        return all(self.status(s) == DEFINED for s in CRITICAL)

    def buckets(self):
        """Confirmed / explicitly excluded / unresolved, as used in the final document."""
        out = {"confirmed": [], "excluded": [], "unresolved": []}
        for slot in ALL_SLOTS:
            item = {"slot": slot, "heading": HEADINGS[slot], "tier": TIER_OF[slot],
                    "status": self.status(slot), "value": self.value(slot)}
            if item["status"] == DEFINED:
                out["confirmed"].append(item)
            elif item["status"] == EXCLUDED:
                out["excluded"].append(item)
            else:
                out["unresolved"].append(item)
        return out
