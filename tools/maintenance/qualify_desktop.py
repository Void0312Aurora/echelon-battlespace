"""Explicit native desktop export/launch; graphical frame receipts are opt-in."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import tempfile
import urllib.request
import zipfile
import zlib

if __package__:
    from . import validate
else:
    import validate

ROOT = validate.ROOT
TEMPLATES = {
    "linux-x86_64": ("linux_debug.x86_64", "linux_release.x86_64"),
    "windows-x86_64": (
        "windows_debug_x86_64.exe", "windows_release_x86_64.exe",
        "windows_debug_x86_64_console.exe", "windows_release_x86_64_console.exe",
    ),
}
PRESETS = {
    "linux-x86_64": ("Linux Desktop", "battlespace.x86_64"),
    "windows-x86_64": ("Windows Desktop", "battlespace.exe"),
}


def digest_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def template_pin(root, target):
    release, version, _, _ = validate.engine_pin(root, target)
    pin = json.loads((root / "game/toolchain.json").read_text(encoding="utf-8"))["export_templates"]
    expected = "Godot_v" + release + "_export_templates.tpz"
    if pin.get("asset") != expected or not re.fullmatch(r"[0-9a-f]{64}", pin.get("sha256", "")):
        raise ValueError("Invalid official template archive pin")
    return release, version, pin


def acquire_templates(destination, release, pin):
    path = destination / pin["asset"]
    url = f"https://github.com/godotengine/godot-builds/releases/download/{release}/{pin['asset']}"
    print(f"Downloading matching standard templates: {url}", flush=True)
    with urllib.request.urlopen(url, timeout=120) as response, path.open("wb") as output:
        shutil.copyfileobj(response, output, length=1024 * 1024)
    return path


def install_templates(archive, digest, template_version, target, editor_directory):
    if digest_file(archive) != digest:
        raise ValueError("Official template archive digest mismatch")
    destination = editor_directory / "editor_data" / "export_templates" / template_version
    selected = ["templates/version.txt", *("templates/" + name for name in TEMPLATES[target])]
    with zipfile.ZipFile(archive) as bundle:
        names = bundle.namelist()
        if any(names.count(name) != 1 for name in selected):
            raise ValueError("Required template members are missing or duplicated")
        version = bundle.read("templates/version.txt").decode("utf-8").strip()
        if version != template_version:
            raise ValueError(f"Template version differs from {template_version}")
        destination.mkdir(parents=True, exist_ok=False)
        for name in selected:
            # Extract only the fixed official target names, not arbitrary ZIP paths.
            with bundle.open(name) as source, (destination / Path(name).name).open("wb") as output:
                shutil.copyfileobj(source, output)
            if target == "linux-x86_64" and Path(name).name in TEMPLATES[target]:
                (destination / Path(name).name).chmod(0o755)
    return destination


def no_engine_errors(output):
    if re.search(r"(?mi)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR|Parse Error):", validate.ANSI_CSI.sub("", output)):
        raise ValueError("Godot reported an engine or script error")


GRAPHICS_MARKER = "BATTLESPACE_GRAPHICS_FRAME_CAPTURED"


def png_frame_dimensions(data):
    """Validate the bounded receipt's PNG chunk structure and CRCs, not pixel quality."""
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Missing valid PNG frame signature")
    offset = 8
    dimensions = None
    image_bytes = 0
    while offset < len(data):
        if len(data) - offset < 12:
            break
        length = struct.unpack_from(">I", data, offset)[0]
        end = offset + length + 12
        if end > len(data):
            break
        kind = data[offset + 4:offset + 8]
        payload = data[offset + 8:end - 4]
        if zlib.crc32(kind + payload) != struct.unpack_from(">I", data, end - 4)[0]:
            raise ValueError("PNG frame chunk CRC mismatch")
        if offset == 8:
            if kind != b"IHDR" or length != 13:
                raise ValueError("PNG frame must start with IHDR")
            dimensions = struct.unpack_from(">II", payload)
        elif kind == b"IHDR":
            raise ValueError("PNG frame has duplicate IHDR")
        if kind == b"IDAT":
            image_bytes += length
        if kind == b"IEND":
            if length == 0 and end == len(data) and image_bytes and dimensions:
                return dimensions
            break
        offset = end
    raise ValueError("Missing complete PNG frame chunk structure")


def verify_graphical_receipt(log, image, required_markers):
    no_engine_errors(log)
    lines = [line.strip() for line in log.splitlines()]
    for marker in (*required_markers, GRAPHICS_MARKER):
        if marker not in lines:
            raise ValueError(f"Missing graphical launch witness: {marker}")
    metadata = None
    for line in lines:
        if not line.startswith("{"):
            continue
        try:
            candidate = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(candidate, dict) and "display_backend" in candidate:
            metadata = candidate
    if not metadata or not isinstance(metadata.get("display_backend"), str) or metadata["display_backend"].lower() in ("", "headless"):
        raise ValueError("Missing non-headless display backend receipt")
    if metadata.get("renderer") != "gl_compatibility" or not metadata.get("adapter"):
        raise ValueError("Missing pinned renderer and adapter receipt")
    width, height = png_frame_dimensions(image.read_bytes())
    if width < 32 or height < 32 or (width, height) != (metadata.get("width"), metadata.get("height")):
        raise ValueError("PNG frame dimensions disagree with renderer receipt")
    return metadata


def capture_graphics(command, cwd, output, name, required_markers):
    image = output / (name + ".png")
    logfile = output / (name + ".log")
    if image.exists() or logfile.exists():
        raise ValueError("Refusing to overwrite a prior graphical receipt")
    try:
        stdout = validate.run(command + ["--windowed", "--resolution", "960x540",
                                        "--audio-driver", "Dummy", "--log-file", str(logfile),
                                        "--", "--capture-frame", str(image)], cwd, timeout=180)
    finally:
        if logfile.is_file():
            print(logfile.read_text(encoding="utf-8", errors="replace"), flush=True)
    log = logfile.read_text(encoding="utf-8", errors="replace")
    metadata = verify_graphical_receipt(stdout + "\n" + log, image, required_markers)
    receipt = {**metadata, "capture": image.name, "sha256": digest_file(image),
               "log": logfile.name, "log_sha256": digest_file(logfile)}
    print(json.dumps(receipt, indent=2), flush=True)
    return receipt


def clean_source(root):
    """Identify the committed native qualification inputs before certifying them."""
    def git(*args):
        try:
            return subprocess.run(["git", *args], cwd=root, check=True,
                                  capture_output=True, text=True, encoding="utf-8").stdout
        except (OSError, subprocess.CalledProcessError) as exc:
            raise ValueError("Native qualification requires a committed Git checkout") from exc

    if Path(git("rev-parse", "--show-toplevel").strip()).resolve() != root.resolve():
        raise ValueError("Native qualification requires the repository checkout root")
    source = {"source_commit": git("rev-parse", "--verify", "HEAD^{commit}").strip(),
              "source_tree": git("rev-parse", "--verify", "HEAD^{tree}").strip()}
    if git("status", "--porcelain=v1", "--untracked-files=all"):
        raise ValueError("Use a clean committed checkout for native qualification")
    return source


def require_unchanged_source(root, expected):
    if clean_source(root) != expected:
        raise ValueError("Source commit or tree changed during native qualification")


def qualify(root, archive=None, graphics_output=None):
    source = clean_source(root)
    target = validate.host_target()
    release, version, pin = template_pin(root, target)
    preset, filename = PRESETS[target]
    template_version = release.replace("-stable", ".stable")
    with tempfile.TemporaryDirectory(prefix="battlespace-native-") as temp:
        work = Path(temp)
        editor = work / "editor"
        editor.mkdir()
        executable = validate.install_engine(root, target, editor)
        # Portable editor data makes template lookup independent of existing user installations.
        (editor / "._sc_").touch()
        actual_archive = archive or acquire_templates(work, release, pin)
        installed = install_templates(actual_archive, pin["sha256"], template_version, target, editor)
        print(f"Verified template SHA-256: {pin['sha256']}; version: {template_version}; installed: {installed}", flush=True)
        output = validate.run([executable, "--version"], root, timeout=30)
        if version not in [line.strip() for line in output.splitlines()]:
            raise ValueError("Godot version mismatch")
        base = [executable, "--headless", "--path", str(root / "game")]
        no_engine_errors(validate.run(base + ["--editor", "--import", "--quit"], root))
        native = work / "export"
        native.mkdir()
        binary = native / filename
        no_engine_errors(validate.run(base + ["--export-release", preset, str(binary)], root, timeout=600))
        if not binary.is_file() or not binary.stat().st_size:
            raise ValueError("Native export did not generate the expected executable")
        logfile = native / "launch.log"
        # subprocess waits for the actual GUI executable on Windows too.
        # The explicit log is required even if the GUI build has no stdout.
        try:
            output = validate.run([str(binary), "--headless", "--quit-after", "3", "--log-file", str(logfile)],
                                  native, timeout=180)
        finally:
            # Preserve failure diagnostics before the temporary export directory disappears.
            if logfile.is_file():
                print(logfile.read_text(encoding="utf-8", errors="replace"), flush=True)
        log = logfile.read_text(encoding="utf-8", errors="replace")
        no_engine_errors(output + "\n" + log)
        if validate.MARKER not in [line.strip() for line in log.splitlines()]:
            raise ValueError("Exported executable did not emit the foundation startup marker")
        require_unchanged_source(root, source)
        result = {
            **source, "source_dirty": False,
            "target": target, "platform": platform.platform(), "godot_version": version,
            "template_sha256": pin["sha256"], "preset": preset,
            "binary": filename, "binary_bytes": binary.stat().st_size,
            "binary_sha256": digest_file(binary), "export_exit": 0, "native_headless_exit": 0,
            "startup_marker_in_native_log": True, "graphical_observation": "not executed",
        }
        print(json.dumps(result, indent=2), flush=True)
        if graphics_output is not None:
            graphics_output.mkdir(parents=True, exist_ok=False)
            # The exported native application is the foundation graphics witness.
            receipt = capture_graphics([str(binary)], native, graphics_output,
                                       "native-foundation", [validate.MARKER])
            result["graphical_observation"] = "frame captured; visual inspection still required"
            result["native_graphical_receipt"] = receipt
            # All other scenes are source-project captures with the exact same editor and display.
            result["source_fixture_graphical_receipts"] = [
                capture_graphics([executable, "--path", str(root / "game"),
                                  "res://" + scene.removeprefix("game/")],
                                 root, graphics_output, Path(scene).stem,
                                 [validate.MARKER, marker])
                for scene, marker in validate.REFERENCE_SLICES
            ]
            require_unchanged_source(root, source)
            print(json.dumps(result, indent=2), flush=True)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--templates", type=Path, help="Previously acquired official TPZ, verified against the pin")
    parser.add_argument("--graphics-output", type=Path,
                        help="Fresh directory for real desktop PNG/log receipts; requires a display")
    args = parser.parse_args()
    qualify(ROOT, args.templates.resolve() if args.templates else None,
            args.graphics_output.resolve() if args.graphics_output else None)


if __name__ == "__main__":
    main()
