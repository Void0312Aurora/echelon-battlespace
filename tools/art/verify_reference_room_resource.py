"""Opt-in preflight for explicitly named reference-room visual resources."""

import argparse
from pathlib import Path
import subprocess
import sys


REPO = Path(__file__).resolve().parents[2]
FIXTURE = REPO / "game" / "fixtures" / "reference_room"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--ef-root",
        type=Path,
        required=True,
        help="Trusted local Echelon-Forge checkout containing the v1 verifier",
    )
    parser.add_argument(
        "--resource",
        choices=("lamp", "surface-pattern"),
        default="lamp",
        help="Select the maintained static resource (default: lamp)",
    )
    args = parser.parse_args(argv)
    try:
        ef_root = args.ef_root.resolve(strict=True)
        if not ef_root.is_dir():
            parser.error("--ef-root must be a local checkout directory")
    except (OSError, RuntimeError, ValueError) as exc:
        parser.error(f"Invalid --ef-root: {exc}")
    if not (ef_root / "python" / "content" / "presentation_resource.py").is_file():
        parser.error("--ef-root does not contain the local EF presentation_resource module")

    # Both selections are fixed product-owned inputs. No caller-supplied path
    # or descriptor field can select a different asset or compatibility target.
    if args.resource == "surface-pattern":
        manifest, asset = "surface_pattern.presentation-resource.json", "surface_pattern.png"
        media_type, format_version = "image/png", "png-rgb8.v1"
    else:
        manifest, asset = "lamp.presentation-resource.json", "lamp.glb"
        media_type, format_version = "model/gltf-binary", "2.0"

    # EF owns parsing, the independent metadata comparison and byte checking.
    command = [
        sys.executable, "-m", "python.content.presentation_resource", "verify",
        "--manifest", str(FIXTURE / manifest),
        "--asset", str(FIXTURE / asset),
        "--namespace", "battlespace.reference_room",
        "--local-id", args.resource,
        "--version", "1",
        "--owner-ref", "battlespace.assets.reference_room",
        "--media-type", media_type,
        "--format-version", format_version,
    ]
    try:
        return subprocess.run(command, cwd=ef_root, check=False).returncode
    except OSError as exc:
        print(f"Could not invoke local EF resource verifier: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
