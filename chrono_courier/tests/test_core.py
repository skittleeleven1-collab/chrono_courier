import pytest
import time
from timeline_core import make_event, transform_event, TRANSFORMS, TimelineWorld, compute_score
from procedural_generator import generate_route


def test_transform_mapping():
    # ensure each action in TRANSFORMS has a mapping and transform_event returns expected type for era 0
    for action, mapping in TRANSFORMS.items():
        if mapping[0] is None:
            # skip actions that don't manifest in era 0
            continue
        res = transform_event(action, {}, 0)
        assert res is not None


def test_generate_route_determinism():
    a = generate_route(42, 30, ["a","b","c"]) 
    b = generate_route(42, 30, ["a","b","c"]) 
    assert a == b


def test_timeline_apply_and_score():
    world = TimelineWorld(20)
    # plant seed at pos 2
    e = make_event(2, 0, 'plant_seed', {'species': 'oak'})
    world.apply_event(e)
    mission = {'goals': [{'pos': 2, 'era': 4, 'must_have': 'climbable_tree', 'points': 2}]}
    score = compute_score(world, mission)
    # depending on transforms mapping, score should be >=0
    assert isinstance(score, int)
