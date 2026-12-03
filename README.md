# 3D Analyzer

A Python toolkit for inspecting 3MF and STL assemblies, measuring geometric clearances, detecting mesh intersections, and evaluating articulated joints.

## Project status

**Stage:** Milestone 2 — Core importer implemented; real-project validation remains  
**Version:** 0.1.0-dev

The importer reads 3MF Core mesh objects, component objects, build-item instances, and affine transforms. STL files are imported as a single part. The command-line inspection report lists part identity, mesh dimensions, and placement transforms.

## Current import scope

- 3MF Core mesh resources and build items.
- Repeated build instances of the same object.
- Nested component objects and composed component/build transforms.
- 3MF units converted to millimetres.
- STL mesh import with an explicit warning that STL does not encode units.
- Duplicate object identifiers, cyclic/missing component references, unsupported units, malformed transforms, malformed XML, and corrupt archives produce clear errors.

Slicer-specific Bambu Studio metadata, painting, material assignments, supports, modifier semantics, and plate UI state are not yet interpreted. A representative Bambu Studio project is still required to validate how its additional metadata maps to the core model objects.

## Quick start

Install the package and development tools:

```powershell
python -m pip install -e ".[dev]"
```

Inspect a model:

```powershell
clearance-analyzer inspect "path\\to\\assembly.3mf"
clearance-analyzer inspect "path\\to\\part.stl"
```

The output is JSON and includes each placed part's local mesh bounds and 4×4 assembly transform. Use `part.world_mesh` in Python to obtain a copy positioned in assembly coordinates.

## Measurement principles

- All internal distances are expressed in millimetres.
- A positive surface distance means separated surfaces.
- Touching and intersecting geometry are reported as distinct conditions.
- Intersection depth is not inferred from a nearest-surface distance query.
- Digital geometry results do not guarantee printed-part fit. Printer calibration, material behaviour, orientation, and manufacturing tolerances must be considered separately.

## Planned technology

- Python 3.11+
- Trimesh and NumPy for mesh processing
- lib3mf for additional 3MF features where needed
- Manifold3D for robust Boolean operations where appropriate
- PyVista for 3D visualization
- pytest for automated tests
- Ruff for linting and formatting

## Roadmap

1. Repository and development foundation.
2. 3MF/STL import and component inventory.
3. Validated static distance and intersection analysis.
4. Joint definitions and articulation simulation.
5. 3D visualization.
6. Reports and repeatable analysis configurations.
7. Validation and 1.0 release.

See [docs/ROADMAP.md](docs/ROADMAP.md) for milestone details.
