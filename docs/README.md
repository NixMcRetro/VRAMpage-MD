# VRAMpage MD documentation

VRAMpage MD is a browser workbench for experimenting with video memory, Work RAM,
and sound-chip inputs in a modified Mega Drive / Genesis emulator. Its controls
represent hardware-informed digital models.

The next stable release, v0.5.5, is in preparation. See [release notes](RELEASE-NOTES-v0.5.5.md). The download links below still point to the published v0.5.4 package.

## Start here

| Task | Where to go |
| --- | --- |
| Open the hosted app | [Play on McRetro.net](https://mcretro.net/projects/vrampage-md/) |
| Run the v0.5.4 final package | [Browser ZIP](https://github.com/NixMcRetro/VRAMpage-MD/releases/download/v0.5.4/VRAMpage-MD-v0.5.4-browser.zip), [Run locally](RUNNING-LOCALLY.md) |
| Learn the controls | [User Guide](../USER-GUIDE.md), [Project overview](../README.md) |
| Review or verify v0.5.4 | [GitHub release](https://github.com/NixMcRetro/VRAMpage-MD/releases/tag/v0.5.4), [Release notes](RELEASE-NOTES-v0.5.4.md), [Corresponding Source ZIP](https://github.com/NixMcRetro/VRAMpage-MD/releases/download/v0.5.4/VRAMpage-MD-v0.5.4-corresponding-source.zip), [Checksums](https://github.com/NixMcRetro/VRAMpage-MD/releases/download/v0.5.4/SHA256SUMS.txt) |
| Publish and deploy without ChatGPT | [Owner's release procedure](OWNER-RELEASE.md) |
| Find current development work | [Work queue](WORK-QUEUE.md), [Development status](DEVELOPMENT-STATUS.md), [Roadmap](../ROADMAP.md), [Changelog](../CHANGELOG.md) |
| Find an older download | [Release history](RELEASE-HISTORY.md), [v0.4.1 complete Mac ZIP](https://github.com/NixMcRetro/VRAMpage-MD/releases/download/v0.4.1/VRAMpage-MD-v0.4.1-macos.zip) |

The original Colour Test is silent. Use the Demo Cart for FM or PSG experiments.
[Colour Test ROM](https://mcretro.net/assets/downloads/2026/10/vrampage-md/VRAMpage-MD-Colour-Test.bin), [Colour Test ROM and source](https://mcretro.net/assets/downloads/2026/10/vrampage-md/VRAMpage-MD-Colour-Test.zip)

## Release and contributor references

- [Release history](RELEASE-HISTORY.md) — Canonical historical versions and current runnable downloads
- [Release presentation](RELEASE-CURATION.md) — Verify the published catalogue without changing releases
- [Versioning](VERSIONING.md) — Current source version and historical identifier mapping
- [v0.5.1 release notes](RELEASE-NOTES-v0.5.1.md) — Preserved lightweight-packaging release record
- [v0.5.2 release checkpoint](DEVELOPMENT-CANDIDATE.md) — Scope and verification for the published release
- [Build and deployment](DEPLOYMENT.md) — Versioned local downloads and separately authorised website deployment
- [Built-In Cartridges](BUILT-IN-CARTRIDGES.md) — approved manifest, selector, reproducible builds and mandatory release gates
- [v0.5.1 lightweight deployment](LIGHTWEIGHT-DEPLOYMENT-v0.5.1.md) — Published static layout and packaging record
- [v0.5.1 licence audit](LICENCE-AUDIT-v0.5.1.md) — Published package source and notices audit
- [Testing guide](TESTING.md) — Automated and manual test matrix, commands and release gates
- [Component pipeline evidence](COMPONENT-PIPELINES.md) - Tracked-source and observed build identity, CI timings, and reuse boundaries

## Workbench controls

- [Compact chip workbench](CHIP-WORKBENCH.md) — chip-local leg controls, audio masks, layout and model limits
- [Circuit configuration files](CIRCUIT-CONFIGURATIONS.md) — development save/preview/apply format, capability checks and failure semantics
- [Experiments](EXPERIMENTS.md) — Read-only saved-export comparison and repeatable zero-fault/RAM-fault procedure
- [Video output](VIDEO-OUTPUT.md) — 640-pixel source stride, native pixels, missing-line recovery and raw output
- [Session checkpoints](SESSION-CHECKPOINT-API.md) — Explicit session-only checkpoint semantics, supported profiles and validation gates
- [CPU recovery](CPU-RECOVERY.md) — v0.2.1 force-resume/reset semantics, metadata and limits
- [v0.5.0 recovery/checkpoint plan](RECOVERY-CHECKPOINT-PLAN.md) — Ordered recovery, one-session checkpoint and acceptance gates
- [Region and hardware profile plan](REGION-PROFILES-PLAN.md) — Development region selection, native lifecycle, acceptance evidence and board limits
- [RGB Encoder Input Contacts](RGB-ENCODER-INPUTS.md) — development-source output approximation, explicit electrical assumptions and lifecycle limits

## VRAM and Work RAM

- [Logic bending](LOGIC-BENDING.md) — v0.2 work-RAM model, runtime scope and known limits
- [VRAM transaction semantics](TRANSACTION-VRAM-SEMANTICS.md) — Selected byte, cache, sprite-table, model/API and recovery rules for staged integration
- [Transaction-level VRAM plan](TRANSACTION-VRAM-PLAN.md) — Pinned access-path inventory, compatibility decisions, staged test gates and current progress
- [VRAM leg switches](VRAM-LEG-SWITCHES.md) — v0.2.6 AD0-AD7 toggles, crosses and bridge selection
- [Address-line chip](ADDRESS-LINE-CHIP.md) — v0.2.6 crossed-wire controls, stuck-low assumptions and logical bus mapping
- [Work RAM Data Lines](WORK-RAM-DATA.md) — Runtime byte-lane cuts, compact controls, lifecycle and evidence boundary
- [Byte transactions](WORK-RAM-BYTES.md) — Standalone byte-lane rules and regression coverage
- [Work RAM Write Inhibit](WORK-RAM-WRITE-INHIBIT.md) — Optional lower/upper byte-store suppression, lifecycle and recorded state
- [RAM pulses](RAM-PULSES.md) — Short contacts, quick address write pairs, frame timing and cancellation
- [Affected-write pulses](ACCESS-LIMITED-PULSES.md) — v0.2.3 transaction cutoffs, longword fix and corrected-core comparisons

## Audio and Z80 RAM

- [Audio bending](AUDIO-BENDING.md) — signal paths, bus ownership, controls, recovery, browser scheduling and evidence limits
- [FM register-input bridge](FM-DATA-BRIDGE.md) — YM2612 input model and fault semantics
- [PSG data-input bridge](PSG-INPUT-DATA-SEMANTICS.md) — PSG input model and fault semantics
- [FM Output Model Selector](FM-OUTPUT-MODEL.md) — Staged Discrete/Integrated behavior, observations and acceptance gates
- [FM Output Model Proof](FM-MODEL-PROOF.md) — Isolated actual-WASM acceptance for Discrete/Integrated output and checkpoint lifetime
- [FM Engine and Output-Model Research](FM-VARIANTS-RESEARCH.md) — Native model probe, engine/model distinction and checkpoint constraints
- [Z80 RAM Write Bridge](Z80-RAM-WRITE-BRIDGE.md) — development-source controls, native scope, counters, configuration and recovery for the optional write-only address pair
- [Z80 Sound RAM Research](Z80-RAM-RESEARCH.md) — verified access/ownership map, proposed write-only alias model and future test gates; no new runtime feature

## Hardware research and emulator diagnostics

- [Sega Manual and MiSTer Evidence](SEGA-MANUAL-EVIDENCE.md) — Primary errata, qualified PAL/Model II RAM maps, ConsoleMods leads and source conflicts
- [VA6 Work RAM Validation](VA6-RAM-VALIDATION.md) — candidate manufacturer pin map and PAL VA6.5 reference; requested NTSC VA6 mapping remains unverified
- [Work RAM Write-Enable Research](WORK-RAM-WRITE-ENABLE-RESEARCH.md) — Proposed byte-write inhibition, active-low polarity and literal acceptance criteria
- [VRAM Timing Research](VRAM-TIMING-RESEARCH.md) — primary memory-device evidence, pinned MiSTer/core comparison and limits before physical serial/raster modelling
- [Video Encoder Research](VIDEO-ENCODER-RESEARCH.md) — CXA1145 signals, related encoders and the browser-model boundary; historical research checkpoint
- [Renderer diagnostic](VRAM-RENDER-DIAGNOSTIC.md) — Mode 5 read inventory, visible/cache acceptance and performance gates
- [VDP access diagnostic](VRAM-ACCESS-DIAGNOSTIC.md) — Developer-only CPU/Z80/DMA hooks, actual-WASM checks and remaining renderer gates
- [Safe VRAM model API groundwork](VRAM-PUBLIC-MODEL-API.md) — optional runtime and diagnostic export separation, validation and acceptance
- [Optional runtime core build](VRAM-RUNTIME-BUILD.md) — isolated production command, corresponding source, profile switching and remaining application gates
- [Native Checkpoint Replay Proof](CHECKPOINT-REPLAY-PROOF.md) — Developer-only capacity, audio continuity and synthetic replay evidence

## Experiments and historical notes

- [Attract-mode observations](ATTRACT-MODE-OBSERVATIONS.md) — read-only demo markers, repeated trials and acceptance limits
- [First affected RAM write trace](RAM-WRITE-TRACE.md) — optional generic diagnostic and bounded private comparison
- [VBlank/RAM alias and audio phase protocol](RAM-ALIAS-AUDIO-PHASE.md) — read-only developer experiment with corrected source interpretation
- [VBlank store origin](VBLANK-STORE-ORIGIN.md) — isolated diagnostic build, CPU provenance tests and bounded write classification
- [VBlank wait/release sequence](VBLANK-WAIT-SEQUENCE.md) — bounded actual-bus flag and instruction observations following the one-write alias
- [Object-memory alias candidate](RAM-GAMEPLAY-CANDIDATE.md) — predefined phase-aligned gameplay experiment, outcomes and limits
- [Eight-write status follow-up](RAM-STATUS-FOLLOWUP.md) — separately predefined object-memory trial using the same core, timing and success criteria
- [Pulse survey](PULSE-EXPERIMENTS.md) — Repeated actual-core survey of all adjacent address write pairs
- [Original documentation roadmap](DOCUMENTATION-ROADMAP.md) — Historical plan from the v0.1.3 baseline
- [Source import](IMPORTING.md) — How the original v0.1 working prototype entered GitHub
- [Prototype notes](PROTOTYPE-V0.1-NOTES.md) — Historical first-stage implementation and technical assumptions

## Documentation conventions

- **Describe what works today separately from what is planned.** Mark features as Implemented, Experimental, Planned or Unverified. Label the v0.2 work-RAM model Experimental until genuine-game checks are recorded; do not imply a verified Sonic outcome or sound bending.
- Record the tested build/ref, hardware revision, game region and display mode where relevant. An NTSC target does not make every game or clone board identical.
- Separate physical facts (with a source), emulator behaviour (with a code location), and digital approximations (with an explicit assumption).
- Keep instructions executable from the **repository root**; where a user must start elsewhere, give the full `cd` command.
- Never add ROM images, game-derived screenshots or secret credentials to the repository. Test games must be original, redistributable homebrew with recorded licensing and provenance.
- Keep screenshots optional for comprehension; provide alt text, keyboard instructions and Markdown descriptions.
- Update the appropriate docs and regression tests in the same pull request as a behaviour change.

## Maintainer release rule

VRAMpage-MD development does not automatically publish to `mcretro.net`. Deploy only a reviewed, approved static build to `/projects/vrampage-md/` through a **separate branch** of the website repository. That merge triggers a full Jekyll/Pagefind rebuild.

See [agent instructions](../AGENTS.md) for review and publishing rules.
