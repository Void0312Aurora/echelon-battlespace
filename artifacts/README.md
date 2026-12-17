# Local Artifacts

**Local-only:** Git ignores everything in this directory except this README.
The links below address retained files on the research machine; a GitHub clone
does not include them. This index is not a plan to upload images, ZIPs, models,
run records, or historical scripts to the source repository.

This tree retains original research inputs/outputs, frozen parameters, and the
records needed to interpret them. It is not a production asset library or an
automatic publication set. Use [contribution rules](<../CONTRIBUTING.md#evidence-and-publication>)
for retention and publication, and the [art index](<../docs/art/README.md>) for
scientific conclusions and corrected interpretations.

## Current result readback

- Community M1A2: [six views](<community-tank-render-20261215/six-views.png>),
  [eight directions](<community-tank-render-20261215/eight-directions.png>),
  [turntable](<community-tank-render-20261215/eight-direction-turntable.gif>), and
  [mother/community comparison](<community-tank-render-20261215/mother-vs-community.png>).
- [Original delivery ZIP](<community-tank-render-20261215/community-tank-render-results.zip>)
  contains fourteen RGBA images and their scripts/parameters, not the community
  FBX or source textures. [View records](<community-tank-render-20261215/view-records.json>)
  own camera and per-image hashes; [scene audit](<community-tank-render-20261215/final-scene-audit.json>)
  records the independent check performed at capture time.
- [Untouched mother image](<hei-comfy-depth-ip-study-20261215/inputs/mother-original-untouched.png>)
  is an identity reference, not the same design as the community model.
- [Verification and isolated replay](<../tools/art/README.md>) are maintained tool
  tasks. Historical scripts and READMEs retain their recorded paths; do not run
  writing scripts directly over this evidence.

## Evidence readback

| Material | Local owner |
|---|---|
| Initial reference and physical-edge experiments | [Reference study](<m1a2-sepv3-reference-test/README.md>) · [coordinate measurement](<coordinate-frame-test/measurement/README.md>) |
| Image request/transport evidence | [Request audit](<image-request-chain-audit-20261214/README.md>) · [behavior study](<image25-behavior-study-20261214/README.md>) |
| Eight-view and matched A/B evidence | [Eight-view study](<image25-multiview-generalization-20261215/README.md>) · [block study](<image25-block-guide-study-20261215/README.md>) |
| Uploaded candidates | [Preparation record](<image26-manual-repro-20261215/README.md>) · [original-pixel review](<image26-upload-review-20261215/README.md>) |
| Comfy execution | [Run evidence](<hei-comfy-depth-ip-study-20261215/README.md>) · [frozen R1 packet](<hei-comfy-depth-ip-study-20261215/hei-comfy-depth-ip-evidence.zip>); interpretation is superseded by [R2](<../docs/art/quality-reports/2026-12-15-hei-comfy-depth-ip-comparison.md>) |
| SEVA | [Single-image plan](<hei-seva-runtime-20261215/PLAN.md>) · [synthetic-reference plan](<hei-seva-sixview-20261215/PLAN.md>) · [official control metrics](<hei-seva-validation-20261215/control-summary.json>) |
| Source/environment snapshots | [Survey sources](<multiview-workflow-survey-20261214/README.md>) · [Comfy file inventory](<hei-lan-comfy-audit-20261215/comfy-filesystem.json>) |

Original pixels, frozen selections, and failed-attempt records are retained along
with successful outputs. This does not make every historical path current or
every retained file suitable for Git publication. Community-source attribution
and redistribution terms remain unresolved. Temporary cleanup/recovery packets
are local ignored material, not a permanent documentation or tool dependency.
