"""Explicit native desktop export and headless launch qualification (not a graphics test)."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import re
import shutil
import tempfile
import urllib.request
import zipfile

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
    if re.search(r"(?mi)^\s*(?:SCRIPT ERROR|ERROR|Parse Error):", validate.ANSI_CSI.sub("", output)):
        raise ValueError("Godot reported an engine or script error")


def qualify(root, archive=None):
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
        result = {
            "target": target, "platform": platform.platform(), "godot_version": version,
            "template_sha256": pin["sha256"], "preset": preset,
            "binary": filename, "binary_bytes": binary.stat().st_size,
            "binary_sha256": digest_file(binary), "export_exit": 0, "native_headless_exit": 0,
            "startup_marker_in_native_log": True, "graphical_observation": "not executed",
        }
        print(json.dumps(result, indent=2), flush=True)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--templates", type=Path, help="Previously acquired official TPZ, verified against the pin")
    args = parser.parse_args()
    qualify(ROOT, args.templates.resolve() if args.templates else None)


if __name__ == "__main__":
    main()
