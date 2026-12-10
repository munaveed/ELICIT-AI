"""Slot Selector: picks the next slot to ask about (conventional code, no LLM)."""
from .schema import MISSING, TIERS, UNCLEAR


class SlotSelector:
    """Chooses which slot to ask about next, from the matrix and the number of questions already asked per slot."""
    def __init__(self, cfg):
        """Keep the settings (max_asks_per_slot, ask_nice_to_have)."""
        self.cfg = cfg

    def select(self, matrix, asks):
        """Critical before Important; UNCLEAR before MISSING inside a tier; a slot already asked
        max_asks_per_slot times is skipped. Nice-to-have slots are only asked if configured."""
        tiers = ["critical", "important"] + (["nice_to_have"] if self.cfg.get("ask_nice_to_have") else [])
        for tier in tiers:
            for status in (UNCLEAR, MISSING):
                for slot in TIERS[tier]:
                    if matrix.status(slot) == status and asks[slot] < self.cfg["max_asks_per_slot"]:
                        return slot
        return None
