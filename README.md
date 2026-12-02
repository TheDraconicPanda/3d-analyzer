# 3D Analyzer

A Python toolkit for inspecting 3MF and STL assemblies, measuring geometric clearances, detecting mesh intersections, and evaluating articulated joints.

## Project status

**Stage:** Foundation / project setup  
**Version:** 0.1.0-dev

The initial milestone establishes the repository structure, development dependencies, automated tests, and continuous integration. Geometry analysis will be implemented only after the project foundation is in place.

## Planned capabilities

- Import 3MF projects and STL meshes.
- Preserve component identity, transforms, and assembly placement where available.
- Validate meshes and report unsupported or ambiguous geometry.
- Measure minimum surface-to-surface distances.
- Detect intersections separately from distance measurements.
- Define mechanical joints and simulate their movement.
- Identify collisions throughout a joint's range of motion.
- Export machine-readable results and human-readable reports.

## Important measurement principles

- All internal distances are expressed in millimetres.
- A positive surface distance means separated surfaces.
- Touching and intersecting geometry are reported as distinct conditions.
- Intersection depth is not inferred from a nearest-surface distance query.
- Digital geometry results do not guarantee printed-part fit. Printer calibration, material behaviour, orientation, and manufacturing tolerances must be considered separately.

## Planned technology

- Python 3.11+
- Trimesh and NumPy for mesh processing
- lib3mf for dedicated 3MF handling where needed
- Manifold3D for robust Boolean operations where appropriate
- PyVista for 3D visualization
- pytest for automated tests
- Ruff for linting and formatting

Dependencies will be introduced incrementally and pinned or constrained in the project configuration as the implementation develops.

## Development setup

Create and activate a virtual environment:

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

### macOS / Linux

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

Run the tests:

```bash
pytest
```

Run lint checks:

```bash
ruff check .
ruff format --check .
```

## Repository layout

```text
src/clearance_analyzer/   Application package
tests/                    Automated tests and test fixtures
examples/                 Example inputs and usage
docs/                     Design and measurement documentation
```

## Roadmap

1. Repository and development foundation.
2. 3MF/STL import and component inventory.
3. Validated static distance and intersection analysis.
4. Joint definitions and articulation simulation.
5. 3D visualization.
6. Reports and repeatable analysis configurations.
7. Validation and 1.0 release.

See [docs/ROADMAP.md](docs/ROADMAP.md) for milestone details.

## Scope of the first release

The first functional release will prioritize trustworthy geometry measurements and explicit limitations over automatic mechanical interpretation. Joint relationships will initially be defined by the user rather than guessed by the software.
