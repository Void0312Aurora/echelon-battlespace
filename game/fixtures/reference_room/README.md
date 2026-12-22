# Reference-room visual fixture

This is a bounded M0-D fixture, not a finished visual prototype. It instantiates the original
[foundation room](<../../scenes/foundation_room.tscn>) and one original low-poly
[lamp model](<lamp.glb>), intended to establish Blender-to-Godot interchange
with no external asset dependencies. The maintained
[editable source and terms](<../../../assets/source/reference_room/README.md>)
describe the production input. The GLB import sidecar is source configuration;
Godot's generated cache is ignored.

With the pinned stock Godot version and
[development setup](<../../../docs/guides/godot-development.md>), run:

```sh
godot --headless --path game --editor --import --quit
godot --headless --path game --quit-after 3 res://fixtures/reference_room/import_slice.tscn
godot --path game res://fixtures/reference_room/import_slice.tscn
```

The second invocation must exit 0, emit
`BATTLESPACE_REFERENCE_IMPORT_READY`, and report no engine or script errors.
The import slice verifies each of the three named parts has a mesh surface and
a material. This is an import/load check, not a judgement of orientation,
surface appearance, animation, interaction, graphics or performance.
Use the third command in a real graphics session for visual inspection.

## Independently runnable slices

All slices reuse the first room and lamp. Import the project once, then run
each scene with the documented pinned engine. For a headless check, append
`--quit-after 3` and use `--headless`. For ordinary graphical inspection,
omit both flags and operate the visible scene.

| Scene (under this directory) | Headless witness | Graphical observation |
| --- | --- | --- |
| [import_slice.tscn](<import_slice.tscn>) | Three named mesh parts with materials; `BATTLESPACE_REFERENCE_IMPORT_READY`. | Inspect size, orientation, and colors. |
| [material_slice.tscn](<material_slice.tscn>) | Two parameterized overrides share [the stylized shader](<stylized_surface.gdshader>) and the imported [texture](<surface_pattern.png>); `BATTLESPACE_REFERENCE_MATERIAL_READY`. | Inspect the original low-poly shape, lighting bands, and material contrast. |
| [animation_slice.tscn](<animation_slice.tscn>) | An actual AnimationPlayer clip drives the shade to both signed tilt poses; `BATTLESPACE_REFERENCE_ANIMATION_READY`. | Observe the looping tilt and its transitions. |
| [inspection_slice.tscn](<inspection_slice.tscn>) | Button signals change the room viewpoint and selected prop label, then restore the initial state; `BATTLESPACE_REFERENCE_INSPECTION_READY`. | Click the visible buttons and check both viewpoints and labels. |

For example:

```sh
godot --headless --path game --quit-after 3 res://fixtures/reference_room/material_slice.tscn
godot --path game res://fixtures/reference_room/inspection_slice.tscn
```

The automated runner requires each scene's own witness and rejects errors.
This verifies resource binding and local scene behavior; headless rendering
does not demonstrate the shader's pixel appearance, visual animation quality,
or actual mouse interaction. The model and original texture/material assets are CC0;
the authored shader and scripts are Apache-2.0. Representative graphical
performance measurement remains pending.

## Graphical frame receipts

On an actual desktop display, the same scene can produce a bounded PNG
frame receipt and exit normally:

```sh
godot --path game --windowed --resolution 960x540 res://fixtures/reference_room/material_slice.tscn -- --capture-frame /absolute/path/material.png
```

The opt-in capture rejects a headless backend and uniform/empty frames. It
records the display backend, renderer, adapter and image dimensions.
The [native qualification guide](<../../../docs/guides/godot-development.md>)
describes the combined on-demand receipt. Inspect actual pixels and interact
with the normal graphical scene before visual acceptance. A captured still
does not demonstrate smooth animation or real pointer interaction, and a
virtual software-rendered display does not establish representative performance.

## Reproducible graphical observation and baseline

In a supported local graphical desktop session, from a clean committed
checkout with the pinned editor, run:

```sh
python -B -X utf8 tools/maintenance/observe_reference_room.py --output tmp/reference-observation
```

Choose a fresh output directory per run. The bounded source-only invocation
imports once and loads the four scenes separately. It captures the original
and stylized lamp under the same room/light/camera settings; captures both
signed poses while the animation naturally advances and verifies a wrap;
then uses scripted mouse events routed through the Godot UI to change
viewpoint and selected prop and captures the two visible states. The neutral
selection disc is only a local visual cue. Actual physical mouse and smoothness
observations remain manual, using the normal scene invocation above.

The material scene records 120 frame-to-frame intervals after 60 drawn warmup
frames, with an uncapped engine frame limit, requested disabled VSync and
actual returned VSync mode. The raw JSON includes intervals, Godot engine
process-time monitor samples, static memory, draw calls, rendered primitives,
reported video memory, CPU/adapter, renderer, viewport and OS. Frame-time
summary uses median, nearest-rank p95, and extrema. Engine process time is not
CPU utilization; zero/unavailable video memory telemetry is not proof of
zero GPU use. Frame intervals include scheduling/presentation effects and
are not isolated GPU timing. Repeat on a representative qualified target
desktop to establish a baseline; do not infer large-scene performance or
arbitrary FPS thresholds from the tiny sample.

Use the `observation` input of the existing
[on-demand desktop qualification workflow](<../../../.github/workflows/desktop-qualification.yml>)
for hosted software-backed graphical runs without downloading export templates.
The runner saves six PNGs, raw JSON, hash/statistics summary, and the execution
log. Human pixel comparison remains required. Hosted software-backed results
qualify the observation procedure, not representative hardware performance.

Visual comparison intent: unobscured low-poly lamp/profile and floor contact,
broad restrained texture bands, distinct muted teal/warm coloration, stable
lighting response, visible signed shade motion and clear selection cue. Compare
the paired import/material frames and inspect the two camera states. This is
a local feasibility target, not a production style freeze.

## Optional shared-resource preflight

From the repository root, with a trusted local Echelon-Forge checkout containing
the `ef.presentation-resource.v1` verifier:

```sh
python tools/art/verify_reference_room_resource.py --ef-root PATH/TO/ECHELON-FORGE
python tools/art/verify_reference_room_resource.py --ef-root PATH/TO/ECHELON-FORGE --resource surface-pattern
```

The first command selects [the lamp descriptor](<lamp.presentation-resource.json>)
and lamp GLB, preserving the default. The second explicitly selects the
[surface pattern descriptor](<surface_pattern.presentation-resource.json>) and the
original [PNG](<surface_pattern.png>) consumed by `material_slice.gd`.
The product-owned `png-rgb8.v1` compatibility label means the declared RGB
8-bit PNG input profile; it is not an official PNG standard version or a claim
that EF decoded the file. The content pin refers to the original PNG bytes,
not the Godot import cache, shader, or material instance.

The tool invokes the EF verification module with the current Python interpreter
in the selected checkout. It independently specifies the expected declaration
key, owner, media type and format version. EF owns descriptor validation and
exact raw-byte verification; the wrapper passes through its JSON receipt or
failure diagnostics and exit status. No dependency is installed, asset fetched,
descriptor path discovered, or image/model imported. Only the two named
selections are accepted; no arbitrary asset or descriptor paths are supported.

This is an opt-in, static metadata/content check, not a new default M0 validation
step. The original Godot import/load acceptance above remains separate. A
successful receipt does not establish renderer compatibility, visual quality,
source availability, licensing clearance or general platform integration.
Each descriptor's source reference and license are metadata, not a URL to fetch
or an independent rights determination. Changes to either asset require an
explicitly reviewed descriptor revision; there is no automatic replacement.
