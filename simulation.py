"""
simulation.py

Core timeline utilities, event preview, and basic replay verification.
"""
from dataclasses import dataclass, asdict
import time
import uuid
from typing import List, Dict, Any, Tuple

from .procedural_generator import generate_route

ERAS = ["Prehistoric","Ancient","Medieval","Industrial","Modern","Cyberpunk","Space-Age"]


@dataclass
class TemporalEvent:
    id: str
    pos: int
    origin_era: int
    action_type: str
    params: Dict[str, Any]
    timestamp: float


def make_event(pos: int, origin_era: int, action_type: str, params: Dict[str, Any] = None) -> TemporalEvent:
    if params is None:
        params = {}
    return TemporalEvent(id=str(uuid.uuid4()), pos=pos, origin_era=origin_era, action_type=action_type, params=params, timestamp=time.time())


# Expanded transform table mapping an action -> per-era manifestation (index = era)
TRANSFORMS = {
    "plant_seed": ["sapling","young_tree","tree_with_rope","oak_tree","climbable_tree","reinforced_tree","oxygen_tree"],
    "repair_bridge": [None,"wooden_bridge","stone_bridge_reinforced","iron_bridge","concrete_bridge","steel_bridge","maglev_bridge"],
    "destroy_factory": [None,None,None,None,"factory_damaged","factory_destroyed","factory_ruins"],
    "build_ramp": [None,"dirt_ramp","stone_ramp","iron_ramp","concrete_ramp","reinforced_ramp","maglev_ramp"],
}


def transform_event(action_type: str, params: Dict[str, Any], era_idx: int):
    mapping = TRANSFORMS.get(action_type)
    if mapping is None:
        return None
    if era_idx < 0 or era_idx >= len(mapping):
        return None
    base = mapping[era_idx]
    if base is None:
        return None
    # example param variant
    if action_type == "plant_seed" and params.get("species"):
        return f"{base}:{params.get('species')}"
    return base


class TimelineWorld:
    def __init__(self, length: int, eras: List[str] = None):
        self.length = length
        self.eras = eras or ERAS
        self.map = [[set() for _ in range(length)] for _ in self.eras]
        self.events: List[TemporalEvent] = []

    def apply_event(self, event: TemporalEvent):
        if event.pos < 0 or event.pos >= self.length:
            raise IndexError("Event position out of world bounds")
        self.events.append(event)
        for era_idx in range(event.origin_era, len(self.eras)):
            obj = transform_event(event.action_type, event.params, era_idx)
            if obj:
                self.map[era_idx][event.pos].add(obj)

    def preview_event(self, event: TemporalEvent) -> Dict[int, str]:
        """Return a map era_idx -> object that would be created (without changing world)."""
        preview: Dict[int, str] = {}
        for era_idx in range(event.origin_era, len(self.eras)):
            obj = transform_event(event.action_type, event.params, era_idx)
            if obj:
                preview[era_idx] = obj
        return preview

    def serialize_events(self) -> List[Dict[str, Any]]:
        return [asdict(e) for e in self.events]


def normalize_event_dict(e: Dict[str, Any]) -> TemporalEvent:
    # Accept either dataclass or plain dict
    if isinstance(e, TemporalEvent):
        return e
    return TemporalEvent(id=e.get("id", str(uuid.uuid4())), pos=int(e["pos"]), origin_era=int(e["origin_era"]), action_type=e["action_type"], params=e.get("params", {}), timestamp=float(e.get("timestamp", time.time())))


def verify_replay(seed: int, length: int, events: List[Dict[str, Any]]) -> Tuple[bool, str]:
    """
    Basic replay verification:
    - bounds checks for positions and eras
    - action types must exist in transform table
    - origin_era must match generated route at that position (strict for MVP)

    Returns (True, "OK") or (False, reason)
    """
    if length <= 0:
        return False, "Invalid length"
    try:
        route = generate_route(seed, length, ERAS)
    except Exception as ex:
        return False, f"Route generation failed: {ex}"

    for idx, raw in enumerate(events):
        try:
            e = normalize_event_dict(raw)
        except Exception as ex:
            return False, f"Bad event format at index {idx}: {ex}"
        if e.pos < 0 or e.pos >= length:
            return False, f"Event {e.id} position out of bounds: {e.pos}"
        if e.origin_era < 0 or e.origin_era >= len(ERAS):
            return False, f"Event {e.id} origin_era invalid: {e.origin_era}"
        # Strict check: ensure event's origin_era matches the era at the route position
        expected_era = route[e.pos]
        if e.origin_era != expected_era:
            return False, f"Event {e.id} origin_era {e.origin_era} mismatches route era {expected_era} at pos {e.pos}"
        if e.action_type not in TRANSFORMS:
            return False, f"Unknown action_type: {e.action_type}"
    return True, "OK"


def preview_event_for_seed(event: Dict[str, Any], seed: int, length: int) -> Dict[str, Any]:
    """Convenience: build a TimelineWorld for the seed and return preview map for an event dict."""
    world = TimelineWorld(length)
    e = normalize_event_dict(event)
    return {ERAS[i]: obj for i, obj in world.preview_event(e).items()}
