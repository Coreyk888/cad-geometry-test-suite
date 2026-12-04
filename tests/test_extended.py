"""Check imported geometry against the documented, hand-derived expectations."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import unittest

import cadquery as cq
import ezdxf
from ezdxf import bbox
from ezdxf.lldxf.const import DXFStructureError
from ezdxf.lldxf.encoding import decode_dxf_unicode

from test_fixtures import EXPECTED, length_of

ROOT = Path(__file__).resolve().parents[1] / "fixtures"
MANIFEST = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))


def counts(entities):
    return dict(Counter(entity.dxftype() for entity in entities))


def endpoint_degrees(lines_and_arcs, tolerance):
    vertices = []
    for entity in lines_and_arcs:
        if entity.dxftype() == "LINE":
            points = entity.dxf.start, entity.dxf.end
        else:
            points = entity.start_point, entity.end_point
        for point in points:
            for entry in vertices:
                if math.dist(point, entry[0]) <= tolerance:
                    entry[1] += 1
                    break
            else:
                vertices.append([point, 1])
    return sorted(degree for _, degree in vertices)


class Suite(unittest.TestCase):
    def test_manifest_is_complete_and_byte_exact(self):
        self.assertEqual(set(MANIFEST), {
            p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()
            and p.suffix in {".dxf", ".step", ".jww", ".jwc"}
        })
        self.assertTrue(40 <= len(MANIFEST) <= 60)
        digests = {}
        for path, case in MANIFEST.items():
            with self.subTest(path=path):
                digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                self.assertEqual(digest, case["sha256"])
                if digest in digests:
                    self.assertEqual({path, digests[digest]},
                                     {"open_rectangle.dxf", "join_within_tolerance.dxf"})
                digests[digest] = path
                self.assertGreaterEqual(case["absolute_tolerance"], 0)
                self.assertTrue(case["derivation"] and case["units"])
                self.assertEqual(case["source"]["license"], "MIT")
                self.assertTrue(case["source"]["url"].startswith("https://"))
                if path in EXPECTED:
                    self.assertEqual(case["expected"], EXPECTED[path])

    def quantities(self, actual, expected, tolerance):
        self.assertEqual(len(actual), len(expected))
        for measured, target in zip(actual, expected):
            self.assertAlmostEqual(measured, target, delta=tolerance)

    def verify_dxf(self, path, case):
        e, tolerance = case["expected"], case["absolute_tolerance"]
        if e.get("strict_error"):
            self.assertNotIn(b"\nEOF", path.read_bytes())
            with self.assertRaises(DXFStructureError):
                ezdxf.readfile(path)
            return
        document = ezdxf.readfile(path)
        self.assertFalse(document.audit().errors)
        model = document.modelspace()
        self.assertEqual(counts(model), e["types"])
        if case["units"] == "mm":
            self.assertEqual(document.units, 4)
        entities = list(model)
        if "expanded" in e:
            entities = [entity for insert in model.query("INSERT")
                        for instance in (insert.multi_insert() if insert.mcount > 1 else (insert,))
                        for entity in instance.virtual_entities()]
            self.assertEqual(counts(entities), e["expanded"])
        if "length" in e:
            self.assertAlmostEqual(sum(map(length_of, entities)), e["length"], delta=tolerance)
        if "bounds" in e:
            bounds = bbox.extents(entities)
            self.quantities((*bounds.extmin.vec2, *bounds.extmax.vec2), e["bounds"], tolerance)
        if "degrees" in e:
            edges = [x for x in entities if x.dxftype() in {"LINE", "ARC"}]
            self.assertEqual(endpoint_degrees(edges, .001), e["degrees"])
        if "welded_degrees" in e:
            self.assertEqual(endpoint_degrees(edges, .01), e["welded_degrees"])
            self.assertAlmostEqual(entities[0].dxf.start.y - entities[-1].dxf.start.y,
                                   -e["parallel_offset"], delta=tolerance)
        if "axes" in e:
            ellipse = entities[0]
            major = ellipse.dxf.major_axis.magnitude
            self.quantities((major, major * ellipse.dxf.ratio), e["axes"], tolerance)
        if "version" in e:
            self.assertEqual(document.dxfversion, e["version"])
        if e.get("binary"):
            self.assertTrue(path.read_bytes().startswith(b"AutoCAD Binary DXF\r\n\x1a\x00"))
        if "units_declared" in e:
            self.assertNotIn(b"$INSUNITS", path.read_bytes())
            self.assertFalse(e["units_declared"])
        if "codepage" in e:
            self.assertEqual(document.header["$DWGCODEPAGE"], e["codepage"])
        for layer in e.get("layers", []):
            self.assertIn(layer, [item.dxf.name for item in document.layers])
        self.assertTrue(set(e.get("text", [])).issubset(
            decode_dxf_unicode(x.dxf.text) for x in model.query("TEXT")
        ))
        if "paperspace" in e:
            self.assertEqual(counts(document.paperspace()), e["paperspace"])
        if "closed" in e:
            self.assertEqual(entities[0].closed, e["closed"])
        if "circle_center_distance" in e:
            self.assertAlmostEqual(math.dist(*(x.dxf.center for x in model.query("CIRCLE"))),
                                   e["circle_center_distance"], delta=tolerance)

    def verify_step(self, path, case):
        e, tolerance = case["expected"], case["absolute_tolerance"]
        raw = path.read_bytes()
        if "signature" in e:
            self.assertTrue(raw.startswith(e["signature"].encode()))
            self.assertFalse(raw.rstrip().endswith(b"END-ISO-10303-21;"))
        if "signature_hex" in e:
            self.assertTrue(raw.startswith(bytes.fromhex(e["signature_hex"])))
        if e.get("strict_error"):
            with self.assertRaises(ValueError):
                cq.importers.importStep(str(path))
            return
        if "schema" in e:
            self.assertRegex(raw, rb"FILE_SCHEMA\(\s*\(\s*'" + e["schema"].encode())
            if e["file_length_unit"] == "in":
                self.assertIn(b"CONVERSION_BASED_UNIT('INCH'", raw)
            else:
                self.assertRegex(raw, rb"LENGTH_UNIT\(\).*SI_UNIT\(\.MILLI\.,\.METRE\.\)")
        if e.get("empty_shape"):
            self.assertTrue(raw.rstrip().endswith(b"END-ISO-10303-21;"))
            self.assertEqual(len(re.findall(rb"=\s*CARTESIAN_POINT\(", raw)), e["points"])
            self.assertEqual(cq.importers.importStep(str(path)).size(), 0)
            return
        shape = cq.importers.importStep(str(path)).val()
        self.assertTrue(shape.isValid())
        self.assertEqual(len(shape.Solids()), e["solids"])
        bounds = shape.BoundingBox()
        self.quantities((bounds.xlen, bounds.ylen, bounds.zlen), e["size"], tolerance)
        if "volume" in e:
            self.quantities((shape.Volume(), shape.Area()), (e["volume"], e["area"]), tolerance)
        if "min" in e:
            self.quantities((bounds.xmin, bounds.ymin, bounds.zmin), e["min"], tolerance)
            for name in e["products"]:
                self.assertIn(f"PRODUCT('{name}'".encode(), raw)
        if "edge_length" in e:
            self.assertEqual(len(shape.Faces()), e["faces"])
            self.assertEqual(len(shape.Edges()), e["edges"])
            self.assertAlmostEqual(shape.Edges()[0].Length(), e["edge_length"], delta=tolerance)


def fixture_test(name, case):
    def verify(self):
        check = self.verify_dxf if case["group"] == "dxf" else self.verify_step
        check(ROOT / name, case)
    return verify


for name, case in MANIFEST.items():
    if name not in EXPECTED and case["group"] in {"dxf", "step"}:
        setattr(Suite, f"test_{case['group']}_{Path(name).stem}", fixture_test(name, case))
