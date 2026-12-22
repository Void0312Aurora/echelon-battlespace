# Development and validation

This guide owns how contributors run the initial product validation workflow. See
the [engineering decisions](<../decisions/product-engineering-baseline.md>) for
licensing scope and phase limits, and the [maintenance rules](<../../CONTRIBUTING.md>)
for publication and validation policy.

## Local checks

Install Python 3.12 and Git. Run at repository root:

```text
python -B -X utf8 tools/maintenance/validate.py
python -B -X utf8 tools/maintenance/validate.py --base origin/main --plan-only
python -B -X utf8 tools/maintenance/validate.py --base origin/main
```

No base means full available validation. `--base` compares **committed HEAD**
against its merge base with the supplied revision; it does not inspect
uncommitted changes. Use the full command before committing. It includes
deleted/renamed source paths (treated as deletion and addition). The same router
is used in the PR workflow. It reports the lane and scope before interpreting
pass, failure, pending or not applicable.

| Lane | Selection and evidence |
| --- | --- |
| Documents | Any changed path (a removed reference target can break links); maintained Markdown path check. |
| Source | Non-document changes outside engine or production asset trees, editable Python asset generators, and the checked-in generated reference texture; maintained bounded source-only unit tests, including routing and source/output consistency contracts. No historical local research or upstream suites. |
| Engine | Game project/configuration, relevant assets/fixtures or CI/router changes; actual pinned Godot headless import and foundation startup, once the project exists. |
| Visual assets | Game project, asset/fixture and validation workflow changes run the reference-room slice smoke with the same pinned engine; a missing canonical fixture in the established project fails the check; no graphical or performance acceptance. |

The initial source suite uses stdlib fixtures. Optional PNG integration tests
report a skip when Pillow is not installed; that invocation does not qualify
full image integration. The source check does not validate Markdown anchors,
remote links or technical claims. See [maintained tools](<../../tools/README.md>).

When the project exists, use the actual pinned Godot executable (local PATH or
`--godot PATH`), or opt into `--download-godot` for the official binary, verified
against the project's toolchain file. The default command does not download
anything. If an affected engine/project check cannot run, it fails rather than
silently passing. While the first engine project is still absent, a
workflow-only change records the lane as pending. Source-only checks can be run
with `--scope source` and engine-only checks with `--scope engine`; each reports
required checks outside its invocation separately.

## PR checks and receipts

[Product validation](<../../.github/workflows/quality.yml>) runs for pull requests
and manual dispatches. It compares the PR base SHA with the checked-out merge
tree; manual runs select the full available set. Its source job always reports
scope. When required, independent Linux and Windows x86_64 runner jobs fetch
the exact official pinned stock engine, verify SHA-256, check the engine
version and require a successful headless import and startup marker without
engine/script errors. The workflow does not fetch full export templates.
Graphical rendering, desktop export/launch and visual quality and performance
remain separately qualified work. Do not treat a skipped job as
an engine pass, nor a successful headless test as a graphical or export pass.
Retain check logs, runner platform, relevant tool versions, failed command and
review disposition with the PR or issue. Retry only an affected, understood
failure; unrelated upstream suites are out of scope.

Use the local command with the same comparison base to investigate source
failures. For engine failures compare the pinned version, import output,
startup output and platform. Missing required prerequisites are failures;
pending reference-scene checks are not acceptance evidence. The current [reference fixture slices](<../../game/fixtures/reference_room/README.md>) check actual import and material binding, AnimationPlayer poses, local inspection signals and their individual startup markers; graphical observations and performance remain separate.

## Asset and dependency handling

- Keep editable project-owned asset sources and actual production assets
  distinct from reproducible build/import caches and research evidence. Only
  source/production inputs necessary to the intended checkout or use belong in
  the tracked project; generated output and retained art experiments stay in
  ignored locations.
- For each actual published asset keep minimal source identity (author or source
  URL/creation record as applicable), applicable terms, any retained notices,
  source version, and whether redistribution was reviewed alongside the asset
  or its containing package. Apply the accepted project scope; do not infer
  publication rights from possession, AI generation, or a format.
- For actual dependency additions record the tool/library version and
  distribution source, applicable license and notices with the consuming
  project or package. A source checkout contains neither a vendored Godot
  distribution nor legacy local research bundles.
- Inspect staged files and sizes before publishing. Do not commit secrets,
  import caches, generated exports or bulk research archives; do not use Git
  LFS or change publication scope without maintainer review. When an actual
  necessary asset exceeds ordinary repository limits, establish a reviewed
  storage/acquisition and rights plan first. Do not publish an arbitrary
  manifest entry or claim a complete asset catalog before actual assets exist.
