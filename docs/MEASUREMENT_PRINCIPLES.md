# Measurement Principles

## Coordinate systems and units

- Internal linear measurements use millimetres.
- Imported units and transforms must be interpreted before measurement.
- Component-local coordinates and assembly/world coordinates must remain distinguishable.
- The importer must not silently centre or reposition assembly components.

## Surface distance

For two non-intersecting meshes, report the minimum Euclidean distance between their surfaces and the corresponding closest points.

A nearest-point distance query alone does not establish whether meshes intersect.

## Intersection

Intersection is a separate geometric condition. The analyzer must report whether the surfaces or enclosed volumes intersect using an appropriate method for the mesh properties.

Intersection volume is only reported when the input geometry and Boolean method support a meaningful result. Open, non-manifold, self-intersecting, or inconsistently oriented meshes may make volume results invalid.

## Touching and numerical tolerance

Exact contact is difficult to classify robustly with floating-point geometry. Results must include the numerical tolerance used and distinguish:
- separated,
- touching/within tolerance,
- intersecting,
- indeterminate due to invalid or unsupported geometry.

The tolerance is a computational classification threshold, not a printer-fit recommendation.

## Articulation

Joint simulation applies transforms to moving components in assembly coordinates. Each pose is evaluated against relevant fixed and moving neighbours.

The report must include:
- joint definition and axis,
- tested range,
- angular or linear step,
- component pairs checked,
- first detected collision pose,
- minimum measured clearance across sampled poses.

A sampled simulation can miss collisions between increments. Adaptive refinement or continuous collision detection may be added after the baseline implementation.

## Manufacturing limitations

Nominal mesh clearance is not equivalent to printed clearance. Actual fit depends on printer calibration, material, shrinkage, orientation, layer height, support/contact surfaces, and post-processing. Reports must not present a digital measurement as a guarantee of physical fit.
