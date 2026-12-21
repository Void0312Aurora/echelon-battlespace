# Platform Consumption, Extension and External Dependencies

**Status:** M0-B platform-consumer assessment for review. E-F is the required
platform and EF Kernel is its shared engineering foundation. The assessment
records consumption requirements, documented platform mechanisms and extension
candidates, capability/support gaps and product-only responsibilities. It does
not approve a specific external implementation, dependency distribution form
or completed product integration.

**Evidence baseline:** E-F main at [`2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94`](https://github.com/Void0312Aurora/Echelon-Forge/tree/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94),
inspected on 2026-12-21 and rechecked as current main for this review. The
previous `d151396` document evidence was refreshed against this revision.
The platform assessment additionally inspects the Kernel owner's maintained
README [E8] at the same revision. Issue and release observations are dated,
not frozen implementation contracts. Godot references use the versioned 4.6
documentation as an investigation sample, not an engine/version decision.

The [architecture overview](<../architecture/overview.md>) owns logical
responsibilities and the [roadmap](<roadmap.md>) owns phase intent. This
reference evaluates the required product responsibilities as a platform
consumer. The repository boundary does not make E-F an optional dependency.
One-time investigation records, specific release observations and review
decisions belong in [M0-B](https://github.com/Void0312Aurora/echelon-battlespace/issues/5)
or its PR; update this reference when reviewed facts materially change.

## Platform consumption assessment method

Begin with the required product responsibility and determine whether it is
shared platform semantics, a common engineering requirement, or a
Battlespace-specific requirement. E-F is the architectural prerequisite.
EF Kernel is not merely a design reference; its underlying platform dependency
is inherited, even when a product module does not link it directly.

For each required responsibility:

1. Locate the documented platform owner and existing facility before considering
   a new product-side mechanism. Assess semantic fit, supported consuming scope,
   extension boundaries, and actual qualification separately.
2. Distinguish an existing facility that fits, an owner-supported extension
   candidate, an unavailable capability or an unverified consuming boundary.
   Preserve the existing contract owner; use proposed facilities only as
   directions, not available contracts.
3. Put genuinely product-specific semantics and user experience in Battlespace.
   Common engineering requirements with matching platform semantics should
   consume the existing foundation when qualified, not reproduce it without
   a documented reason. Ordinary third-party engines/tools are separate.
4. Record evidence, owner and affected phase for each unresolved need. A
   capability gap (required facility not established) differs from a support
   gap (facility exists; appropriate consuming scope or qualification is not
   established). Neither proves the facility is impossible.

| Classification | Meaning |
| --- | --- |
| Required platform dependency | E-F and its underlying EF Kernel foundation. This relationship is an architectural premise, not an optional facility selection. |
| Platform consumption | Use a matching existing, supported facility within its owner's documented scope. Actual product dependency form and compatibility still require qualification; presence alone is not a passing gate. |
| Platform extension candidate | A product requirement belongs at the platform boundary and warrants review against existing documented extension facilities. A candidate does not select a concrete interface, authorize new E-F work or imply a supported extension exists. |
| Platform capability or support gap | A required facility or suitable consuming scope has not been established. Retain its platform owner and the later acceptance constraint; do not create a parallel implementation by default. |
| Product-specific implementation | Own the game-specific experience, local presentation, visual/content policies and tools; use matching common platform or engine facilities rather than reconstructing their generic mechanics. |
| Ordinary external dependency or existing local tool | Consume engine/tool primitives if qualified; keep existing local checks within their demonstrated scope. Upstream governance may inform product engineering without transferring its release or validation authority. |

Evidence status (maintained scope, accepted decision, proposed, unknown) is
separate from classification. A gate is an unresolved condition for accepting
the named phase, not necessarily a blocker to M0 documentation. Conditional
dependencies become gates if required by the reviewed product scope. Standalone
visual or UI evidence cannot close a mandatory platform integration gate.

### Existing common engineering foundation

The inspected E-F architecture [E1] places EF Kernel below the runtime and
engine. Its owner documents a domain-neutral C++20 foundation with public
source/build-tree facilities [E8]: declaration metadata, reference and
dependency management, diagnostics, generic catalog/context and lifecycle
facilities. The optional structural JSON facility is separate. The owner
explicitly does not promise installed SDK metadata, a cross-release ABI,
dynamic plugin loading or a second execution authority. [E4] records K6
acceptance and the still-open K7 qualification.

These facilities are concrete evidence for prioritizing common platform
engineering consumption. The product must distinguish the inherited platform
dependency from the specific direct dependencies it needs and qualifies.
Do not assume a separately installed Kernel SDK or a general product plugin
system, and do not move product policy or underlying semantic authority into
the generic foundation. Remaining direct consuming scope and distribution
questions are support gaps, not reasons to disregard the platform.

## Application, foundation and integration

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Technical application organization, launch/configuration, ordinary client lifecycle and error handling — Battlespace Application | **Product-specific implementation + ordinary dependency.** Godot's documented node/scene lifecycle [G1] fits generic application organization. Product launch and configuration remain product responsibilities; shared composition needs are evaluated against EF Kernel below. | M0 engine/foundation decision and bounded visual experiment: choose and qualify supported engine build/tooling and application behavior. Product preferences are not technical configuration. |
| External application-lifecycle and runtime availability — E-F for platform scope; Battlespace for product consumption | **Required platform consumption; support gap.** [E1] documents the existing runtime; [E8] documents common scoped lifecycle facilities, not the product's external application-lifecycle contract. The engine's node lifetime is also distinct. | M0: owner-confirm required application-facing supported scope and dependency form, retain M1/M4 compatibility gates. No concrete integration mechanism is selected by this assessment. |
| Common composition, references, dependency ordering, diagnostics and scoped engineering lifecycle — EF Kernel for generic semantics; relevant Battlespace owners for product policy | **Platform consumption priority.** E-F is already based on the Kernel; [E8] documents domain-neutral maintained generic facilities and source/build-tree consumption, and [E4] records integrated migration work. Shared reference and dependency needs warrant using matching facilities rather than reproducing generic mechanics. | M0: determine the actual bounded common needs, qualify the consuming dependency and supported revision; direct use is not a blanket requirement for every module. No installed SDK, plugin loader or cross-release ABI is established. Keep generic foundation, application lifecycle and product-specific policy distinct. |
| Engine/build/extension and export primitives — engine owner; Battlespace chooses and qualifies tooling | **Ordinary external dependency candidate.** Godot's native extensions and export tooling [G2, G3] address generic engine extension and packaging needs. They neither replace E-F nor establish platform compatibility. | M0 foundation: choose engine/toolchain and target platforms with evidence. Godot 4.6 documentation bounds version compatibility (older targets generally work on newer minor releases, not conversely; 4.0 is an exception and floating-point precision must match). Export requires templates and can require platform SDKs. Resource archives are not runnable exports. M0 experiment/M4: actual build and export evidence. |
| Distributable E-F platform dependency — E-F release engineering, Battlespace consuming owner | **Platform consumption support gap.** [E6] declares a Python distribution at version 0.2.0 (Python 3.10+) and release policy; reviewed public releases were evidence artifacts, not a verified installed game SDK. [E8] documents Kernel source/build-tree scope, not installed package or ABI support. | M0 foundation: obtain owner evidence of supported consumption/distribution form and version. M1/M4: qualify actual compatibility and distributable product. Package metadata does not prove installability, ABI or platform support. |
| Routine development/verification — Battlespace engineering | **Existing local tools + ordinary product engineering.** Maintained source-only link and fixture checks [B1] cover bounded documentation/offline validation; stdlib is sufficient for source-only checks, optional Pillow for image checks. E-F release governance [E6] informs product qualification but is not inherited CI or a product environment lock. | M0 development/verification setup: expand checks only for actual needs. Offline checks do not establish an engine build, platform integration or distribution qualification. |

## World and presentation

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Shared-world visual source — E-F semantic owner; Battlespace presentation acceptance | **Required platform consumption; consuming support gap.** [E1] establishes existing runtime/consumer facilities and platform authority. Actual supported game-facing visual source is not established. World and Dynamics [E2] is an open direction, not a released game contract. | M1 gate: owner-confirmed supported visual source and actual compatibility for the agreed bounded non-combat fixture. Standalone rendering is not platform integration; no competing authoritative local world. |
| Scene, camera behavior, representation, animation and audio — Battlespace World and presentation | **Product-specific implementation + ordinary engine facilities.** Generic scene/camera/animation/audio facilities [G1, G4] fit visual needs. E-F spectator facilities [E3] have a related but distinct product scope; their proposed ADR is not a release contract for this game's presentation. | M0 visual experiment/M1: qualify visual behavior and representation interchange. Candidate consumption of documented platform presentation evidence must respect its scope; game-specific visual mappings and style remain product-owned. |

## Player experience

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Ordinary UI, selection display, accessibility, input and view profiles — Battlespace Player experience | **Product-specific implementation + ordinary engine facilities.** UI/input primitives [G4] support generic application interaction. The product's independently composable profiles and UX are its own responsibilities. | M1: basic selection display and camera/view experience; M2: cohesive interface, input and view profiles; review accessibility within the selected scope, with broader M5 expansion. Local UI does not establish external rights or support. |
| Externally governed participation and information boundaries — E-F contract owner; Battlespace product owner | **Required platform relationship; consuming support/extension review gap.** E-F's accepted Policy ADR [E5] is normative within its owner; broader directions in [E2] are proposed. Product-specific experience must respect those supported boundaries. | M2 gate: owner-reviewed scope and limitations for the approved bounded non-combat increment. Existing normative direction does not establish a product-facing implementation or authorize a new external interface. |

## Assets and content

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Shared resource identity, compatibility, provenance and governance — external resource owners; Battlespace consumer | **Platform consumption/extension requirement; capability and support gap.** Unified Asset Architecture (UAA) [E7] is an open directional RFC, not a frozen schema, SDK or migration authorization. Common resource governance belongs at the platform boundary. EF Kernel supplies relevant generic facilities [E8], but not a domain-specific asset contract. | M3 gate for claimed shared/UAA compatibility: owner-approved contract and actual qualification. Evaluate existing supported mechanisms before extending; retain shared semantic ownership, not parallel governance. Visual work does not substitute for shared integration. |
| Visual resource interpretation, appearance profiles, asset replacement and product-side validation — Battlespace Assets and content | **Product-specific implementation, with platform contracts and ordinary engine facilities.** Game presentation and visual compatibility are not shared simulation semantics. Engine formats [G5] and local bounded research [B2] are relevant; E-F presentation examples [E3] do not establish a general visual asset SDK. | M1/M3: qualify identity-preserving visual replacement, technical compatibility and supported shared resource references. Keep semantic authority with its platform owner. |
| Model import and ordinary visual creation workflow — Battlespace asset owner; engine/import-tool owners | **Product-specific workflow + ordinary dependency.** Godot 4.6 importer [G5] documents glTF/GLB; direct `.blend` import needs local Blender (3.0+; 3.5+ recommended). Format support does not establish material/rig/animation compatibility. | M0 visual experiment/M3: select versions and exercise rights-cleared examples. Local research is not an approved distribution set. |
| Product-side package metadata, construction, discovery, compatibility/conflict policy and diagnostics — Battlespace Assets and content; common foundations and shared semantics — platform owners | **Product-specific rules + platform consumption + ordinary engine facilities.** EF Kernel documents generic reference/dependency facilities [E8]; prioritize those where semantics match. UAA shared resource contract remains an owner-reviewed gap [E7]. Godot PCK/ZIP [G6] is an archive mechanism, not a product package governance or trust model. | M3 gate: distinguish product metadata/admission policy from shared resource governance and common mechanics; qualify actual supported dependencies and diagnostic behavior. Archive loading does not admit arbitrary executable content. |
| External scenario/content facilities and prospective world creation — E-F scenario owner; World Compiler owner unresolved; Battlespace content/creator experience | **Platform consumption candidate and future tool/extension gap.** [E1] documents existing scenario compilation, not a qualified game authoring contract. The main architecture overview identifies the open World Compiler question; no particular generator is required for early visual experiments. | M3/M4: owner-reviewed external content compatibility where required by product scope; determine prospective tool ownership/support rather than assume availability or duplicate external semantics. |

## Game product

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Menus, onboarding, local preferences, product/session experience — Battlespace Game product | **Product-specific implementation + ordinary dependency.** Engine generic UI [G4] and local config facilities [G7] are suited to local presentation and settings, not platform session semantics. | M4: qualify coherent game product experience and ordinary local preferences. Application owns technical setup; local settings are not externally authoritative saves. |
| Playback experience and existing replay/export facilities — Battlespace Game product for experience, E-F for platform semantics | **Platform consumption candidate; support gap.** [E1, E3] document existing replay/export and spectator material. Product playback experience is product-specific, even where qualified platform facilities are consumed. | M4 gate: establish actual supported playback scope, compatibility and limitations. Playback and authoritative session restoration are different requirements. |
| Authoritative session persistence/restoration — E-F platform semantic owner; product-facing UX owned by Battlespace | **Required platform relationship; support/capability gap.** Replay/export and release policy [E1, E6] do not certify a game save/restore contract. Do not substitute a competing product authority for missing platform support. | M4 gate for reviewed persistence claims: owner-confirm supported scope, compatibility and limitations separately from playback. |
| Product release, distribution, licensing and attribution — Battlespace release/content owners and rights holders | **Product-specific accountability + ordinary engine export.** E-F release policy [E6] provides relevant governance principles; Godot export and license guidance [G3, G8] documents engine facilities/notices. E-F LICENSE is Apache-2.0, Godot MIT; Battlespace has not selected its own license. | M0 foundation: choose product licensing and dependency governance. M3/M4: review specific dependency artifacts, provenance, attribution, redistribution terms and qualify actual export. No combined license clearance conclusion. |
| Broader platform/multiplayer and expansion — product and relevant platform owners | **Conditional product/consumption requirements.** Roadmap M5 is a candidate direction, not an approved multiplayer or broader platform contract. Existing generic facilities do not establish supported expanded scope. | M5: determine reviewed scope, platform dependencies, extension needs and evidence before commitment; do not impose speculative M0/M1 requirements. |

## Creator tooling

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Asset/scene preview, editing workflows and presentation of diagnostics — Battlespace Creator tooling | **Product-specific implementation + ordinary engine tools.** Godot editor/import plugins [G9] provide generic editor facilities. Local art checks [B2] remain applicable to the same research scope, not a production SDK. Creator tooling consumes Assets and content's rules and any qualified shared resource contracts without creating another admission owner. | M3 gate: demonstrate a rights-cleared creator workflow and supported inputs/limitations under agreed visual and shared content contracts. |

## Evidence references

The links below identify the evidence inspected. They establish documented scope
and decision status, not an independent behavioral qualification.

### E-F

- **E1:** [Architecture overview](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/docs/architecture/overview.md) and [repository introduction](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/README.md). Sections on topology and Python layer responsibilities document existing runtime, scenario and replay/export facilities.
- **E2:** [World and Dynamics #545](https://github.com/Void0312Aurora/Echelon-Forge/issues/545) and [Agency #549](https://github.com/Void0312Aurora/Echelon-Forge/issues/549), original 2026-12-21 observations: open design discussions.
- **E3:** [Documentation map](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/docs/README.md), [spectator presentation ADR](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/docs/architecture/standards/spectator_presentation_boundary_adr.md) (proposed scope linked to [#492](https://github.com/Void0312Aurora/Echelon-Forge/issues/492)). Existing examples are scoped evidence, not game-facing contracts.
- **E4:** [Maintained composition migration reference](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/docs/reference/architecture/composition_migration.md), checkpoint and closure-gates sections; [#558](https://github.com/Void0312Aurora/Echelon-Forge/issues/558). K6 accepted/integrated, K7 authorized and not closed in the pinned evidence.
- **E5:** [Accepted Policy ADR](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/docs/decisions/policy_observation_action_contract_adr.md), referencing [#365](https://github.com/Void0312Aurora/Echelon-Forge/issues/365). Normative within E-F, not a game support receipt.
- **E6:** [Release and dependency policy](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/docs/specifications/engineering/release_and_dependency_policy.md), [package metadata](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/pyproject.toml), [LICENSE](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/LICENSE), [third-party notices](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/THIRD_PARTY_NOTICES.md). Original release observations are recorded in the review PR, not a maintained release count.
- **E7:** [UAA #564](https://github.com/Void0312Aurora/Echelon-Forge/issues/564), open direction on 2026-12-21; distinguishes common resource governance from domain semantics.
- **E8:** [Native kernel foundation owner README](https://github.com/Void0312Aurora/Echelon-Forge/blob/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94/native/kernel/README.md), Ownership and public targets and Standalone configuration; documented source/build-tree generic facilities and explicit distribution/extension boundary. This is not an installed SDK or consumer qualification record.

### Candidate engine and project tools

- **G1:** Godot 4.6 [SceneTree](https://docs.godotengine.org/en/4.6/classes/class_scenetree.html).
- **G2:** Godot 4.6 [godot-cpp and version compatibility](https://docs.godotengine.org/en/4.6/tutorials/scripting/cpp/about_godot_cpp.html#version-compatibility).
- **G3:** Godot 4.6 [exporting projects](https://docs.godotengine.org/en/4.6/tutorials/export/exporting_projects.html).
- **G4:** Godot 4.6 [Control](https://docs.godotengine.org/en/4.6/classes/class_control.html), [InputMap](https://docs.godotengine.org/en/4.6/classes/class_inputmap.html), [Camera3D](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html), [AnimationPlayer](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html), [AudioStreamPlayer](https://docs.godotengine.org/en/4.6/classes/class_audiostreamplayer.html).
- **G5:** Godot 4.6 [available 3D formats, including direct Blender import](https://docs.godotengine.org/en/4.6/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html).
- **G6:** Godot 4.6 [exporting resource packs](https://docs.godotengine.org/en/4.6/tutorials/export/exporting_pcks.html).
- **G7:** Godot 4.6 [ConfigFile](https://docs.godotengine.org/en/4.6/classes/class_configfile.html) and [local persistent user data](https://docs.godotengine.org/en/4.6/tutorials/io/data_paths.html).
- **G8:** Godot 4.6 [license guidance](https://docs.godotengine.org/en/4.6/about/complying_with_licenses.html).
- **G9:** Godot 4.6 [editor plugins](https://docs.godotengine.org/en/4.6/tutorials/plugins/editor/index.html).
- **B1:** Battlespace [maintained tools](<../../tools/README.md>) and documentation/fixture checks.
- **B2:** Battlespace [art research](<../art/README.md>) and [offline art tools](<../../tools/art/README.md>), limited local research evidence and optional local dependencies, not product runtime requirements.

## Review boundary and subsequent decisions

This read-only assessment reviewed project requirements, the platform
architecture and common foundation's owner documentation, existing and proposed
extension boundaries, decision/release metadata, source-tree evidence, and
candidate engine documentation. It does not prove external behavioral compatibility, product
build/export, or third-party artifact clearance. Candidate findings do not
freeze a language, engine, dependency form, external interface, code layout or
future work-package identifier.

Before approving further foundation work, reconcile consumption requirements
and gap ownership with M0-A. Consider owner-supported platform facilities and
extension mechanisms first; evaluate engine, release and consuming compatibility
separately. Missing shared facilities or unsupported scope require a platform
owner decision; product-only responsibilities retain their own owner. Classify each unresolved shared requirement as missing capability, support or
qualification evidence before proposing any owner-side implementation work.
Keep the later phase gates visible; change scope only through the owning review. Any early technical check uses small synthetic, non-combat
fixtures and states its supported scope. No external implementation has been
modified.
