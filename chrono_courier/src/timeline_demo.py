"""
timeline_demo.py

A minimal CLI simulation demonstrating TemporalEvent propagation across eras.
"""
from dataclasses import dataclass, asdict
import uuid
import time
import json
import argparse
import os
import sys

# allow importing sibling module when run as a script
sys.path.append(os.path.dirname(__file__))
from procedural_generator import generate_route

ERAS = ["Prehistoric","Ancient","Medieval","Industrial","Modern","Cyberpunk","Space-Age"]


@dataclass
class TemporalEvent:
    id: str
    pos: int
    origin_era: int
    action_type: str
    params: dict
    timestamp: float


def make_event(pos: int, origin_era: int, action_type: str, params: dict = None) -> TemporalEvent:
    if params is None:
        params = {}
    return TemporalEvent(id=str(uuid.uuid4()), pos=pos, origin_era=origin_era, action_type=action_type, params=params, timestamp=time.time())


# Simple transform table: action_type -> per-era manifestation
TRANSFORMS = {
    "plant_seed": ["sapling","young_tree","tree_with_rope","oak_tree","climbable_tree","reinforced_tree","oxygen_tree"],
    "repair_bridge": [None,"wooden_bridge","stone_bridge_reinforced","iron_bridge","concrete_bridge","steel_bridge","maglev_bridge"],
    "destroy_factory": [None,None,None,None,"factory_damaged","factory_destroyed","factory_ruins"],
}


def transform_event(action_type: str, params: dict, era_idx: int):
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
    def __init__(self, length: int, eras = ERAS):
        self.length = length
        self.eras = eras
        # map[era_idx][pos] -> set(objects)
        self.map = [ [set() for _ in range(length)] for _ in eras ]
        self.events = []

    def apply_event(self, event: TemporalEvent):
        self.events.append(event)
        for era_idx in range(event.origin_era, len(self.eras)):
            obj = transform_event(event.action_type, event.params, era_idx)
            if obj:
                self.map[era_idx][event.pos].add(obj)

    def summarize(self, start: int = 0, end: int = None) -> str:
        end = end or self.length
        header = "Pos " + " ".join(f"{i:3}" for i in range(start, end))
        lines = [header]
        for era_idx, era in enumerate(self.eras):
            row = []
            for pos in range(start, end):
                cell = self.map[era_idx][pos]
                if not cell:
                    row.append(" . ")
                else:
                    # compact: map known keywords to letters
                    if any("tree" in s for s in cell):
                        row.append(" T ")
                    elif any("bridge" in s for s in cell):
                        row.append(" B ")
                    elif any("factory" in s for s in cell):
                        row.append(" F ")
                    else:
                        row.append(" ? ")
            lines.append(f"{era_idx:02d} {era[:12]:12} | " + " ".join(row))
        return "\n".join(lines)

    def print_summary(self, start: int = 0, end: int = None):
        print(self.summarize(start, end))

    def serialize_events(self):
        return [asdict(e) for e in self.events]


def demo(seed: int = 1234, length: int = 40):
    route = generate_route(seed, length, ERAS)
    world = TimelineWorld(length, ERAS)

    # Example actions:
    plant_pos = max(0, int(length * 0.2))
    e1 = make_event(plant_pos, 0, "plant_seed", {"species":"oak"})
    world.apply_event(e1)

    mid_pos = length // 2
    e2 = make_event(mid_pos, 2, "repair_bridge", {})
    world.apply_event(e2)

    cyber_idxs = [i for i, era in enumerate(route) if era == 5]
    if cyber_idxs:
        pos = cyber_idxs[len(cyber_idxs) // 2]
        e3 = make_event(pos, 5, "destroy_factory", {})
        world.apply_event(e3)

    print("Route era indices (sample):")
    print(route[:min(len(route), 80)])
    print("\nWorld summary (T=tree, B=bridge, F=factory):\n")
    world.print_summary()
    print("\nSerialized events:\n")
    print(json.dumps(world.serialize_events(), indent=2))


def parse_args_and_run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1234)
    parser.add_argument("--length", type=int, default=40)
    args = parser.parse_args()
    demo(args.seed, args.length)


if __name__ == "__main__":
    parse_args_and_run()
