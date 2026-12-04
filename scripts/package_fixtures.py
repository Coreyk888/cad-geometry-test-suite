"""Build portable, deterministic format-specific fixture ZIPs and checksums."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
GROUP_NAMES = {"dxf": "DXF", "step": "STEP", "jww-jwc": "JWW/JWC"}
VERSION = "v0.2.0"


def entry(zip_file, name, data):
    item = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
    item.external_attr = 0o100644 << 16
    zip_file.writestr(item, data, compress_type=ZIP_DEFLATED)


def package(output):
    output.mkdir(parents=True, exist_ok=True)
    fixtures = ROOT / "fixtures"
    manifest = json.loads((fixtures / "manifest.json").read_text(encoding="utf-8"))
    available = {}
    for group, label in GROUP_NAMES.items():
        chosen = {name: case for name, case in manifest.items() if case["group"] == group}
        archive = output / f"cad-geometry-{group}-{VERSION}.zip"
        with ZipFile(archive, "w") as zipped:
            entry(zipped, "README.txt", (
                f"CAD Geometry Test Suite {VERSION} — {label}\n"
                f"Includes {len(chosen)} files, including intentionally invalid cases.\n"
                "manifest.json is keyed by the file path inside this ZIP.\n"
                "Expected results, tolerances, source and SHA-256 are in each entry.\n"
                "https://github.com/Coreyk888/cad-geometry-test-suite\n"
            ).encode())
            entry(zipped, "LICENSE", (ROOT / "LICENSE").read_bytes())
            if group == "jww-jwc":
                for name in ("THIRD_PARTY_NOTICES.md", "docs/ezjww-fixture-LICENSE.txt"):
                    entry(zipped, name, (ROOT / name).read_bytes())
            entry(zipped, "manifest.json", (json.dumps(chosen, ensure_ascii=False, indent=2) + "\n").encode())
            for name, case in sorted(chosen.items()):
                data = (fixtures / name).read_bytes()
                if sha256(data).hexdigest() != case["sha256"]:
                    raise ValueError(f"Fixture has changed: {name}")
                entry(zipped, name, data)
        available[archive.name] = sha256(archive.read_bytes()).hexdigest()
    (output / "SHA256SUMS.txt").write_text(
        "".join(f"{digest}  {name}\n" for name, digest in sorted(available.items())), encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    package(parser.parse_args().output)
