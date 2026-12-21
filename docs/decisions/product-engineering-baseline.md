# Product Engineering Baseline

**Status:** Accepted by maintainer, 2026-12-21. These are durable product
engineering directions, not claims of a working engine project, platform
integration, or a cleared release.

The [architecture overview](<../architecture/overview.md>) owns system and
responsibility boundaries. The [roadmap](<../reference/roadmap.md>) owns phase
outcomes. The [platform assessment](<../reference/external-dependencies.md>)
records upstream evidence and gaps; implementation issues own their individual
scope, dependencies and receipts.

## Technology and scope

- Adopt Godot 4, stock engine first. An engine fork requires a demonstrated
  unmet need and separate maintainer review. Qualify an exact engine version,
  renderer and compatible tools against the actual initial product requirements
  before pinning them; no untested version is prescribed here.
- Use languages according to responsibility: typed GDScript for ordinary
  engine-side UI, presentation and editor workflows; Godot Shader Language for
  materials; Python for appropriate offline processing and automation. Use
  C++ for native extensions only when a real supported requirement and
  engineering evidence justify it. This does not require every module to use
  every language or link EF Kernel directly.
- Prioritize Windows and Linux desktop. Establish reproducible setup, launch
  and export evidence for the selected desktop targets; report any unsupported
  target as an unresolved acceptance condition, not an unqualified support
  claim. Other platforms are deferred.
- Preserve the accepted E-F platform-consumer placement. Qualify actual
  dependencies needed for current work; do not assume an SDK, a public ABI,
  a new platform facility or a second implementation of shared semantics.
  Document outstanding owner dependencies at their affected phase gates.

## Visual technology and qualification

Continue the investigated low-poly, reusable stylized shader and material
direction. Validate the combined result in the actual engine; earlier offline
art experiments do not certify import, animation, material behavior or visual
quality in Godot. Do not reproduce proprietary game assets.

Use one bounded, synthetic non-combat reference scene (for example a room with
generic props and simple animations), with independently runnable verification
slices. Cover import and ordinary rendering, camera and basic local UI,
animation, and visual correctness. Keep independent slice inputs and evidence
explicit; a local fixture is not authoritative platform state, and standalone
visual success is not an external integration receipt.

Record reproducible test conditions, scene/load, CPU/GPU, OS, engine version,
resolution, rendering settings, frame times and resource use where applicable.
Choose performance thresholds from measured baseline and reviewed product needs;
do not claim platform-scale performance from a small visual fixture.

## Licensing and asset scope

The project intentionally adopts different terms for different kinds of work.

| Material | Default disposition |
| --- | --- |
| Project-owned software code, including shaders as code, scripts and code examples | [Apache-2.0](<../../LICENSE>), consistent with E-F. |
| Published project-owned art assets (source and production models, textures, visual materials, animations, original audiovisual assets) and purpose-made public test assets | [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/legalcode), to the extent of rights the project can dedicate; no attribution or commercial-use restriction imposed by the project. |
| Project-owned documentation, written tutorials and prose | [CC BY 4.0 International](https://creativecommons.org/licenses/by/4.0/legalcode); code examples retain the software default. |
| Third-party code, art, dependencies and incorporated material | Their original applicable terms and notices; do not relicense them by directory or default. Verify permitted use/redistribution for the intended scope. |
| Project name, logos and branding rights | Not included in the default public-domain dedication or software/documentation grants; separate permission where applicable. |
| Material with unresolved rights or local research inputs/outputs | No release grant inferred; retain locally or otherwise within authorized scope until reviewed. |

CC0 applies to project-owned published art including AI-assisted work, not
automatically to every historical experiment, embedded third-party work or
reference input. The dedication covers only rights that can lawfully be waived
or licensed; it does not remove other parties' rights. Purely generated content
may lack copyright in some jurisdictions; no ownership warranty is made.
CC0 does not require attribution by the project, but existing third-party
obligations still apply. Keep minimal source, applicable terms and publication
rights evidence for actual shipped assets; AI tooling alone does not establish
permission and does not require a parallel provenance framework.

## Engineering and quality governance

Distinguish editable sources, production assets, generated/reproducible
outputs and research evidence. Follow the publication and local artifact rules
in [CONTRIBUTING](<../../CONTRIBUTING.md#evidence-and-publication>); retain only
material independently required for source checkout or supported product use.
Do not migrate historical art research wholesale into the repository.

Establish local verification entry points and proportionate CI with separate
document, code/build and visual/asset checks as relevant. Run affected checks
based on changed dependencies and retain reviewable receipts; do not silently
skip a required check, run unrelated E-F suites solely because it is a
dependency, or confuse documentation validation with runtime qualification.
Grow the workflow from demonstrated needs and documented tools.

Exact source layout, engine and tool versions, concrete asset formats beyond
validated needs, performance limits and external implementation contracts
remain subject to scoped implementation evidence. Wider product features and
upstream work remain governed by their owning phases and decisions.
