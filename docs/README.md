# Documentation

Use this map to find a document's purpose and authority. The repository currently
contains an accepted M0 architecture baseline and product engineering
directions, a minimal Godot application foundation, local art tools, and
bounded art research; it has no playable game, stable SDK, or accepted
production asset contract.

## Start here

- [Godot development and desktop export](<guides/godot-development.md>) — setup, launch, and export the bounded application foundation.
- [Development and validation](<guides/development-validation.md>) — local and PR checks, applicable scope and receipts.
- [Architecture overview](<architecture/overview.md>) — accepted M0 baseline,
  logical responsibilities and decision boundaries, not implemented APIs.
- [Product engineering baseline](<decisions/product-engineering-baseline.md>) — accepted technology, validation, licensing and quality directions.
- [Platform consumption and dependency assessment](<reference/external-dependencies.md>) —
  required platform facilities, extension candidates, evidence and gaps.
- [Development roadmap](<reference/roadmap.md>) — accepted M0, active M1 and proposed later phase outcomes,
  long-lived workstreams, not release commitments.
- [Art procedures and research](<art/README.md>) — specialized procedure owners and
  dated findings, with their unresolved limitations.
- [Contribution rules](<../CONTRIBUTING.md>) — documentation placement, lifecycle,
  language, review and acceptance, evidence retention, and publication boundaries.

## General engineering by document type

Types come first and topics second. The current maintained surface is small:

| Purpose | Owner |
|---|---|
| Architecture | [Architecture baseline](<architecture/overview.md>) |
| Decisions | [Product engineering baseline](<decisions/product-engineering-baseline.md>) |
| Guides | [Godot development and desktop export](<guides/godot-development.md>), [Development and validation](<guides/development-validation.md>) |
| Repository maintenance rules | [Contributing](<../CONTRIBUTING.md>) |
| Reference / planning status | [Development roadmap](<reference/roadmap.md>), [platform consumption](<reference/external-dependencies.md>) |

Add specifications, decisions, reference, guides, tutorials, or explanations only
for an independent need. Do not create empty trees or relocate a specialized
procedure merely to populate this table. Directory placement does not approve a
proposal. Local source/tool READMEs remain concise responsibility and usage routes.

## Planning and delivery

Start with the [roadmap](<reference/roadmap.md>) for phase intent and use the
[project planning rules](<../CONTRIBUTING.md#project-planning-and-delivery>)
for milestones, issues, decision records and delivery evidence.

## Specialized material

[Art](<art/README.md>) owns P3D-QC, its report template, fixed-mesh capture guidance,
and dated research reports. Existing Chinese specialist documents retain their
full local meaning and paths; this English navigation is not an equivalent
translation or an authority upgrade. Dated reports establish a run or hypothesis,
not a current deployment promise.

[Artifacts](<../artifacts/README.md>) describes local-only readback inputs and
outputs excluded from Git; links into that evidence tree require the research
machine's files and are not promised to work in a source-only clone.
[art tools](<../tools/art/README.md>) contains the maintained offline verification
and replay-preparation commands. Historical runner scripts in artifacts are not
automatically maintained public entry points.
Source-only validation and tool responsibility routes are maintained by the
[tools entry point](<../tools/README.md>).

## Authority rule

- **Descriptive authority:** current source, configuration, and actual execution
  evidence establish what the tools currently do, within the observed scope.
- **Normative authority:** explicitly adopted decisions, maintained contracts,
  and the stated scope of approved procedures establish expected behavior.
  P3D-QC/0.1 is a trial art-review procedure, not an accepted game-engine contract
  or a claim of a complete automated checker.
- **Historical evidence:** dated reports, model/environment inventories, past
  scores, and proposed next steps describe their revision or run. A later
  correction must identify the older interpretation it supersedes.

Investigate disagreements instead of flattening these sources into one ranking.
Do not edit a normative requirement to bless drift, promote a historical success
to general capability, or let tests substitute for architectural review. The
accepted architecture baseline and engineering directions do not turn later roadmap candidates or unimplemented contracts into demonstrated capabilities.

## Basis for these rules

The organization follows Echelon-Forge's
[documentation map](<https://github.com/Void0312Aurora/Echelon-Forge/blob/6fd3e06787b938a32bd2c6f9713c9c4bb846266f/docs/README.md>)
and [contribution constraints](<https://github.com/Void0312Aurora/Echelon-Forge/blob/6fd3e06787b938a32bd2c6f9713c9c4bb846266f/CONTRIBUTING.md>)
at the inspected revision. Platform contracts apply within their supported
consuming scope; E-F software licenses and validation results do not
automatically establish Battlespace release rights or qualification. The local
maintenance rules have one owner: [CONTRIBUTING.md](<../CONTRIBUTING.md>).
