# Architecture Overview

**Status:** M0 architecture baseline accepted by maintainer; specific technical
choices remain subject to their decision records and qualification. This is
not an implemented API or approved implementation specification.

Echelon: Battlespace is a highly customizable game product and presentation
of the Echelon-Forge (E-F) platform. A separate repository is a maintenance
boundary, not a second platform architecture. Its product goals include
independently composable participation, view, interaction and presentation,
and independently authored content. It is not a competing simulation
implementation or restricted to one conventional game genre.

This overview owns enduring responsibilities and boundaries. The
[architecture RFC](https://github.com/Void0312Aurora/echelon-battlespace/issues/1)
owns the discussion; the [roadmap](<../reference/roadmap.md>) owns phased
product outcomes; the [platform consumption assessment](<../reference/external-dependencies.md>)
owns availability, extension evidence, consumption limitations and capability gaps. At this baseline the
repository has documentation, art research and offline validation tools, but no
playable client, accepted production asset contract or qualified game integration.

### Decision status

| Topic | Status at this baseline |
| --- | --- |
| E-F platform consumer and separate repository boundary | Maintainer-confirmed product placement; the RFC, roadmap and M0 work items record its scope. |
| External simulation authority, replaceable presentation, and explicit extension boundaries | Existing design principles in the RFC and roadmap; accepted as architectural principles, not implemented contracts. |
| Logical responsibilities below | Accepted logical architecture baseline, not a code or deployment layout. |
| Godot 4; stock engine before an engine fork | Accepted engineering direction; exact version and suitability require qualification. See the [product engineering decision](<../decisions/product-engineering-baseline.md>). |
| E-F and EF Kernel platform foundation | Required architectural dependency, inherited through E-F; direct use of matching generic facilities is a priority candidate, not a decision to link every module. |
| World, UAA and Agency upstream architecture | Maintainer-agreed semantic directions in E-F; scoped qualification and unresolved product support are tracked in the [platform assessment](<../reference/external-dependencies.md#upstream-rfc-maturity-and-joined-design-investigation>). |
| Specific supported contracts, version/distribution form, hosting mode, lifecycle and package interoperability | Unresolved; assess existing platform mechanisms and owner evidence before selecting them. |
| Additional close-up views, larger-scale multiplayer, production content volume | Optional or deferred according to the roadmap, not conditions for the first prototype. |

The project RFC remains open; later Roadmap phases remain candidates. The
[accepted product engineering directions](<../decisions/product-engineering-baseline.md>)
record durable technology and governance choices. The reviewed baseline and
accepted decisions do not approve a specific unqualified implementation
contract. Accepted decisions in E-F remain authoritative within E-F, but do not establish Battlespace
integration or compatibility. Record independently necessary durable decisions
only after maintainer approval.

## 1. System boundary

The architecture starts from E-F as the required platform, not from a
standalone game searching for optional reusable components.

- **E-F owns authoritative shared semantics and execution.**
- **EF Kernel is the platform's common, domain-neutral engineering foundation.**
  Battlespace inherits this architectural dependency through E-F. Where a
  product engineering requirement matches an existing supported generic
  facility, prioritize consuming it instead of inventing a parallel mechanism.
  Explicit direct dependencies are subject to actual consuming scope, build and
  compatibility evidence.
- **Battlespace owns product-specific presentation, interaction experience,
  visual content and creator experience, application and game product duties.**
  Consuming or extending a platform facility does not transfer its semantic
  ownership to the game.
- A product-facing integration boundary must respect the supported platform
  contracts; the game must not create a second authority for shared semantics.

The product assessment distinguishes mandatory platform consumption, supported
extension candidates, unresolved platform support or capability gaps, and
independent product-specific implementation. Ordinary engine/asset/tool
dependencies are assessed separately. A missing platform facility is an
owner-reviewed gap, not automatic permission for a parallel framework.

Whether E-F is hosted in-process or as a separate process is an implementation decision to be made from build complexity, deployment requirements, and measured performance. The integration boundary should remain stable across either choice.

### 1.1 Logical responsibilities

The workstreams below are logical responsibilities, not mandatory packages,
services, repositories, or parallel implementation commitments.

| Responsibility | Battlespace ownership | High-level dependency / boundary |
| --- | --- | --- |
| Application, foundation and integration | Product application organization, technical/build/launch configuration, local application lifecycle, platform consumption and engineering verification. | Consume matching EF Kernel generic facilities where qualified; platform runtime and application-facing support retain E-F ownership. Product preferences are not technical configuration. |
| World and presentation | Visual scene organization, camera behavior, representations, animation, rendering, audio and visual performance. | Display consumes the agreed, supported source; visual state is not authoritative world state. Asset compatibility is owned by Assets and content; player-facing view settings are owned by Player experience. |
| Player experience | UI, selection, accessibility, input and view profiles, player-facing interaction experience. | The backend's documented information and interaction boundaries retain their own authority. No specific external player-facing interface is established by this baseline. |
| Assets and content | Visual resource interpretation, import and validation, appearance profiles, product-side package metadata, discovery, packaging, product conflict/compatibility policy and diagnostics. | Shared resource governance and generic matching reference/dependency facilities remain platform-owned; consume or extend them within supported scope. Product-specific admission rules remain with Assets and content, used by Creator tooling. |
| Game product | Product/session experience, menus, onboarding, local preferences, supported save/playback experience, release and distribution. | Application owns technical launch/build configuration; external session and persistence semantics retain their respective owners. Release qualification consumes engineering and content evidence. |
| Creator tooling | Editor workflows, asset/scene previews, content creation and presentation of import/validation diagnostics. | Consume the validation and package rules owned by Assets and content. Engine tools, supported content contracts and rights constrain usable inputs and outputs. |

Application responsibilities coordinate the product experience; presentation
and UI use the agreed external source rather than establish a separate world.
Assets and content is the owner of product-side visual compatibility and
package rules. Creator tooling and the game UI present the resulting diagnostics,
rather than performing independent admission decisions. Application owns
technical setup and build/launch configuration; Game product owns preferences,
menus and session experience. Player experience owns configurable view and input
profiles, and World and presentation owns rendering behavior.
The surface used by creators must not gain authority simply because an asset
or extension is imported. No engine-specific representation may become the
owner of shared object identity or semantics.

### 1.2 External ownership and integration evidence

Battlespace owns product integration and qualification; E-F owns its platform
facilities and extension contracts. A matched shared requirement first seeks
an existing supported platform mechanism. If the contract is not available or
its supported scope is uncertain, record the gap and require the platform
owner's decision. Product-specific responsibilities can use ordinary engine
primitives without assuming the game is independent of the platform. Similar
behavior alone does not establish supported consumption or extension.
Review missing mandatory dependencies explicitly: retain them as affected-phase
blockers or obtain a maintainer-reviewed scope decision.
A standalone rendering or UI experiment is not an integrated product pass.

The revised upstream RFCs agree on common identity, ownership, composition
and lifecycle principles. Preserve logical resource identity separately from
content revisions, and distinguish presentation from shared semantics.
Use existing generic mechanisms only where their contracts match; distinguish
shared resource governance from consumer-specific interpretation and
qualification. A resource update is not automatic live replacement. Prefer
explicit owner contracts to a universal object, asset or lifecycle framework.
Upstream accepted directions and scoped qualification inform the baseline,
but are not an SDK or supported product interface. The maintained assessment
owns changing upstream status and evidence, not this architecture overview.
Keep the E-F authority boundary separate from engine-specific presentation,
and defer selection of concrete transport, deployment, package and lifecycle
contracts to the appropriate later reviews. No change to an external owner
is authorized by this document.

## 2. Orthogonal interaction dimensions

Traditional game labels often bundle several independent decisions. This project should keep them separate.

| Dimension | Examples |
| --- | --- |
| Decision source | Human, scripted policy, learned policy, LLM-backed policy, external service |
| Control scope | Strategic/operational, formation, individual entity |
| Observation perspective | Global map, tactical top-down, isometric, third-person, first-person |
| Input modality | Mouse, keyboard, controller, touch, external interface |
| Representation | Symbol, sprite, layered sprite, billboard/impostor, mesh, specialized view |

A combination is valid when the relevant observation, action, authority, and presentation contracts are satisfied. No dimension should force a particular value in another dimension.

## 3. Human interaction as a decision source

**Status:** Existing RFC direction; the specific external integration contract remains unresolved.

Human input should enter the simulation through an adapter that implements the appropriate Agent/Policy-facing contract.

Conceptual flow:

```text
Human device input
    -> Game input adapter
    -> Human decision adapter / Policy
    -> Agent action and authority boundary
    -> E-F runtime
    -> Authoritative world state
```

The client should not translate raw input directly into writes to authoritative simulation state.

A player may occupy different decision positions without changing the underlying world:

- issue organizational or mission-level commands;
- control a formation or subordinate Agent;
- directly control an individual entity.

Control handoff needs explicit semantics: policy suspension or replacement, authority limits, parent-command behavior, and restoration of the previous policy. These are open design questions.

## 4. Observation and authority

**Status:** Architectural principle, not a verified client-facing capability.

Observation is not equivalent to unrestricted access to the world state.

The client should render and expose only information admitted to the relevant player role or Agent. Different control positions may have different observation and action contracts.

The architecture should distinguish:

- authoritative world state;
- observations available to a human or Agent;
- internal Agent state such as memory or belief;
- proposed actions;
- actions admitted by authority and runtime contracts.

## 5. Representation system

A semantic world object may have multiple visual representations. Representation is a client-side interpretation of world identity, state, geometry, and presentation metadata; it is not the owner of simulation truth.

Candidate representation families:

- map symbols and tactical markers;
- directional spritesheets and animated sprites;
- layered sprites (for independently articulated parts);
- billboards and impostors;
- low- or high-detail meshes;
- specialized first-person or close-up views.

Representation selection may depend on view context, distance, object role, available assets, and performance budget. Switching representation must not change the object's authoritative identity or simulation state.

A first-person view is optional, not a foundational requirement. Individual-unit control can be presented through a top-down or pseudo-3D view.

## 6. Asset and visual compatibility

The project should distinguish semantic content from visual assets.

Preserve the distinction between shared resource governance and visual
interpretation, including compatibility with the shared UAA direction.
The [dependency reference](<../reference/external-dependencies.md#assets-and-content>)
owns UAA maturity, shared-resource extension candidates and capability-gap evidence. Do not introduce a competing semantic
asset owner or assume an unreviewed shared package contract. The game owns its
visual compatibility and presentation tooling.

A visual asset contract may eventually describe:

- geometry, scale, origin, orientation, and coordinate conventions;
- material slots and texture semantics;
- skeleton profiles, animation slots, and attachment points where relevant;
- LODs and representation variants;
- visual-state bindings;
- package identity, version, dependencies, and compatibility declarations.

Visual compatibility has several distinct concerns:

1. Technical compatibility: file formats, units, UVs, normals, material interfaces.
2. Spatial compatibility: texel density, tiling, seams, and texture boundaries.
3. Rendering compatibility: shader requirements, color spaces, lighting assumptions, and render-pipeline support.
4. Art-direction compatibility: palette, detail density, proportions, and visual style.

The project should provide importers, validation, preview scenes, diagnostics, and documented profiles. It cannot guarantee that arbitrary community assets will be aesthetically compatible.

Visual material properties must remain distinct from simulation properties. Replacing a wall texture must not silently change its physical or semantic properties.

## 7. Customization surface

Customization should be tiered rather than treated as one unrestricted mod interface.

| Tier | Extension surface | Intended users |
| --- | --- | --- |
| Scenario | Initial conditions, factions, objectives, rules | Players and scenario authors |
| Content | Semantic object definitions and reusable assemblies | Advanced creators |
| Assets | Models, sprites, textures, animation, audio | Artists |
| Visuals | Materials, shaders, visual profiles, effects | Technical artists |
| Interaction | UI, HUD, camera and control profiles | UI/gameplay developers |
| Simulation | Policies and approved E-F extensions | Programmers and researchers |
| Rendering/engine | Renderer extensions or custom engine builds | Advanced developers |

Packages need explicit identity, versions, dependencies, conflicts, and load/override rules. Arbitrary code and shaders must not be treated as trusted merely because they are distributed as a mod package. Sandboxing, permissions, and resource budgets remain open design topics.

## 8. Engine strategy

Godot 4 is the accepted engine direction. The
[product engineering baseline](<../decisions/product-engineering-baseline.md>)
owns stock-engine-first, language, desktop and qualification decisions.
Exact engine/tool versions and renderer remain to be qualified. Native
extensions are not mandatory; use them for demonstrated, supported needs.
No concrete external integration mechanism is selected here.

## 9. World creation and external tools

A dedicated world-generation/compiler toolchain is under consideration. It should not be assumed to be part of this repository or coupled to Godot.

Potential inputs include external geospatial data, procedural generators, manual authoring, and community packages. The output should preserve semantic world data separately from engine-specific visual resources.

The need for a separate World Compiler is under upstream design investigation; do not assume it exists or is required. Its scope and relation to existing facilities remain with the E-F owners. This project should not duplicate or redefine E-F contracts unilaterally.

## 10. Open architectural questions

- What is the minimal stable E-F client contract?
- Which E-F observation/action and authority contracts are required for human control?
- How should control handoff between Human Policy and automated Policy work?
- What is the first representation contract that supports both sprites and meshes?
- How should spritesheet direction, animation state, layered articulation, and impostor capture be described?
- How should visual state be derived from authoritative world state?
- Which asset validation checks can be automated reliably?
- How should package dependencies, conflicts, permissions, and overrides work?
- What is the smallest useful editor and mod SDK?
- Which capabilities genuinely require engine source changes?

The platform assessment records consumption requirements, available
extension directions, unresolved owner decisions and affected milestones.
Qualify the selected engine and initial desktop targets during foundation work; resolve visual compatibility and
creator contracts against bounded, rights-cleared examples rather than a
speculative all-purpose SDK. M0 verification uses small synthetic, non-combat
fixtures and records what is and is not integrated.

See the project RFC for the discussion scope and decision process. Treat
unresolved decisions as such until they are reviewed; do not create duplicate
ADRs for principles already owned by another document.
