"""Opt-in preflight for the reference-room lamp using the EF resource owner."""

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
    args = parser.parse_args(argv)
    try:
        ef_root = args.ef_root.resolve(strict=True)
        if not ef_root.is_dir():
            parser.error("--ef-root must be a local checkout directory")
    except (OSError, RuntimeError, ValueError) as exc:
        parser.error(f"Invalid --ef-root: {exc}")
    if not (ef_root / "python" / "content" / "presentation_resource.py").is_file():
        parser.error("--ef-root does not contain the local EF presentation_resource module")

    # Independently select the one resource and expected identity. The EF owner
    # parses the descriptor, checks compatibility and verifies the actual bytes.
    command = [
        sys.executable, "-m", "python.content.presentation_resource", "verify",
        "--manifest", str(FIXTURE / "lamp.presentation-resource.json"),
        "--asset", str(FIXTURE / "lamp.glb"),
        "--namespace", "battlespace.reference_room",
        "--local-id", "lamp",
        "--version", "1",
        "--owner-ref", "battlespace.assets.reference_room",
        "--media-type", "model/gltf-binary",
        "--format-version", "2.0",
    ]
    try:
        return subprocess.run(command, cwd=ef_root, check=False).returncode
    except OSError as exc:
        print(f"Could not invoke local EF resource verifier: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
