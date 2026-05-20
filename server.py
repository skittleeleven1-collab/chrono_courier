"""
Minimal daily missions server for Chrono Courier prototype.
Endpoints:
 - GET /daily -> returns a generated mission
 - POST /submit -> accepts a replay, verifies deterministically, and returns result
"""
from flask import Flask, jsonify, request
import time
import random
import uuid
import os
import json

from procedural_generator import generate_route
from timeline_core import TimelineWorld, deserialize_event, compute_score, ERAS

app = Flask(__name__)

# In-memory storage (for prototype)
MISSIONS = {}
LEADERBOARDS = {}

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR, exist_ok=True)


def create_mission(seed: int = None, length: int = 40):
    if seed is None:
        seed = random.randint(0, 2**31 - 1)
    mission_id = str(uuid.uuid4())
    route = generate_route(seed, length, ERAS)
    # build simple goals by sampling positions and expecting tree/bridge
    goals = []
    rng = random.Random(seed)
    for _ in range(2):
        pos = rng.randint(1, max(1, length-2))
        era = route[pos]
        # pick a goal type based on era
        if era <= 1:
            must_have = 'sapling'  # planting
        elif era == 2:
            must_have = 'stone_bridge'  # repair
        elif era <= 4:
            must_have = 'climbable_tree'
        else:
            must_have = 'factory_ruins'
        goals.append({'pos': pos, 'era': era, 'must_have': must_have, 'points': 1})

    mission = {'id': mission_id, 'seed': seed, 'length': length, 'created': time.time(), 'goals': goals}
    MISSIONS[mission_id] = mission
    LEADERBOARDS[mission_id] = []
    return mission


@app.route('/daily', methods=['GET'])
def daily():
    # For prototype, always return a fresh mission
    m = create_mission()
    return jsonify(m)


@app.route('/submit', methods=['POST'])
def submit():
    payload = request.get_json()
    if not payload:
        return jsonify({'ok': False, 'reason': 'no json payload'}), 400
    mission = payload.get('mission')
    if mission is None:
        # allow mission_id + fetch
        mid = payload.get('mission_id')
        mission = MISSIONS.get(mid)
        if mission is None:
            return jsonify({'ok': False, 'reason': 'unknown mission id'}), 400
    seed = mission['seed']
    length = mission['length']
    events = payload.get('events', [])
    player = payload.get('player', 'anonymous')

    # replay deterministically and compute score
    try:
        world = TimelineWorld(length)
        for ev in events:
            e = deserialize_event(ev)
            world.apply_event(e)
        score = compute_score(world, mission)
    except Exception as ex:
        return jsonify({'ok': False, 'reason': f'replay failed: {ex}'}), 400

    claimed = int(payload.get('claimed_score', score))
    accepted = score >= claimed

    # record submission
    entry = {'player': player, 'score': score, 'claimed': claimed, 'time': time.time(), 'events': events}
    LEADERBOARDS.setdefault(mission['id'], []).append(entry)
    # keep top 10 sorted
    LEADERBOARDS[mission['id']] = sorted(LEADERBOARDS[mission['id']], key=lambda x: x['score'], reverse=True)[:20]

    return jsonify({'ok': accepted, 'score': score, 'claimed': claimed, 'rank': LEADERBOARDS[mission['id']].index(entry) + 1})


@app.route('/leaderboard/<mission_id>', methods=['GET'])
def leaderboard(mission_id):
    lb = LEADERBOARDS.get(mission_id, [])
    return jsonify({'mission_id': mission_id, 'leaderboard': lb})


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000)
