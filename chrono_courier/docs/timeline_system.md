Timeline System — Data Model & Propagation

Overview

The timeline system manages player actions that should persist and influence future eras. Instead of mutating every era state individually at save time, the game records compact `TemporalEvent`s and regenerates derived era states by applying these events deterministically on load.

Core types

- `Era`: an index and metadata (name, traversal rules, transform modifiers)
- `Segment`: a spatial slot (map X position) that can contain era-specific objects
- `TemporalEvent`:
  - `id`: unique event id
  - `pos`: spatial position
  - `originEra`: era index where the action occurred
  - `actionType`: e.g., `plantSeed`, `repairBridge`, `destroyFactory`
  - `params`: action parameters (species, repairQuality, force)
  - `timestamp`: ordering for deterministic conflict resolution

Transform table

A data-driven table maps `actionType` to per-era manifestations.
Example (pseudo-JSON):

```
plantSeed: ["sapling", "young_tree", "rope_tree", "oak_tree", "climbable_tree", "reinforced_tree", "oxygen_tree"]
repairBridge: [null, "wooden_bridge", "stone_bridge", "iron_bridge", "concrete_bridge", "steel_bridge", "maglev_bridge"]
```

Propagation algorithm (forward-only)

1. Load mission from `seed` and base map modules for each era.
2. Load `events[]` sorted by `timestamp`.
3. For each event `e` in order:
   - for era in range(e.originEra, LAST_ERA+1):
       - `obj = transform(e.actionType, e.params, era)`
       - if `obj` non-null: apply to `Segment[pos]` for that era (spawn/modify object)
4. Resolve conflicts deterministically: player events have priority > scripted world; ties use timestamp.

Notes

- Serialization: save only the `seed` + `events[]` (compact).
- Replay/leaderboard verification: re-run the same deterministic generation + events to verify results from replays.
- Performance: applying events on load is linear in `events[]` * average propagation length; keep `events[]` small (player actions only) and use efficient in-memory structures.

Example

`TemporalEvent(id='e1', pos=120, originEra=0, actionType='plantSeed', params={species:'oak'})`

Applying `e1` will add a `sapling` object at era 0 / pos 120, `young_tree` at era 1 / pos 120, etc., producing a climbable tree in later eras according to the transform table.

Implementation note

Use a deterministic RNG seeded by mission seed for module placement and generator steps. Keep transform tables data-driven (JSON or ScriptableObjects) so designers can tweak mappings without code changes.