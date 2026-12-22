"""Opt-in preflight for explicitly named reference-room visual resources."""

import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys


REPO = Path(__file__).resolve().parents[2]
FIXTURE = REPO / "game" / "fixtures" / "reference_room"


def ef_checkout_state(root):
    """Observe the explicitly selected Git checkout, not the surrounding repository."""
    def git(*args):
        try:
            return subprocess.run(["git", *args], cwd=root, check=True,
                                  capture_output=True, text=True, encoding="utf-8").stdout
        except (OSError, subprocess.CalledProcessError) as exc:
            raise ValueError("A receipt requires an actual local EF Git checkout") from exc

    if Path(git("rev-parse", "--show-toplevel").strip()).resolve() != root:
        raise ValueError("A receipt requires --ef-root to name the EF checkout root")
    return {"commit": git("rev-parse", "--verify", "HEAD^{commit}").strip(),
            "tree": git("rev-parse", "--verify", "HEAD^{tree}").strip(),
            "dirty": bool(git("status", "--porcelain=v1", "--untracked-files=all"))}


def file_identity(path):
    content = path.read_bytes()
    return {"path": path.relative_to(REPO).as_posix(), "size_bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest()}


def receipt_inputs(ef_root, manifest, asset):
    return {"ef_checkout": ef_checkout_state(ef_root),
            "descriptor": file_identity(FIXTURE / manifest),
            "asset": file_identity(FIXTURE / asset)}


def run_with_receipt(command, ef_root, receipt_path, expected, manifest, asset):
    # Capture the external verifier's output, not a second interpretation of its
    # receipt or descriptor. The optional local record supplies review context.
    before = receipt_inputs(ef_root, manifest, asset)
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    with receipt_path.open("x", encoding="utf-8") as stream:
        execution_error = None
        try:
            completed = subprocess.run(command, cwd=ef_root, check=False, capture_output=True)
            stdout, stderr, status = completed.stdout, completed.stderr, completed.returncode
        except OSError as exc:
            stdout, stderr, status = b"", b"", None
            execution_error = str(exc)
        # Preserve the external CLI's standard streams and exit on normal calls.
        sys.stdout.buffer.write(stdout)
        sys.stdout.buffer.flush()
        sys.stderr.buffer.write(stderr)
        sys.stderr.buffer.flush()
        evidence_error = None
        try:
            after = receipt_inputs(ef_root, manifest, asset)
        except (OSError, ValueError) as exc:
            after, evidence_error = None, str(exc)
        stable = before == after
        receipt = {"resource": expected, "python_version": platform.python_version(),
                   "before": before, "after": after, "recorded_snapshots_match": stable,
                   "ef_git_clean_before_and_after": (not before["ef_checkout"]["dirty"]
                                                     and after is not None
                                                     and not after["ef_checkout"]["dirty"]),
                   "verification_exit": status,
                   "verification_stdout": stdout.decode("utf-8", errors="replace"),
                   "verification_stderr": stderr.decode("utf-8", errors="replace"),
                   "stdout_sha256": hashlib.sha256(stdout).hexdigest(),
                   "stderr_sha256": hashlib.sha256(stderr).hexdigest(),
                   "execution_error": execution_error, "evidence_error": evidence_error}
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    if execution_error:
        print(f"Could not invoke local EF resource verifier: {execution_error}", file=sys.stderr)
        return 1
    if not stable:
        print("EF checkout or resource identity changed; receipt does not establish stable inputs",
              file=sys.stderr)
        return status or 1
    return status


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
    parser.add_argument("--receipt", type=Path,
                        help="Fresh JSON evidence file under repository tmp/ (optional)")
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

    expected = {"namespace": "battlespace.reference_room", "local_id": args.resource,
                "exact_version": "1", "owner_ref": "battlespace.assets.reference_room",
                "media_type": media_type, "format_version": format_version}

    # EF owns parsing, the independent metadata comparison and byte checking.
    command = [
        sys.executable, "-B", "-m", "python.content.presentation_resource", "verify",
        "--manifest", str(FIXTURE / manifest),
        "--asset", str(FIXTURE / asset),
        "--namespace", expected["namespace"],
        "--local-id", expected["local_id"],
        "--version", expected["exact_version"],
        "--owner-ref", expected["owner_ref"],
        "--media-type", media_type,
        "--format-version", format_version,
    ]
    try:
        if args.receipt:
            receipt_path = args.receipt.resolve()
            scratch = (REPO / "tmp").resolve()
            if not receipt_path.is_relative_to(scratch) or receipt_path == scratch:
                raise ValueError("Receipt path must be inside repository tmp/")
            return run_with_receipt(command, ef_root, receipt_path, expected, manifest, asset)
        return subprocess.run(command, cwd=ef_root, check=False).returncode
    except (OSError, ValueError) as exc:
        action = "record local EF resource receipt" if args.receipt else "invoke local EF resource verifier"
        print(f"Could not {action}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
