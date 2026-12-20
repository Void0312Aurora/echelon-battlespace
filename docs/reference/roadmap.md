# Development Roadmap

**Status:** Draft for maintainer review. Milestone names, scope, and ordering
below are proposals, not release dates or implementation commitments.

The roadmap organizes Battlespace as a customizable game product. It describes
the outcomes of development phases, not a second technical specification, a
per-task checklist, or evidence of current implementation. The
[architecture overview](<../architecture/overview.md>) and the
[architecture RFC](https://github.com/Void0312Aurora/echelon-battlespace/issues/1)
remain the places to discuss technical boundaries. External project work and
unresolved integrations require their owners' separate review; this client-side
planning draft neither changes those contracts nor authorizes work in another
repository.

## Workstreams

These are long-lived responsibilities, not parallel delivery commitments.
Milestones select bounded increments from the relevant workstreams.

| Workstream | Product responsibility |
| --- | --- |
| Application and foundation | Application organization, build and launch workflow, project configuration, review and validation. |
| World and presentation | Visual scene organization, fictional environment assets, camera, representation, rendering, animation and audio. |
| Player experience | Interface layout, accessibility, selection, input and view preferences. |
| Assets and content | Visual asset import, metadata, compatibility, content packaging and appearance customization. |
| Game product | Menus, local preferences, onboarding, authored demonstrations, release and distribution experience. |
| Creator tooling | Asset preview, import diagnostics, content authoring and validation. |

## Milestones

The first phase should have a concrete, reviewable scope before implementation
issues are opened. Later milestones remain candidates until the preceding
work establishes the necessary evidence. A milestone may include work across
multiple workstreams.

### M0 — Architecture & Foundation

- Reconcile the project introduction, architecture overview, and roadmap.
- Identify application responsibilities, externally owned dependencies, and
  unresolved architecture decisions without claiming new capabilities.
- Establish a supported project setup and a minimal engine-side presentation
  experiment using synthetic, non-combat fixtures.
- Record the evidence and limitations of the selected development workflow.

**Exit evidence:** Reviewed project boundaries and a reproducible, bounded
application/visual prototype with documented setup and limitations. Decisions
accepted during this phase have their own canonical record.

### M1 — World Presentation

- Display an authored fictional environment and generic objects using
  placeholder or rights-cleared assets.
- Establish a usable camera, selection display, and visual scene organization.
- Demonstrate interchangeable visual representations and animation playback.
- Check visual correctness and ordinary rendering performance within the
  chosen synthetic scene.

**Exit evidence:** A reproducible standalone visual prototype that can be
inspected without external runtime or research data.

### M2 — Interactive Prototype

- Provide cohesive camera, view, selection, and interface interaction.
- Demonstrate that input preferences and view/interface profiles are
  independently configurable.
- Validate the interaction flow using local, synthetic scenes and
  clearly bounded presentation-only examples.

**Exit evidence:** A coherent, user-testable client interaction prototype.
This is not acceptance of external simulation or authority contracts.

### M3 — Content & Customization

- Establish a minimal visual asset import and validation workflow.
- Demonstrate replacing a visual model, material, or appearance profile.
- Organize optional visual content packages with explicit metadata,
  compatibility and attribution.
- Provide actionable import diagnostics and a basic preview workflow.

**Exit evidence:** An independently authored, rights-cleared visual package
can be imported, checked, and used through documented behavior. Shared or
external asset contracts remain subject to their own owners' decisions.

### M4 — Game Product

- Bring together a coherent application shell, menus, onboarding, configuration,
  and authored demonstration content.
- Establish local preference persistence, understandable error handling,
  and an ordinary launch and distribution workflow.
- Document the demonstrated product scope and remaining dependencies.

**Exit evidence:** A self-contained, usable product increment with a
documented launch path, bounded content, and verification evidence. Do not
describe unimplemented external functionality as part of a completed release.

### M5 — Expansion

Potential directions include improved rendering performance, advanced creator
tools, accessibility, broader platform support, and additional community
content. Scope and release criteria should follow measured requirements and
maintainer decisions rather than an advance implementation commitment.

## Planning and evidence

Apply the [project planning rules](<../../CONTRIBUTING.md#project-planning-and-delivery>)
when creating or closing GitHub milestones and implementation issues. The
architecture RFC may remain open across multiple phases; it is not an
implementation task to close solely because an initial milestone finishes.
