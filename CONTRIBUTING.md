# Contributing and Maintenance

Project implementation and asset contracts remain exploratory. Start with the
[documentation map](<docs/README.md>) and the relevant implementation or research
owner before changing a maintained interface or rule.

## Documentation rules

- **Classify by purpose before choosing a path.** General engineering material is
  organized by document type, then topic: architecture, specifications, decisions,
  reference, guides, tutorials, or explanations. Create a category only when a
  real reader task needs it. Root contribution rules stay here.
- **Keep specialized ownership.** Art measurement rules, research conclusions,
  templates, and required provenance stay with their art owners. A dated name or
  a `standards`-like heading alone is not a reason to move or delete a record.
  Check actual scripts, frozen manifests, human readback, and links first.
- **One maintained owner for each rule or fact.** Indexes route readers; source-tree
  READMEs describe local responsibilities, commands, and limitations. Link to an
  existing owner rather than copying its policy, experiment table, or parameter
  list into another overview. A useful page has an independent reader task, not
  merely a new directory or a completed work item.
- **Keep authority explicit.** Follow the [authority rule](<docs/README.md#authority-rule>).
  A proposal is not accepted by moving it into a directory. A successful run is
  not a production contract, and a passing check does not settle a technical
  disagreement. Resolve implementation drift or conflicting requirements with
  the maintainer; do not silently change a standard to match current behavior.
- **Control document growth.** Update or consolidate existing pages first. Do not
  add per-task ADRs, cleanup reports, permanent inventories, exception ledgers,
  empty categories, directory-by-directory READMEs, or old-path forwarding pages.
  Retired generic prose belongs in Git history; if it has never been committed,
  preserve any sole recovery copy in ignored scratch until it can be retired.
- **Close migrations.** Update incoming links, commands, tool consumers, and
  maintained navigation together. Delete superseded internal prose instead of
  leaving a compatibility shell. Preserve genuine public or persisted-data
  obligations; historical references do not by themselves create such a promise.
- **Use semantic names** for maintained files and tools. Real experiment dates,
  protocol versions, and historical identities remain meaningful; temporary
  work-package numbers are not stable responsibilities.
- **Language:** new and substantially rewritten general engineering pages use
  English `.md` as canonical. Maintained `.zh.md` companions, when useful, must
  agree factually. Existing specialized Chinese art procedures remain the full
  local source at their current paths until an equivalent translation is reviewed;
  an English index or summary is not that translation. Historical reports and
  frozen evidence retain their original language and identifiers.

## Project planning and delivery

Use the [development roadmap](<docs/reference/roadmap.md>) for phase intent,
workstreams and milestone dependencies. Keep the architecture overview focused
on system boundaries and accepted versus proposed structure. RFC issues are
discussion and decision records, not automatically implementation authorization.

Use GitHub Milestones to group bounded, approved execution issues. Their
descriptions state the deliverable, exit evidence, and link to the roadmap.
Keep changing task status and detailed acceptance evidence with the owning
issue or PR rather than maintaining duplicate checklists in living prose.
Close a milestone only after its actual agreed outcome and limitations have
been reviewed. Do not create an artificial date, empty
milestone, speculative backlog, or permanent work ledger without a product need.

Before opening a nontrivial implementation issue, identify its owner, bounded
scope, dependencies, and observable completion criteria. Record accepted durable
design decisions in the existing type-first documentation layout; use the
maintainer's decision process for changed boundaries and external dependencies.

## Evidence and publication

Use `tmp/<run-id>/` for local runs, replay copies, temporary audits, logs, and
recovery output. It is ignored. Record routine engineering validation in the
relevant review or change discussion, not in a new permanent document.

Retain research inputs, original outputs, failed-attempt ledgers, frozen review
selections, source identities, and conclusions when they are needed to interpret
an experiment. Keep original and derived pixels separate. Replays use a fresh
workspace rather than overwriting those records. The
[art quality procedure](<docs/art/pseudo-3d-quality-control.md>) owns the technical
measurement requirements; [tool instructions](<tools/art/README.md>) own commands.

The [local artifact tree](<artifacts/README.md>) is local-only retained evidence.
Git ignores its entire contents except the lightweight directory README; it is
not part of a source checkout. Do not force-add its images, archives, manifests,
models, or historical scripts. Publishing any selected asset requires a separate
explicit scope and rights review, not a broad `git add` or Git LFS migration.
Frozen payloads may contain historical paths; do not
rewrite them merely to make a relocation look like a fresh execution. Link to
the current readback or replay entry instead.

Before publishing, review the actual staged files for size, credentials, local
paths, copied upstream material, attribution, and redistribution rights. Do not
publish bulky generated output, third-party source/models, or material with
unresolved rights merely because it exists locally. Apply the [accepted licensing and asset scope](<docs/decisions/product-engineering-baseline.md#licensing-and-asset-scope>). Project-owned grants do not override third-party terms; preserve applicable licenses and notices and do not assume rights for research material. Document actual external dependencies and redistribution obligations before publication.

## Tool design and maintenance

Group maintained tools by actual operational responsibility. Keep small CLIs
thin: domain semantics stay with their owner, argument parsing and filesystem
I/O stay at the tool boundary. Reuse an existing implementation only where its
contract fits; add shared helpers or abstractions for real consumers, not a
speculative framework or a mirror of a workflow/manifest.

Validate required inputs once at their owning ingress using explicit errors,
not `assert` statements that optimization disables. Document optional inputs
and defaults. Catch only expected failures in a small scope; a CLI may report
those failures and exit nonzero, but must not turn them into success or silently
fall back. Validate raw paths/values before lossy normalization.

Test observable contracts, including invalid input and side effects, rather
than incidental code shape or wording. Source-only tests use small fixtures;
optional research artifacts stay separate. Retire an obsolete tool only after
checking imports, CLI use, tests, runbooks, and workflows, and update consumers
without permanent forwarding wrappers. Keep one-off probes and reports in
ignored scratch, not the maintained tool tree.

The [tools entry point](<tools/README.md>) owns commands and responsibility routes;
external Echelon-Forge tools inform these boundaries but are not dependencies.

## Proportionate validation

Check changed document paths and relevant anchors, then read the surrounding text
for authority and technical accuracy. Exercise documented commands only within
their stated dependencies and scope. Current offline art checks are described
by the [owning tools](<tools/art/README.md>); they do not prove full asset quality
or engine integration.

Do not add prose-hash gates, wording assertions, naming registries, or a new
documentation-control framework. Byte hashes are appropriate for frozen images,
models, and experimental provenance, not for locking living documentation.
