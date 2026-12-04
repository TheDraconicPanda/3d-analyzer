# Dummy13TPU200 reference component atlas

This atlas records the fixed reference geometry extracted from `Dummy13TPU200.3mf`.
It is a location-based working map, not a claim that the source file contains anatomical labels.

## Reference rules

- Units: millimetres.
- Coordinate frame: assembly-local; printer-bed translation removed; 2x assembly scale retained.
- Positive Y points toward the head; negative Y points toward the feet.
- Positive and negative X identify the two sides of the model. They are called +X/-X here rather than anatomical left/right.
- The 43 component IDs refer to the component order/IDs in the extracted reference package.
- Do not alter this skeleton when designing armour. Armour is fitted around it.

## Provisional component regions

The region labels below are inferred from component placement and dimensions. They are deliberately broad; individual anatomical identities and joint roles remain unverified.

| Region | Component IDs | Interpretation |
|---|---|---|
| Head / neck candidate | 12, 24, 35 | Three centred components at the top of the assembly |
| Upper torso / shoulder junction | 1, 2, 14, 16, 26, 30, 32, 34 | Components around the upper torso and shoulder line; some may be joint hardware or torso sub-parts |
| Central torso / waist / pelvis | 3, 4, 5, 7, 8, 9, 10, 13, 29, 39, 40 | Centred components and the paired components around the waist/pelvis transition |
| Arm assemblies | 6, 11, 15, 17, 18, 21, 25, 27, 31, 36, 43 | Components extending outward from the shoulder region toward the hands |
| Leg assemblies | 19, 20, 22, 23, 28, 33, 37, 38, 41, 42 | Components extending downward from the pelvis toward the feet |

## Geometric symmetry candidates

These pairs have matching triangle counts and matching dimensions/centres mirrored across X=0 within 0.02 mm. This is a geometric symmetry check, not proof that the meshes are identical or interchangeable.

- (1, 2)
- (3, 4)
- (5, 13)
- (6, 27)
- (10, 29)
- (11, 43)
- (14, 34)
- (15, 26)
- (17, 21)
- (18, 36)
- (19, 22)
- (20, 23)
- (25, 31)
- (28, 38)
- (30, 32)
- (33, 41)
- (37, 42)

## Known geometric totals

- 43 component instances.
- 435,498 triangles in total.
- 43/43 meshes are watertight in the extracted digital model.
- Overall bounds: 91.4573 × 241.9942 × 19.2000 mm.
- These are nominal source-mesh properties. They do not establish printed fit, physical strength, or working clearances.

## Next validation

1. Inspect the components in a rotatable 3D view and assign verified names to each ID.
2. Identify which overlaps are intended joint engagements versus unintended interference.
3. Establish articulation axes and movement limits from the assembled model.
4. Use this unchanged reference for all armour fit tests.


## Reference quality flag

- Components 5 and 13 are exact coincident duplicates in the extracted source: identical vertex arrays, identical face arrays, identical bounds, and identical volume. Each has 14,480 triangles.
- Both instances are retained. Do not delete or merge either automatically.
- Until the source author/model is checked, treat this as a source-assembly ambiguity. Clearance and collision reports should identify this pair as a known duplicate rather than report it as an ordinary accidental collision.


## Static contact baseline

A triangle-surface intersection check was run on the extracted component meshes in the source assembly pose.

- 54 component pairs have overlapping axis-aligned bounding boxes.
- 52 pairs have a detected triangle-surface intersection using VTK `vtkCollisionDetectionFilter` in `AllContacts` mode (0.00001 mm tolerance).
- 2 pairs have AABB overlap but no detected triangle-surface intersection: (14, 15) and (26, 34).
- Pair (5, 13) is the exact coincident duplicate noted above.

The contact-cell count is a diagnostic count, not penetration depth, overlap volume, or contact area. This is a static-pose baseline only. It does not establish whether each contact is mechanically intended and does not replace articulation testing. The machine-readable pair list is in `src/clearance_analyzer/reference_profiles/dummy13tpu200_static_contacts.json`.
