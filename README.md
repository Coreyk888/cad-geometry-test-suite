# CAD Geometry Test Suite

Synthetic DXF and STEP drawings with measurable expectations for CAD importers, CAM file-preparation tools, and geometry regression tests. Every drawing is described in the [fixture catalog](docs/fixtures.md) and in the [machine-readable manifest](fixtures/expected.json).

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Use the committed files directly, or regenerate them with `python scripts/generate.py`. The DXF validator numerically samples curves and checks endpoint topology and duplicates for this corpus. STEP tests reopen the files in OCCT and compare their B-Rep properties with analytic volumes, surface areas and bounds.

## License and provenance

The repository contains synthetic drawings created for this suite. The original code, documentation, and fixture data are available under the [MIT License](LICENSE). See the [contribution guide](CONTRIBUTING.md) for adding new cases.

Maintained by the [OnlineCADTools team](https://onlinecadtools.com/en/methodology). The fixtures and checks run independently of the site.
