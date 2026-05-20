"""
client.py

Client CLI that can run a local demo or fetch a daily mission from the server,
apply player events, compute a score and submit a replay for verification.
"""
import argparse
import json
import requests
import os
import sys
import time

# ensure src package modules are importable when running as script
sys.path.insert(0, os.path.dirname(__file__))

from timeline_core import TimelineWorld, make_event, deserialize_event, compute_score, ERAS
from procedural_generator import generate_route, compress_route_to_zones


def run_local_demo(seed: int, length: int):
    route = generate_route(seed, length, ERAS)
    world = TimelineWorld(length)

    # sample events: plant seed at 20%, repair bridge at mid, optional destroy factory in cyberpunk
    plant_pos = max(0, int(length * 0.2))
    e1 = make_event(plant_pos, 0, "plant_seed", {"species": "oak"})
    world.apply_event(e1)

    mid_pos = length // 2
    e2 = make_event(mid_pos, 2, "repair_bridge", {})
    world.apply_event(e2)

    cyber_idxs = [i for i, era in enumerate(route) if era == 5]
    if cyber_idxs:
        pos = cyber_idxs[len(cyber_idxs) // 2]
        e3 = make_event(pos, 5, "destroy_factory", {})
        world.apply_event(e3)

    print("Local demo world summary (T=tree, B=bridge, F=factory):\n")
    world.print_summary = lambda start=0, end=None: print("(Use timeline_core or timeline_demo to inspect maps)")
    print("Events:")
    print(json.dumps(world.serialize_events(), indent=2))
    return world, {'seed': seed, 'length': length}


def fetch_daily(server_url: str):
    r = requests.get(server_url.rstrip('/') + '/daily')
    r.raise_for_status()
    return r.json()


def submit_replay(server_url: str, player: str, mission: dict, events: list, claimed_score: int):
    payload = {
        'player': player,
        'mission_id': mission.get('id'),
        'seed': mission['seed'],
        'length': mission['length'],
        'mission': mission,
        'events': events,
        'claimed_score': claimed_score
    }
    r = requests.post(server_url.rstrip('/') + '/submit', json=payload)
    r.raise_for_status()
    return r.json()


def demo_with_server(server_url: str, player: str):
    mission = fetch_daily(server_url)
    seed = mission['seed']
    length = mission['length']
    route = generate_route(seed, length, ERAS)
    world = TimelineWorld(length)

    # For demo purposes, attempt to satisfy mission goals by applying naive actions
    for goal in mission.get('goals', []):
        # pick an action to achieve the must_have string heuristically
        pos = int(goal['pos'])
        era = int(goal['era'])
        if 'tree' in goal['must_have']:
            ev = make_event(pos, 0, 'plant_seed', {'species': 'oak'})
            world.apply_event(ev)
        elif 'bridge' in goal['must_have']:
            # schedule repair at an earlier era if possible
            ev = make_event(pos, max(0, era-1), 'repair_bridge', {})
            world.apply_event(ev)
        else:
            # fallback: no-op
            continue

    score = compute_score(world, mission)
    print(f"Computed demo score: {score}")
    resp = submit_replay(server_url, player, mission, world.serialize_events(), score)
    print("Server response:\n", json.dumps(resp, indent=2))


def parse_args_and_run():
    p = argparse.ArgumentParser()
    p.add_argument('--mode', choices=['local','daily'], default='local')
    p.add_argument('--seed', type=int, default=1234)
    p.add_argument('--length', type=int, default=40)
    p.add_argument('--server', type=str, default='http://127.0.0.1:8000')
    p.add_argument('--player', type=str, default='tester')
    args = p.parse_args()

    if args.mode == 'local':
        run_local_demo(args.seed, args.length)
    else:
        demo_with_server(args.server, args.player)


if __name__ == '__main__':
    parse_args_and_run()
