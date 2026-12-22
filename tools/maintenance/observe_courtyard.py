"""Capture actual courtyard appearance and animation poses on a graphical display."""
# SPDX-License-Identifier: Apache-2.0
import argparse
import json
import math
from pathlib import Path
import re
import shutil
import tempfile

if __package__:
    from . import qualify_desktop as desktop, validate
else:
    import qualify_desktop as desktop
    import validate

SCENE = "res://scenes/showcase_courtyard.tscn"
WOOD, TEAL = (0.51, 0.35, 0.24), (0.12, 0.52, 0.55)
CAPTURES = {"appearance-wood": (2, WOOD), "appearance-teal": (2, TEAL),
            "animation-positive": (1, TEAL), "animation-negative": (3, TEAL)}
MARKERS = ("BATTLESPACE_SHOWCASE_COURTYARD_READY",
           "BATTLESPACE_COURTYARD_APPEARANCE_OBSERVED",
           "BATTLESPACE_COURTYARD_ANIMATION_OBSERVED",
           "BATTLESPACE_COURTYARD_GRAPHICS_OBSERVATION_READY")


def vector(value):
    return (isinstance(value, list) and len(value) == 3
            and all(type(v) in (int, float) and math.isfinite(v) for v in value))


def same_vector(left, right):
    return all(math.isclose(a, b, abs_tol=1e-5) for a, b in zip(left, right))


def verify_observation(output, log, source, godot_version):
    desktop.no_engine_errors(log)
    lines = {line.strip() for line in log.splitlines()}
    if any(marker not in lines for marker in MARKERS):
        raise ValueError("Missing courtyard graphical observation witness")
    path = output / "observation.json"
    metadata = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(metadata, dict) or metadata.get("scene") != SCENE
            or metadata.get("renderer") != "gl_compatibility"
            or metadata.get("display_backend") not in ("X11", "Wayland", "Windows")
            or metadata.get("os") not in ("Linux", "Windows")
            or (metadata["os"] == "Windows") != (metadata["display_backend"] == "Windows")
            or not all(isinstance(metadata.get(k), str) and metadata[k].strip()
                       for k in ("adapter", "version"))
            or not isinstance(metadata.get("engine_hash"), str)
            or not re.fullmatch(r"[0-9a-f]{40}", metadata["engine_hash"])
            or not metadata["engine_hash"].startswith(godot_version.rsplit(".", 1)[-1])
            or metadata.get("overlay_hidden") is not True
            or metadata.get("animation_clip") != "sway"):
        raise ValueError("Invalid scene, engine, graphical display or capture configuration")
    frames = metadata.get("frames")
    if not isinstance(frames, dict) or set(frames) != set(CAPTURES):
        raise ValueError("Incomplete courtyard frame receipts")
    hashes = {}
    dimensions = None
    for name, (phase, color) in CAPTURES.items():
        frame = frames[name]
        if (not isinstance(frame, dict) or frame.get("phase") != phase
                or not vector(frame.get("albedo")) or not same_vector(frame["albedo"], color)
                or not vector(frame.get("rotation"))):
            raise ValueError(f"Unexpected appearance or animation phase: {name}")
        image = output / (name + ".png")
        size = desktop.png_frame_dimensions(image.read_bytes())
        if (size != (frame.get("width"), frame.get("height")) or min(size) < 32
                or (dimensions is not None and dimensions != size)):
            raise ValueError("Courtyard frame dimensions differ")
        dimensions = size
        hashes[image.name] = desktop.digest_file(image)
    if len(set(hashes.values())) != len(CAPTURES):
        raise ValueError("Courtyard observations contain identical frames")
    if (not same_vector(frames["appearance-wood"]["rotation"], frames["appearance-teal"]["rotation"])
            or same_vector(frames["animation-positive"]["rotation"], frames["animation-negative"]["rotation"])):
        raise ValueError("Courtyard animation poses do not match the capture plan")
    return {**source, "godot_version": godot_version, "observation": metadata,
            "observation_sha256": desktop.digest_file(path), "frame_sha256": hashes,
            "qualification": "bounded appearance/pose observation; not performance, hardware or physical input qualification"}


def observe(root, output, executable, download):
    source = desktop.clean_source(root)
    target = validate.host_target()
    _, version, _, _ = validate.engine_pin(root, target)
    with tempfile.TemporaryDirectory(prefix="battlespace-courtyard-editor-") as temp:
        binary = (validate.install_engine(root, target, Path(temp))
                  if download else executable or shutil.which("godot"))
        if not binary:
            raise ValueError("Supply the pinned Godot or --download-godot")
        if version not in validate.run([binary, "--version"], root, timeout=30).splitlines():
            raise ValueError("Godot version does not match the development pin")
        desktop.no_engine_errors(validate.run([binary, "--headless", "--path", "game",
                                               "--editor", "--import", "--quit"], root))
        desktop.require_unchanged_source(root, source)
        output.mkdir(parents=True, exist_ok=False)
        logfile = output / "observation.log"
        try:
            stdout = validate.run([binary, "--path", "game", "--windowed",
                                   "--resolution", "960x540", "--audio-driver", "Dummy",
                                   "--log-file", str(logfile), "--script",
                                   "res://tests/observe_courtyard.gd", "--", str(output)], root, timeout=180)
        finally:
            if logfile.is_file():
                print(logfile.read_text(encoding="utf-8", errors="replace"), flush=True)
        log = stdout + "\n" + logfile.read_text(encoding="utf-8", errors="replace")
        report = verify_observation(output, log, source, version)
        desktop.require_unchanged_source(root, source)
        report["observation_log_sha256"] = desktop.digest_file(logfile)
        (output / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New ignored or external receipt directory")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--godot", help="Local pinned editor executable")
    group.add_argument("--download-godot", action="store_true", help="Download only the pinned editor, not export templates")
    args = parser.parse_args()
    observe(validate.ROOT, args.output.resolve(), args.godot, args.download_godot)


if __name__ == "__main__":
    main()
