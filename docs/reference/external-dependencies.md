# External Dependencies and Integration Readiness

**Status:** M0-B review baseline; documentation and source-metadata evidence,
not a build, runtime qualification, or supported integration claim.

**E-F evidence revision:** [`d15139661defa72722f06596f8a63c8f55469472`](https://github.com/Void0312Aurora/Echelon-Forge/tree/d15139661defa72722f06596f8a63c8f55469472)
(main inspected on 2026-12-21). The cited RFC and release-index observations are
dated to that inspection, rather than frozen implementation contracts. Godot
documentation is the upstream stable documentation as consulted on that date;
the project has not selected a Godot release or initial target platform.

The [architecture overview](<../architecture/overview.md>) owns project
boundaries; the [roadmap](<roadmap.md>) owns phase intent. This reference
records external evidence and its effect on those responsibilities. Update an
entry when its upstream revision or reviewed compatibility status changes.
Detailed one-time findings and reviews belong in the
[dependency review issue](https://github.com/Void0312Aurora/echelon-battlespace/issues/5)
or its PR.

## How to interpret status

- **Supported (upstream scope):** upstream documentation establishes a
  maintained capability; this does not certify Battlespace's use of it.
- **Implemented / support unconfirmed:** there is current implementation or
  maintained source evidence, but the intended game-facing scope is unverified.
- **Accepted direction:** a normative decision exists; implementation and
  qualification remain distinct questions.
- **Proposed:** open design intent, not a committed interface or implementation.
- **Unknown:** evidence for the required scope is missing or not yet reviewed.

A **gate** below is an unresolved condition for accepting the affected
milestone, not necessarily a blocker to preliminary documentation work in M0.
A conditional dependency becomes a gate only if the reviewed product scope
requires it. A missing mandatory integration cannot be counted as complete
through a standalone client demo or an unrecorded scope reduction.

## E-F and shared facilities

| Facility / upstream owner | Evidence and status | Impact and open decision |
| --- | --- | --- |
| World data-source availability and runtime ownership (E-F architecture/runtime) | **Implemented / support unconfirmed.** The [living architecture](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/docs/architecture/overview.md) and [repository introduction](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/README.md) describe an existing simulation runtime and language bindings. These are not evidence of a qualified Battlespace client boundary. [World and Dynamics #545](https://github.com/Void0312Aurora/Echelon-Forge/issues/545) remains open architectural exploration. | M0: document ownership and unknowns. M1 gate: owner-confirmed supported visual source and compatibility within the approved bounded fixture. Do not select a specific adapter or assume the RFC's proposed model is available. |
| Presentation (E-F visualization owner) | **Existing facilities; game-facing support unconfirmed.** The [documentation map](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/docs/README.md) routes to maintained spectator material. [#492](https://github.com/Void0312Aurora/Echelon-Forge/issues/492) and the [presentation ADR](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/docs/architecture/standards/spectator_presentation_boundary_adr.md) establish a spectator-oriented product direction, but the ADR is explicitly proposed, not a finished transport contract. | M1 gate: confirm the supported source for the game-facing visual increment. Neither a spectator tool nor a developer diagnostic view establishes a player-facing interface by itself. |
| Participation and information boundaries (E-F architecture/contract owner) | **Accepted upstream direction; product support unknown.** E-F's [Policy ADR](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/docs/decisions/policy_observation_action_contract_adr.md) is marked accepted through [#365](https://github.com/Void0312Aurora/Echelon-Forge/issues/365). [#549](https://github.com/Void0312Aurora/Echelon-Forge/issues/549) remains an open exploration. An accepted backend decision does not establish a game integration or approve changes to E-F. | M2 gate: review the owner-supported scope and limitations separately; do not infer new control or information privileges from design proposals. No concrete action or authority interface is selected here. |
| General composition and dependency lifecycle (E-F Kernel owners) | **Implemented migration work; final program qualification not inferred.** [#558](https://github.com/Void0312Aurora/Echelon-Forge/issues/558) is still open at inspection; the [maintained migration reference](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/docs/reference/architecture/composition_migration.md) distinguishes accepted checkpoints from outstanding qualification. | M0 foundation and M1–M4 compatibility: refresh evidence before fixing a consuming revision. A migration acceptance in E-F is not game integration acceptance. |
| Unified Asset Architecture (E-F asset/resource owners) | **Proposed direction.** [#564](https://github.com/Void0312Aurora/Echelon-Forge/issues/564) explicitly describes a directional placeholder, not a frozen schema, implementation or migration authorization. No supported UAA SDK was established by the evidence reviewed. | M3 gate for any claim of UAA-compatible shared content: approved contract and compatibility evidence. Visual asset research may progress independently, but it cannot stand in for shared resource integration. |
| Scenario Compiler (E-F scenario owner) | **Implemented / game-facing support unconfirmed.** The [architecture overview](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/docs/architecture/overview.md) identifies maintained scenario compilation facilities; the inspected repository tree includes scenario source and tests. No client-side authoring or deployment contract was established. | M3 content and M4 session experience: conditional gate for the reviewed scope. Retain the external semantic owner; do not independently redefine a compiler contract in Battlespace. |
| Future World Compiler (owner to be decided) | **Proposed.** Battlespace [RFC #1](https://github.com/Void0312Aurora/echelon-battlespace/issues/1) and its [architecture overview](<../architecture/overview.md>) describe the open world-creation question. No dedicated supported compiler or repository contract was established in this review. A directory-name search is not proof of nonexistence. | M0–M1: not presumed required for synthetic visual experiments. M3/M4: conditional dependency where reviewed world-authoring scope requires it; establish ownership and relation to existing scenario facilities first. |
| Session persistence, playback and product distribution (E-F owners for authoritative data; Battlespace product owner for experience) | **Unknown for the planned game scope.** The [E-F release policy](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/docs/specifications/engineering/release_and_dependency_policy.md) defines release/retained-artifact checks; it does not certify a game save or playback contract. | M4 gate for the reviewed persistence/playback claims; establish actual support, version and limitations before advertising them. M5 multiplayer scope and evidence remain separate. |
| Distributable E-F dependency (E-F release engineering) | **Metadata exists; distribution support unconfirmed.** At the inspected revision [`pyproject.toml`](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/pyproject.toml) identifies a Python distribution at version 0.2.0. The [public release index](https://github.com/Void0312Aurora/Echelon-Forge/releases) returned five evidence prereleases, not a verified Battlespace SDK release. The release policy requires explicit release evidence and applicable dependency and asset checks. A version field is not an install or ABI guarantee. | M0-C: determine which supported dependency form and version may be used after review. M1/M4 gates: compatibility of the selected supported source and distributable product; no production packaging claim based solely on metadata. |

## Engine and external creation tools

| Dependency / owner | Evidence and status | Impact and open decision |
| --- | --- | --- |
| Godot (Godot project; Battlespace chooses supported version/platforms) | **Supported upstream features; project candidate.** Official [godot-cpp documentation](https://docs.godotengine.org/en/stable/tutorials/scripting/cpp/about_godot_cpp.html) describes supported native extension facilities; [export documentation](https://docs.godotengine.org/en/stable/tutorials/export/exporting_projects.html) describes platform export and templates. No actual build, export or project compatibility was exercised. | M0-C gate: select the engine and version, extension/toolchain compatibility and initial target platforms. Qualify a small ordinary application/visual prototype in M0-D; later claims need actual export evidence. |
| Visual import and authoring (Godot importer, Blender and asset producers; Battlespace visual/content owner) | **Supported upstream formats; product pipeline unconfirmed.** The [Godot format guidance](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html) identifies glTF/GLB and other import formats; direct Blender import uses a local Blender installation. Existing [art research](<../art/README.md>) and [offline tools](<../../tools/art/README.md>) qualify bounded procedures, not a production engine pipeline. | M0-D: evaluate ordinary visual compatibility with a rights-cleared synthetic example. M3 gate: demonstrated import, replacement, diagnostics and supported profile; select exact tool/format versions only when the workflow is exercised. |
| Build and verification tools (Battlespace engineering) | **Existing limited offline checks; engine toolchain unknown.** The [maintained tools entry point](<../../tools/README.md>) documents Python-based source-link and fixture checks and optional Pillow image verification. No Godot project or engine build is present at the inspected Battlespace baseline. E-F's qualification is not Battlespace's CI. | M0-C/E gate: select supported development environment, document build/export dependencies, establish proportionate CI and checks. M0-D verifies the prototype independently of historic art evidence. |
| Licenses, attribution and third-party resources (respective rights holders; Battlespace release/content owners) | **License evidence; game distribution clearance unknown.** E-F's [LICENSE](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/LICENSE) is Apache-2.0; its [third-party notices](https://github.com/Void0312Aurora/Echelon-Forge/blob/d15139661defa72722f06596f8a63c8f55469472/THIRD_PARTY_NOTICES.md) and release policy set additional review points. Godot's [license guidance](https://docs.godotengine.org/en/stable/about/complying_with_licenses.html) identifies its MIT license and third-party notices. The Battlespace project has not selected its own license, and specific local models and evidence are not automatically redistributable. | M0-C: decide project licensing and initial dependency governance. For M0-D use independently authored or demonstrably rights-cleared fixtures. M3/M4: verify specific asset provenance and redistribution terms before inclusion or distribution. No combined license-compatibility conclusion is made here. |

## Review boundary

The source inspection was read-only: upstream documentation and accepted
decision metadata, RFC state, the revision's repository tree and packaging
metadata, and public release records. It establishes neither behavioral
equivalence nor a test result on E-F. Godot, external dependencies, and license
conditions need concrete version/artifact review at the corresponding stage.
No external implementation has been changed.

M0-A and M0-B can be reviewed on this basis; document any remaining evidence
gaps and maintainer decisions. The phase-specific gates above must remain
visible until actually satisfied or explicitly resolved through the owning
review. Early experiments use small synthetic, non-combat fixtures; such
experiments cannot establish broader unsupported integration claims.
