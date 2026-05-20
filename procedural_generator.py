"""
procedural_generator.py

Simple, seeded procedural route generator for Chrono Courier prototype.
"""
import random
from typing import List


def generate_route(seed: int, length: int, eras: List[str]) -> List[int]:
    """Generate an era index for every horizontal position.

    Deterministic: same seed + params => same route.
    Produces a smooth progression through eras with some jitter.
    """
    rng = random.Random(seed)
    num_eras = len(eras)
    route = []
    if length <= 1:
        return [0]
    for pos in range(length):
        base = pos / (length - 1) * (num_eras - 1)
        jitter = rng.uniform(-0.6, 0.6)
        era_idx = int(round(base + jitter))
        era_idx = max(0, min(num_eras - 1, era_idx))
        route.append(era_idx)
    return route


def compress_route_to_zones(route: List[int]):
    """Compress a per-position route into (era, start, end) zones."""
    zones = []
    if not route:
        return zones
    cur = route[0]
    start = 0
    for i in range(1, len(route)):
        if route[i] != cur:
            zones.append((cur, start, i - 1))
            cur = route[i]
            start = i
    zones.append((cur, start, len(route) - 1))
    return zones


if __name__ == "__main__":
    # Quick smoke test
    eras = ["Prehistoric","Ancient","Medieval","Industrial","Modern","Cyberpunk","Space-Age"]
    r = generate_route(12345, 40, eras)
    print(r)
    print(compress_route_to_zones(r))
