# External Dependencies and Integration Readiness

**Status:** M0-B review baseline. Reuse dispositions are evidence-backed
recommendations, not implementation authorization or completed integration.
This reference owns observed upstream maturity, compatibility evidence and
unresolved dependency status.

**Evidence baseline:** E-F main at [`2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94`](https://github.com/Void0312Aurora/Echelon-Forge/tree/2d8833c7c3dd9a5e8c144f9a02fc1398a017cd94),
inspected on 2026-12-21. The earlier `d151396` document inspection was refreshed
against that revision; nine cited E-F files were unchanged and the composition
migration reference was updated. Issue and release observations are dated,
not frozen implementation contracts. Godot references use the versioned 4.6
documentation as an investigation sample, not an engine/version decision.

The [architecture overview](<../architecture/overview.md>) owns logical
responsibilities and the [roadmap](<roadmap.md>) owns phase intent. This
reference evaluates the required responsibilities against external evidence.
One-time investigation records, specific release observations and review
decisions belong in [M0-B](https://github.com/Void0312Aurora/echelon-battlespace/issues/5)
or its PR; update this reference when reviewed facts materially change.

## Reuse assessment method

Start with the product requirement and establish its semantic owner before
searching available facilities. A similar name, feature set, file format or
existing demonstration is only a discovery clue. For each responsibility:

1. Determine whether the required purpose, semantics and responsibility match
   the upstream facility; keep authoritative and presentation concerns distinct.
2. Assess the maintained scope and public support evidence separately from
   implementation existence or an accepted architectural direction.
3. Evaluate the consuming boundary, dependency isolation, revision/platform
   compatibility, qualification, provenance and distribution constraints.
4. Choose a disposition and retain the missing evidence as an explicit
   question, gate or conditional dependency of the affected Roadmap phase.

Use the following dispositions; the same responsibility may combine a product
implementation with consumption of a generic upstream primitive.

| Disposition | Meaning |
| --- | --- |
| Direct consumption (existing scope) | Existing maintained local or upstream facility already used within the demonstrated scope. Not evidence of wider product integration. |
| Direct consumption candidate | Upstream capability matches a bounded generic requirement, but actual version, compatibility, rights and consuming qualification remain to be established. |
| Contract reuse / external ownership | Preserve an independently owned semantic or governance boundary. Where support is unconfirmed, this identifies a candidate contract and dependency gap, not a selected API, schema or implementation. |
| Design borrowing | Apply a useful principle or review approach while retaining the product's independent responsibilities; no code dependency implied. |
| Independent product implementation | Product-specific semantics, UX or validation belong to Battlespace. Reuse generic facilities only where justified; do not duplicate external authority. |
| Unresolved / not justified | Missing support evidence, incompatible scope, or no demonstrated requirement. Record the owner and affected gate; do not infer direct reuse. |

Evidence status is separate from disposition: **supported upstream scope**,
**implemented / consuming support unconfirmed**, **accepted direction**,
**proposed**, or **unknown**. A gate is an unresolved condition for accepting
the named phase, not necessarily a blocker to documentation work. Conditional
dependencies become gates if the reviewed scope requires them. A standalone
visual or UI demo cannot close a mandatory integration gate.

## Application, foundation and integration

| Required responsibility and owner | Evidence, disposition and rationale | Limits and affected phase |
| --- | --- | --- |
| Technical application organization, launch/configuration, ordinary client lifecycle and error handling — Battlespace Application | **Independent product implementation + direct consumption candidate.** Godot's documented node/scene lifecycle [G1] fits generic application organization, but project-specific dependency setup and launch experience are separate responsibilities. | M0 engine/foundation decision and bounded visual experiment: engine, supported versions, build environment and application behavior need qualification. Product preferences are not technical configuration. |
| External application-lifecycle and runtime availability — E-F for externally owned scope; Battlespace for product compatibility | **External ownership; unresolved consuming support.** [E1] describes an existing simulation runtime. This establishes owner and presence, not a reviewed game-facing lifecycle or hosting contract. Neither engine node lifetime nor the composition migration proves external application-lifecycle support. | M0: explicitly record unknown scope, required dependency form and owner review; retain M1/M4 compatibility gates for the reviewed product scope. Do not select a concrete integration mechanism on this evidence. |
| General composition/dependency engineering — respective application and upstream composition owners | **Design borrowing; direct consumption not justified.** [E4] records existing composition facilities and K6 acceptance with K7 still open. Generic responsibility overlap motivates evaluation, not an automatic dependency on the E-F framework. No product-specific reason or supported consumption evidence establishes direct reuse. | M0: choose the smallest justified engineering facilities; refresh upstream qualification before fixing any consuming revision. No second generic framework or unsupported dependency commitment. |
| Engine/build/extension and export primitives — engine owner; Battlespace chooses and qualifies tooling | **Direct consumption candidate.** Godot's native extensions and export tooling [G2, G3] address generic engine extension and packaging responsibilities; they do not establish backend compatibility. | M0 foundation decision: select engine/toolchain and target platforms based on evidence. Godot 4.6 documentation bounds minor-version compatibility (older targets generally work on newer minor releases, not conversely; 4.0 is an exception and floating-point precision must match). Export requires templates and can require platform SDKs. A resource archive is not a runnable export. M0 bounded experiment/M4 release: actual build and export evidence. |
| External distributable dependency — E-F release engineering, Battlespace consuming owner | **Unresolved.** [E6] declares a Python package version 0.2.0 with Python 3.10+ and a release policy; public releases reviewed were evidence artifacts, not a verified game SDK or installed compatibility claim. | M0 foundation: determine supported dependency form and version with owner evidence. M1/M4 gate: validate selected dependency compatibility and distributable product. Metadata does not prove installability, ABI, or platform support. |
| Routine development/verification — Battlespace engineering | **Direct consumption (existing scope) + design borrowing.** Existing maintained source-only link and unit checks [B1] already satisfy bounded documentation/offline validation; Python stdlib is sufficient for source-only checks, with optional Pillow for image checks. E-F release governance [E6] supplies useful principles for qualified versions, scoped evidence and rights, not inherited CI or a product environment lock. | M0 development/verification setup: extend only with actual engineering needs; existing offline checks are not engine builds, cross-project integration or distribution qualification. |

## World and presentation

| Required responsibility and owner | Evidence, disposition and rationale | Limits and affected phase |
| --- | --- | --- |
| Shared-world visual source — externally owned semantics, Battlespace presentation acceptance | **External ownership; unresolved support.** Existing runtime and language facilities [E1] establish relevance; the actual game-facing supported source remains unverified. The World and Dynamics proposal [E2] is not a released or accepted game contract. | M1 gate: owner-confirmed supported visual source for the agreed bounded non-combat fixture, plus actual compatibility evidence. Do not replace the shared source with a separate authoritative client or count standalone rendering as integration. |
| Scene, camera behavior, representation, animation and audio — Battlespace World and presentation | **Independent product implementation + direct consumption candidate.** A candidate engine provides generic scene, camera, animation and audio facilities [G1, G4]. E-F has spectator and related presentation facilities [E3]; their purpose is relevant but the proposed spectator ADR is not evidence of a reusable product interface or code. Game representation choices, style and identity-preserving replacement belong to Battlespace. | M0 bounded visual experiment/M1: verify chosen engine visual scope, representation interchange and source-independent visual behavior. Upstream spectator or diagnostic facilities do not by themselves satisfy game-facing product needs. |

## Player experience

| Required responsibility and owner | Evidence, disposition and rationale | Limits and affected phase |
| --- | --- | --- |
| Ordinary UI, selection display, accessibility, input and view profiles — Battlespace Player experience | **Independent product implementation + direct consumption candidate.** Engine UI/input primitives [G4] serve generic application interaction; the independently composable product profiles and UX are not engine-provided semantics. | M1: basic selection display and camera/view experience; M2: cohesive interface, input and view profiles. Review accessibility within the selected scope, with broader expansion in M5. Local UI behavior neither grants new external information/interaction rights nor establishes external support. |
| Externally governed participation and information boundaries — E-F contract owner; Battlespace product owner | **External ownership; accepted upstream direction, consuming scope unknown.** The accepted E-F Policy ADR [E5] is normative within its owner; [E2] remains discussion for broader architecture. Similar high-level concepts do not demonstrate game-specific support. | M2 gate: separately review supported scope and limitations with owner evidence for the approved bounded non-combat increment. No specific external action or authority interface is selected here. |

## Assets and content

| Required responsibility and owner | Evidence, disposition and rationale | Limits and affected phase |
| --- | --- | --- |
| Shared resource identity, compatibility, provenance and governance — external resource owners; Battlespace consumer | **Design borrowing; future contract reuse candidate.** Unified Asset Architecture (UAA) [E7] is an open directional RFC, not a frozen schema, SDK, or migration authorization. Common resource-governance requirements are relevant; existing composition facilities do not establish a supported Battlespace content-package contract. | M3 gate for any claim of shared/UAA compatibility: record approved shared contract and actual qualification. Independent visual work may proceed, not substitute for shared integration. Maintain a single owner of shared semantics. |
| Visual resource interpretation, appearance profiles, asset replacement and product-side validation — Battlespace Assets and content | **Independent product implementation + direct consumption candidate.** The requirements concern game presentation and technical visual compatibility, not simulation semantics. Engine format support [G5] and local bounded research [B2] are relevant primitives/evidence, not a production asset contract. E-F's existing presentation examples do not establish a general asset SDK [E3]. | M1/M3: verify identity-preserving visual replacement and actual visual compatibility. Do not copy semantic asset ownership or assume any example-specific implementation fits the product. |
| Model import and ordinary visual creation workflow — Battlespace asset owner; engine/import-tool owners | **Direct consumption candidate.** Godot 4.6 importer [G5] documents glTF/GLB support; direct `.blend` import depends on a local Blender installation (3.0+; 3.5+ recommended). Format support alone does not establish compatible materials, rigs or animations. | M0 bounded visual experiment/M3: select versions and exercise rights-cleared examples. Existing research assets are not an approved distribution set. |
| Product-side package metadata, construction, discovery, versions/dependencies/conflicts and compatibility diagnostics — Battlespace Assets and content | **Independent product implementation + direct consumption candidate.** Engine PCK/ZIP [G6] supports resource packaging, not the product's package-governance or trust semantics. Shared resource and local visual package rules must remain distinct until an external contract is reviewed. | M3 gate: product-owned metadata, packaging, diagnostic and compatibility rules; assess actual content trust and rights. Archive loading is not approval of arbitrary executable content. |
| External scenario/content facilities and prospective world creation — E-F scenario owner; World Compiler owner unresolved; Battlespace content/creator experience | **External ownership; scenario facilities exist, consuming support unknown; future World Compiler proposed.** [E1] describes existing scenario compilation; the main architecture overview identifies the open World Compiler question. The [roadmap](<roadmap.md>) does not require a specific generator for early visual verification. | M3/M4: preserve owner-approved external content compatibility as a dependency where required by reviewed scope. Determine future tool ownership and support; do not treat it as available or duplicate external semantics. |

## Game product

| Required responsibility and owner | Evidence, disposition and rationale | Limits and affected phase |
| --- | --- | --- |
| Menus, onboarding, local preferences, product/session experience — Battlespace Game product | **Independent product implementation + direct consumption candidate.** Engine generic UI [G4] and local configuration facilities [G7] fit product presentation and user settings, but not the product's session semantics. Application owns technical startup and dependency configuration. | M4: coherent product experience and ordinary local preferences; local settings are not an externally authoritative save. |
| Playback experience and existing replay/export facilities — Battlespace Game product for product experience, E-F for upstream semantics | **Existing facilities; consuming support unconfirmed.** [E1, E3] identify upstream replay/export and spectator material. Shared purpose makes them candidates for owner review, not approved game playback support or direct code reuse. | M4 gate: establish actual supported playback scope, compatibility and limitations. Presentation playback and authoritative session restoration are different requirements. |
| Authoritative session persistence/restoration — external semantic owner; product-facing UX owned by Battlespace | **External ownership; unknown.** Existing replay/export evidence and release/retained-artifact policy [E1, E6] do not certify a game save/restore contract. No evidence establishes support for the planned product scope. | M4 gate for reviewed persistence claims: confirm owner support, compatibility and limitations separately from playback. |
| Product release, distribution, licensing and attribution — Battlespace release/content owners with respective rights holders | **Independent accountability + design borrowing and direct consumption candidate for generic engine export.** E-F release policy [E6] supplies relevant governance principles; Godot export and license guidance [G3, G8] covers engine facilities and notices. Neither transfers project-specific release acceptance. E-F LICENSE is Apache-2.0 and Godot is MIT; Battlespace has not selected its license. | M0 foundation: choose project license and dependency governance. M3/M4: review exact dependency artifacts, asset provenance, attribution and redistribution terms; qualify actual product export. No combined license compatibility or clearance conclusion. |
| Broader platform/multiplayer and expansion — product and relevant external owners | **Unresolved / conditional.** Roadmap M5 is candidate expansion, not an approved platform or multiplayer contract. Generic engine or E-F facility presence does not establish supported scope. | M5: define reviewed requirements, dependencies and evidence before commitment; do not impose speculative M0/M1 requirements. |

## Creator tooling

| Required responsibility and owner | Evidence, disposition and rationale | Limits and affected phase |
| --- | --- | --- |
| Asset/scene preview, editing workflows and presentation of diagnostics — Battlespace Creator tooling | **Independent product implementation + direct consumption candidate.** Godot editor/import plugins [G9] are generic facilities for the relevant creator work. Existing offline art tools [B2] can be directly retained for the same research evidence scope, not a production editor. The Assets and content owner provides validation/package rules, so creator tools do not introduce separate admission or conflict rules. | M3 gate: demonstrate a bounded, rights-cleared creator workflow using agreed visual compatibility rules; document supported inputs and limitations rather than assume third-party asset eligibility. |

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

This read-only assessment reviewed project requirements, owner documentation,
decision and release metadata, source-tree evidence, and candidate engine
documentation. It does not prove external behavioral compatibility, product
build/export, or third-party artifact clearance. Candidate findings do not
freeze a language, engine, dependency form, external interface, code layout or
future work-package identifier.

Before approving the next foundation work, reconcile these dispositions with
M0-A and review the identified engine, release and externally supported scope
questions. Keep the later phase gates visible; change scope only through the
owning review. Any early technical check uses small synthetic, non-combat
fixtures and states its supported scope. No external implementation has been
modified.
