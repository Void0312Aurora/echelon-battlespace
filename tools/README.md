# Maintained Tools

Tools are grouped by operational responsibility, not by the task that introduced
them. Keep CLI I/O at its owning boundary and reuse existing semantic owners;
do not create a second runtime or a generic validation framework here. The
[maintenance rules](<../CONTRIBUTING.md#tool-design-and-maintenance>) govern changes.

- [Art](<art/README.md>): selected local experiment verification and isolated
  community-model replay preparation (using ignored local evidence), and the
  optional reference-room resource preflight.
- [Development and validation guide](<../docs/guides/development-validation.md>): change-impact routing, local and PR checks, scope and asset/dependency handling.
- [Validation entry point](<maintenance/validate.py>): run the affected maintained checks and report pending or inapplicable lanes.
- [Markdown path check](<maintenance/check_links.py>): standard-library-only
  source-document path validation. Local art payload links and machine paths are
  reported separately, so a source-only clone does not need research images.

Run the planned available validation from the repository root with
`python -B -X utf8 tools/maintenance/validate.py`. The lower-level source-only
commands remain independently available:

```powershell
python -B -X utf8 tools/maintenance/check_links.py
python -B -X utf8 -m unittest discover -s tests -v
```

The tests create small temporary fixtures without reading the local research
tree, calling network services, or starting Blender. PNG integration additionally
uses Pillow when available and is explicitly skipped otherwise; the input,
manifest, ZIP, CLI, and source-link contracts use only the standard library.

The link checker covers inline Markdown path targets, not anchors, HTTP URLs, or
technical correctness. It is not an architecture, naming, or prose-content gate.

For the courtyard's appearance and animation poses only, dispatch
[desktop qualification](<../.github/workflows/desktop-qualification.yml>) with
`courtyard: true` (the native-export and reference-room jobs are skipped), or run
on a graphical display with the pinned editor:

```powershell
python -B -X utf8 tools/maintenance/observe_courtyard.py --output <new ignored or external directory>
```

The tool records four original viewport PNGs, actual display/renderer information,
source commit/tree, and phase/material receipts. Its scripted controls and hidden
overlay isolate the visual changes; it does not qualify representative hardware,
performance, or physical interaction (#19).
