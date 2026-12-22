# Development and validation

This guide owns how contributors run the initial product validation workflow. See
the [engineering decisions](<../decisions/product-engineering-baseline.md>) for
licensing scope and phase limits, and the [review and acceptance rules](<../../CONTRIBUTING.md#review-and-acceptance>)
for review, receipt reuse, and acceptance policy.

## Local checks

Install Python 3.12 and Git. Run at repository root:

```text
python -B -X utf8 tools/maintenance/validate.py
python -B -X utf8 tools/maintenance/validate.py --base origin/main --plan-only
python -B -X utf8 tools/maintenance/validate.py --base origin/main
```

No base means full available validation. `--base` compares **committed HEAD**
against its merge base with the supplied revision; it does not inspect
uncommitted changes. Before committing, exercise the affected lower-level
checks or run the full command when their scope is uncertain; after committing,
use the same comparison as CI. Comparison includes deleted/renamed source paths
(treated as deletion and addition). The same router is used in the PR workflow.
It reports the lane and scope before interpreting pass, failure, pending or not
applicable. A plan-only invocation is not test evidence.

| Lane | Selection and evidence |
| --- | --- |
| Documents | Any changed path (a removed reference target can break links); maintained Markdown path check. |
| Source | Known source-only tools and tests, the two optional reference-room resource descriptors, editable asset generators, the checked-in generated reference texture, and unclassified non-document paths; maintained bounded source-only unit tests, including routing and source/output consistency contracts. No historical local research or upstream suites. |
| Engine | Recognized Godot project/configuration and runtime inputs, relevant assets/fixtures, quality workflow/router changes, and unclassified non-document paths; actual pinned Godot headless import, foundation startup and independent local viewer behavior check. |
| Visual assets | Required engine checks also run the four reference-room slice smokes with the same pinned engine; a missing canonical fixture in the established project fails the check; no graphical or performance acceptance. |

Routing uses the actual maintained inputs in the
[validation entry point](<../../tools/maintenance/validate.py>). Maintained
documentation and Markdown under `docs/` and `.github/` need only document
checks; other paths are not exempt by their suffix alone. Source-only exclusions
from engine validation are explicit: offline tools, the two named optional
resource descriptors and wrapper/test, and manual desktop qualification tools
and workflow. The two resource descriptors are static preflight inputs, not
Godot runtime inputs. Stand-in wrapper tests do not verify the actual descriptor
contract. For changes affecting manual qualification behavior, review must
identify the targeted graphical/export evidence required and whether it was
obtained; source-only tests are not a substitute.

Unknown non-document paths conservatively require source and engine checks.
Recognized Godot inputs require the engine checks; add source checks where there
is a real source/output or other source-side consumer. Deletions and renames
have the same impact rules as additions. Change routing with corresponding
tests when actual dependencies change; do not broaden a source-only exemption
to a whole new input class based on filename similarity alone.

The initial source suite uses stdlib fixtures. Optional PNG integration tests
report a skip when Pillow is not installed; that invocation does not qualify
full image integration. The source check does not validate Markdown anchors,
remote links or technical claims. See [maintained tools](<../../tools/README.md>).

When an engine check is required, use the actual pinned Godot executable (local PATH or
`--godot PATH`), or opt into `--download-godot` for the official binary, verified
against the project's toolchain file. The default command does not download
anything. If an affected engine/project check cannot run, it fails rather than
silently passing, including missing engine inputs after M0. Source-only checks
can be run with `--scope source` and engine-only checks with `--scope engine`; each reports
required checks outside its invocation separately.

## PR checks and receipts

[Product validation](<../../.github/workflows/quality.yml>) runs for pull requests
and manual dispatches. It compares the PR base SHA with the checked-out merge
tree; manual runs select the full available set. Its source job always reports
scope. When required, independent Linux and Windows x86_64 runner jobs fetch
the exact official pinned stock engine, verify SHA-256, check the engine
version and require a successful headless import, foundation startup marker
and separate viewer behavior markers without engine/script errors. The workflow does not fetch full export templates.
The stable **Product validation gate** job always evaluates the source job and
both separately identified platform jobs. A required engine scope needs both
platform successes; an explicitly not-applicable scope needs both to be skipped.
A failed or cancelled source/platform job, unexpected skip, or missing scope
does not pass the gate. Not-applicable engine checks are not engine successes.
The scope summaries record the actual checked-out commit, tree, and supplied
comparison revision and merge base when applicable. Verify both the required
and not-applicable routes in real hosted CI before making the gate a required
branch check. The gate summarizes engineering checks only, not independent
review, external contract, graphical or manual qualification, or issue/milestone
acceptance.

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

The [local courtyard viewer](<godot-development.md#run-the-local-courtyard-viewer>)
has its own engine-lane behavior check, distinct from the M0 visual-assets
lane. It instantiates the checked-in viewer and requires both its startup and
behavior markers with no engine/script errors. The headless test exercises
programmatic viewport pointer and key events, bounded camera rotation/zoom,
reset, local picking and the displayed selection/clear state. It also operates
both presentation buttons, verifies the two distinct bench material bindings
without changing the selected prop or its picking identity, and observes
multiple sculpture poses, pause/resume and looping without moving the prop
root or picking shape. Missing viewer source or check script fails the required
engine lane. Local headless behavior does not establish an authoritative source
integration, rendered pixel appearance, physical input experience or hardware
performance.

When extending the product further, add verification of the new behavior to the
consuming work item's acceptance criteria and establish its actual check and
affected inputs. The foundation markers and an import pass cannot qualify a
new product scene by themselves.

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
