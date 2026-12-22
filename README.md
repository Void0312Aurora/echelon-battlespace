# Echelon: Battlespace

> A customizable, world-driven simulation game built around hierarchical human and AI interaction.

**Repository:** `echelon-battlespace`  
**Project status:** [M0 architecture and foundation](https://github.com/Void0312Aurora/echelon-battlespace/milestone/1) accepted and closed within its reviewed scope; [M1 World Presentation](https://github.com/Void0312Aurora/echelon-battlespace/milestone/2) approved and in progress\
**Engine direction:** Godot 4, stock engine first (4.8 stable pinned; bounded Windows and Linux x86_64 native export and graphical feasibility evidence accepted)\
**Simulation backend:** [Echelon-Forge](https://github.com/Void0312Aurora/Echelon-Forge)

Echelon: Battlespace is a game product and presentation of the Echelon-Forge (E-F) platform. Its repository is independently maintained, but its architecture is platform-dependent. It is not intended to be constrained to a conventional RTS/FPS genre boundary.

The central idea is that a player can participate in a simulated world at different decision levels: issuing high-level organizational commands, controlling a formation, or directly controlling an individual unit. Human input is treated as one possible decision source for an Agent/Policy interface, alongside scripted, learned, or other custom policies.

The camera, interaction method, control scope, and visual representation should remain independently composable.

## Project direction

The project aims to explore:

- **A shared simulation world:** consume the authoritative world state and dynamics provided by Echelon-Forge rather than reimplementing domain simulation in the game client.
- **Hierarchical interaction:** let a human participate at different Agent/Policy decision positions, subject to observation and authority contracts.
- **Decoupled interaction dimensions:** control scope, observation perspective, input device, and visual representation are independent choices.
- **Multiple representations:** map symbols, spritesheets, billboards/impostors, layered sprites, and 3D meshes may represent the same semantic world object at different scales or contexts.
- **Deep customizability:** scenarios, content, models, textures, materials, shaders, animation, UI, interaction profiles, and advanced rendering extensions should have explicit extension boundaries.
- **Community creation:** provide stable asset/content contracts and validation tools so independently created resources can be composed safely and predictably.

## Architectural boundary

Echelon-Forge is the required platform, not an optional component source. Its
shared semantic authority and common EF Kernel foundation are part of the
product's architecture. Battlespace consumes supported platform facilities and
considers extensions through their owning contracts; it does not assume that
every client module must link the Kernel directly or that every proposed
facility is already available. This repository owns player-facing and
product-specific responsibilities, including:

- observation and interaction adapters;
- camera, view, and control interfaces;
- visual representation resolution and rendering;
- asset import, validation, packaging, and mod discovery;
- game UI and presentation.

The client must not silently become the authority for simulation state.
Visual changes must not implicitly alter authoritative simulation semantics.
Where a requirement belongs to the shared platform, investigate existing
facilities first; record missing or unqualified capabilities with their platform
owner rather than establishing a parallel product implementation by default.

A separate World Compiler / world-generation project is being considered, but its repository boundary and contracts have not yet been decided. This project should avoid depending on a particular generator or terrain source prematurely.

## Initial design principles

1. **Simulation truth is separate from presentation.**
2. **Human input must respect the supported authority boundary; the concrete Policy-facing integration remains subject to contract review.**
3. **Control scope is independent of camera perspective and representation.**
4. **Visual representation is replaceable and may be 2D, 2.5D, impostor-based, or 3D.**
5. **Custom content is composed through explicit contracts, not filename conventions or load-order accidents.**
6. **Prefer stock Godot and GDExtension first; only consider an engine fork when a demonstrated requirement cannot be met through supported extension points.**
7. **Do not assume every world object needs a production-quality 3D model or first-person representation.**

## Early prototype direction

After the M0 foundation work, M1 and subsequent candidate prototype phases should establish the integration and interaction model rather than content volume:

- load and visualize a small E-F-driven world;
- inspect and select semantic entities;
- expose at least one human-controlled Agent through a Policy-compatible adapter;
- switch between organizational commands and individual-unit control;
- use a low-cost representation such as sprites or impostors where appropriate;
- demonstrate that a visual asset can be replaced without changing simulation truth.

M1 is active; subsequent candidate milestones are tracked in the Roadmap. The exact external integration mode, first integrated scenario and production visual details remain open; platform consumption requirements, extension candidates and gaps are tracked separately. Early verification uses bounded synthetic, non-combat fixtures.

## Repository status

The repository includes a minimal stock Godot application foundation that loads a neutral room independently of external platform services. M0 application and visual acceptance covers that foundation and the bounded reference fixture, not representative hardware performance or physical interaction. Those observations were explicitly deferred to [#19](https://github.com/Void0312Aurora/echelon-battlespace/issues/19). See the [M0-D acceptance disposition](https://github.com/Void0312Aurora/echelon-battlespace/issues/9#issuecomment-7931577505) for the evidence and limits. The repository does **not** yet contain a playable game, a stable SDK, a finalized asset contract, a production-ready mod system, or a qualified full desktop release. Statements above describe project intent, not implemented capabilities.

See:

- [Godot development and desktop export](<docs/guides/godot-development.md>) — acquire the pinned engine and run the minimal project.
- [Development and validation](<docs/guides/development-validation.md>) — run the applicable engineering checks.
- [Documentation map and authority](<docs/README.md>)
- [Development roadmap](<docs/reference/roadmap.md>)
- [Architecture baseline](<docs/architecture/overview.md>)
- [Accepted product engineering decisions](<docs/decisions/product-engineering-baseline.md>)
- [Platform consumption and dependency assessment](<docs/reference/external-dependencies.md>)
- [Contribution and maintenance rules](<CONTRIBUTING.md>)
- [Local results and retained evidence](<artifacts/README.md>)
- [Architecture RFC](https://github.com/Void0312Aurora/echelon-battlespace/issues/1)

The art research currently verifies a fixed-community-mesh multi-view rendering method,
not a mother-vehicle reconstruction or a production-ready game asset. Historical
failed experiments and corrected interpretations are retained with the results.
The results directory is local-only: Git excludes its contents except a lightweight
README. Research images, models, archives, and run evidence are not uploaded with
the source repository, and source-only clones do not include them.

## License

Project-owned software is licensed under [Apache-2.0](<LICENSE>). Published project-owned art is dedicated under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/); project-owned written documentation is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party materials keep their applicable terms. Branding and material with unresolved rights are not included by default. See the [accepted licensing scope](<docs/decisions/product-engineering-baseline.md#licensing-and-asset-scope>) for exceptions and publication boundaries.
