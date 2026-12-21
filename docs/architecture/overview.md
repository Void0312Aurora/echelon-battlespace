# Architecture Overview

**Status:** M0 architecture baseline, proposed for maintainer review. The
product direction is established in the project documents; technical choices
remain subject to their decision records. This is not an implemented API or
approved implementation specification.

Echelon: Battlespace is an independent, highly customizable game product built
around a shared Echelon-Forge (E-F) world. Its goal is to make participation,
view, interaction and presentation independently composable, while enabling
independently authored content. It is not a competing simulation implementation
or restricted to one conventional game genre.

This overview owns enduring responsibilities and boundaries. The
[architecture RFC](https://github.com/Void0312Aurora/echelon-battlespace/issues/1)
owns the discussion; the [roadmap](<../reference/roadmap.md>) owns phased
product outcomes; the [external dependency reference](<../reference/external-dependencies.md>)
owns the evidence and limitations of external facilities. At this baseline the
repository has documentation, art research and offline validation tools, but no
playable client, accepted production asset contract or qualified game integration.

### Decision status

| Topic | Status at this baseline |
| --- | --- |
| Product direction and independent project boundary | Established project direction; see the RFC and roadmap. |
| External simulation authority, replaceable presentation, and explicit extension boundaries | Existing architectural principles; preserve them in subsequent proposals. |
| Logical responsibilities below | Proposed baseline for maintainer review, not a code or deployment layout. |
| Godot 4; stock engine before an engine fork | Preferred candidate and engineering preference, not a version or implementation commitment. |
| Specific external contracts, hosting mode, lifecycle and package interoperability | Unresolved; require owner evidence and later review. |
| Additional close-up views, larger-scale multiplayer, production content volume | Optional or deferred according to the roadmap, not conditions for the first prototype. |

Accepted decisions in E-F remain authoritative within E-F, but do not by
themselves establish Battlespace integration or compatibility. New durable
decisions are recorded only after maintainer approval.

## 1. System boundary

The project is a player-facing consumer of Echelon-Forge (E-F).

- **E-F owns authoritative simulation state and simulation dynamics.**
- **The game client owns presentation, player input, observation interfaces, and game-specific interaction.**
- A client adapter translates between the E-F contracts and the game-facing systems.
- The game must not create a second, conflicting authority for simulation truth.

Whether E-F is hosted in-process or as a separate process is an implementation decision to be made from build complexity, deployment requirements, and measured performance. The integration boundary should remain stable across either choice.

### 1.1 Logical responsibilities

The workstreams below are logical responsibilities, not mandatory packages,
services, repositories, or parallel implementation commitments.

| Responsibility | Battlespace ownership | High-level dependency / boundary |
| --- | --- | --- |
| Application, foundation and integration | Application organization, configuration, launch, dependency compatibility, lifecycle experience and validation. | External runtime and supported data-source contracts remain owned by E-F; engine/runtime choices remain open. |
| World and presentation | Visual scene organization, camera, representations, animation, rendering, audio and visual performance. | Display consumes the agreed, supported source; visual state is not authoritative world state. Engine capabilities and visual assets are dependencies. |
| Player experience | UI, selection, accessibility, input and view profiles, player-facing interaction experience. | The backend's documented information and interaction boundaries retain their own authority. No specific external player-facing interface is established by this baseline. |
| Assets and content | Visual resource interpretation, import, validation, appearance profiles, package discovery and creator-facing compatibility diagnostics. | External semantic content and shared resource governance remain with their respective owners; UAA is a direction, not a released contract. |
| Game product | Product configuration, menus, onboarding, scenarios and sessions at the player-facing level, preferences, supported save/playback experience and distribution. | Availability and semantics of externally owned data, session and persistence facilities must be established separately. |
| Creator tooling | Asset/scene previews, authoring experience, visual validation, import diagnostics and community creation workflows. | Engine tools, supported content contracts and third-party rights constrain usable inputs and outputs. |

Application responsibilities coordinate the product experience; presentation
and UI use the agreed external source rather than establish a separate world.
Creator tooling and assets share the product's visual compatibility rules.
The surface used by creators must not gain authority simply because an asset
or extension is imported. No engine-specific representation may become the
owner of shared object identity or semantics.

### 1.2 External ownership and integration evidence

Battlespace owns its product integration and qualification, not the independent
implementation responsibilities of E-F, Godot, future world-authoring tools
or other dependencies. The dependency reference distinguishes maintained
upstream capabilities, accepted decisions, proposals and unverified
compatibility. Review missing mandatory dependencies explicitly: retain them
as affected-phase blockers or obtain a maintainer-reviewed scope decision.
A standalone rendering or UI experiment is not an integrated product pass.

E-F is undergoing its own architectural changes. The accepted upstream
decisions and existing tools are useful evidence, not an SDK guarantee.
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
interpretation. E-F's [UAA RFC](https://github.com/Void0312Aurora/Echelon-Forge/issues/564)
records the proposed resource-governance direction. It is not a frozen asset
schema or a supported SDK. Do not introduce a competing semantic asset owner or
freeze a shared package format on that assumption. The game owns its visual
compatibility and presentation tooling.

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

Godot 4 is the current preferred candidate because of its open-source license, C++ extension support, and accessible editor/tooling. This is not yet a frozen decision.

Initial preference:

- use stock Godot APIs where possible;
- use GDExtension for native integration and specialized functionality;
- keep the E-F bridge independent from Godot-specific presentation code;
- avoid a long-lived engine fork until profiling or a concrete feature demonstrates that supported extension points are insufficient.

## 9. World creation and external tools

A dedicated world-generation/compiler toolchain is under consideration. It should not be assumed to be part of this repository or coupled to Godot.

Potential inputs include external geospatial data, procedural generators, manual authoring, and community packages. The output should preserve semantic world data separately from engine-specific visual resources.

The boundary between a future World Compiler and E-F's existing Scenario Compiler must be designed with E-F maintainers; this project should not duplicate or redefine E-F contracts unilaterally.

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

The dependency reference records which external questions need owner review
and which milestones they affect. Resolve engine and initial supported
development targets during foundation work; resolve visual compatibility and
creator contracts against bounded, rights-cleared examples rather than a
speculative all-purpose SDK. M0 verification uses small synthetic, non-combat
fixtures and records what is and is not integrated.

See the project RFC for the discussion scope and decision process. Treat
unresolved decisions as such until they are reviewed; do not create duplicate
ADRs for principles already owned by another document.
