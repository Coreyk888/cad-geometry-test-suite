"""Create project-authored synthetic fixtures using ezdxf and CadQuery."""
import json
from math import asinh, pi, sqrt
from pathlib import Path
import re

import cadquery as cq
import ezdxf

ROOT = Path(__file__).resolve().parents[1] / "fixtures"


def generate():
    ezdxf.options.write_fixed_meta_data_for_testing = True
    ROOT.mkdir(exist_ok=True)
    cases = {}

    def dxf(name, description, lengths, open_paths, duplicate_lines, draw, units=4, tolerance=0):
        doc = ezdxf.new("R2013", units=units)
        doc.layers.add("CUT")
        doc.layers.add("MARK")
        draw(doc.modelspace())
        file = f"{name}.dxf"
        doc.saveas(ROOT / file)
        cases[file] = dict(description=description, units=units, length_by_layer=lengths,
                           open_paths=open_paths, duplicate_lines=duplicate_lines,
                           endpoint_tolerance=tolerance)

    def outline(space, gap=0):
        vertices = [(0, 0), (40, 0), (40, 20), (0, 20), (0, gap)]
        for start, end in zip(vertices, vertices[1:]):
            space.add_line(start, end, dxfattribs={"layer": "CUT"})

    def reversed_line(space):
        for start, end in [((0, 0), (30, 40)), ((30, 40), (0, 0))]:
            space.add_line(start, end, dxfattribs={"layer": "CUT"})

    def circular(space):
        space.add_arc((0, 0), 10, 350, 80, dxfattribs={"layer": "CUT"})
        space.add_circle((40, 10), 4, dxfattribs={"layer": "CUT"})

    def layers(space):
        outline(space)
        space.add_line((5, 5), (11, 13), dxfattribs={"layer": "MARK"})

    dxf("closed_rectangle", "Four LINE edges form a closed 40 × 20 profile.",
        {"CUT": 120}, 0, 0, outline)
    dxf("open_rectangle", "Endpoints are 0.1 mm apart with a 0.01 mm join tolerance.",
        {"CUT": 119.9}, 1, 0, lambda space: outline(space, 0.1), tolerance=0.01)
    dxf("join_within_tolerance", "Endpoints are 0.1 mm apart with a 0.11 mm join tolerance.",
        {"CUT": 119.9}, 0, 0, lambda space: outline(space, 0.1), tolerance=0.11)
    dxf("reversed_duplicate", "Two oppositely directed copies of a 30-40-50 line.",
        {"CUT": 100}, 1, 1, reversed_line)
    dxf("arc_wrap_and_circle", "A radius-10, 90-degree arc crossing zero plus a radius-4 circle.",
        {"CUT": 13*pi}, 1, 0, circular)
    dxf("bulged_polyline", "A semicircle and its closing chord in a closed LWPOLYLINE.",
        {"CUT": 10*pi + 20}, 0, 0,
        lambda space: space.add_lwpolyline([(0, 0, 1), (20, 0, 0)], format="xyb",
                                          close=True, dxfattribs={"layer": "CUT"}))
    dxf("quadratic_spline", "A clamped quadratic Bézier representing x=t, y=t².",
        {"CUT": sqrt(5)/2 + asinh(2)/4}, 1, 0,
        lambda space: space.add_open_spline([(0, 0, 0), (0.5, 0, 0), (1, 1, 0)],
                                             degree=2, dxfattribs={"layer": "CUT"}))
    dxf("cut_and_mark_layers", "Closed CUT profile plus an independent MARK segment.",
        {"CUT": 120, "MARK": 10}, 0, 0, layers)
    dxf("inch_rectangle", "The same 40 × 20 numeric coordinates declared as inches.",
        {"CUT": 120}, 0, 0, outline, units=1)
    dxf("unitless_rectangle", "Coordinates have no physical unit declaration.",
        {"CUT": 120}, 0, 0, outline, units=0)
    dxf("empty_modelspace", "Valid DXF containing no modelspace geometry.", {}, 0, 0,
        lambda space: None)

    def step(name, shape, description, volume, area, size, solids=1):
        file = f"{name}.step"
        path = ROOT / file
        cq.exporters.export(shape, str(path))
        content = path.read_text(encoding="ascii")
        content = re.sub(r"(FILE_NAME\('[^']*',')[^']*'", r"\g<1>2026-12-03T00:00:00'", content, count=1)
        path.write_text(content, encoding="ascii")
        cases[file] = dict(description=description, solids=solids, volume_mm3=volume,
                           surface_area_mm2=area, bounding_size_mm=size)

    cube = cq.Solid.makeBox(10, 10, 10)
    step("cube", cube, "Axis-aligned 10 mm cube.", 1000, 600, [10, 10, 10])
    step("cylinder", cq.Solid.makeCylinder(5, 12), "Radius-5 mm, height-12 mm cylinder.",
         300*pi, 170*pi, [10, 10, 12])
    step("two_cubes", cq.Compound.makeCompound([cube, cube.translate((30, 0, 0))]),
         "Two disconnected cubes with a 20 mm space between them.", 2000, 1200, [40, 10, 10], 2)
    step("plate_with_hole", cq.Solid.makeBox(40, 20, 3).cut(
         cq.Solid.makeCylinder(3, 3, pnt=(20, 10, 0))),
         "A 40 × 20 × 3 mm plate with a central through-hole of radius 3 mm.",
         2400-27*pi, 1960, [40, 20, 3])
    (ROOT / "expected.json").write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    generate()
