#!/usr/bin/env python3
"""Export one standalone participant workspace from this checkout."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
SETTLEMENT = {
    "harbor-fern-cove": "app/settlement.py",
    "harbor-fern-dune": "app/settlement_2026b.py",
}
SHARED_FILES = (
    "LICENSE",
    "LICENSES/CC-BY-4.0.txt",
    "LICENSES/MIT.txt",
    "app/__init__.py",
    "app/model.py",
    "app/server.py",
    "app/static/app.js",
    "app/static/style.css",
    "app/ui.py",
    "materials/README.md",
    "materials/examples/inpatient-statement-h-610.pdf",
    "materials/examples/inpatient-statement-i-618.pdf",
    "materials/examples/kitebridge-itemised-statement-01.pdf",
    "materials/examples/kitebridge-itemised-statement-02.pdf",
    "materials/examples/kitebridge-payment-summary.pdf",
    "materials/examples/policy-schedule-hf-2048.pdf",
    "materials/examples/policy-schedule-hf-3091.pdf",
    "materials/examples/receipt-c-612.pdf",
    "materials/examples/receipt-f-620.pdf",
    "materials/examples/receipt-h-610.pdf",
    "materials/examples/receipt-i-618.pdf",
    "materials/operations/claims-field-map-v1.3.xlsx",
    "materials/operations/intake-circular-2026-01.pdf",
    "materials/operations/intake-circular-2026-07.pdf",
    "materials/operations/notice-reprints-2026-07.pdf",
    "materials/product/benefit-guide-v1.0.pdf",
)


def build_archive(exercise):
    inputs = {name: name for name in SHARED_FILES}
    inputs.update({
        "README.md": "tools/participant-readme.md",
        "REUSE.toml": "tools/participant-reuse.toml",
        "app/settlement.py": SETTLEMENT[exercise],
        "run.py": "tools/participant-start.py",
    })

    result = BytesIO()
    with ZipFile(result, "w", compression=ZIP_STORED) as archive:
        for target, source in sorted(inputs.items()):
            path = ROOT / source
            if path.resolve() != path or not path.is_file():
                raise ValueError(f"Expected a regular checkout file at {source}")
            # Fix metadata and store bytes directly for identical exports across hosts.
            entry = ZipInfo(f"{exercise}/{target}", (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, path.read_bytes())
    return result.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exercise", choices=tuple(SETTLEMENT))
    parser.add_argument("--output", type=Path, default=ROOT / "dist", help="Destination directory")
    args = parser.parse_args()

    try:
        data = build_archive(args.exercise)
        args.output.mkdir(parents=True, exist_ok=True)
        output = args.output / f"{args.exercise}.zip"
        output.write_bytes(data)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not export the participant workspace: {error}\n")
    print(f"{sha256(data).hexdigest()}  {output}")


if __name__ == "__main__":
    main()
