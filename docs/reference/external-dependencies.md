# Platform Consumption, Extension and External Dependencies

**Status:** Accepted M0-B platform-consumer assessment at the stated evidence
baseline. E-F is the required platform and EF Kernel is its shared engineering foundation. The assessment
records consumption requirements, documented platform mechanisms and extension
candidates, capability/support gaps and product-only responsibilities. It does
not approve a specific external implementation, dependency distribution form
or completed product integration. The [subsequent scoped M0 qualification](<#subsequent-scoped-m0-qualification>)
records later product evidence separately.

**Evidence baseline:** E-F main at [`b8628a874a35f5fce4045e2583d34fb3f87eec1c`](https://github.com/Void0312Aurora/Echelon-Forge/tree/b8628a874a35f5fce4045e2583d34fb3f87eec1c),
inspected and rechecked as current main for the PR #6 review on 2026-12-21. The
previous `2d8833c` document evidence was refreshed against this revision.
The Kernel owner README [E8] is unchanged; the maintained composition
reference [E4] now records completed acceptance of its frozen scope.
Issue comments were rechecked on 2026-12-21, including the common
G1–G3 records [E2, E7, E9]. Dated decisions and qualification receipts
are not frozen implementation contracts or product qualification. Godot
references use the versioned 4.6 documentation as an investigation sample,
not a pinned engine release or qualification. The
[accepted engineering direction](<../decisions/product-engineering-baseline.md>)
is Godot 4, stock engine first.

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

Evidence status (maintained scope, accepted semantic direction, scoped
qualification, design investigation, proposed or unknown) is separate from
classification. Upstream qualification is bounded to its stated owner,
revision and test scope. Product consumption requires its own evidence.
A gate is an unresolved condition for accepting the named phase, not necessarily a blocker to M0 documentation. Conditional
dependencies become gates if required by the reviewed product scope. Standalone
visual or UI evidence cannot close a mandatory platform integration gate.

### Existing common engineering foundation

The inspected E-F architecture [E1] places EF Kernel below the runtime and
engine. Its owner documents a domain-neutral C++20 foundation with public
source/build-tree facilities [E8]: declaration metadata, reference and
dependency management, diagnostics, generic catalog/context and lifecycle
facilities. The optional structural JSON facility is separate. The owner
explicitly does not promise installed SDK metadata, a cross-release ABI,
dynamic plugin loading or a second execution authority. [E4] records
acceptance of K0–K7 and closure of #558 within its original frozen scope, at integrated revision `2d8833c`.
This supersedes the previously open K7 status, not the documented
distribution limits; the historical CI and residual-cost disposition
are not a new product qualification.

These facilities are concrete evidence for prioritizing common platform
engineering consumption. The product must distinguish the inherited platform
dependency from the specific direct dependencies it needs and qualifies.
Do not assume a separately installed Kernel SDK or a general product plugin
system, and do not move product policy or underlying semantic authority into
the generic foundation. Remaining direct consuming scope and distribution
questions are support gaps, not reasons to disregard the platform.

### Upstream RFC maturity and joined design investigation

The three umbrella RFCs remain open. Their 2026-12-21 decision and review
records agree on 23 common semantic decisions, grouped around identity,
ownership, composition and lifecycle; G1 design review is complete. G2 has
passed its limited gate, and G3 is detailed design and implementation-scope
investigation only [E2, E7, E9].

| Upstream scope | Evidence reported by its owner | Product assessment consequence |
| --- | --- | --- |
| World / #545 | W1-Q scoped acceptance; the native supplementary packet reports 18 passing neutral cases. Public runtime freshness and broader lifecycle/persistence scope remain outside the accepted gate. | An agreed world/presentation boundary, not a qualified product-facing interface. Keep visual work independent of unsupported source contracts. |
| Agency / #549 | A1-Q declaration-level acceptance, 17 passing neutral cases. Actual production source/admission, runtime freshness and new resource consumption are partial or deferred. | Existing accepted owner contracts and agreed semantic boundaries do not establish a game-facing capability. |
| UAA / #564 | U2-Q scoped acceptance (10/10 items; 115 cases reported). Existing exact-reference and byte-handling mechanics, including two maintained consumption boundaries, were qualified. | This is not two adopters of a new common production descriptor, a released SDK, generalized asset acquisition or migrated resource population. Visual asset interpretation remains product-owned. |

The [G3 shared record](https://github.com/Void0312Aurora/Echelon-Forge/issues/545#issuecomment-7917104848)
retains the established Kernel and recommends narrowly scoped references and
owner contracts rather than universal object types. Distinguish content updates
from consumer replacement, independently owned derived products from private
caches, and reference/integrity checks from consumer qualification. Do not
infer a need for a new shared implementation from similar mechanics: a
justified use of an existing supported facility, or no new implementation,
is a valid disposition. General shared code extraction requires two real
compatible consumers under E-F's own criteria. A real product need may inform
an owner review but is not proof of a supported extension or grounds to bypass
these criteria. Neither the G2 nor the G3 records authorize a new product integration.
The common neutral room/laboratory context is a provisional validation design,
not a released artifact; independently testable, read-only visual and resource
fixtures may share that setting without requiring a new backend or shared
mutable test state. Any actual cross-project qualification is separately scoped.

## Application, foundation and integration

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Technical application organization, launch/configuration, ordinary client lifecycle and error handling — Battlespace Application | **Product-specific implementation + ordinary dependency.** Godot's documented node/scene lifecycle [G1] fits generic application organization. Product launch and configuration remain product responsibilities; shared composition needs are evaluated against EF Kernel below. | M0 engine/foundation decision and bounded visual experiment: choose and qualify supported engine build/tooling and application behavior. Product preferences are not technical configuration. |
| External application-lifecycle and runtime availability — E-F for platform scope; Battlespace for product consumption | **Required platform consumption; support gap.** [E1] documents the existing runtime; [E8] documents common scoped lifecycle facilities, not the product's external application-lifecycle contract. The engine's node lifetime is also distinct. | M0: identify required application-facing scope and distribution-form questions, retain unsupported or unqualified needs as M1/M4 compatibility gates. No concrete integration mechanism is selected by this assessment. |
| Common composition, references, dependency ordering, diagnostics and scoped engineering lifecycle — EF Kernel for generic semantics; relevant Battlespace owners for product policy | **Platform consumption priority.** E-F is already based on the Kernel; [E8] documents domain-neutral maintained generic facilities and source/build-tree consumption, and [E4] records integrated migration work. Shared reference and dependency needs warrant using matching facilities rather than reproducing generic mechanics. | M0: determine the actual bounded common needs; qualify direct consumption and its supported revision only when required for the selected M0 work. Otherwise record the support/qualification gap and affected later acceptance gate. Direct use is not a blanket requirement for every module. No installed SDK, plugin loader or cross-release ABI is established. Keep generic foundation, application lifecycle and product-specific policy distinct. |
| Engine/build/extension and export primitives — engine owner; Battlespace chooses and qualifies tooling | **Ordinary external dependency; bounded M0 qualification recorded.** At the M0-B baseline, Godot was selected in direction and pending qualification. Godot's native extensions and export tooling [G2, G3] address generic engine extension and packaging needs. They neither replace E-F nor establish platform compatibility. | M0 foundation: engine/toolchain pinned and bounded desktop qualification accepted (see [subsequent evidence](<#subsequent-scoped-m0-qualification>)). Godot 4.6 investigation documentation bounds version compatibility (older targets generally work on newer minor releases, not conversely; 4.0 is an exception and floating-point precision must match). Export requires templates and can require platform SDKs. Resource archives are not runnable exports. M0 experiment evidence remains bounded; M4 requires actual product build and export qualification. |
| Distributable E-F platform dependency — E-F release engineering, Battlespace consuming owner | **Platform consumption support gap.** [E6] declares a Python distribution at version 0.2.0 (Python 3.10+) and release policy; reviewed public releases were evidence artifacts, not a verified installed game SDK. [E8] documents Kernel source/build-tree scope, not installed package or ABI support. | M0 foundation: assess available owner evidence on consumption/distribution form and version, document gaps. M1/M4: qualify actual compatibility and distributable product. Package metadata does not prove installability, ABI or platform support. |
| Routine development/verification — Battlespace engineering | **Existing local tools + ordinary product engineering.** Maintained source-only link and fixture checks [B1] cover bounded documentation/offline validation; stdlib is sufficient for source-only checks, optional Pillow for image checks. E-F release governance [E6] informs product qualification but is not inherited CI or a product environment lock. | M0 development/verification setup: expand checks only for actual needs. Offline checks do not establish an engine build, platform integration or distribution qualification. |

## World and presentation

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Shared-world visual source — E-F semantic owner; Battlespace presentation acceptance | **Required platform consumption; consuming support gap.** [E1] establishes existing runtime/consumer facilities and platform authority. Actual supported game-facing visual source is not established. World and Dynamics [E2, E9] has an agreed semantic direction and scoped G2 evidence, not a released game contract. | M1 gate: owner-confirmed supported visual source and actual compatibility for the agreed bounded non-combat fixture. Standalone rendering is not platform integration; no competing authoritative local world. |
| Scene, camera behavior, representation, animation and audio — Battlespace World and presentation | **Product-specific implementation + ordinary engine facilities.** Generic scene/camera/animation/audio facilities [G1, G4] fit visual needs. E-F spectator facilities [E3] have a related but distinct product scope; their proposed ADR is not a release contract for this game's presentation. | M0 visual experiment/M1: qualify visual behavior and representation interchange. Candidate consumption of documented platform presentation evidence must respect its scope; game-specific visual mappings and style remain product-owned. |

## Player experience

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Ordinary UI, selection display, accessibility, input and view profiles — Battlespace Player experience | **Product-specific implementation + ordinary engine facilities.** UI/input primitives [G4] support generic application interaction. The product's independently composable profiles and UX are its own responsibilities. | M1: basic selection display and camera/view experience; M2: cohesive interface, input and view profiles; review accessibility within the selected scope, with broader M5 expansion. Local UI does not establish external rights or support. |
| Externally governed participation and information boundaries — E-F contract owner; Battlespace product owner | **Required platform relationship; consuming support/extension review gap.** E-F's accepted Policy ADR [E5] is normative within its owner; Agency [E2, E9] has an agreed semantic direction and declaration-level G2 evidence, not production game-facing support. Product-specific experience must respect those supported boundaries. | M2 gate: owner-reviewed scope and limitations for the approved bounded non-combat increment. Existing normative direction does not establish a product-facing implementation or authorize a new external interface. |

## Assets and content

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Shared resource identity, compatibility, provenance and governance — external resource owners; Battlespace consumer | **Platform consumption/extension requirement; broader capability and support gaps remain.** At the M0-B baseline, Unified Asset Architecture (UAA) [E7, E9] had an agreed common descriptor/reference direction with domain-specific contracts and scoped G2 mechanical evidence, not a frozen schema, production descriptor, SDK or migration authorization. The two optional static verification cases in the [subsequent evidence](<#subsequent-scoped-m0-qualification>) do not establish a general product contract. Common resource governance belongs at the platform boundary. EF Kernel supplies relevant generic facilities [E8], but not a domain-specific asset contract. | M3 gate for claimed shared/UAA compatibility: owner-approved contract and actual qualification. Evaluate existing supported mechanisms before extending; retain shared semantic ownership, not parallel governance. Visual work does not substitute for shared integration. |
| Visual resource interpretation, appearance profiles, asset replacement and product-side validation — Battlespace Assets and content | **Product-specific implementation, with platform contracts and ordinary engine facilities.** Game presentation and visual compatibility are not shared simulation semantics. Engine formats [G5] and local bounded research [B2] are relevant; E-F presentation examples [E3] do not establish a general visual asset SDK. | M1/M3: qualify identity-preserving visual replacement, technical compatibility and supported shared resource references. Keep semantic authority with its platform owner. |
| Model import and ordinary visual creation workflow — Battlespace asset owner; engine/import-tool owners | **Product-specific workflow + ordinary dependency.** Godot 4.6 importer [G5] documents glTF/GLB; direct `.blend` import needs local Blender (3.0+; 3.5+ recommended). Format support does not establish material/rig/animation compatibility. | M0 visual experiment/M3: select versions and exercise rights-cleared examples. Local research is not an approved distribution set. |
| Product-side package metadata, construction, discovery, compatibility/conflict policy and diagnostics — Battlespace Assets and content; common foundations and shared semantics — platform owners | **Product-specific rules + platform consumption + ordinary engine facilities.** EF Kernel documents generic reference/dependency facilities [E8]; prioritize those where semantics match. Broader UAA production resource support remains an owner-reviewed gap [E7, E9]; the [subsequent static qualification](<#subsequent-scoped-m0-qualification>) is narrower. Scope genuinely needed shared coverage without treating every local visual resource as a required UAA asset. Godot PCK/ZIP [G6] is an archive mechanism, not a product package governance or trust model. | M3 gate: distinguish product metadata/admission policy from shared resource governance and common mechanics; qualify actual supported dependencies and diagnostic behavior. Archive loading does not admit arbitrary executable content. |
| External scenario/content facilities and prospective world creation — E-F scenario owner; World Compiler owner unresolved; Battlespace content/creator experience | **Platform consumption candidate and future tool/extension gap.** [E1] documents existing scenario compilation, not a qualified game authoring contract. G3 investigates actual existing owner needs before proposing a separate World Compiler [E9]; no new compiler is a prerequisite for early visual experiments or assumed available. | M3/M4: owner-reviewed external content compatibility where required by product scope; determine prospective tool ownership/support rather than assume availability or duplicate external semantics. |

## Game product

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Menus, onboarding, local preferences, product/session experience — Battlespace Game product | **Product-specific implementation + ordinary dependency.** Engine generic UI [G4] and local config facilities [G7] are suited to local presentation and settings, not platform session semantics. | M4: qualify coherent game product experience and ordinary local preferences. Application owns technical setup; local settings are not externally authoritative saves. |
| Playback experience and existing replay/export facilities — Battlespace Game product for experience, E-F for platform semantics | **Platform consumption candidate; support gap.** [E1, E3] document existing replay/export and spectator material. Product playback experience is product-specific, even where qualified platform facilities are consumed. | M4 gate: establish actual supported playback scope, compatibility and limitations. Playback and authoritative session restoration are different requirements. |
| Authoritative session persistence/restoration — E-F platform semantic owner; product-facing UX owned by Battlespace | **Required platform relationship; support/capability gap.** Replay/export, release policy [E1, E6] and scoped World G2 evidence [E9] do not certify a game save/restore contract. Do not substitute a competing product authority for missing platform support. | M4 gate for reviewed persistence claims: owner-confirm supported scope, compatibility and limitations separately from playback. |
| Product release, distribution, licensing and attribution — Battlespace release/content owners and rights holders | **Product-specific accountability + ordinary engine export.** E-F release policy [E6] provides relevant governance principles; Godot export and license guidance [G3, G8] documents engine facilities/notices. E-F LICENSE is Apache-2.0, Godot MIT; Battlespace has separately accepted the [licensing scope](<../decisions/product-engineering-baseline.md#licensing-and-asset-scope>). | M0 foundation: apply the accepted licensing and dependency governance; verify actual dependencies. M3/M4: review specific dependency artifacts, provenance, attribution, redistribution terms and qualify actual export. No combined license clearance conclusion. |
| Broader platform/multiplayer and expansion — product and relevant platform owners | **Conditional product/consumption requirements.** Roadmap M5 is a candidate direction, not an approved multiplayer or broader platform contract. Existing generic facilities do not establish supported expanded scope. | M5: determine reviewed scope, platform dependencies, extension needs and evidence before commitment; do not impose speculative M0/M1 requirements. |

## Creator tooling

| Required responsibility and owner | Platform assessment / evidence and rationale | Limits and affected phase |
| --- | --- | --- |
| Asset/scene preview, editing workflows and presentation of diagnostics — Battlespace Creator tooling | **Product-specific implementation + ordinary engine tools.** Godot editor/import plugins [G9] provide generic editor facilities. Local art checks [B2] remain applicable to the same research scope, not a production SDK. Creator tooling consumes Assets and content's rules and any qualified shared resource contracts without creating another admission owner. | M3 gate: demonstrate a rights-cleared creator workflow and supported inputs/limitations under agreed visual and shared content contracts. |

## Evidence references

The links below identify the evidence inspected. They establish documented scope
and decision status, not an independent behavioral qualification.

### E-F

- **E1:** [Architecture overview](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/docs/architecture/overview.md) and [repository introduction](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/README.md). Sections on topology and Python layer responsibilities document existing runtime, scenario and replay/export facilities.
- **E2:** [World and Dynamics #545](https://github.com/Void0312Aurora/Echelon-Forge/issues/545) and [Agency #549](https://github.com/Void0312Aurora/Echelon-Forge/issues/549), open umbrella RFCs with agreed semantic direction: [common decisions](https://github.com/Void0312Aurora/Echelon-Forge/issues/545#issuecomment-7915722225), [Agency design](https://github.com/Void0312Aurora/Echelon-Forge/issues/549#issuecomment-7915727288), [common G1 closeout](https://github.com/Void0312Aurora/Echelon-Forge/issues/545#issuecomment-7916071057) and [Agency G1 closeout](https://github.com/Void0312Aurora/Echelon-Forge/issues/549#issuecomment-7916078072). See [E9] for scoped G2 and G3 status.
- **E3:** [Documentation map](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/docs/README.md), [spectator presentation ADR](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/docs/architecture/standards/spectator_presentation_boundary_adr.md) (proposed scope linked to [#492](https://github.com/Void0312Aurora/Echelon-Forge/issues/492)). Existing examples are scoped evidence, not game-facing contracts.
- **E4:** [Maintained composition migration reference](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/docs/reference/architecture/composition_migration.md), migration disposition; [#558 final maintainer decision](https://github.com/Void0312Aurora/Echelon-Forge/issues/558#issuecomment-7909900645). K0–K7 accepted at the original integrated revision; historical receipts are not fresh product/CI evidence.
- **E5:** [Accepted Policy ADR](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/docs/decisions/policy_observation_action_contract_adr.md), referencing [#365](https://github.com/Void0312Aurora/Echelon-Forge/issues/365). Normative within E-F, not a game support receipt.
- **E6:** [Release and dependency policy](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/docs/specifications/engineering/release_and_dependency_policy.md), [package metadata](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/pyproject.toml), [LICENSE](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/LICENSE), [third-party notices](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/THIRD_PARTY_NOTICES.md). Original release observations are recorded in the review PR, not a maintained release count.
- **E7:** [UAA #564](https://github.com/Void0312Aurora/Echelon-Forge/issues/564), open umbrella RFC; [UAA agreed semantic design](https://github.com/Void0312Aurora/Echelon-Forge/issues/564#issuecomment-7915734888) and [G1 closeout](https://github.com/Void0312Aurora/Echelon-Forge/issues/564#issuecomment-7916083829). Distinguishes common resource governance from domain semantics; see [E9] for qualification and investigation.
- **E8:** [Native kernel foundation owner README](https://github.com/Void0312Aurora/Echelon-Forge/blob/b8628a874a35f5fce4045e2583d34fb3f87eec1c/native/kernel/README.md), Ownership and public targets and Standalone configuration; documented source/build-tree generic facilities and explicit distribution/extension boundary. This is not an installed SDK or consumer qualification record.
- **E9:** 2026-12-21 scoped G2 decisions: [World/shared closeout](https://github.com/Void0312Aurora/Echelon-Forge/issues/545#issuecomment-7916727628), [Agency](https://github.com/Void0312Aurora/Echelon-Forge/issues/549#issuecomment-7916734516), [UAA](https://github.com/Void0312Aurora/Echelon-Forge/issues/564#issuecomment-7916742754). G3 design investigation: [common/World](https://github.com/Void0312Aurora/Echelon-Forge/issues/545#issuecomment-7917104848), [Agency](https://github.com/Void0312Aurora/Echelon-Forge/issues/549#issuecomment-7917110169), [UAA](https://github.com/Void0312Aurora/Echelon-Forge/issues/564#issuecomment-7917114772). These records use the pinned baseline above; cited tests are owner-reported, not independently rerun by Battlespace.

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
candidate engine documentation. It does not prove external behavioral
compatibility, product build/export, or third-party artifact clearance.
This assessment alone does not freeze an engine version, dependency form,
external interface or code layout. Accepted technology and governance directions
are recorded in the separate product engineering decision. The subsequent
qualified product evidence below is additive to the M0-B investigation; it
does not refresh every upstream source or close every remaining consuming gap.

M0-A and M0-B were reconciled through the reviewed architecture/assessment
baseline; retain scope and gap ownership as foundation work advances. An
unresolved upstream contract is not a blanket prerequisite to engine evaluation, local engineering setup or
standalone non-combat art and read-only visual experiments. Do not design
a temporary replacement platform; identify actual supported scope and
keep separate evidence for later product integration. Consider
owner-supported platform facilities and extension mechanisms first; evaluate engine, release and consuming compatibility
separately. Missing shared facilities or unsupported scope require a platform
owner decision; product-only responsibilities retain their own owner. Classify each unresolved shared requirement as missing capability, support or
qualification evidence before proposing any owner-side implementation work.
Keep the later phase gates visible; change scope only through the owning review. Any early technical check uses small synthetic, non-combat
fixtures and states its supported scope. No external implementation has been
modified.

## Subsequent scoped M0 qualification

M0 closeout was reviewed at Battlespace main
[`915108a`](https://github.com/Void0312Aurora/echelon-battlespace/tree/915108ab49feea923df087f7b9f68b31f836ed58).
The following product evidence records the limited qualification achieved after
M0-B, without representing a new survey of upstream main:

- **Engine/toolchain:** the [Godot development guide](<../guides/godot-development.md>)
  and [toolchain pin](<../../game/toolchain.json>) identify the actual stock Godot
  4.8 stable dependency, matching export templates and desktop x86_64 targets.
  [PR #13](https://github.com/Void0312Aurora/echelon-battlespace/pull/13) records
  native desktop qualification; M0-D's [graphical evidence](https://github.com/Void0312Aurora/echelon-battlespace/pull/18#issuecomment-7931293614)
  records bounded source visual feasibility on both Windows and Linux. The
  [M0-D acceptance](https://github.com/Void0312Aurora/echelon-battlespace/issues/9#issuecomment-7931577505)
  distinguishes hosted graphical observations from representative hardware
  performance and physical interaction, which remain follow-up work in
  [#19](https://github.com/Void0312Aurora/echelon-battlespace/issues/19). These are
  foundation and fixture receipts, not a full desktop release qualification.
- **Optional external resource check:** [E-F #617](https://github.com/Void0312Aurora/Echelon-Forge/pull/617)
  supplied the static verifier consumed in [Battlespace #16](https://github.com/Void0312Aurora/echelon-battlespace/pull/16)
  and reused for a second fixture input in [#17](https://github.com/Void0312Aurora/echelon-battlespace/pull/17).
  The [fixture's preflight instructions](<../../game/fixtures/reference_room/README.md#optional-shared-resource-preflight>)
  own the two actual selections and command prerequisites. Reviewed scope is
  the source descriptor metadata and exact raw-byte verification of the selected
  original lamp and texture files; invoking the optional check requires a
  separately supplied E-F checkout. It is not a runtime or default validation
  dependency, an engine import or rendering receipt, a rights determination, or
  general platform/UAA production qualification. The broader M3 consuming gate
  remains unaffected.
