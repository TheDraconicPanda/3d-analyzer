# Dummy 13 TPU 200% — provisional joint topology

## Purpose

This document records candidate mechanical interfaces inferred from the fixed 43-component reference skeleton in its supplied static pose. It is a map for the next inspection stage, not a completed kinematic model.

## Coordinate convention

- Units: millimetres.
- Assembly-local coordinates; printer-bed translation removed; root 2x scale retained.
- +Y points toward the head; -Y points toward the feet.
- +X and -X denote the two model sides. They are not labelled anatomical left/right.
- The component STL files in the reference package are already expressed in assembly coordinates. Do not apply the per-component assembly transform to those exported STL meshes a second time. The transforms in the manifest describe the source-local placement and are retained for traceability.

## Candidate interfaces

| Region | Candidate component pairs | Approximate contact location(s), mm | Confidence |
|---|---|---|---|
| Head / neck | 12–24, 12–35, 12–16, 16–35 | Near X=0, Y=91–113 | Medium |
| Shoulder, +X side | 2–14, 2–15, 14–16, 14–32, 16–32, 6–15 | X=11–29, Y=72–87 | Medium |
| Shoulder, -X side | 1–26, 1–34, 16–30, 16–34, 30–34, 26–27 | X=-29 to -10, Y=72–87 | Medium |
| Elbows | 6–25, 27–31 | X=±32.5, Y≈47.4 | Medium |
| Wrist / hand transitions | 11–36, 31–43, 17–36, 18–21, 18–43 | X=±34 to ±40, Y≈9–38 | Low |
| Hips / pelvis | 3–9, 3–10, 4–9, 4–29, 9–10, 9–29, 10–28, 29–38, 9–40 | X≈±16 and centre, Y≈-9 to 7 | Medium |
| Knees | 19–28, 22–38, 19–37, 22–42 | X≈±16, Y≈-47 to -59 | Medium |
| Ankles / feet | 33–37, 41–42, 20–33, 23–41 | X≈±16, Y≈-96 to -114 | Medium |
| Internal torso contacts | 5–7, 5–16, 7–8, 7–39, 8–39, 8–40, 8–9, 7–16 | Around X=0, Y≈7–59 | Low |

The machine-readable profile contains individual contact centroids and the full contact-pair list.

## What the static geometry establishes

- A VTK triangle-surface intersection pass over the 43 meshes detects 52 intersecting component pairs in the supplied pose.
- There are 54 pairs with overlapping axis-aligned bounding boxes; two have no detected triangle-surface intersection: 14–15 and 26–34.
- Components 5 and 13 are exact coincident duplicate mesh instances in the source export. Both remain in the reference; neither is automatically removed.
- The contact centroids identify where the static surface-intersection events cluster. They are not necessarily pivot centres.
- The geometry does not encode joint axes, degrees of freedom, stops, friction, intended assembly order, or allowable movement limits.

## What must not be inferred yet

Do not assign a rotation axis from the contact centroid or from the figure's current lying-down orientation. A ball-and-socket interface may permit multiple rotations, while a pin or hinge may constrain motion to one axis. The present static mesh cannot distinguish these reliably without examining the actual mating geometry.

Do not treat every one of the 52 intersection pairs as a mechanical joint. Some may be intentional nested surfaces, overlapping shells, or duplicate geometry.

## Next validation procedure

1. Inspect each candidate interface in close-up, including the mating surfaces on both components.
2. Identify the actual pivot feature: spherical centre, cylindrical pin axis, hinge barrel, or other constraint.
3. Record the candidate pivot centre and axis in assembly coordinates, with evidence from the geometry.
4. Test a small angular sweep around the proposed axis and check whether the pair remains engaged without unintended penetration or separation.
5. Expand to the neighbouring components and check whether the movement causes secondary collisions.
6. Record conservative movement limits only after the geometry supports them.

## Armour-fit implications

For armour analysis, the initial requirement is not a fully simulated humanoid. It is a dependable per-region clearance envelope around the unchanged reference skeleton. However, a static envelope is only valid for the supplied pose. Armour around shoulders, elbows, wrists, hips, knees, and ankles must eventually be checked against their verified motion ranges.
