Chrono Courier — Game Design Document (High Level)

Pitch

Chrono Courier is a fast-paced, side-scrolling action-puzzle about delivering packages across dynamically shifting eras. The player manipulates the timeline: actions in earlier eras cause permanent changes in later eras, creating layered puzzles and strategic choices.

Core Loop

- Accept mission (procedural timeline + delivery constraints)
- Pick gear and era suit
- Traverse zones, solve puzzles, and make temporal changes
- Deliver package and earn rewards/unlocks

Eras

The game world transitions smoothly along the X axis through these eras:
- Prehistoric — dense foliage, hazards, stampedes
- Ancient — ruins, traps, guardian puzzles
- Medieval — knights, repair puzzles, fragile bridges
- Industrial — conveyors, steam hazards, power routing
- Modern — traffic, drones, hacking puzzles
- Cyberpunk — vertical neon, security systems, time instability
- Space-Age — low gravity, delayed machinery, AI swarms

Key Systems

1) Dynamic Time-Shift Zones
- The map is partitioned into contiguous era zones with smooth visual/audio transitions.
- Each era provides unique enemies, traversal mechanics, puzzles, and environmental rules.

2) Cause-and-Effect Timeline System
- Player actions generate `TemporalEvent`s that are applied to all future era states at the same spatial position.
- Events are serialized onto the mission seed so saves are compact and deterministic.
- Transform rules map actions to era-specific manifestations (data-driven table).
- Conflicts are resolved deterministically with priority tiers and timestamps.

3) Courier Gear & Upgrades
- Temporal Boots: short-era dash/skip
- Quantum Satchel: increased capacity, tradeoff mass/handling
- Chrono-Grapple: latch onto anchors persistent across eras
- Era Suits: reduce detection/damage in specific eras
- Upgrade tree: cooldown, capacity, multi-target grapple, cosmetics

4) Procedural Route Generator
- Inputs: seed, length, difficulty, eraBias, delivery constraints
- Pipeline: era sequence generation → modular segment selection → inject cause-effect nodes → place package spawn & delivery endpoint → validate solvability via a heuristic solver
- Deterministic, seeded RNG for reproducibility

5) Daily Urgent Missions
- Server-published daily seeds + anomalies
- Global leaderboards and cosmetic rewards
- Server-side replay verification for anti-cheat

Technical Notes

- Engine recommendation: Unity (C#) for editor/workflow; Godot for lightweight open-source; prototype possible in Python/Pygame for mechanics testing.
- Data: JSON/ScriptableObjects for transform tables and mission configs
- Determinism: seeded RNG, fixed-step simulation where required
- Save format: seed + ordered `events[]` (compact)

MVP Roadmap

- Phase 1: core movement + one era + finalized GDD
- Phase 2: timeline event model + two-era propagation visuals
- Phase 3: procedural generator + solver validation
- Phase 4: gear + UI + single-player campaign
- Phase 5: daily missions server + leaderboards + polish

Example Mission Walkthrough

Deliver a fragile seed from left to right:
- Prehistoric: plant seed in sheltered grove
- Medieval: prune the sapling into a climbable staircase
- Modern: tree provides access to repaired bridge
- Cyberpunk/Space-Age: use Chrono-Grapple to traverse final gap and deliver

Design decisions and tradeoffs are recorded in `docs/timeline_system.md` (next).