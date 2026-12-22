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
been reviewed and its execution issues are accounted for. At closeout, reconcile
the root README status and any materially changed facts in their owning
reference pages; preserve historical receipts and link the milestone or issue
for detailed acceptance. Do not create an artificial date, empty milestone,
speculative backlog, or permanent work ledger without a product need.

Before opening a nontrivial implementation issue, identify its owner, bounded
scope, dependencies, and observable completion criteria. Record accepted durable
design decisions in the existing type-first documentation layout; use the
maintainer's decision process for changed boundaries and external dependencies.

### Review and acceptance

- Use a PR for nontrivial changes. Identify the owning issue or accepted scope,
  actual change and non-goals, affected contracts/consumers and applicable
  validation. Link results and state outstanding limits. Keep incomplete work
  in draft; mark ready only when it has a complete reviewable scope and the
  required evidence and known review findings are accounted for.
- Nontrivial implementation, accepted contract, publication-scope and governance
  changes require independent review, not only the implementer's self-check.
  Record the reviewer, reviewed revision, findings and their disposition in the
  PR. Address findings or record the maintainer's explicit disposition before
  merge. Confirm required applicable checks and the review cover the intended
  head and its combination with the current target branch. Reassess changed
  inputs before merging; do not equate a successful earlier run with review of
  a new tree.
- Reuse an existing receipt only when its revision, check scope, relevant
  dependencies, configuration and execution environment are identified and
  remain applicable to the intended acceptance claim. Compare affected source,
  inputs and consumers against the tested revision; record the receipt link
  and why intervening changes do not invalidate it. Recheck affected behavior
  or obtain missing evidence, not unrelated suites. The
  [development and validation guide](<docs/guides/development-validation.md>)
  owns check selection, commands and result interpretation.
- For issue and milestone acceptance, record the reviewed revision and each
  criterion's actual disposition with its evidence. Distinguish passed, failed,
  pending/blocked, skipped, not applicable and explicitly deferred work. No
  skipped or unavailable required check counts as a pass. Review, merge and
  acceptance are distinct; a merged PR need not close its parent issue.
- A change to an agreed acceptance scope requires explicit maintainer approval
  before closure. Record the original unmet criterion, rationale, limitations
  and affected downstream gates in its owning issue or milestone. If still
  required, link a bounded follow-up issue with owner and acceptance criteria;
  do not erase the original requirement or claim that it was verified. A
  deferred dependency remains a gate for later claims that rely on it.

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

The [tools entry point](<tools/README.md>) owns commands and responsibility routes.
External tool documentation does not by itself introduce a product dependency.
An explicitly supported optional tool may depend on a separately supplied
external implementation for that invocation; record the supported scope and
prerequisites with the consuming tool. Do not silently add it to default
validation or runtime dependencies.

## Proportionate validation

Check changed document paths and relevant anchors, then read the surrounding text
for authority and technical accuracy. Exercise documented commands only within
their stated dependencies and scope. Current offline art checks are described
by the [owning tools](<tools/art/README.md>); they do not prove full asset quality
or engine integration.

Do not add prose-hash gates, wording assertions, naming registries, or a new
documentation-control framework. Byte hashes are appropriate for frozen images,
models, and experimental provenance, not for locking living documentation.
