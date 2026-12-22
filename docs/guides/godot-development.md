# Godot development and desktop export

The [Godot project](<../../game/project.godot>) is the minimal desktop
application foundation. Its checked-in main scene is an original neutral room
with primitive meshes, lighting, camera, and startup witness. It needs no
Blender input, local research artifact, native extension, or platform service.
It is not an authoritative world or a production visual prototype.

## Toolchain

- Use the stock, non-.NET Godot **4.8 stable**, x86_64, for Linux and Windows.
  The exact version string, official archive names, SHA-256 digests, executable
  names, and matching export-template archive are pinned in
  [game/toolchain.json](<../../game/toolchain.json>). Acquire them from the
  [official release](https://github.com/godotengine/godot-builds/releases/tag/4.8-stable)
  and verify the selected archive SHA-256 against that record before extraction.
  Keep both Windows ZIP executables together; the console wrapper is the CLI
  entry point. Linux can use `sha256sum`, Windows `Get-FileHash -Algorithm SHA256`.
- Compare the chosen executable's `--version` output with `godot_version` in
  the pin, not just the major/minor version. The stock Compatibility renderer
  (`gl_compatibility`) is selected for broad desktop support and a minimal
  primitive scene that does not need advanced rendering features. See the
  [renderer overview](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html).
  This choice is not a full renderer or product performance qualification.
- No extra package manager, .NET runtime, C++ toolchain, plug-in, external
  assets or platform SDK is required for the checked-in scene. A later work
  item must justify and verify any added dependency.
- If a project export is needed, acquire the exact matching standard template
  archive from the same release, verify its digest and install it using the
  editor's **Editor > Manage Export Templates** dialog. Refer to the
  [official export instructions](https://docs.godotengine.org/en/stable/tutorials/export/exporting_projects.html).
  The editor, templates, caches and generated exports are not tracked here.

## Run from a source checkout

Run these from the repository root using the pinned executable named `godot`
(or use its absolute path instead). For desktop editing, open the project in
Godot and run the main scene:

```sh
godot --path game --editor
godot --path game
```

For a source-only launch check without a display server:

```sh
godot --headless --path game --editor --import --quit
godot --headless --path game --quit-after 3
```

Both commands must exit successfully with no engine/script errors. The second
command must emit `BATTLESPACE_FOUNDATION_READY` when the actual main scene's
`_ready()` runs. The equivalent commands on Windows use the console executable
specified in the toolchain record. Headless startup demonstrates scene loading,
not pixel rendering, interactive window behavior or target native export.

The [foundation scene](<../../game/scenes/foundation_room.tscn>) is the small
launch handoff for visual reference work; its meshes are primitive Godot
resources, and it is intentionally not a full art-validation fixture. Existing
[repository checks](<../../tools/README.md>) are maintained separately.

## Run the local courtyard viewer

The [courtyard scene](<../../game/scenes/showcase_courtyard.tscn>) is a small
fictional exhibition of four generic props. It is an independent presentation
sample, not a replacement for the main scene or the reference-room slices.
Run it explicitly from the repository root:

```sh
godot --path game res://scenes/showcase_courtyard.tscn
```

- Left-click a prop to select it; the selected name and a ground cue identify
  the local selection. Click empty space, use **Clear selection**, or press
  **Esc** to clear it.
- Right-drag horizontally to rotate the fixed-elevation oblique camera
  (yaw −35° to 65°). Scroll to zoom the orthographic view (size 6.5 to 12.5).
  **R** restores the starting view (yaw 28°, size 9).
- Use **Switch bench to teal** / **Switch bench to wood** to alternate the
  seat and back finish of the same bench. Its name, location, picking shape
  and selection remain unchanged.
- The decorative sculpture starts a four-second repeating sway of its visible
  form. Use **Pause sculpture** / **Play sculpture** to hold or resume that
  pose; the sculpture root and picking shape remain stationary. **R** resets
  only the camera.
- The scene contains original, project-owned primitive meshes, materials and
  layout in its checked-in source. The teal finish and `sway` animation are
  authored directly in `showcase_courtyard.tscn` (the tracked scene is both
  their editable source and runtime input). They follow the project's accepted
  CC0 visual-asset scope; GDScript is Apache-2.0. No external art, separate
  generated output, additional asset descriptor or platform resource is
  consumed. The M0 lamp and texture inputs remain unchanged.

For the independent headless behavior check, first import the project with the
pinned Godot as above, then run:

```sh
godot --headless --path game --script res://tests/showcase_courtyard_check.gd
```

Require a successful exit without engine/script errors and both
`BATTLESPACE_SHOWCASE_COURTYARD_READY` and
`BATTLESPACE_SHOWCASE_COURTYARD_CHECK_PASSED`. The check loads the actual
viewer scene, dispatches programmatic viewport events, checks camera bounds
and reset, and observes local prop picking, selection feedback and clearing.
It operates the same finish and playback buttons, checks both applied bench
materials, preserves selection and picking identity across the finish change,
checks two distinct sculpture poses, pause/resume and looping, and verifies
that the sculpture root and picking shape do not move. This is a programmatic
behavior check, not observation of physical pointer use, graphical pixels or
representative hardware performance. The [development and validation guide](<development-validation.md>)
describes how it participates in CI.

The prop layout is local, non-authoritative presentation content. The camera,
selection, finish and playback controls only change the local view, its
feedback or visual representation; they do not operate a world, establish an
external consumption contract, verify platform integration or implement
gameplay.

## Desktop exports

The tracked [export presets](<../../game/export_presets.cfg>) select Linux and
Windows desktop x86_64 release builds, with project data embedded in the
executable. Create the output directories first. On Linux:

```sh
mkdir -p tmp/exports/linux tmp/exports/windows
godot --headless --path game --export-release "Linux Desktop" "$PWD/tmp/exports/linux/battlespace.x86_64"
godot --headless --path game --export-release "Windows Desktop" "$PWD/tmp/exports/windows/battlespace.exe"
./tmp/exports/linux/battlespace.x86_64 --headless --quit-after 3
./tmp/exports/linux/battlespace.x86_64
```

On Windows with the pinned console executable available as `$Godot`:

```powershell
New-Item -Force -ItemType Directory tmp/exports/windows | Out-Null
& $Godot --headless --path game --export-release 'Windows Desktop' (Join-Path (Get-Location) 'tmp/exports/windows/battlespace.exe')
```

Launch the exported executable on each actual target. On Windows, run
`tmp/exports/windows/battlespace.exe` from a desktop session; on Linux, use the
second launch command above. Observe the neutral room and normal exit. Record
headless export startup and graphical startup separately, including platform
and display/renderer conditions. A cross-export is not evidence of native
Windows launch. Treat missing
export templates, incompatible graphics environments, or any failed export as
an explicit qualification gap; do not substitute a PCK pack, the editor binary,
or a differently versioned template and call the target export successful.
The presets are checked in; their target build/launch qualifications require
actual receipts in the owning issue or pull request.

## On-demand native qualification

The [native qualification workflow](<../../.github/workflows/desktop-qualification.yml>)
is dispatched explicitly for a reviewed revision, not on every pull request.
Each native Windows/Linux runner independently obtains the exact official engine
and standard template archive; the archive is large (about 1.35 GB at 4.8).
With Python 3.12 and Git, run the equivalent local command on each native host
from a clean committed repository checkout:

```text
python -B -X utf8 tools/maintenance/qualify_desktop.py
python -B -X utf8 tools/maintenance/qualify_desktop.py --templates PATH_TO_OFFICIAL_TPZ
```

The script checks that the checkout root has a clean committed Git state
before acquiring tools. It records the exact source commit and tree and
rechecks both and cleanliness before reporting export success (and again
before the combined graphical receipt, if requested). Dirty, uncommitted or
changed source states cannot qualify a commit. Use a fresh checkout with no
unreviewed ignored project inputs; Git status intentionally permits ignored
local outputs and normal import caches. Keep any graphical output directory
outside the checkout or under ignored `tmp/`. The receipt is a review witness,
not a claim of bit-identical reproducibility or a hermetic build.

The script uses isolated editor data, verifies archive digest and matching
template version/members, imports the project, exports the native release
preset, then runs the exported executable from its isolated directory with
an explicit headless log and timeout. An existing template archive can avoid
repeated large downloads; it must still pass digest verification. The workflow
retains command output, source commit/tree and clean state, target platform,
version, archive and executable hashes, native startup marker and exit evidence
in the job log. Generated binaries and the downloaded editor/templates are
not uploaded. The native
headless check does not observe a graphical window or certify rendering; record
that separately using the desktop launch instructions above.

For opt-in graphical receipts on a host with a usable display, use:

```text
python -B -X utf8 tools/maintenance/qualify_desktop.py --graphics-output PATH_TO_NEW_DIRECTORY
```

This runs the native exported application in windowed mode and independently
captures the source reference fixture slices with the same pinned editor.
It requires actual non-headless display/renderer metadata, a successful
startup and capture witness and a non-uniform viewport PNG, and records the
frame/log hashes. The manually dispatched workflow's graphics input selects
this path; the Linux hosted runner uses a virtual X11/software-renderer
display and the Windows hosted runner requires a usable graphical backend.
Failures are reported, not substituted with headless or skipped successes.
Only original screenshot and diagnostic log receipts are uploaded, not
binary exports or engine templates. These are frame-capture receipts and
must be visually reviewed; normal interactive desktop observations and
representative performance measurements remain separate.

## Source fixture observation (without native exports)

For graphical comparison and bounded frame-time measurement on a qualified
desktop, see the [reference-room observation instructions](<../../game/fixtures/reference_room/README.md#reproducible-graphical-observation-and-baseline>).
The existing workflow's `observation` input selects this source-only path
instead of the native export job. It downloads only the pinned editor and
retains small graphical/measurement receipts. It does not rerun native
export qualification or the normal PR matrix.

## Source and rights

Project settings and the startup script are original project software under
[Apache-2.0](<../../LICENSE>). The purpose-made neutral primitive scene is a
public test asset under the
[accepted licensing scope](<../decisions/product-engineering-baseline.md#licensing-and-asset-scope>)
(CC0 1.0 to the extent of project-owned rights). There is no imported third-party
art or local research data. Godot is a separately acquired MIT-licensed engine;
its bundled third-party components retain their own terms. Before distributing
an exported game include applicable engine license text and notices per the
[Godot licensing guidance](https://docs.godotengine.org/en/stable/about/complying_with_licenses.html)
and the actual export inputs. No exported executable is published by this
foundation source change.
