## Active Stabilisation

The major video, Work RAM and audio controls are integrated, including the
[FM Output Model selector](https://github.com/NixMcRetro/VRAMpage-MD/pull/108).
The owner accepted the [Safari local-ROM fix](https://github.com/NixMcRetro/VRAMpage-MD/pull/109).
Continue bounded crash/regression, browser/audio and usability stabilisation
under the feature freeze; preserve intentional glitch/HALT outcomes.

The published v0.5.2 release bundles the full Demo Cart v0.3.8 and includes
FM model and browser input and audio fixes. Current review includes the
[FM and PSG activity preview](https://github.com/NixMcRetro/VRAMpage-MD/pull/124)
and the [Demo Cart playback preview](https://github.com/NixMcRetro/VRAMpage-MD/pull/125).
The [work queue](docs/WORK-QUEUE.md) tracks outstanding review. Current stabilisation includes authenticated CI dependency handling and observational component identity, with all original checks and independent rebuilds preserved. [Component pipeline evidence](docs/COMPONENT-PIPELINES.md) records the staged approach; compiled reuse is disabled until complete identity, trusted provenance, and equivalence are demonstrated. The opt-in Sakura correction is integrated, not promoted.

## Completed FM Output Model Proof

[PR #107](https://github.com/NixMcRetro/VRAMpage-MD/pull/107) establishes native
PCM, DAC/status, chip-local fault routing and fixed-model checkpoint replay.
All seven PR/main checks and four CodeQL analyses passed. Its
[contract and evidence](docs/FM-MODEL-PROOF.md) support the bounded public control;
synthetic emulator output does not establish audible or physical board accuracy.

## Completed v0.5.1 Release and Lightweight Website

[PR #102](https://github.com/NixMcRetro/VRAMpage-MD/pull/102) and
[website PR #12](https://github.com/NixMcRetro/mcretro.net/pull/12) are merged.
v0.5.1 is published and live, with one complete same-origin source ZIP, matching
GitHub source mirror, literal Musashi notice in WASM and verified non-commercial
hosting. PR/main/release/site/CodeQL and all 17 live file checks passed; earlier
releases and unrelated website content remain unchanged. The v0.5.2 release is
separately approved; future hosting changes require separate approval.

## Built-In Cartridge Selection

The approved manifest drives the compact selector, automatic default and every
future complete browser/static package. See [maintenance and acceptance gates](docs/BUILT-IN-CARTRIDGES.md).
The owner approved the full Demo Cart v0.3.8 on 30 October 2026. The manifest
subsequently advanced to approved Demo Cart v0.4.0 and retains original Colour Test v1. The opt-in v0.4.1 source correction does not change the approved manifest.
Application versions, cartridge versions, public artifacts and deployment remain
independent. Later Demo Cart revisions still require explicit approval.

# VRAMpage MD roadmap

## Authorized Work RAM Write Inhibit — Development Source

The user approved the [bounded write-inhibit contract](docs/WORK-RAM-WRITE-INHIBIT.md).
Reuse native Work RAM byte/word hooks and compact chip view to inhibit lower,
upper or both byte stores. Preserve existing fault replacement, recovery,
checkpoint and normal/fallback behavior. Require literal native/sanitizer and
actual-WASM CPU/Z80 evidence, independent review, three-browser/package CI and
verified main. No version bump, release, website deployment or FM selector.

## Next Bounded Research — 28 October 2026 (UTC)

The [write-enable report](docs/WORK-RAM-WRITE-ENABLE-RESEARCH.md) recommends
future lower/upper byte-store inhibition using the accepted PAL two-byte circuit.
The [FM follow-up](docs/FM-VARIANTS-RESEARCH.md) separates emulation engines,
output models and board circuits, and identifies checkpoint-lifetime gates.
These reports and the native characterization probe do not implement new runtime
features. Prioritize the RAM contract before a staged FM model/replay proof;
retain the existing composite-receiver and physical VRAM timing evidence gaps.

## Completed Work RAM Data Lines — 29 October 2026

Development source implements [runtime data-line cuts](docs/WORK-RAM-DATA.md) across D0–D7 and
D8–D15, reusing the Work RAM chip, direction controls, byte-local bridges,
configuration and recovery lifecycle. Use the documented PAL Model 1 VA6.5
two-device circuit as the reference. Exact NTSC VA6 verification in #73 is
optional research, not a development blocker. Add another physical model choice
only when evidence supports a meaningful implemented difference. Preserve
normal/fallback binaries, all public releases and McRetro.net.

## Completed Hardware Follow-Up and Demo Cart

PR #90 delivered the original Demo Cart and staged auto-load as development work.
The owner subsequently approved the full v0.3.8 show from PR #106 for v0.5.2;
the earlier around-v0.6.0 review deferral is superseded by that approval.
Website deployment remains separate. The [updated hardware evidence](docs/SEGA-MANUAL-EVIDENCE.md)
now reviews all three replacement PDFs and the supplied ConsoleMods pages.
Their Model II identities and unresolved source conflicts do not establish the
NTSC Model 1 VA6 map; #73 remains open. Physical profiles still need matching
board, device and routing evidence. These limits do not block the bounded digital
data-line model above.

## Supplied Hardware References — 28 October 2026

The [Sega manual evidence review](docs/SEGA-MANUAL-EVIDENCE.md) records useful
primary errata, a PAL VA6.5 reference map and Model 2 package differences, checked
against the pinned MiSTer HDL where relevant. Documented header masks extend
the existing region test. Physical VA profiles still require matching board,
device and routing evidence; no extra selector or electrical model is implied.

## Authorized Region Selection — Development Source

The user approved the [region selection plan](docs/REGION-PROFILES-PLAN.md).
Expose the runtime's region modes with NTSC-U unchanged by default, stage choices
until Load ROM/Clean Restart, and use native cadence/viewport in display and
exports. CPU Reset retains the active region and checkpoint. The normal core
remains fixed NTSC-U; physical VA profiles and #73 await board evidence. This is
a bounded feature-freeze exception, with actual-WASM/browser tests, independent
specialist review, all required CI/CodeQL and verified main CI before integration.
No version bump, public artifact replacement or McRetro.net deployment.

## Authorized RGB Encoder Inputs — Development Source

The user's instruction to continue independently authorizes one bounded RGB
input approximation following the research below. Off by default, it changes
only copied canvas pixels using explicit black-termination/equal-impedance
assumptions. See [RGB Encoder Input Contacts](docs/RGB-ENCODER-INPUTS.md).
Configuration, exports, comparison and lifecycle are included; native cores,
composite/sync/mono audio, VERSION, existing releases and McRetro.net are outside
this slice. Require literal/exhaustive model tests, actual-core noninterference,
independent specialist review, the declared display-performance gate, all seven
PR checks and verified main CI. This is a bounded feature-freeze exception.

## Video Encoder Research — 27 October 2026

The user requested research while reviewing the Z80 RAM build. The
[CXA1145 report](docs/VIDEO-ENCODER-RESEARCH.md) separates analogue RGB/composite
signal faults from memory corruption, compares related encoders and proposes
bounded acceptance evidence. RGB input contacts are the smallest candidate;
composite sync/subcarrier behaviour needs a receiver/timing model. The research checkpoint itself authorized no implementation; the later bounded
RGB decision above supersedes that restriction without authorizing a release or deployment.

## Authorized Z80 RAM Write Bridge — Development Source

The user approved one bounded extension after the research: an off-by-default,
write-only address pair in the Z80's 8 KiB RAM, reusing native ownership and
existing UI/configuration/export/recovery paths. See the [implementation guide](docs/Z80-RAM-WRITE-BRIDGE.md).
This is a scoped exception to the feature freeze; bus-arbitration faults and
physical VRAM timing remain deferred. VERSION/public v0.5.0 and all older
artifacts remain unchanged. Accept only with meaningful native/sanitizer and
actual-WASM memory/PCM/lifecycle evidence, independent specialist review,
three-browser/package CI and verified main CI.

## Hardware Follow-Up Research — 27 October 2026

The user authorized independent research, starting with the bounded Z80 task.
The [Z80 report](docs/Z80-RAM-RESEARCH.md) specifies a candidate write-only
8 KiB RAM address bridge and its acceptance tests, preserving native arbitration.
The [VRAM timing report](docs/VRAM-TIMING-RESEARCH.md) compares primary device
waveforms, pinned MiSTer HDL and the existing line-batched core; physical timing
implementation awaits an explicit oracle. These are research outcomes for
#75/#74, not shipped features or a new release decision. Feature freeze remains.
[VA6 validation](docs/VA6-RAM-VALIDATION.md) supplies a candidate device map and
PAL reference; #73 stays open until matching NTSC board evidence is established.

## v0.5.0 Cross-Platform Release

The browser ZIP/checksum and release notes are published for Windows, macOS and
Linux. Hosted HTTP(S) use needs no local Python; local use reuses the Python
server and optional Mac convenience launcher. The source/tag/package remain
aligned at the verified release commit. Preserve immutable v0.5.0/v0.4.1 and all
older releases; McRetro.net remains separate. Continue concrete stability and
compatibility reports without restarting completed feature/research work.

## Active strategy: complete usable major features

| Phase | Delivery |
|---|---|
| A, delivered | v0.3.0: browser transaction-VRAM selection, existing chip controls, safe RAM coordination, exports and acceptable runtime performance |
| B, delivered | v0.4.0: independent YM2612/PSG input bridges, verified Z80 routes and clean normal audio; public package verified |
| C, accepted | Essential saved configurations, reproducible presets, coordinated faults, recovery and experiment comparison |
| D, active | Feature freeze, comprehensive crash/regression fixing, browser/audio stability, performance, usability and release candidate |

Phase C already includes saved configuration preview/apply and the compact
four-chip workbench in public v0.4.1. The current bounded addition is coordinated
fault removal with explicit partial-failure status, retaining memory-only CPU
recovery and clean restart as separate actions. PR #49 completed that slice with
passing PR/main CI. PR #50 completed read-only comparison of two saved experiment exports,
separating identity compatibility from recorded settings and results; all seven
PR/main checks pass. PR #51 completed the requested compact Randomiser
row with independent PSG, FM and VRAM buttons. It reuses existing chip-local cut
and bridge models, preserves Work RAM and the other chip settings, and retains
truthful configuration/export and failure behavior. All seven PR/main checks
pass. PR #52 delivered a compact CPU reset shortcut, an A11–A15 random write
burst (eight affected writes/one-frame maximum, no CPU recovery at completion),
and all-domain clearing without forced pause on confirmed success. Its seven
PR and main checks pass; evidence is recorded in the current checkpoint. The
requested follow-up replaces that shortcut with ten individual eight-frame
A11–A15 WRITE pair buttons without automatic CPU recovery. Combined automated
acceptance now covers saved configuration, presets, randomisation, pulse guards,
removal, CPU recovery, restart, export and read-only comparison on the supported
paths, with normal/runtime compatibility evidence. Phase C is accepted through PR #53;
Phase D feature freeze and stabilisation are active. All seven PR and main checks pass;
evidence is recorded in the integration checkpoint. Preserve the existing release and verify remaining manual limits.
Do not repeat the completed configuration or chip integration.

Reuse the merged VRAM engine, API and runtime builder. Focused correctness and
independent specialist review remain mandatory during implementation; full
regression and browser verification happen at integration boundaries. Do not
repeat completed research or publish minor intermediate releases. Historical
milestones below remain available as evidence.

The first Phase D slice, PR #54, removes stale/unconsumable host audio queues
without changing emulated sound, fault outcomes or recovery. Its 1,500-cycle
actual-core soak, complete regressions and all seven PR/main checks pass;
integration evidence is in the current checkpoint. Continue concrete stability/compatibility and manual checks.

PR #55 completes safe cartridge replacement and coherent export identity, including
rejected files, stale reads and uncertain native-start failures. It preserves
accepted restart bytes and intentional glitch outcomes. Integration evidence and
remaining manual acceptance are recorded in the current checkpoint.

PR #56 isolates browser modifier shortcuts from game/preset/pause keys while
preserving plain controls and Shift contacts. The current integration checkpoint
records independent review, regression results and remaining manual acceptance.

The user reports Mac Safari audio/mute, tab/app switching, randomisers, eight-frame
RAM contacts and recovery checks passing. The requested follow-up adds a compact
Clean restart copy, press-duration RAM Hold, chip-targeted 1–9 shortcuts and 0
cycling with a keyboard-target label and active-fault chip outlines. It reuses existing fault/recovery
paths; PR #57 is merged after seven passing PR checks. Integration evidence
is recorded in the current checkpoint. Public v0.4.1
and McRetro.net remain preserved; the future recovery milestone is separate.

PR #58 corrects the user-facing indication to active-chip outlines with neutral
infill, distinguishes unavailable VRAM randomisation during RAM contacts, and
prevents conflicting VRAM shortcuts on focused RAM controls. All seven PR checks
pass; integration evidence is recorded in the latest checkpoint.

The latest user refinement makes **Hold while pressed** the fresh-page RAM WRITE
default, with explicit eight-frame pulses still available. Active fault chips now
receive pale green fills as well as outlines; idle chips remain neutral. No native
fault, recovery or timing changes are involved. PR #59 is merged after all seven
PR checks pass; integration evidence is in the latest checkpoint.

## Development Recovery Milestone: v0.5.0 Target

Manual session checkpoints are merged and user-tested; the source version and
immutable public release remain v0.4.1. The updated request adds default-On
**Force Resume** and **CPU Recovery** preferences beside Randomiser. Confirm HALT
on two eligible frames, attempt Force Resume, and permit one CPU-only reset after
eight further HALT frames. HALT clearing cancels escalation. One bounded sequence
per explicit fault experiment prevents automatic reset loops; both switches Off
select unassisted behavior. No static-data heuristic or automatic rewind is added.
See [recovery semantics](docs/CPU-RECOVERY.md#development-source-ordered-recovery).

Default-On behavior explicitly supersedes the earlier opt-in arming preference.
PR #66 completed independent review, all seven PR/main checks and matching-package
verification. The user reports the recovery controls seem OK and has no further
practical tests to add. Continue release-candidate preparation with the SRAM
(Work RAM) label, current evidence and version-aligned packaging; retain unverified
native Firefox/gamepad limits and preserve v0.4.1/McRetro.net.

## Previous public delivery: v0.2.8 compact Work RAM interface

The source import, display fixes and work-RAM development through v0.2.4 are
consolidated into one runnable application. v0.2.5 adds independent VRAM leg
switches while retaining that foundation. v0.2.6 adds source-commit identification
to experiment exports without changing the fault models. v0.2.7 adds an optional,
default-disabled first-affected-write diagnostic. v0.2.8 makes the Work RAM chip
25% shorter for smaller laptop windows. The complete versioned Mac ZIP
includes the compiled core, source/notices and launcher; see
[Run locally](docs/RUNNING-LOCALLY.md). The immediate goal is reliable launching
and acceptance on the user's Mac. The user reports that v0.2.5 appears to work
on their Mac. Subsequent feedback confirms sound, USB keyboard, resize and
fullscreen. Removing a fault does not recover an exception or hard crash; CPU
restart or clean restart is required. Physical gamepad acceptance remains open.
Per-access VRAM and audio bending remain
separate future milestones. Historical milestones below retain their original
research context.


## Current integration: v0.3.0 transaction VRAM

The browser now selects the existing frame model or transaction-level Mode 5
model using the same legs and bridges. Safe RAM/VRAM handoff, capability/status,
completed-frame counts and separate experiment metadata are implemented and
independently reviewed. Production packaging includes the compiled runtime and
matching source; the normal core remains a fallback.

The 99-test full suite, fresh five-profile WASM and actual-core Chromium pass.
The reviewed inactive renderer path passes the unchanged fixed performance gate;
[both timing records](docs/experiments/vram-runtime-performance-2026-10-24-v2-summary.json)
are preserved. PR #43 is merged as `4cfb983`; all seven PR/main checks pass. The complete
v0.3.0 Mac download is published and freshly verified against its checksum,
source, tag, compiled core and launcher. Audio is the next active milestone.
Physical electrical fidelity and native Mac acceptance remain separate evidence.

Development source has off-by-default PSG and FM input-data bridges with
independent controls and exports. Matching normal/runtime FM tests cover YM2612
and YM3438; an original Z80 program verifies the PSG bus route. Mixed Z80 traffic, repeated output and browser scheduling probes are now
implemented and independently reviewed. All seven PR/main checks and publication pass; the fresh public v0.4.0 ZIP
passes checksum, source/tag/version, launcher and actual-core browser checks. Z80 RAM/arbitration faults are deferred.

## v0.1 | NTSC hardware-mode foundation

**Known local working baseline (22 October 2026)**

- NTSC-U Mode 1 Genesis Plus GX WebAssembly build starts Sonic 1 in Firefox.
- Local cartridge picker, three-button controls, audio enable/mute, pause/reset.
- VDP external AD0–AD7 keyboard patchbay, one short at a time, low-dominant deterministic model.
- Core project styling renamed VRAMpage MD v0.1; decorative scanlines removed; unfiltered nearest-neighbour game image.
- User verified the game boots, controls respond, sound works, and address-net switches produce visible corruption.
- Prototype uses frame-level VRAM projection and write reconciliation. The interface must identify this as a hardware-*informed* simulation, not a cycle-accurate hardware replica.

**Acceptance gates:** local clean boot, stereo sound without fault, keyboard input, repeatable active short, restored video after disconnection (except persistence caused by genuine writes), no ROM included, no external runtime dependencies.

## v0.1.4 | Display foundation (included in v0.2.4)

- Implemented: measured window sizing, unchanged native framebuffer recovery,
  focused-control keyboard activation and synthetic browser regressions.
- Included source correction: write one native output row per input row and
  use byte pitch correctly in the pinned custom blitter. Rebuild the core; the
  legacy framebuffer recovery remains available for old core binaries.
- Verified locally: Chromium layout/input/fullscreen/media response at nine sizes.
- Verified locally: Emscripten build, full Sonic title/Green Hill in Chromium,
  fault selection/removal and clean restart.
- Verified in CI: all source tests and Chromium/Firefox/WebKit synthetic suites.
- Pending: native macOS/Firefox gameplay, fullscreen and audible playback acceptance;
  see [testing evidence](docs/TESTING.md) and [changelog](CHANGELOG.md).
- Carry the open display acceptance checks forward while v0.2 work begins; they
  remain separate from browser-independent model work.

## Completed increment: v0.2.7 first affected RAM write trace

The default-disabled metadata-only diagnostic identifies the first affected bus
write in the one-write phase-delay experiment. Traced/untraced equivalence, exact write
budgets, strict/sanitizer tests, actual-WASM coverage and independent specialist
review passed. The bounded [audio/state follow-up](docs/RAM-ALIAS-AUDIO-PHASE.md)
reproduces the one-tick player/demo delay without audio hash alignment at five
tested offsets. Corrected source allocation identifies the VBlank flag. The
[isolated instruction diagnostic](docs/VBLANK-STORE-ORIGIN.md) identifies a
zero-write at PC `$B46`. The [wait-sequence record](docs/VBLANK-WAIT-SEQUENCE.md)
then verified delayed release. The subsequent [eight-write follow-up](docs/RAM-STATUS-FOLLOWUP.md)
now verifies bounded same-input-phase player trajectory divergence; no game code
or variables were edited directly and no CPU intervention was applied.

## v0.2.0 | Logic-bending experiments

Goal: an **unscripted attract-mode desynchronisation** where Sonic's demo controller playback continues, but faulty RAM or cartridge transactions change the game state. Sonic could collide with scenery, get stuck or crash depending on the hardware fault.

**Current status:** experimental work-RAM integration and UI are implemented.
The predefined A12/A13 eight-write follow-up on the public v0.2.7 core meets the
bounded attract-mode criterion: all 596 demo-state/input tuples match baseline
at phase 0 while position differs by at least one pixel for 594 ticks, longest
run 432. Six fresh-core trials and an independent byte-identical rerun pass the
integrity and safety gates. See [protocol and limitations](docs/RAM-STATUS-FOLLOWUP.md).
This does not establish physical electrical fidelity or native Mac/visual/audible
acceptance. Earlier one-write negative and whole-demo-delay evidence remains
available in the [read-only observations](docs/ATTRACT-MODE-OBSERVATIONS.md).
The [transaction-level VRAM plan](docs/TRANSACTION-VRAM-PLAN.md) records the
source-backed architecture and test gates. Its [reviewed semantics](docs/TRANSACTION-VRAM-SEMANTICS.md) fix the byte,
cache, sprite-table and compatibility rules. The isolated native helper supplies tested byte-access and cache-dependency
primitives, and the [developer-only access diagnostic](docs/VRAM-ACCESS-DIAGNOSTIC.md)
now covers CPU/Z80 ports and DMA. Renderer/cache read integration is next; the
public app remains frame-scoped.

- Start with 68000 work-RAM address/data short model, focusing on bus read/write integration rather than arbitrary random values.
- Distinguish read and write faults and persistent emulator-RAM changes; do not
  describe stored changes as permanent physical chip damage.
- Keep RAM and VRAM fault domains separate during experiments.
- Provide fault statistics and CPU STOP/HALT monitoring; do not silently rescue crashes.
- Add deterministic reproduction metadata (model version, short pins, ROM fingerprint, activation frame and reset state).
- Document precise RAM chips and pin mappings for a chosen NTSC Model 1 board revision before claiming physical pin fidelity.
- A Sonic 1 RAM map/disassembly may be used diagnostically but **must not** hard-code specific Sonic variable edits as simulated hardware behaviour.

**Acceptance:** Test the integrated access paths, then demonstrate a normal
attract replay and at least one recorded faulted replay while preserving
unmodified game code. Follow [the experiment procedure](docs/EXPERIMENTS.md).
No guaranteed target effect for arbitrary modeled shorts.

## v0.2.1 | Explicit CPU recovery (experimental)

- Force resume or CPU-only reset after disconnecting faults, preserving RAM.
- Record every intervention; do not count forced execution as hardware fidelity
  or proof that attract-mode playback continues.
- See [CPU recovery](docs/CPU-RECOVERY.md). This review label does not complete
  the v0.2 attract-mode milestone or change the planned video/audio work below.

## v0.2.2 | Short fault contacts (experimental)

- Frame-counted RAM pulses followed by explicit force resume; adjacent-address
  write-pulse buttons and exported intervention timing.
- A repeated [one-frame survey](docs/PULSE-EXPERIMENTS.md) found smaller-change
  and changing-output candidates at one activation point; most pairs yielded
  static output despite clear CPU flags.
- Smaller corruption and continued attract-mode gameplay remain experiments,
  not acceptance claims. See [RAM pulses](docs/RAM-PULSES.md).

## v0.2.3 | Affected-write limits (experimental)

- Core-enforced transaction budgets and a one-frame maximum, with release reasons.
- Correct both halves of faulted longword writes; preserve old survey results
  as historical records of the incomplete hook.
- Repeated corrected-core surveys find small-change and divergent-output cases,
  but continued demo input and healthy gameplay remain unverified.
- See [Affected-write pulses](docs/ACCESS-LIMITED-PULSES.md).

## v0.2.4 | Chip-style address controls (experimental)

- Independent A1–A15 stuck-low switches with crossed wires on a logical chip view.
- Deterministic multi-line aliasing and exported configuration transitions.
- Physical SRAM packages/pin mapping and floating-input behavior remain unverified;
  see [Address-line chip](docs/ADDRESS-LINE-CHIP.md).

## v0.2.5 | VRAM leg switches (incremental)

- Click individual AD0–AD7 legs to toggle deterministic stuck-low signals with ×.
- Keep Bridge mode, presets and momentary contacts; masks and bridges replace one another.
- Preserve frame-scoped projection, persistent writes and VRAM/RAM exclusivity.
- Export active VRAM mask/bridge and frame-stamped line changes.
- See [VRAM leg switches](docs/VRAM-LEG-SWITCHES.md) for assumptions and reproduction.
- Continue current-stage work as v0.2.6, v0.2.7, etc.; this does not complete the
  attract-mode desynchronisation criterion or introduce per-access VRAM.

## v0.3.0 | More accurate VRAM reads and writes

- Move from frame-level projection to fault handling at VDP VRAM access paths.
- Model row/column address multiplexing and write/read timing, with explicit treatment of VDP pattern-cache invalidation.
- Investigate serial VRAM access semantics, tile fetches, scrolling and sprites.
- Validate several signal faults against recorded physical-hardware observations where practical.
- Keep deterministic low-dominant contention as a selectable *approximation* until measurements support alternatives.

## v0.4.0 | Audio bending

- Introduce Yamaha YM2612 register/address/data fault hooks and SN76489-compatible PSG bus experiments.
- Extend to Z80 sound-CPU shared memory and bus arbitration only when mapping has been verified.
- Keep clean audio separate from deliberate faults; don't apply post-mix DSP glitch filters and call them electrical faults.
- Diagnose stuck notes, corrupted patch parameters and incorrect sound playback without guaranteeing any one effect.

## Later

- Combined Video / Logic / Audio panel with saveable patch profiles and repeatable fault log.
- Per-signal controls, intermittent shorts, stuck-high/low (clearly distinguish shorts to rails from bridged active outputs).
- Save states and quick attract-mode restart.
- Pin-level reference documentation by motherboard revision, performance tests and public hardware comparison recordings.
- Consider deeper MiSTer HDL timing work; don't claim electrical circuit accuracy solely from FPGA HDL.

## Release policy

- Develop in `NixMcRetro/VRAMpage-MD`.
- Build and test with original/legally usable cartridges; **never commit newly generated or commercial ROMs**.
- Prepare complete browser/source packages with every manifest-approved cartridge, matching source, notices and checksums.
- Stage an approved thin bundle into `NixMcRetro/mcretro.net:homepages/vrampage-md/` **on a review branch only**.
- Deploy to mcretro.net only on explicit approval. A push to McRetro's main triggers the site's full Jekyll/Pagefind rebuild.

## Documentation and tests

For documentation milestones, regression coverage and manual acceptance gates, see [the Markdown documentation roadmap](docs/DOCUMENTATION-ROADMAP.md), [testing guide](docs/TESTING.md) and [documentation index](docs/README.md). Document hardware assumptions separately from experimentally verified behaviour.
