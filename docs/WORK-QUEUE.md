# Development work queue

## Current release priority

Owner approved promoting v0.5.3f to v0.5.4 final on 16th December 2026. Keep the published candidate immutable and the beta website PR #606 unmerged. Prepare exact final-version packages and verify protected PR/main CI, CodeQL, source rebuild and independent package identity. Publication and production deployment are separate approvals. Demo Cart v0.4.1 and Colour Test v1 remain unchanged. No new feature or CI optimisation is in scope.

Updated 15th December 2026 (Sydney). This is the current queue. **Update these sections
in place; do not prepend historical checkpoint logs.** Exact commits, CI,
downloads and verification limits belong in [development status](DEVELOPMENT-STATUS.md).
The root [development instructions](../AGENTS.md) remain authoritative.

## Current scope

Phase D feature freeze and stabilisation are active. Transaction-level VRAM,
hardware-informed audio, essential configurations/presets, recovery and experiment
comparison are integrated. Continue bounded browser/audio, input, crash/failure
safety and usability corrections supported by concrete evidence.

Ponytail Full Mode is the default for subsequent tasks and new sessions, with
project instructions taking precedence. Reuse completed native/WASM, performance,
RAM research and soak evidence when the relevant source is unchanged.

## Priorities and dependencies

| Work | Dependency | Acceptance |
| --- | --- | --- |
| Sakura piano roll header spacing | [#191](https://github.com/NixMcRetro/VRAMpage-MD/pull/191) merged and independently verified; #157 closed as superseded | v0.4.1 promotion requires full protected candidate and independent main checks, including both regions; release and deployment remain separate approvals. |
| Independent component pipelines | #192 tracked-source identity verified on main; #193 build evidence independently verified on main | Complete transitive input identity, trusted producer provenance, and cold/reused equivalence before enabling any reuse. Keep all checks and independent rebuilds. #158 remains a reference, not the current job graph. |
| Guided first experiment / Firefox picker gate | [PR #156](https://github.com/NixMcRetro/VRAMpage-MD/pull/156); repeated second-picker timeout; guide regression passed | Verify permanent filechooser interception with both trusted openings, cancellation, unchanged ROM precedence, exact events/start count, full protected checks, CodeQL and independent review before merge |
| Play / Workbench / Laboratory views | Verified integration of PR #156 | Presentation only; preserve one session, active faults, recovery access, checkpoints, audio and input; default layout unchanged; desktop and mobile browser regressions |
| Sound activation discoverability | [#197](https://github.com/NixMcRetro/VRAMpage-MD/pull/197) merged and independently verified | Prominent existing Enable Sound action, visible muted/enabled/retry state, keyboard/touch access, unchanged gesture and audio lifecycle, protected CI before integration. Include in next approved public release. |
| Concrete stabilisation regression | Reproducible failure or owner report; inspect the existing implementation and tests first | Bounded correction, regression evidence, review proportional to risk, applicable checks and verified integration |
| Optional NTSC Model 1 VA6 mapping, issue #73 | Matching board markings and routing evidence | Record physical evidence honestly and keep the display conceptual |

[PR #117](https://github.com/NixMcRetro/VRAMpage-MD/pull/117) integrated the full
180-second Demo Cart v0.3.8, and [PR #118](https://github.com/NixMcRetro/VRAMpage-MD/pull/118)
records the completed [v0.5.2 publication](https://github.com/NixMcRetro/VRAMpage-MD/releases/tag/v0.5.2).
The separate 20-second Music Lab audition and the stacked demo drafts retain
their own evidence. The [development status](DEVELOPMENT-STATUS.md) records the
published artifacts and verification.
[Issue #73](https://github.com/NixMcRetro/VRAMpage-MD/issues/73) remains optional;
the accepted PAL reference and implemented controls do not establish that NTSC map.

## Component architecture and approval boundaries

See [component pipeline evidence](COMPONENT-PIPELINES.md) for the measured decision not to restore the original shared cartridge job, tracked-source identities, and observational build evidence. No compiled-output reuse is authorised. The latest main/CI evidence is in [development status](DEVELOPMENT-STATUS.md).

Keep one repository and independently verifiable Demo Cart, Colour Test, emulator normal/runtime JS/WASM and corresponding source, frontend, and integrated assembly. The existing site receives one approved application with the default Demo Cart. Audit repeated builder calls before introducing producer dependencies; prefer measured improvements, fail-closed verification, and existing infrastructure. Never use untrusted PR compiled-output caches as release evidence. Consider reusable publication and website staging workflows only with separate explicit approval, immutable versioned assets, source mirrors, and existing protected checks. No cross-repository write credentials by default. Preserve Phase D feature freeze; other laboratory and presentation ideas remain lower-priority options.

## Pull request tracking

| Review item | Pull requests and current status |
| --- | --- |
| Workbench usability | [#138](https://github.com/NixMcRetro/VRAMpage-MD/pull/138) improved layout and version presentation. [#139](https://github.com/NixMcRetro/VRAMpage-MD/pull/139) grouped Display & System, Recovery and advanced controls. Pass 3 adds chip-local keyboard targeting and fault indicators. |
| Demo Cart v0.4.0 | [Interactive controls](INTERACTIVE-CART.md), three FM tracks, PSG lab and SAKURA06.MID. v0.4.1 promotion preserves the verified v0.4.0 show and adds #191's Sakura correction. |
| Demo Cart soundtrack quality | [#101][pr101], [#103][pr103], [#104][pr104] and [#105][pr105] retain earlier score drafts. [#106][pr106] contains the separate 20-second audition and pitch/operator corrections. The owner reported that the intended ska-punk style did not come through. Keep Night Drive as an option. See [Brass Transit and the FM selector](TESTING.md#two-track-fm-audition). See [#130][pr130] for earlier listening notes. |
| ROM controls and sound modes | [#125][pr125] merged. The selectable v0.3.9a ROM starts FM at boot, uses the D-pad to skip scenes and offers isolated PSG Sound and FM Music Loop in the menu. |
| FM and PSG input activity | [#124][pr124] merged. The User Guide covers the input dots and the expected PSG behaviour for both ROM builds. |
| Work RAM activity | [#129][pr129] merged. The monitor shows address transitions or data-lane activity in the selected read/write direction. The optional physical NTSC VA6 question remains in [#73][issue73]. |
| VRAM activity | [#128][pr128] merged. Review the browser shortcut for enabling the Transaction monitor from Frame mode. Keep the default model unchanged. See the [VRAM activity controls](TRANSACTION-VRAM-SEMANTICS.md#vram-activity-monitor). |
| Beta numbering | [#125][pr125] labels the Demo Cart playback beta v0.3.9a. [#127][pr127] merged the lettered website footer option. |
| CI identity and performance | #190 authenticated APT reuse, #192 tracked-source fingerprints, #193 observed build evidence. See [current checks](DEVELOPMENT-STATUS.md#latest-source-and-integration-checks). |
| Browser CI maintenance | [#122][pr122] pinned cache v6.1.0 and [#123][pr123] updated Playwright to 1.65.2. Both merged with protected CI and CodeQL. [#119][pr119] and [#120][pr120] retain the original Dependabot proposals. |
| Published release and hosted version | [#117][pr117] integrated v0.5.2 and [#118][pr118] records publication. [McRetro.net #432][web432] deployed v0.5.3a. [McRetro.net #514](https://github.com/NixMcRetro/mcretro.net/pull/514) deployed v0.5.3b. |

The possible browser audio/visual delay raised while discussing the demo remains
unconfirmed. A reproducible scene and measured offset would establish whether
there is a timing issue to investigate.

[pr101]: https://github.com/NixMcRetro/VRAMpage-MD/pull/101
[pr103]: https://github.com/NixMcRetro/VRAMpage-MD/pull/103
[pr104]: https://github.com/NixMcRetro/VRAMpage-MD/pull/104
[pr105]: https://github.com/NixMcRetro/VRAMpage-MD/pull/105
[pr106]: https://github.com/NixMcRetro/VRAMpage-MD/pull/106
[pr117]: https://github.com/NixMcRetro/VRAMpage-MD/pull/117
[pr118]: https://github.com/NixMcRetro/VRAMpage-MD/pull/118
[pr119]: https://github.com/NixMcRetro/VRAMpage-MD/pull/119
[pr120]: https://github.com/NixMcRetro/VRAMpage-MD/pull/120
[pr122]: https://github.com/NixMcRetro/VRAMpage-MD/pull/122
[pr123]: https://github.com/NixMcRetro/VRAMpage-MD/pull/123
[pr124]: https://github.com/NixMcRetro/VRAMpage-MD/pull/124
[pr125]: https://github.com/NixMcRetro/VRAMpage-MD/pull/125
[pr127]: https://github.com/NixMcRetro/VRAMpage-MD/pull/127
[pr128]: https://github.com/NixMcRetro/VRAMpage-MD/pull/128
[pr129]: https://github.com/NixMcRetro/VRAMpage-MD/pull/129
[pr130]: https://github.com/NixMcRetro/VRAMpage-MD/pull/130
[issue73]: https://github.com/NixMcRetro/VRAMpage-MD/issues/73
[web432]: https://github.com/NixMcRetro/mcretro.net/pull/432

## Continue a bounded task

1. Read the current [status](DEVELOPMENT-STATUS.md), inspect main/open PRs and
   changes since the recorded evidence, and preserve local work.
2. Define the reproduction, affected files, dependencies and acceptance. Use
   existing helpers; follow AGENTS for worker choice and independent review.
3. Fix the concrete issue while preserving intentional glitch/HALT outcomes,
   recovery semantics and existing assertions. Run focused checks during edits
   and the required applicable gates at integration; reuse valid unchanged evidence.
4. Record the reviewed/merged commits, actual check results, blockers and next
   bounded task in the current sections. Distinguish pending checks from passes.

## Approval and preservation boundaries

The v0.5.2 release and the earlier v0.5.1 release/website rollout complete their
respective approvals. Preserve public artifacts. Future version bumps, release
publication and McRetro.net deployment each require separate explicit approval.

[site/cartridges.json](../site/cartridges.json) owns approved identities: default
Demo Cart **v0.4.1** and original Colour Test **v1** in new builds. The older
Demo Carts remain in their published bundles. The short Music Lab audition remains an experimental listening reference.
Every future complete browser/static bundle includes all manifest-approved
cartridges, matching source and notices under the
[cartridge maintenance policy](BUILT-IN-CARTRIDGES.md). Preserve original Demo Cart
v0.1 assets, portrait/logo, attribution and recorded experiment JSON.

## Complete historical queue

The [complete queue at merged PR #115](https://github.com/NixMcRetro/VRAMpage-MD/blob/a15fce5ac0352b4486486d6b9db43d7cc075f0f6/docs/WORK-QUEUE.md)
preserves every earlier checkpoint, source identity and evidence link byte for
byte, with original relative navigation. Its old next-task directives are
historical; the current sections above govern continuation. Recover it locally:

```sh
git show a15fce5ac0352b4486486d6b9db43d7cc075f0f6:docs/WORK-QUEUE.md
```
