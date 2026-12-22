"""Select and run the affected Battlespace source and headless engine checks."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[2]
LANES = ("documents", "source", "engine", "visual_assets")
# These are maintained document and source-only paths, not a general rule
# that Markdown, Python, or JSON cannot affect the runtime.
DOCUMENT_PATHS = {
    "AGENTS.md", "CONTRIBUTING.md", "README.md", "artifacts/README.md",
    "assets/source/reference_room/README.md", "game/fixtures/reference_room/README.md",
    "tools/README.md", "tools/art/README.md",
}
SOURCE_ONLY_PATHS = {
    "game/fixtures/reference_room/lamp.presentation-resource.json",
    "game/fixtures/reference_room/surface_pattern.presentation-resource.json",
    "tools/art/verify_reference_room_resource.py", "tests/test_reference_room_resource_tool.py",
    "tools/art/prepare_replay.py", "tools/art/verify_artifacts.py", "tests/test_art_tools.py",
    "tools/maintenance/check_links.py", "tests/test_document_links.py",
    # Manual qualification has its own evidence; headless PR smoke is not a
    # substitute for exercising an affected graphical/export workflow.
    "tools/maintenance/qualify_desktop.py", "tests/test_desktop_qualification.py",
    "tools/maintenance/observe_reference_room.py", "tests/test_reference_observation.py",
    ".github/workflows/desktop-qualification.yml",
}
ENGINE_INPUT_SUFFIXES = {
    ".glb", ".gltf", ".blend", ".png", ".jpg", ".webp", ".svg", ".wav", ".ogg",
    ".tscn", ".tres", ".res", ".gdshader", ".gd", ".uid", ".import", ".cfg", ".godot",
}
MARKER = "BATTLESPACE_FOUNDATION_READY"
# The local viewer has its own behavior check, independent of the M0 slices.
VIEWER_SCENE = "game/scenes/showcase_courtyard.tscn"
VIEWER_CHECK = "game/tests/showcase_courtyard_check.gd"
VIEWER_MARKERS = (
    "BATTLESPACE_SHOWCASE_COURTYARD_READY",
    "BATTLESPACE_SHOWCASE_COURTYARD_CHECK_PASSED",
)
REFERENCE_SCENE = "game/fixtures/reference_room/import_slice.tscn"
REFERENCE_MARKER = "BATTLESPACE_REFERENCE_IMPORT_READY"
# Real, independently runnable reference scenes; not a generic fixture framework.
REFERENCE_SLICES = (
    (REFERENCE_SCENE, REFERENCE_MARKER),
    ("game/fixtures/reference_room/material_slice.tscn", "BATTLESPACE_REFERENCE_MATERIAL_READY"),
    ("game/fixtures/reference_room/animation_slice.tscn", "BATTLESPACE_REFERENCE_ANIMATION_READY"),
    ("game/fixtures/reference_room/inspection_slice.tscn", "BATTLESPACE_REFERENCE_INSPECTION_READY"),
)
ANSI_CSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def changed_paths(base, root=ROOT):
    """Compare the committed tree with its merge-base, including deletions and renames."""
    result = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", base + "^{commit}"],
        cwd=root, text=True,
    )
    common = subprocess.check_output(["git", "merge-base", result.strip(), "HEAD"],
                                     cwd=root, text=True).strip()
    raw = subprocess.check_output(
        ["git", "diff", "--no-renames", "--name-only", "-z", common, "HEAD", "--"],
        cwd=root,
    )
    return [os.fsdecode(path) for path in raw.split(b"\0") if path]


def select(paths):
    """No paths means full validation; an empty list means no committed changes."""
    full = paths is None
    paths = paths or []
    # Source-link targets may disappear when any kind of path changes.
    docs = full or bool(paths)
    source = engine = full
    for path in paths:
        if path in DOCUMENT_PATHS or (
            path.startswith(("docs/", ".github/")) and Path(path).suffix.lower() == ".md"
        ):
            continue
        if path in SOURCE_ONLY_PATHS:
            source = True
            continue
        # Recognized game inputs must run the actual engine. A generated
        # surface texture also has a source-side consistency test.
        if path == "game/fixtures/reference_room/surface_pattern.png":
            source = engine = True
        elif path.startswith("game/") and (
            path == "game/toolchain.json" or Path(path).suffix.lower() in ENGINE_INPUT_SUFFIXES
        ):
            engine = True
        else:
            # New inputs, editable generators, the router, quality workflow
            # and unclassified tests may affect more than their own directory.
            # Do not claim non-applicability without a known boundary.
            source = engine = True
    engine_status = "required" if engine else "not-applicable"
    return {
        "documents": ("required" if docs else "not-applicable",
                      "Source Markdown path targets (including removed paths)."),
        "source": ("required" if source else "not-applicable",
                   "Bounded source-only unittest suite; no upstream or research inputs."),
        "engine": (engine_status,
                   "Pinned engine headless import, foundation startup and local viewer behavior; export/graphical checks are separate."
                   if engine_status == "required" else
                   "No affected engine inputs."),
        "visual_assets": (engine_status,
                          "Reference-room import, material binding, animation pose and inspection-control smoke; not graphics acceptance."
                          if engine_status == "required"
                          else "No affected asset/fixture inputs."),
    }


def run(command, root=ROOT, timeout=180):
    print("Running:", subprocess.list2cmdline([str(x) for x in command]), flush=True)
    try:
        completed = subprocess.run(command, cwd=root, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                   errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired as error:
        # TimeoutExpired.output can be bytes even when text=True.
        if error.output:
            output = (error.output.decode("utf-8", errors="replace")
                      if isinstance(error.output, bytes) else error.output)
            print(output, end="" if output.endswith("\n") else "\n", flush=True)
        raise
    print(completed.stdout, end="" if completed.stdout.endswith("\n") else "\n", flush=True)
    if completed.returncode:
        raise ValueError(f"Command exited with {completed.returncode}")
    return completed.stdout


def engine_pin(root, target):
    pin = json.loads((root / "game/toolchain.json").read_text(encoding="utf-8"))
    release, version = pin["release"], pin["godot_version"]
    if not isinstance(release, str) or not re.fullmatch(r"4\.\d+(?:\.\d+)?-stable", release):
        raise ValueError("Invalid stable Godot 4 release pin")
    if not isinstance(version, str) or not re.fullmatch(r"4\.\d+(?:\.\d+)?\.stable\.official\.[0-9a-f]{9,40}", version):
        raise ValueError("Invalid official Godot version pin")
    if not version.startswith(release.removesuffix("-stable") + ".stable.official."):
        raise ValueError("Version and release disagree")
    binary = pin["binaries"][target]
    name, digest, executable = binary["asset"], binary["sha256"], binary["executable"]
    stem = "Godot_v" + release
    expected = {
        "linux-x86_64": (stem + "_linux.x86_64.zip", {stem + "_linux.x86_64"}),
        "windows-x86_64": (stem + "_win64.exe.zip",
                           {stem + "_win64.exe", stem + "_win64_console.exe"}),
    }[target]
    if name != expected[0] or executable not in expected[1] or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("Invalid official binary pin")
    return release, version, binary, expected[1]


def install_engine(root, target, destination):
    release, _, pin, allowed = engine_pin(root, target)
    archive = destination / pin["asset"]
    url = f"https://github.com/godotengine/godot-builds/releases/download/{release}/{pin['asset']}"
    digest = hashlib.sha256()
    with urllib.request.urlopen(url, timeout=120) as response, archive.open("wb") as output:
        while chunk := response.read(1024 * 1024):
            digest.update(chunk)
            output.write(chunk)
    if digest.hexdigest() != pin["sha256"]:
        raise ValueError("Official engine download digest mismatch")
    with zipfile.ZipFile(archive) as bundle:
        names = bundle.namelist()
        if not names or len(names) != len(set(names)) or set(names) != allowed:
            raise ValueError("Engine archive members differ from the expected release files")
        for name in names:
            # Only the exact expected flat member names may be written; no zip path extraction.
            with bundle.open(name) as source, (destination / name).open("wb") as output:
                shutil.copyfileobj(source, output)
    binary = destination / pin["executable"]
    binary.chmod(0o755)
    return str(binary)


def host_target():
    system = platform.system()
    machine = platform.machine().lower()
    if machine not in ("x86_64", "amd64") or system not in ("Linux", "Windows"):
        raise ValueError("Headless CI is qualified only for Linux/Windows x86_64")
    return system.lower() + "-x86_64"


def check_engine(root, executable=None, download=False, reference=False):
    if not (root / "game/project.godot").is_file():
        raise ValueError("Required engine project is absent")
    target = host_target()
    _, version, _, _ = engine_pin(root, target)
    with tempfile.TemporaryDirectory(prefix="battlespace-godot-") as temp:
        binary = install_engine(root, target, Path(temp)) if download else executable or shutil.which("godot")
        if not binary:
            raise ValueError("Install the pinned Godot or provide --godot / --download-godot")
        output = run([binary, "--version"], root, timeout=30)
        if version not in [line.strip() for line in output.splitlines()]:
            raise ValueError(f"Godot version output does not match {version}")
        base = [binary, "--headless", "--path", "game"]
        for flags in (["--editor", "--import", "--quit"], ["--quit-after", "3"]):
            output = run(base + flags, root)
            if re.search(r"(?mi)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR|Parse Error):", ANSI_CSI.sub("", output)):
                raise ValueError("Godot reported an engine or script error")
        if MARKER not in [line.strip() for line in output.splitlines()]:
            raise ValueError("Godot did not emit the foundation startup marker")
        for path in (VIEWER_SCENE, VIEWER_CHECK):
            if not (root / path).is_file():
                raise ValueError(f"Required local viewer input is absent: {path}")
        output = run(base + ["--script", "res://" + VIEWER_CHECK.removeprefix("game/")], root)
        if re.search(r"(?mi)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR|Parse Error):", ANSI_CSI.sub("", output)):
            raise ValueError("Godot reported a local viewer error")
        if any(marker not in [line.strip() for line in output.splitlines()] for marker in VIEWER_MARKERS):
            raise ValueError("Local viewer did not emit its startup and behavior check markers")
        if reference:
            try:
                for scene, marker in REFERENCE_SLICES:
                    if not (root / scene).is_file():
                        raise ValueError(f"Required reference fixture scene is absent: {scene}")
                    output = run(base + ["--quit-after", "3", "res://" + scene.removeprefix("game/")], root)
                    if re.search(r"(?mi)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR|Parse Error):", ANSI_CSI.sub("", output)):
                        raise ValueError(f"Godot reported a reference fixture error: {scene}")
                    if marker not in [line.strip() for line in output.splitlines()]:
                        raise ValueError(f"Reference fixture did not emit its own marker: {scene}")
                return "passed", "All reference slice markers (import, material, animation, inspection); no engine/script errors."
            except (OSError, ValueError, subprocess.TimeoutExpired) as error:
                print(f"visual_assets: {error}", file=sys.stderr, flush=True)
                return "failed", "Reference slice failed; see command output."
    return None


def execute(plan, scope, root, executable=None, download=False):
    outcome = {}
    fixture_result = None
    for lane in LANES:
        status, detail = plan[lane]
        if lane == "visual_assets" and status == "required":
            if scope in ("all", "engine") and fixture_result is not None:
                status, evidence = fixture_result
                detail += " " + evidence
            else:
                status = "pending"
                detail += " Requires the successful engine invocation; not executed here."
            outcome[lane] = {"status": status, "detail": detail}
            continue
        if status == "required" and scope not in ("all", "engine" if lane == "engine" else "source"):
            status = "pending"
            detail += (" Requires the separate engine job; not executed here." if lane == "engine"
                       else " Outside this invocation.")
        elif status == "required":
            try:
                if lane == "documents":
                    run([sys.executable, "-B", "-X", "utf8", "tools/maintenance/check_links.py"], root)
                elif lane == "source":
                    run([sys.executable, "-B", "-X", "utf8", "-m", "unittest",
                         "discover", "-s", "tests", "-v"], root)
                    if importlib.util.find_spec("PIL") is None:
                        detail += " Optional PNG integration has no Pillow (reported skip)."
                elif lane == "engine":
                    fixture_result = check_engine(root, executable, download,
                                                  reference=plan["visual_assets"][0] == "required")
                status = "passed"
            except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired, zipfile.BadZipFile) as error:
                status = "failed"
                detail += " See command output for the failure."
                print(f"{lane}: {error}", file=sys.stderr, flush=True)
        outcome[lane] = {"status": status, "detail": detail}
    return outcome


def ci_gate(source_result, engine_scope, linux_result, windows_result):
    """Require the source job and the exact result of each applicable engine job."""
    if source_result != "success":
        raise ValueError(f"Source job must succeed, got {source_result!r}")
    if engine_scope == "required":
        expected = "success"
    elif engine_scope == "not-applicable":
        expected = "skipped"
    else:
        raise ValueError(f"Missing or unexpected engine scope: {engine_scope!r}")
    for platform_name, result in (("Linux", linux_result), ("Windows", windows_result)):
        if result != expected:
            raise ValueError(f"{platform_name} engine job must be {expected} for {engine_scope} scope, got {result!r}")
    return ("Required source and both engine jobs succeeded." if engine_scope == "required"
            else "Source job succeeded; both engine jobs not applicable (skipped, not passed).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ci-gate", nargs=4, metavar=("SOURCE", "ENGINE_SCOPE", "LINUX", "WINDOWS"),
                        help="Evaluate the separate CI job conclusions instead of running checks")
    parser.add_argument("--base", help="Committed comparison base; omit to validate the full tree")
    parser.add_argument("--scope", choices=("all", "source", "engine"), default="all")
    parser.add_argument("--plan-only", action="store_true", help="Print routing without executing")
    parser.add_argument("--godot", help="Explicit locally installed executable")
    parser.add_argument("--download-godot", action="store_true",
                        help="Acquire exact verified official engine for this host; no export templates")
    parser.add_argument("--github-output", type=Path)
    parser.add_argument("--summary", type=Path)
    args = parser.parse_args()
    if args.godot and args.download_godot:
        parser.error("--godot and --download-godot are mutually exclusive")
    try:
        if args.ci_gate is not None:
            print(ci_gate(*args.ci_gate), flush=True)
            return 0
        paths = changed_paths(args.base) if args.base else None
        plan = select(paths)
        outcome = ({lane: {"status": status, "detail": detail}
                    for lane, (status, detail) in plan.items()} if args.plan_only
                   else execute(plan, args.scope, ROOT, args.godot, args.download_godot))
        print(json.dumps({"comparison": "full" if paths is None else "committed merge-base diff",
                          "changed_paths": None if paths is None else len(paths),
                          "lanes": outcome}, indent=2))
        if args.github_output:
            with args.github_output.open("a", encoding="utf-8") as output:
                output.write("engine=" + plan["engine"][0] + "\n")
        if args.summary:
            commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
            tree = subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"], cwd=ROOT, text=True).strip()
            with args.summary.open("a", encoding="utf-8") as summary:
                summary.write(f"Checkout: `{commit}`; tree: `{tree}`.\n\n")
                if args.base:
                    base = subprocess.check_output(["git", "rev-parse", "--verify", "--end-of-options",
                                                    args.base + "^{commit}"], cwd=ROOT, text=True).strip()
                    common = subprocess.check_output(["git", "merge-base", base, "HEAD"],
                                                     cwd=ROOT, text=True).strip()
                    summary.write(f"Comparison revision: `{base}`; merge base: `{common}`.\n\n")
                summary.write("### Validation scope\n\n| Lane | Status | Coverage |\n|---|---|---|\n")
                for lane, row in outcome.items():
                    summary.write(f"| {lane} | {row['status']} | {row['detail']} |\n")
                summary.write("\nPending and not-applicable lanes are not passed checks.\n")
        return 1 if any(row["status"] == "failed" for row in outcome.values()) else 0
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
