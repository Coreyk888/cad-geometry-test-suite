# CAD Geometry Test Suite

[![Validate CAD fixtures](https://github.com/Coreyk888/cad-geometry-test-suite/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/Coreyk888/cad-geometry-test-suite/actions/workflows/validate.yml)
[Deutsch](README.de.md) · [日本語](README.ja.md)

CAD exchange files for importer tests, CAM teaching and geometry regression. The suite includes 24 DXF, 15 STEP, and 11 JWW/JWC files. The [manifest](fixtures/manifest.json) gives values and units, tolerance, derivation, source and SHA-256 for every file. The [fixture guide](docs/fixtures.md) explains how to interpret the checks.

| Download | Examples | Preview |
| --- | --- | --- |
| [DXF ZIP](https://github.com/Coreyk888/cad-geometry-test-suite/releases/download/v0.2.0/cad-geometry-dxf-v0.2.0.zip) | Cut contours, weld tolerances, blocks, paper space, CP1252, binary DXF | [Slot detail](docs/previews/dxf-slot.png) |
| [STEP ZIP](https://github.com/Coreyk888/cad-geometry-test-suite/releases/download/v0.2.0/cad-geometry-step-v0.2.0.zip) | AP203/AP214/AP242, inch normalization, placed assembly, wire-only import | [Assembly](docs/previews/step-assembly.png) |
| [JWW/JWC ZIP](https://github.com/Coreyk888/cad-geometry-test-suite/releases/download/v0.2.0/cad-geometry-jww-jwc-v0.2.0.zip) | Japanese labels, layer groups and mixed scales, legacy JWC | [Floor plan](docs/previews/jww-floor-plan.png) |

[Release and SHA-256 checksums](https://github.com/Coreyk888/cad-geometry-test-suite/releases/tag/v0.2.0) · [Changelog](CHANGELOG.md) · [Cite this dataset](CITATION.cff)

For reproducible citations, use the [Zenodo DOI for the v0.2.0 dataset](https://doi.org/10.5281/zenodo.24833845). The archive includes the same fixture files, expected results, licenses and SHA-256 checksums.

## Run the checks

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
npm ci --ignore-scripts
npm test
python scripts/package_fixtures.py
```

Start with any committed drawing. For example, import `fixtures/dxf/slot_line_arc.dxf`, sum the two 50 mm lines and two radius-10 semicircles, and compare against `100 + 20π` mm. The special-case fixtures include malformed files and valid shape-free files. The per-case expectation defines the intended outcome.

## Scope and reuse

ezdxf checks DXF structure and sampled curves. CadQuery/OCCT reopens STEP and compares against analytical geometry. The STEP writer and reader share OCCT. ezjww checks supported JWW/JWC profiles, including decoded Japanese text and scale metadata. These results describe the pinned libraries; coverage of a proprietary CAD application's import or a machine's cutting behavior requires a separate check.

The original code, docs and synthetic drawings use the [MIT License](LICENSE). The single redistributed ezjww JWC fixture has its own [MIT attribution](THIRD_PARTY_NOTICES.md). The preview files show actual fixture geometry. See the [contribution guide](CONTRIBUTING.md) for acceptable sources and expectations.

Maintained by OnlineCADTools. The project's [CAD validation methodology](https://onlinecadtools.com/en/methodology) describes how the test assets relate to its browser tools.
