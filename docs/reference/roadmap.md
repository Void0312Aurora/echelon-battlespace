# Development Roadmap

**Status:** M0 accepted and closed; M1 approved and in progress. M2 and later
milestone scope and ordering remain proposals, not release dates or implementation commitments.

This roadmap covers the complete product direction of Echelon: Battlespace,
a highly customizable game product and presentation of the Echelon-Forge
(E-F) platform.
It includes the product's integration and dependency outcomes as well as
its own client, presentation, interaction, content, and tooling work.
The [architecture overview](<../architecture/overview.md>) and
[architecture RFC](https://github.com/Void0312Aurora/echelon-battlespace/issues/1)
own technical design discussion; the roadmap owns phase intent.

## Workstreams

These are long-lived responsibilities, not parallel delivery commitments.
Milestones select bounded increments from the relevant workstreams.

| Workstream | Product responsibility |
| --- | --- |
| Application, foundation and integration | Application organization, integration boundaries and dependency compatibility, build, launch, configuration and validation. |
| World and presentation | Shared-world visual presentation, spatial organization, camera, interchangeable representations, rendering, animation and audio. |
| Player experience | Hierarchical participation as described in the architecture RFC, independently composable view, input and interface profiles, accessibility and selection. |
| Assets and content | Semantic/content references, visual asset import and validation, appearance profiles, packages, customization, and compatibility with shared resource governance. |
| Game product | Scenario and session experience, menus, local preferences, supported persistence and playback, onboarding, release and distribution. |
| Creator tooling | Content authoring, scene and asset preview, import diagnostics, validation and community creation workflows. |

## Integration and dependency boundaries

Assigning an external responsibility to its owner does not remove its
integration outcome from the Battlespace roadmap.

- E-F is the required platform and retains shared semantic and execution
  authority. EF Kernel is its common engineering foundation, inherited as a
  product architecture dependency. Prefer consuming supported, semantically
  matching platform facilities and extending them through owner-reviewed
  mechanisms; do not create parallel authority or generic framework by default.
- Platform capability and supported-consumption gaps remain with their owning
  platform or contract responsibility. Product-specific implementations and
  ordinary third-party dependencies have separate ownership and qualification.
- Shared resource governance, including UAA compatibility, retains its
  respective owner; its availability and consumption evidence are maintained in
  the [dependency reference](<external-dependencies.md#assets-and-content>).
  Battlespace owns visual asset interpretation, presentation bindings and
  creator experience.
- World Compiler responsibilities and availability remain subject to their
  owner investigation, including whether a separate compiler is needed. Do
  not assume a particular world generator is available or required for an
  early, bounded prototype.
- Engine and third-party asset dependencies require supported versions,
  compatibility evidence and appropriate rights.

The [platform consumption assessment](<external-dependencies.md>) records
required platform consumption, extension candidates, capability/support gaps,
product-specific duties and ordinary dependencies, with owners, evidence and
affected milestones. External implementation work needs separate owner
approval; this roadmap is not authorization to change another repository.
An unresolved mandatory dependency remains visible as a blocker or an
explicitly reviewed scope decision. A local test double or standalone visual
demo can validate a client increment, but does not establish integration or
complete-project acceptance.

Platform and product milestones need not proceed in lockstep. With the
upstream semantic direction established, engineering foundation, engine
assessment, local asset workflows and bounded non-combat visual experiments
can proceed without waiting for the entire upstream RFC program. Actual
platform-dependent product claims must still wait for the relevant owner
contract and product evidence. Do not substitute a temporary implementation
of shared semantics for an unsupported contract. The dependency reference
owns current upstream decision and qualification status.

## Milestones

Implementation issues require concrete, reviewable scope and completion
criteria. Later milestones remain candidates until the preceding
work establishes the necessary evidence. A milestone may include work across
multiple workstreams. Demonstrations and early verification should use small,
synthetic, non-combat fixtures so that evidence is proportionate to the
architecture question.

### M0 — Architecture & Foundation

- Reconcile the project introduction, architecture overview, and roadmap.
- Establish the E-F platform-consumer architecture, including the common
  foundation dependency and product-specific responsibilities. Assess platform
  consumption requirements and matching existing facilities, supported
  extension candidates, capability/support gaps and ordinary engine/tool
  dependencies without selecting unsupported implementation contracts.
- Establish the qualified engine/toolchain and reproducible project setup
  according to the [accepted engineering directions](<../decisions/product-engineering-baseline.md>).
- Demonstrate the bounded engine-side visual experiment and independent
  verification slices; record evidence and limitations.
- Establish proportionate local checks, CI, asset handling and repeatable
  development and validation workflows. Foundation and quality work may start
  in parallel; visual work starts once the minimal engine environment exists.
  Final engine/visual checks in the workflow require the relevant inputs.

**Exit evidence:** Reviewed platform-consumer boundaries, explicit consumption
and extension requirements, capability gaps and their owners, and a
reproducible, bounded application/visual prototype with documented setup and limitations, and a
usable development and quality workflow.
M0 does not require closure of all upstream RFCs or passing later integration
gates. Accepted durable decisions are recorded separately; detailed work-item
status and receipts remain in the owning issues/PRs. Missing external contracts are identified rather than represented as implemented capabilities.

### M1 — World Presentation

Active [M1 milestone](https://github.com/Void0312Aurora/echelon-battlespace/milestone/2).
The approved increment is a single bounded fictional non-combat viewing sample.
Existing M0 fixtures remain regression controls; platform support assessment and
product-side standalone presentation may proceed independently.
Detailed work scope, dependencies and evidence are owned by
[#26](https://github.com/Void0312Aurora/echelon-battlespace/issues/26),
[#27](https://github.com/Void0312Aurora/echelon-battlespace/issues/27),
[#28](https://github.com/Void0312Aurora/echelon-battlespace/issues/28),
[#29](https://github.com/Void0312Aurora/echelon-battlespace/issues/29) and
[#19](https://github.com/Void0312Aurora/echelon-battlespace/issues/19).

- Establish a usable visual presentation of a small fictional world and
  generic objects through the agreed, supported E-F data-source boundary.
- Demonstrate that the shared-world display derives from the authorized
  source rather than a separately simulated client world.
- Establish a usable camera, selection display, and visual scene organization.
- Demonstrate interchangeable visual representations and animation playback;
  check visual correctness and ordinary rendering performance.

**Exit evidence:** A reproducible viewer whose E-F data-source integration
and client presentation have both been demonstrated for a bounded, non-combat
fixture. Standalone visual testing is an intermediate increment, not a
substitute for the agreed source integration. The previously deferred #19
representative desktop measurement and physical interaction observations are
within the M1 acceptance scope; thresholds follow measured product needs.

### M2 — Interactive Prototype

- Provide cohesive camera, view, selection, and interface interaction.
- Demonstrate the independence of input, view/interface profiles, and the
  participation context in the product's architecture.
- Review and demonstrate an owner-supported, bounded non-combat interaction
  flow through the agreed E-F integration boundary; preserve the external
  authority and information boundaries.
- Keep optional views and representations independent of the game object's
  identity.

**Exit evidence:** A coherent, user-testable integrated interaction
prototype, with supported behavior and limitations identified. Standalone
UI demonstrations do not establish support for unverified external contracts.

### M3 — Content & Customization

- Establish a minimal visual asset import and validation workflow.
- Demonstrate replacing a visual model, material, or appearance profile
  without changing the underlying authoritative semantics.
- Organize optional content packages with explicit metadata, compatibility,
  attribution and trust boundaries.
- Review compatibility with the shared asset and world/scenario resource
  directions; demonstrate a bounded, approved customization workflow
  with independently authored content.
- Preserve the customization tiers described in the architecture overview,
  including externally owned extension surfaces; distinguish supported
  content changes from proposed extension capabilities.
- Provide actionable import diagnostics and a basic preview workflow.

**Exit evidence:** A rights-cleared external content example can be imported,
checked, and used in the supported integrated product. Shared or external
asset contracts and unsupported content extensions retain their own owner's
decision and acceptance requirements.

### M4 — Game Product

- Bring together a coherent, playable product increment with an integrated
  game experience, application shell, menus, onboarding, configuration,
  and authored content.
- Provide an appropriate scenario/session experience and explicitly supported
  persistence and playback features; distinguish actual support from
  presentation-only demonstrations.
- Establish understandable error handling, local preferences, and an
  ordinary launch and distribution workflow.
- Document the demonstrated product scope and remaining dependencies.

**Exit evidence:** A self-contained, usable game product increment within
its reviewed supported scope, with a documented launch path and
end-to-end verification evidence. Do not describe incomplete integrations
or unimplemented external functionality as part of a completed release.

### M5 — Expansion

Potential directions include broader fictional-world and content coverage,
production art and animation workflows, optional close-up views, improved
rendering performance, advanced creator tools, accessibility, additional
engine extensions, broader platform and multiplayer support, and community
content distribution. Scope, dependency implications and release criteria should follow
measured requirements and maintainer decisions rather than an advance
implementation commitment.

## Planning and evidence

Apply the [project planning rules](<../../CONTRIBUTING.md#project-planning-and-delivery>)
when creating or closing GitHub milestones and implementation issues. The
architecture RFC may remain open across multiple phases; it is not an
implementation task to close solely because an initial milestone finishes.
