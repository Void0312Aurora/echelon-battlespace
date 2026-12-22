# Art Verification and Isolated Replay

These tools read existing local evidence or prepare a fresh workspace. They do
not download models, call image APIs, use SSH, start services, or run Blender.
The experiment tools require the relevant local artifact files, which Git deliberately excludes;
a source-only clone does not contain the experiment evidence or frozen scripts.
[Contribution rules](<../../CONTRIBUTING.md>) own documentation/publication policy;
[fixed-mesh capture guidance](<../../docs/art/fixed-mesh-multiview.md>) owns the
specialist workflow. Dependencies are existing Python with Pillow for image
verification; no environment installation is performed here.

For the tracked reference-room lamp and surface-pattern texture, see the separate optional
[shared-resource preflight](<../../game/fixtures/reference_room/README.md#optional-shared-resource-preflight>)
using a trusted local EF checkout. The wrapper needs only the Python standard
library and does not require Pillow or ignored experiment artifacts. Recording
an optional change-review receipt also requires Git to observe the exact local
checkout revision and dirty state; it does not acquire EF or verify an arbitrary
checkout's support status.

## Verify existing results

```powershell
python -B -X utf8 tools/art/verify_artifacts.py
```

The verifier uses the experiments' own output manifests to check fourteen
community RGBA views, twelve Comfy originals, saved mesh/camera audit consistency,
and the original community delivery ZIP. Names, cells, and experiment-relative
paths must be unique and agree across the two Comfy manifests. Missing local
evidence or a mismatch exits nonzero, including under Python optimization; no
input is downloaded or silently skipped. It does not execute a saved scene,
recalculate geometric scores, or certify production quality.

Source-document paths have a separate standard-library-only
[checker](<../maintenance/check_links.py>), described by the [tools entry point](<../README.md>).
They are not an art-evidence validation responsibility.

To save a local receipt, explicitly choose an ignored scratch path; stdout is the
default. A receipt path must be fresh and inside repository scratch:

```powershell
python -B -X utf8 tools/art/verify_artifacts.py --output tmp/art-verification.json
```

## Prepare a community-model replay

[Original scripts](<../../artifacts/community-tank-render-20261215/README.md>) retain
their recorded layout and bytes. Supply the original user ZIP explicitly; the
preparer verifies its known SHA256, both ZIP path sets, size bounds, and CRC before
restoring a new workspace. The model/texture source is not distributed here.

```powershell
python -B -X utf8 tools/art/prepare_replay.py `
  --asset-zip 'PATH/TO/m1a2-sep-v2.zip' `
  --workspace tmp/replays/community-check
```

This prints the working directory and script directory, not machine-specific
shell commands. **Preparation is not a render.** It also needs the retained
original scripts, metadata, and mother image in the ignored artifact tree;
the source ZIP alone is insufficient in a source-only clone.

If a replay is wanted, manually run sample → fourteen views → independent audit
→ result construction from the printed working directory. For example, in
PowerShell with an already installed compatible Blender selected explicitly:

```powershell
$blender = 'PATH/TO/blender.exe'
$experiment = 'tmp/community-tank-render-20261215'
& $blender --background --factory-startup --disable-autoexec --python-exit-code 2 --python "$experiment/render_views.py" -- --sample --pathtrace
& $blender --background --factory-startup --disable-autoexec --python-exit-code 2 --python "$experiment/render_views.py" -- --pathtrace
& $blender --background --factory-startup --disable-autoexec --python-exit-code 2 --python "$experiment/audit_final_scene.py"
python -B -X utf8 "$experiment/build_delivery.py"
```

No Blender discovery, installation, or execution is performed by the preparer.
Result construction additionally needs NumPy and Pillow.

An existing destination stops preparation. New results stay in scratch; they do
not overwrite frozen outputs. Recreating the source model still depends on a
SHA-matching external ZIP. Merely viewing/verifying the retained images does not.

## Historical measurement self-test

The [trial P3D procedure](<../../docs/art/pseudo-3d-quality-control.md>) owns review
requirements. Its retained strict-alpha helper can run contract checks without
loading or scoring an experiment image:

```powershell
python -B -X utf8 artifacts/hei-comfy-depth-ip-study-20261215/analysis/measure_outputs.py self-test
```

This additionally needs the existing NumPy/OpenCV/Pillow environment matching the
frozen helper contract. An identity/version mismatch is an investigation, not a
reason to replace a frozen hash. Historical Comfy/SEVA runners are execution
records, not maintained service-launch entry points.
