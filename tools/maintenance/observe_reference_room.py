"""Capture and measure the neutral source fixtures on a real graphical backend."""
# SPDX-License-Identifier: Apache-2.0
import argparse
import json
import math
from pathlib import Path
import shutil
import re
import statistics
import subprocess
import tempfile

if __package__:
    from . import qualify_desktop as desktop, validate
else:
    import qualify_desktop as desktop
    import validate

CAPTURES = ("import", "material", "animation-positive", "animation-negative",
            "inspection-lamp", "inspection-sphere")
MARKERS = ("BATTLESPACE_REFERENCE_BASELINE_RECORDED",
           "BATTLESPACE_REFERENCE_ANIMATION_OBSERVED",
           "BATTLESPACE_REFERENCE_POINTER_DISPATCH_OBSERVED",
           "BATTLESPACE_REFERENCE_VISUAL_OBSERVATION_READY")


def series(values, count, positive):
    if (not isinstance(values, list) or len(values) != count
            or any(type(v) not in (int, float) or not math.isfinite(v)
                   or v < 0 or (positive and v == 0) for v in values)):
        raise ValueError("Invalid or incomplete frame samples")
    ordered = sorted(values)
    return {"min": ordered[0], "median": statistics.median(ordered),
            "p95_nearest_rank": ordered[math.ceil(count * 0.95) - 1],
            "max": ordered[-1]}


def nonnegative(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def verify_observation(output, log, source_version, godot_version):
    desktop.no_engine_errors(log)
    lines = {line.strip() for line in log.splitlines()}
    if any(m not in lines for m in (*MARKERS, *(m for _, m in validate.REFERENCE_SLICES))):
        raise ValueError("Missing graphical observation or scene witness")
    baseline = json.loads((output / "baseline.json").read_text(encoding="utf-8"))
    if (not isinstance(baseline, dict) or baseline.get("scene") != "material_slice" or baseline.get("warmup_frames") != 60
            or baseline.get("sample_frames") != 120 or baseline.get("max_fps") != 0
            or baseline.get("renderer") != "gl_compatibility"
            or baseline.get("display_backend") not in ("X11", "Wayland", "Windows")
            or not isinstance(baseline.get("adapter"), str) or not baseline.get("adapter")):
        raise ValueError("Unexpected baseline scene, rendering configuration or sample count")
    hardware = ("logical_cpu_count", "static_memory_bytes", "draw_calls",
                "rendered_primitives", "reported_video_memory_bytes")
    if (baseline.get("os") not in ("Linux", "Windows")
            or (baseline["os"] == "Windows") != (baseline["display_backend"] == "Windows")
            or not all(isinstance(baseline.get(k), str) and baseline[k].strip()
                       for k in ("cpu", "version"))
            or not isinstance(baseline.get("engine_hash"), str)
            or not re.fullmatch(r"[0-9a-f]{40}", baseline["engine_hash"])
            or not baseline["engine_hash"].startswith(godot_version.rsplit(".", 1)[-1])
            or not all(nonnegative(baseline.get(k)) for k in hardware)
            or not baseline["logical_cpu_count"] >= 1
            or not nonnegative(baseline.get("vsync_mode"))
            or baseline["vsync_mode"] not in (0, 1, 2, 3)):
        raise ValueError("Missing or invalid hardware, toolchain or actual display settings")
    frames = series(baseline.get("frame_interval_ms"), 120, True)
    process = series(baseline.get("engine_process_ms"), 120, False)
    images = {}
    for capture in CAPTURES:
        path = output / (capture + ".png")
        width, height = desktop.png_frame_dimensions(path.read_bytes())
        if (width, height) != (baseline.get("width"), baseline.get("height")) or min(width, height) < 32:
            raise ValueError("Frame and baseline dimensions differ")
        images[path.name] = desktop.digest_file(path)
    if images["import.png"] == images["material.png"]:
        raise ValueError("Import and stylized material have identical frames")
    if images["animation-positive.png"] == images["animation-negative.png"]:
        raise ValueError("Animation observations have identical frames")
    if images["inspection-lamp.png"] == images["inspection-sphere.png"]:
        raise ValueError("Inspection observations have identical frames")
    return {"source_commit": source_version, "frame_interval_ms": frames,
            "engine_process_ms": process, "frame_sha256": images,
            "baseline_sha256": desktop.digest_file(output / "baseline.json"),
            "qualification": "bounded graphical observation; inspect pixels; host representativeness is separate"}


def observe(root, output, executable, download):
    _, version, _, _ = validate.engine_pin(root, validate.host_target())
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    # Record only reviewed, committed inputs; ignored import caches are allowed.
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True).strip():
        raise ValueError("Use a clean committed checkout for comparable observation")
    with tempfile.TemporaryDirectory(prefix="battlespace-visual-editor-") as temp:
        binary = (validate.install_engine(root, validate.host_target(), Path(temp))
                  if download else executable or shutil.which("godot"))
        if not binary:
            raise ValueError("Supply the pinned Godot or --download-godot")
        engine_version = validate.run([binary, "--version"], root, timeout=30)
        if version not in engine_version.splitlines():
            raise ValueError("Godot version does not match the development pin")
        desktop.no_engine_errors(validate.run([binary, "--headless", "--path", "game",
                                               "--editor", "--import", "--quit"], root))
        output.mkdir(parents=True, exist_ok=False)
        logfile = output / "observation.log"
        try:
            stdout = validate.run([binary, "--path", "game", "--windowed",
                                   "--resolution", "960x540", "--audio-driver", "Dummy",
                                   "--log-file", str(logfile), "--script",
                                   "res://fixtures/reference_room/observe_visuals.gd",
                                   "--", str(output)], root, timeout=180)
        finally:
            if logfile.is_file():
                print(logfile.read_text(encoding="utf-8", errors="replace"), flush=True)
        log = stdout + "\n" + logfile.read_text(encoding="utf-8", errors="replace")
        report = verify_observation(output, log, commit, version)
        report.update({"godot_version": version, "observation_log_sha256": desktop.digest_file(logfile)})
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
