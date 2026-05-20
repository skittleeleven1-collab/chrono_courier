"""
timeline_core.py

Shared core timeline types, transforms, world model and scoring utilities.
"""
from dataclasses import dataclass, asdict
from typing import List, Dict, Any
import time
import uuid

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


# Transform table: action -> per-era manifestation (index = era)
TRANSFORMS: Dict[str, List[Any]] = {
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
    # small param-based variant (e.g., species)
    if action_type == "plant_seed" and params.get("species"):
        return f"{base}:{params.get('species')}"
    return base


class TimelineWorld:
    def __init__(self, length: int, eras: List[str] = None):
        self.length = length
        self.eras = eras or ERAS
        # map[era_idx][pos] -> set(objects)
        self.map = [ [set() for _ in range(length)] for _ in self.eras ]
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


def deserialize_event(d: Dict[str, Any]) -> TemporalEvent:
    return TemporalEvent(id=d.get("id", str(uuid.uuid4())), pos=int(d["pos"]), origin_era=int(d["origin_era"]), action_type=d["action_type"], params=d.get("params", {}), timestamp=float(d.get("timestamp", time.time())))


def compute_score(world: TimelineWorld, mission: Dict[str, Any]) -> int:
    """Compute a simple score: count mission goals satisfied.

    Mission format:
      { "goals": [ {"pos": int, "era": int, "must_have": str, "points": int}, ... ] }
    """
    score = 0
    for goal in mission.get("goals", []):
        pos = int(goal["pos"])
        era = int(goal["era"])
        must_have = goal["must_have"]
        points = int(goal.get("points", 1))
        if 0 <= era < len(world.eras) and 0 <= pos < world.length:
            if any(must_have in s for s in world.map[era][pos]):
                score += points
    return score
