# Initial Architecture

The application is organized into independent layers:

- `importer/`: format readers and normalized assembly/component representation.
- `geometry/`: mesh validation, transforms, proximity and distance operations.
- `collision/`: intersection and collision predicates.
- `joints/`: user-authored joint definitions and constraints.
- `simulation/`: pose generation and motion-range evaluation.
- `visualization/`: optional 3D display.
- `reporting/`: stable result models and exports.
- `cli.py`: command-line interface only; geometry logic belongs in library modules.

## Design rules

1. Keep import, geometry, simulation, and presentation concerns separate.
2. Preserve source component identity and assembly transforms.
3. Make units and numerical tolerances explicit.
4. Distinguish measured facts from assumptions and heuristics.
5. Keep core geometry tests independent of visualization.
6. Prefer deterministic, known-answer test fixtures.
7. Avoid silently repairing or changing source geometry.
