# Development Roadmap

## Milestone 1 — Repository foundation

**Deliverables**
- Python package and dependency configuration.
- Documented local development setup.
- Initial automated tests.
- GitHub Actions continuous integration.
- Defined measurement principles and project boundaries.

**Exit criteria**
- Package installs in a clean Python 3.11+ environment.
- The command-line entry point runs.
- Tests and Ruff checks pass locally and in CI.

## Milestone 2 — 3MF/STL import and component inventory

**Deliverables**
- Import STL meshes.
- Inspect 3MF model/build items and component instances.
- Preserve object names, transforms, units, and assembly placement when present.
- Report component count, dimensions, bounds, and mesh validity.
- Explicit warnings for unsupported 3MF features or ambiguous units.

**Exit criteria**
- Test fixtures cover single STL, multi-object 3MF, transformed instances, and malformed input.
- Component inventory matches independently verified source-model information.

## Milestone 3 — Static geometry analysis

**Deliverables**
- Minimum surface distance and closest-point pairs.
- Explicit intersection detection.
- Robust handling of touching surfaces and numerical tolerances.
- Optional intersection volume for suitable watertight meshes.
- Known-answer geometric fixtures.

**Exit criteria**
- Separation, touching, overlap, diagonal-nearest-point, and nested-cylinder tests pass.
- Results include units, tolerances, method, and limitations.

## Milestone 4 — Joint definitions and articulation

**Deliverables**
- User-defined fixed and moving components.
- Revolute and prismatic joint definitions initially.
- Pivot/axis validation.
- Configurable motion ranges and increments.
- Collision checks throughout motion.
- First-collision angle and component-pair reporting.

**Exit criteria**
- Synthetic hinge and slider assemblies produce known collision/no-collision outcomes.
- Transformations do not modify source meshes or accumulate numerical drift.

## Milestone 5 — Visualization

**Deliverables**
- Assembly viewer.
- Component selection and isolation.
- Closest-point and clearance visualization.
- Collision highlighting.
- Joint pose inspection.

**Exit criteria**
- Visualized measurements can be traced to the corresponding numerical result.

## Milestone 6 — Reports and reproducibility

**Deliverables**
- JSON results schema.
- CSV measurement export.
- HTML report.
- Saved analysis configuration.
- Comparison between model revisions.

**Exit criteria**
- Re-running an analysis with the same inputs and settings produces equivalent results.

## Milestone 7 — Validation and 1.0 release

**Deliverables**
- Regression suite for supported formats and geometry cases.
- Documented supported features and limitations.
- Performance and numerical-robustness checks.
- Versioned release and usage guide.

**Exit criteria**
- All required tests pass.
- Known limitations are documented.
- A representative real-world assembly can be imported, measured, simulated, and reported.

## Out of scope for the first release

- Automatic inference of all mechanical joints.
- Finite-element stress or fatigue prediction.
- Guaranteed print-fit prediction from nominal CAD geometry.
- Automatic geometry repair or redesign.
