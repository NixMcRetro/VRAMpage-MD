# Development status

## v0.5.5 Release Closeout and Maintenance

On 16th December 2026, v0.5.5 was published and deployed following separate owner approvals. Exact release source `f6743f0934f13f29542c95330b2e92accbf2427e`; [PR #214](https://github.com/NixMcRetro/VRAMpage-MD/pull/214), [main checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49616391034), [package](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49617972363), [check-only](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49619790902), [publication](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49621858288), [website stage](https://github.com/NixMcRetro/mcretro.net/actions/runs/49622702861), [website PR #618](https://github.com/NixMcRetro/mcretro.net/pull/618), [production](https://github.com/NixMcRetro/mcretro.net/actions/runs/49624545443). Production commit `700113e0708ad01da160f79d9749ad9c62e314f9`. All 17 live file checks passed in deploy; the separate scheduled audit job was skipped by design. The owner confirmed all nine live interaction checks, including both cartridges, focus, mobile return, scanlines/raw display, activity, Transaction/Frame modes and Recovery checkpoint round trip. This is owner browser acceptance, not independent assistant or physical-console testing.

Release catalogue and documentation reconciliation is the final administrative closeout. No further feature development, speculative optimisation, new release or deployment is authorised by this record. Preserve approved packages and cartridges. Historical handover review remains an administrative task.

## v0.5.4 Final Release and Live Acceptance

Updated 16th December 2026 (Sydney). v0.5.4 is stable Latest and deployed at https://mcretro.net/projects/vrampage-md/. The owner separately approved publication and production and confirmed five live checks: Return after Sound/Pause/Fullscreen, reset focus, scanlines, fullscreen/cartridge selection, and both cartridges. Automated deployment verified all 17 live files. Owner interaction checks are not independent assistant browser tests or physical-console validation.

## Latest Source and Integration Checks

| Evidence | Result |
| --- | --- |
| [Source #205](https://github.com/NixMcRetro/VRAMpage-MD/pull/205) | `0da0c98419cc4b0ee7f0be0dfbe0c715f6e5b4ac`, [main CI](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49568291864) all 20 checks passed |
| [Package](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49571242482), [check-only](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49572905625), [publish](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49573813880) | First attempts passed; immutable v0.5.4 exact source and four assets |
| [Stage](https://github.com/NixMcRetro/mcretro.net/actions/runs/49575454846), [website #611](https://github.com/NixMcRetro/mcretro.net/pull/611) | Package-only diff and protected checks passed, main `82abe608c53bfa42dd8f1214ab0e26c2f1d3c85a` |
| [Production](https://github.com/NixMcRetro/mcretro.net/actions/runs/49582146965) | Build, release-source, deploy and all 17 live files passed attempt 1 |
| [README #206](https://github.com/NixMcRetro/VRAMpage-MD/pull/206) | Main `f518be5d2110828d980167dd87d3971cb73ab860`, [main CI](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49582277380) passed; WebKit timeout retried without weakening checks |

Asset SHA-256: browser ZIP `f7dbb491ca9bd4535643ce3b5775757547b13d6088729b686bc968e12a241ec5`, source ZIP `dc7aa3297c929363d0daab4415c46643613a5418a1921fd71e2838d7ca0b426a`, static archive `7adea4604f979e0160af65b2343b05d4e0fe06bdc143768a81e32012d30c95be`, release checksums `ceb7dd761504ce30e24a6c56cc9e5997934fcbe4fcb737c8a193b4df61f9aec7`. Publisher and deployment verified assets; no additional local extraction claimed. Approved Demo Cart v0.4.1 and Colour Test v1 unchanged. Human author Nix McRetro; GitHub squash committer and Actions release creator are platform attribution.

Old PRs #150, #151, #152, #153, #154, #158, #181, #182 and website #606 closed unmerged with reasons; branches and published v0.5.3f retained. Reusable publication and staging proven. Defer CI optimisation and compiled reuse; resume application improvements in [work queue](WORK-QUEUE.md). Historical comment review incomplete. Prior evidence below is historical, not current operational status.

## Historical CI and Integration Evidence (15th December 2026)

Protected main `e94f9c7c233ad1771da78327207b5ff1c9062d3c` contains [PR #193](https://github.com/NixMcRetro/VRAMpage-MD/pull/193), exact tested tree `75bec69b34fd0c3e4f75cc83179f344f328667bb`. The [candidate run](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49438897972) passed 16/16 jobs and 21/21 check records including CodeQL, 252 elapsed seconds / 1,667 summed runner seconds. [Independent main run](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49439792069) passed all 16 jobs and 20 check records, including four CodeQL analyses, in 226 elapsed / 1,564 summed runner seconds. All candidate regression outcomes, eight APT inventories, twelve artifact names, authenticated SDK and independent source rebuild were preserved. Human author Nix McRetro; GitHub platform squash committer. No bypass.

| Checkpoint | Elapsed seconds | Summed runner seconds |
| --- | ---: | ---: |
| [#190 main](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49432442272) | 231 | 1572 |
| [#191 main](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49434152561) | 255 | 1615 |
| [#192 candidate](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49435951097) | 224 | 1582 |
| [#192 main](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49436593557) | 242 | 1616 |
| #193 candidate | 252 | 1667 |
| #193 main | 226 | 1564 |

Strict targets are below 240 elapsed and 1800 summed runner seconds. These are individual samples, not controlled benchmarks. #190 retained authenticated scoped APT provisioning and reduced packaged Firefox audio provisioning to 8/10/10s in two candidate runs and main versus prior 30s. All eight package inventories and existing regression outcomes remain unchanged. #193 source200/core197 (four new fixtures twice), WASM8/native39/browser105/99/107/97/204/packaged4 each/assembly4 logged outcomes, actual-core14/endurance and twelve artifacts verified, SDK authentication and independent source rebuild retained.

[PR #191](https://github.com/NixMcRetro/VRAMpage-MD/pull/191) merged the reconciled opt-in Demo Cart v0.4.1 Sakura header correction. Its 4,194,304-byte candidate checksum 4C81 and SHA-256 `c63bce91b062e93892eaa3217ddddf6cab03b6b9aaeb507ea09aabbe7def5e4b` match original #157, with 14-pixel framebuffer gap and NTSC/PAL full and garden playback. Independent main passed; #157 closed as superseded with historical branch retained. At that checkpoint, approved v0.4.0 SHA-256 `0f26b86fa336ece293c9e43e66b9b3fb3a6de5d6bd5319dd4a7eb174ffe869d0` and Colour Test v1 remain unchanged. Two prior corresponding-source archives were independently inspected and the two ROMs reproduced as recorded in the permanent handovers; this is not a claim of independent local WASM recompilation or extraction of every artifact.

#192 reports tracked-source identities; group and complete snapshot digests match candidate and main. #193 adds observed toolchain/environment and upstream/output evidence, with explicit reuse_eligible=false. Candidate and independent main tracked-source and output identities match exactly; only the observed platform kernel differs (7.0.0-1018-aws vs 7.0.0-1020-azure). Do not infer general kernel independence from two builds. [Component pipeline evidence](COMPONENT-PIPELINES.md) records limitations and next acceptance gates. #158 remains a reference: current five direct cartridge builds cost 9s versus projected shared producer/transfer cost 17s. Do not restore the obsolete job graph. No compiled-output cache enabled.

At that historical checkpoint, the latest recorded hosted package was v0.5.3d with Demo Cart v0.4.0, from the supplementary handover; not independently rechecked in this checkpoint. The v0.4.1 promotion change updates the development manifest only; it does not publish a release or deploy the website. Complete historical handover prose review and separate human review remain outstanding.

[PR #156](https://github.com/NixMcRetro/VRAMpage-MD/pull/156), guided first
experiment: native collapsed help, recovery navigation and clearer consequences.
At head `845ff968983bbffd2362bb50a8840a4bfb7bb539`,
[source checks run 49083454436](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49083454436)
passed six of seven jobs on both attempts; the new guide regression passed in
all three browser engines. Firefox logic failed twice at the second filechooser
event in `test_cartridge_picker_cancels_pending_demo_even_when_dismissed`
([second failed job](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/49083454436/job/151008016479)).
The passing neighbouring picker regression retains a permanent event listener
between openings. Apply that same harness pattern to the stalled-demo test,
retain every existing assertion and add exact event/start counts and menu
focus/closure assertions. This is a proposed interception-lifecycle correction,
not a verified diagnosis of an application defect. New-head CI, CodeQL and
independent review remain required. No runtime, cartridge, version, release or
website deployment changes.

[PR #155](https://github.com/NixMcRetro/VRAMpage-MD/pull/155) targets v0.5.3 with Demo Cart v0.4.0, including the reset focus fix and [interactive controls](INTERACTIVE-CART.md).

## Previous development builds

[PR #142](https://github.com/NixMcRetro/VRAMpage-MD/pull/142) merged the
double frame and v0.3.9c default at `886d089`.
[Protected checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/48921981956),
[CodeQL](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/48921981349)

The [local v0.3.9d preview](TESTING.md#local-title-preview) passed Genesis Plus GX
NTSC-U and PAL playback checks with the new selection strip and FM layout.
Its SHA-256 is `7da6013f20910dedf2f20d6bd79244701b938019e5e80c2e716ecf4462998481`.
It is outside the approved bundle.

The separate [v0.3.9e audition](TESTING.md#night-drive-soundtrack-audition)
retains that menu. Its 120 BPM score passed the NTSC-U and PAL playback and
loop checks. ROM SHA-256 is
`9abfcef3a263dd15efb9dfeea2de9a19a1eeabcdc90ac66d6dafc5e958a45923`.
The owner asked to retain Night Drive as a music option.

The [two-track v0.3.9f preview](TESTING.md#two-track-fm-audition) adds
Brass Transit and retains the 23,040-byte Night Drive score unchanged.
ROM SHA-256 is `99cbd41d66e181dbf4f1258580c6580aab6ba2a51b7b6c66ebda14ee47c25254`.
The new arrangement and boot choice await listening feedback.

The [v0.3.9g Afterburn preview](TESTING.md#afterburn-preview) passed NTSC-U
and PAL emulator playback checks, including road animation, night switching,
menu restoration and both FM loops. The ROM occupies 483,476 bytes of 524,288.
SHA-256 is `4fcfb0ec7503ef65c9c6093a38d3fcd676d0931b62234decdbc1a90ed3823cbd`.
This is an opt-in preview with no release or deployment changes.

The [v0.3.9h Neon preview](TESTING.md#neon-preview) builds on
[Afterburn](https://github.com/NixMcRetro/VRAMpage-MD/pull/146). NTSC-U and
PAL emulator runs showed the complete 48-pose cat turn, 192 sprite formations,
32 wireframe poses and both music loops. The 1,020,608-byte ROM fits 8 Mbit.
SHA-256 is `35255b1b397d696ece953cf85bab1715304ba4ce1eee5fff7c4f0aaeb710f48d`.

The [patchbay update](https://github.com/NixMcRetro/VRAMpage-MD/pull/148) explains unavailable VRAM
activity and adds a [Transaction shortcut](TRANSACTION-VRAM-SEMANTICS.md#vram-activity-monitor).
The default remains Frame. This change is confined to the browser and leaves
the cartridge and runtime core unchanged.

[PR #139](https://github.com/NixMcRetro/VRAMpage-MD/pull/139) grouped Display
& System, Recovery and advanced controls at main commit
`5bc045a`. Its reviewed tree matched the merged tree.
[Protected checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/48693720572),
[CodeQL](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/48693715477)

The v0.5.3a package adds the selectable Demo Cart v0.3.9a while retaining
v0.3.8 as the startup choice. It reproduces the playback ROM SHA-256
`ac9b8cb098b6cdb9f6b62c9d00d18e15dc3dbc0d4141f6e31164fbd93ca06992`.
The Genesis Plus GX WebAssembly checks passed in NTSC-U and PAL for all
three cartridges, including FM at boot, D-pad skipping and the standalone
sound modes in v0.3.9a.

[PR #128](https://github.com/NixMcRetro/VRAMpage-MD/pull/128) added optional
[VRAM activity](TRANSACTION-VRAM-SEMANTICS.md#vram-activity-monitor) at main
commit `f47e0cd04dc8fa19f441d403d27ce37a823edd36`. The reviewed and merged trees
match. The actual-WASM tests cover Transaction-mode sampling, clearing the
sample, and the unchanged Frame path. The candidate passed all seven
[protected checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46757639002)
and [CodeQL](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46757629206).
[Main checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46759041702),
[Main CodeQL](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46759038837)

[PR #129](https://github.com/NixMcRetro/VRAMpage-MD/pull/129) added optional
[Work RAM activity](WORK-RAM-DATA.md#work-ram-activity-monitor) at main commit
`dbe67aab912b69fe32669ef57beacb1888a7c3b5`. The reviewed integration tree
matches the merged tree. The protected checks cover all three browser engines
and the packaged Transaction runtime. A separate actual-WASM test exercises
the odd instruction-fetch path with activity enabled.
[Main checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46757590950),
[Main CodeQL](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46757589750)

[PR #125](https://github.com/NixMcRetro/VRAMpage-MD/pull/125) added the opt-in
Demo Cart v0.3.9a ROM at `a81bfe105d10aaac42555434bf96c5444b6471ad`.
[PR #124](https://github.com/NixMcRetro/VRAMpage-MD/pull/124) added the FM and
PSG input dots at `9ea5a03d03d63d323027bd789ec6686ed6f5d91c`. Both passed the
main checks and CodeQL. The audio run passed on retry after a queue-timing
assertion failed on the first attempt.
[Playback checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46755868832),
[Playback CodeQL](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46755869726),
[Audio checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46705270886),
[Audio CodeQL](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46705270543)

[PR #123](https://github.com/NixMcRetro/VRAMpage-MD/pull/123) updated Playwright
to 1.65.2 at main commit `b1690e48bac3b389c0342ebe4c158180a209dd28`. All seven
[main checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46642843883)
and four [CodeQL analyses](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46642843290)
passed.

[PR #122](https://github.com/NixMcRetro/VRAMpage-MD/pull/122) pinned the cache
actions to v6.1.0 at main commit `d46debcc9788fda4177e967c613aa196565683b5`.
The final integration candidate passed all seven
[protected checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46639812171)
and four [CodeQL analyses](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/46639806745).
The merged tree matches the reviewed candidate. The earlier
[documentation and release navigation update](https://github.com/NixMcRetro/VRAMpage-MD/pull/121)
passed its own [source checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/45602269229)
and [CodeQL](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/45602269214).

[PR #117](https://github.com/NixMcRetro/VRAMpage-MD/pull/117) integrated the full
180-second Demo Cart v0.3.8 as the default at release commit
`bbb63443657fb96948ebec146ddbb1b00ba64b79`. The 167,720-byte ROM has SHA-256
`1baf324f8f997029513cea9855856148589df91882e7ae5d0c2a3b8906da5ffc`.
The native NTSC/PAL checks covered both approved cartridges and the full demo's
scene PCM, menu, restart, input and clean VDP recovery. The release commit passed
[all seven protected checks](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/41070284563)
and [four CodeQL analyses](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/41364397877).
The browser core matched the corresponding-source archive, which rebuilt to
byte-identical JS/WASM with Emscripten 4.0.23.

## Reviewed behaviour and retained evidence

Enable Sound resumes both interrupted and suspended contexts and requires the
context to reach running before enabling output. Rejected or ineffective resumes
stay muted and permit retry with the existing context. Permission errors use
browser-neutral wording.

PR #115's regression fails before the correction and passes Chromium/WebKit:
trusted gestures, suspended/running states, failure, retry and context reuse are
covered. Genuine AudioContext/production-core queue checks pass both engines;
31 focused documentation checks passed. These are recorded source-checkpoint
results, not new physical interruption or listening acceptance.

PR #114 guards policy-blocked gamepad reads, preserves keyboard/frame progress
and checkpoint suppression, and completes standard A/D-pad mapping with short
button-array safety. Its protected integration checks passed.

Reuse the completed [testing evidence](TESTING.md),
[FM model proof](FM-MODEL-PROOF.md) and
[FM selector contract](FM-OUTPUT-MODEL.md) for unchanged native/WASM, checkpoint,
region, fault and performance behaviour. Historical failures, negative results
and bounded RAM trajectory acceptance remain preserved in the snapshot below.

## Manual and security limits

The owner accepted the Safari local-ROM picker correction in
[PR #109](https://github.com/NixMcRetro/VRAMpage-MD/pull/109). This is acceptance
of that reported interaction. Linux WebKit automation does not establish native
Safari/iOS interruption behaviour, broad native macOS/Windows compatibility,
physical gamepad mapping, human listening quality or physical electrical fidelity.
Specific earlier owner feedback retains its recorded scope.

The owner approved the full v0.3.8 cartridge; the separate short Music Lab
audition remains experimental. Synthetic PCM/core checks do not independently
establish musical quality. Optional NTSC VA6 issue
#73 needs matching board evidence and does not block source integration.

Repository Dependabot/code-scanning alert-list API reads returned HTTP 403.
Public PyPI responses reported no advisories for the tested Playwright **1.64.1**,
pyee **13.0.1** and greenlet **3.5.5**. This does not establish that repository
alert lists are empty or that all dependencies are clear.

## Published and approved identities

[VRAMpage MD v0.5.2](https://github.com/NixMcRetro/VRAMpage-MD/releases/tag/v0.5.2)
is published from `bbb63443657fb96948ebec146ddbb1b00ba64b79`, with full Demo Cart
v0.3.8 and original Colour Test v1. [PR #118](https://github.com/NixMcRetro/VRAMpage-MD/pull/118)
records the [publication audit](https://github.com/NixMcRetro/VRAMpage-MD/actions/runs/41078489797)
and preservation of earlier releases. The SHA-256 values are recorded in the
[published checksum file](https://github.com/NixMcRetro/VRAMpage-MD/releases/download/v0.5.2/SHA256SUMS.txt).

| Asset | SHA-256 |
| --- | --- |
| Browser ZIP | `57d6bb4419f9fa01af11a977fdc3c9651b4b11eb59749a1be01a594dc176b44e` |
| Corresponding source ZIP | `9ba828dcbf47cd43b2c6a62b8a7ac4d236a4034f0d69961fff692950749a5584` |

McRetro.net serves [v0.5.3b](https://github.com/NixMcRetro/VRAMpage-MD/releases/tag/v0.5.3b)
with Demo Cart v0.3.8 at startup and v0.3.9a selectable. All 18 live files matched
the deployed package, including the same-origin source ZIP and its GitHub mirror.
[Website PR #514](https://github.com/NixMcRetro/mcretro.net/pull/514),
[Live verification](https://github.com/NixMcRetro/mcretro.net/actions/runs/48746893141)

The development manifest promotes v0.4.1 as the sole built-in Demo Cart. It
frames the title and FM Music Loop menus and shows the version once in
Choose Cartridge. Existing tabs with the former playback cartridge selection
automatically load the current default on refresh.

## Complete historical status

The [complete status at merged PR #115](https://github.com/NixMcRetro/VRAMpage-MD/blob/a15fce5ac0352b4486486d6b9db43d7cc075f0f6/docs/DEVELOPMENT-STATUS.md)
retains every earlier commit, CI run, checksum, failed run and evidence limit
byte for byte, with original relative navigation. Its old continuation directives
are historical. The current queue/status govern new work. Recover it locally:

```sh
git show a15fce5ac0352b4486486d6b9db43d7cc075f0f6:docs/DEVELOPMENT-STATUS.md
```
