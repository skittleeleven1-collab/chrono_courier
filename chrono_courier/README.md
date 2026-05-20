Chrono Courier — Prototype

Overview

This repository contains a small design and a minimal Python prototype demonstrating the core timeline/event propagation systems for "Chrono Courier" — a side-scrolling action-puzzle where player actions in earlier eras change later eras.

What’s included

- docs/GDD.md — high-level game design document
- docs/timeline_system.md — timeline data model and propagation pseudocode
- src/procedural_generator.py — seeded procedural route generator (pure Python)
- src/timeline_demo.py — simple CLI demo that generates a route and applies time events
- src/__main__.py — entry point to run the demo

Requirements

- Python 3.8+

Quick run

From the workspace root run:

```bash
python C:/Users/%userprofile%/chrono_courier/src/timeline_demo.py --seed 12345 --length 60
```

This will generate a route and apply a few example temporal actions (plant seed, repair bridge, destroy factory), then print a compact world summary and serialized events.

Next steps

- Expand `timeline_demo.py` into a visual prototype (Pygame, Godot, or Unity)
- Add unit tests for the transform rules and deterministic generator
- Start building a playable level prototype (movement + era transitions)
