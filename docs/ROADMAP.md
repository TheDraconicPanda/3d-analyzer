# Development Roadmap

## Milestone 1 — Repository foundation

**Status:** Complete. The package installs, and local tests and Ruff checks pass.

## Milestone 2 — 3MF/STL import and component inventory

**Status:** Initial implementation in progress.

**Implemented**
- Import STL meshes.
- Read 3MF Core mesh resources, build items, and repeated instances.
- Resolve nested component objects and transforms.
- Convert declared 3MF units to millimetres.
- Preserve each build instance's object identity and assembly transform.
- Provide a JSON CLI inventory command.
- Test synthetic 3MF and STL fixtures.

**Remaining**
- Validate against representative Bambu Studio 3MF projects.
- Parse slicer-specific object names and plate metadata where useful.
- Expand coverage for multi-object projects, component hierarchies, and malformed archives.
- Document unsupported 3MF extensions and metadata.

**Exit criteria**
- Test fixtures cover single STL, multi-object 3MF, transformed instances, and malformed input.
- Component inventory matches independently verified source-model information.
- A real Bambu Studio project has been imported and reviewed.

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
