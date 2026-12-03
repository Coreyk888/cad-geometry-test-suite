"""Reopen the serialized models and compare measurements to fixture oracles."""
from collections import Counter, defaultdict
import json
from math import dist
from pathlib import Path
import unittest

import cadquery as cq
import ezdxf

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
EXPECTED = json.loads((FIXTURES / "expected.json").read_text(encoding="utf-8"))


def points_for(entity):
    kind = entity.dxftype()
    if kind == "LINE":
        return entity.dxf.start, entity.dxf.end
    if kind == "ARC":
        return entity.start_point, entity.end_point
    if kind == "LWPOLYLINE":
        return None if entity.closed else tuple(entity.vertices())[::len(entity)-1]
    if kind == "SPLINE":
        tool = entity.construction_tool()
        return tool.point(0), tool.point(tool.max_t)
    if kind == "CIRCLE":
        return None
    raise AssertionError(f"Unexpected fixture entity: {kind}")


def length_of(entity):
    kind = entity.dxftype()
    if kind == "LINE":
        return dist(entity.dxf.start, entity.dxf.end)
    if kind == "SPLINE":
        vertices = list(entity.construction_tool().approximate(8192))
    else:
        if kind == "LWPOLYLINE":
            return sum(length_of(piece) for piece in entity.virtual_entities())
        vertices = list(entity.flattening(1e-7))
    return sum(dist(a, b) for a, b in zip(vertices, vertices[1:]))


def cut_paths(model, tolerance):
    keys = Counter(tuple(sorted(tuple(v) for v in points_for(entity)))
                   for entity in model.query("LINE") if entity.dxf.layer == "CUT")
    duplicates = sum(count - 1 for count in keys.values())
    vertices = []
    adjacency = defaultdict(list)
    seen_lines = set()
    for entity in model:
        if entity.dxf.layer != "CUT":
            continue
        points = points_for(entity)
        if points is None:
            continue
        a, b = (tuple(point) for point in points)
        if entity.dxftype() == "LINE":
            key = tuple(sorted((a, b)))
            if key in seen_lines:
                continue
            seen_lines.add(key)
        edge = []
        for point in (a, b):
            index = next((i for i, other in enumerate(vertices) if dist(point, other) <= tolerance),
                         len(vertices))
            if index == len(vertices):
                vertices.append(point)
            edge.append(index)
        start, end = edge
        adjacency[start].append(end)
        adjacency[end].append(start)
    unseen = set(adjacency)
    open_paths = 0
    while unseen:
        stack = [unseen.pop()]
        component = []
        while stack:
            node = stack.pop()
            component.append(node)
            adjacent = unseen.intersection(adjacency[node])
            unseen -= adjacent
            stack.extend(adjacent)
        open_paths += any(len(adjacency[node]) != 2 for node in component)
    return open_paths, duplicates


def dxf_case(file, expected):
    def verify(self):
        doc = ezdxf.readfile(FIXTURES / file)
        self.assertFalse(doc.audit().errors)
        self.assertEqual(doc.units, expected["units"])
        model = doc.modelspace()
        lengths = defaultdict(float)
        for entity in model:
            lengths[entity.dxf.layer] += length_of(entity)
        self.assertEqual(set(lengths), set(expected["length_by_layer"]))
        for layer, length in lengths.items():
            self.assertAlmostEqual(length, expected["length_by_layer"][layer], places=5)
        self.assertEqual(cut_paths(model, expected["endpoint_tolerance"]),
                         (expected["open_paths"], expected["duplicate_lines"]))
    return verify


def step_case(file, expected):
    def verify(self):
        shape = cq.importers.importStep(str(FIXTURES / file)).val()
        self.assertTrue(shape.isValid())
        self.assertEqual(len(shape.Solids()), expected["solids"])
        self.assertAlmostEqual(shape.Volume(), expected["volume_mm3"], places=6)
        self.assertAlmostEqual(shape.Area(), expected["surface_area_mm2"], places=6)
        bounds = shape.BoundingBox()
        for measured, target in zip((bounds.xlen, bounds.ylen, bounds.zlen), expected["bounding_size_mm"]):
            self.assertAlmostEqual(measured, target, places=6)
    return verify


class Fixtures(unittest.TestCase):
    def test_manifest_covers_every_drawing(self):
        self.assertEqual(set(EXPECTED), {file.name for file in FIXTURES.iterdir()
                                        if file.suffix in {".dxf", ".step"}})


for name, expected in EXPECTED.items():
    case = dxf_case if name.endswith(".dxf") else step_case
    setattr(Fixtures, f"test_{Path(name).stem}", case(name, expected))
