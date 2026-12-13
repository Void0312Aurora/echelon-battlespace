# Initial Roadmap

**Status:** Exploratory. No milestone below is approved as a delivery commitment.

The roadmap prioritizes architectural proof over content volume. It is expected to change as the RFC discussion resolves boundaries and dependencies.

## M0 — Repository and contract discovery

- [ ] Record the current E-F revision and identify supported client-facing observation/action interfaces.
- [ ] Inspect Agent, Policy, authority, runtime lifecycle, and state publication contracts.
- [ ] Identify what can be consumed without changing E-F and what requires a separate E-F RFC.
- [ ] Decide the initial engine and integration mode based on a small technical spike.

**Exit evidence:** A documented integration boundary and a minimal end-to-end data-flow proposal.

## M1 — World viewer

- [ ] Load a small, deterministic test world through the agreed E-F boundary.
- [ ] Display entity identity, position, and selected state.
- [ ] Support camera movement, pause/step, and basic inspection.
- [ ] Use placeholder geometry or symbols; do not block on final art.

**Exit evidence:** The displayed world is derived from E-F state rather than a separately scripted client-side simulation.

## M2 — Human Policy adapter

- [ ] Select an Agent/decision position for human control.
- [ ] Translate device input into contract-valid observations and actions.
- [ ] Enforce observation and authority boundaries.
- [ ] Define safe handoff and restoration behavior for automated Policy implementations.

**Exit evidence:** Human input participates through the agreed decision contract; the client does not write authoritative state directly.

## M3 — Orthogonal interaction prototype

- [ ] Demonstrate organizational commands and individual-unit control.
- [ ] Demonstrate that control scope can change independently of camera perspective.
- [ ] Demonstrate at least two representation types for the same semantic object.
- [ ] Keep first-person rendering optional.

**Exit evidence:** One world supports different human decision positions and presentation profiles without duplicating simulation logic.

## M4 — Representation and asset pipeline

- [ ] Import a third-party model and a directional sprite asset.
- [ ] Define an initial representation binding format.
- [ ] Validate scale, UVs, material channels, texture color-space settings, and package metadata where feasible.
- [ ] Demonstrate replacement of visual assets without changing simulation semantics.

**Exit evidence:** A small external asset pack can be imported, diagnosed, and used in the prototype.

## M5 — Scenario and customization prototype

- [ ] Load a scenario/content package without recompiling the client.
- [ ] Establish package identity, versioning, dependency, and conflict behavior.
- [ ] Document trusted versus untrusted extension types.
- [ ] Add a minimal authoring workflow only after the underlying contracts are stable.

**Exit evidence:** A creator can change a bounded set of world/game content using documented interfaces.

## Deferred

- Full land/sea/air mechanism coverage.
- Production-quality character creation and animation pipeline.
- Full custom renderer or long-lived Godot fork.
- Large-scale multiplayer.
- Public mod marketplace or distribution service.
- General-purpose World Compiler implementation.

These are not ruled out; they are intentionally deferred until the core integration and customization boundaries are proven.
