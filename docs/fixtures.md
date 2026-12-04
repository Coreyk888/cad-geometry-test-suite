# Fixture catalog and measurement conventions

Each file has a description and numeric oracle in [expected.json](../fixtures/expected.json). The suite generates files with ezdxf and CadQuery, then opens the serialized files for verification. In STEP, exporter and importer both use OCCT. The analytic oracles are independent of OCCT, but these tests do not establish interoperability with a second STEP implementation.

| Fixture | Oracle |
| --- | --- |
| closed_rectangle.dxf | 120 drawing units on CUT; zero open paths |
| open_rectangle.dxf | 119.9 on CUT; one open path with 0.01 endpoint tolerance |
| join_within_tolerance.dxf | 119.9 on CUT; zero open paths with 0.11 endpoint tolerance |
| reversed_duplicate.dxf | 100 raw on CUT; one duplicate LINE; retained path length 50 |
| arc_wrap_and_circle.dxf | 13π on CUT; one open path |
| bulged_polyline.dxf | 10π + 20 on CUT; zero open paths |
| quadratic_spline.dxf | √5/2 + asinh(2)/4 on CUT; one open path |
| cut_and_mark_layers.dxf | 120 on CUT and 10 on MARK; zero open CUT paths |
| inch_rectangle.dxf | 120 in on CUT; 3,048 mm physical length |
| unitless_rectangle.dxf | 120 drawing units; physical length unspecified |
| empty_modelspace.dxf | No modelspace geometry |
| cube.step | 1 solid; 1,000 mm³, 600 mm², 10 × 10 × 10 mm |
| cylinder.step | 1 solid; 300π mm³, 170π mm², 10 × 10 × 12 mm |
| two_cubes.step | 2 solids; 2,000 mm³, 1,200 mm², 40 × 10 × 10 mm |
| plate_with_hole.step | 1 solid; 2,400 − 27π mm³, 1,960 mm², 40 × 20 × 3 mm |

The DXF manifest stores raw geometric length by layer in drawing units, including duplicate geometry. Path counts apply to the CUT layer after removing exact reversed LINE duplicates and grouping endpoints within the fixture tolerance. The selected examples have no ambiguous branches or chains of nearly coincident points. Near duplicates, partial overlaps, intersecting or self-intersecting paths, and machine-specific CAM behavior are outside the scope of these checks.

The spline oracle integrates √(1 + 4t²) from 0 to 1. The plate hole removes two radius-3 disks and adds a cylindrical wall of equal total area because the plate thickness is 3 mm. STEP measurements are physical units. No JWW or JWC files are distributed in this release.

## Extended fixture manifest

[manifest.json](../fixtures/manifest.json) is the canonical inventory for v0.2.0. The paths above and `expected.json` preserve the original 15 tests. The two legacy rectangle-gap paths use identical bytes to exercise 0.01 mm and 0.11 mm endpoint tolerances. All 35 additions have distinct bytes and test distinct structures or parser behavior. The protocol quartet intentionally uses one geometry while changing the serialized schema or unit.

- **DXF.** Numeric length checks use drawing units. R12 does not declare a physical unit here. Ellipse axes, MINSERT order and count, layout separation, encoding and endpoint topology are tested independently. Intersections can exist even when every endpoint has degree two. The strict corruption case may be partially recoverable by other readers.
- **STEP.** Local import normalizes lengths to mm, area to mm² and volume to mm³. Part 21 schema identifiers are tested from bytes. An empty transfer differs from a parse failure and from a transferred wire with zero faces. The assembly checks the placed geometry and product names, and retains original colors in the fixture.
- **JWW/JWC.** Dimensions are on paper unless the oracle explicitly names model dimensions. To obtain those dimensions, multiply by the relevant layer-group scale. The R15 detail at 1:50 becomes R750 mm even on a sheet containing a 1:100 group. The tests exercise serialized structures and selected text, with no printer/font equivalence guarantee. The only positive JWC fixture covers one fixed-layout profile.

Discrete results use exact equality. A tolerance of zero indicates an exact check. Numeric tolerances apply in each manifest entry's declared unit. Legacy DXF checks also specify a distinct endpoint join tolerance. For the near-duplicate DXF, expected endpoint degrees at 0.001 and 0.01 mm describe a topology outcome rather than machine clearance.

The new drawings are immutable test inputs. The [original generator](../scripts/generate.py) recreates the initial shapes for experiments and may stamp new writer metadata; release hashes refer to the committed files. STEP and DXF previews can be rebuilt with `python scripts/render_previews.py` (Matplotlib). The JWW floor plan PNG is a rasterization of the public fixture's paper-space PDF export. Package the same committed files using `python scripts/package_fixtures.py`.
