## Development Update - Interface and Release Procedure

- Distinguish read-only Work RAM activity from actual fault state in the native checkpoint guard, preserving refusal for active faults, pulses, and inputs.

- Select Subtle scanlines and the Work RAM, FM/PSG, and VRAM activity preferences by default on all viewport sizes. VRAM monitoring requires supported Transaction mode, now preferred during clean browser startup. Frame remains the manual and compatibility fallback. Retain manual Off controls, raw-output bypass, and undersampling protection.

- Move the single Session Checkpoint controls from Work RAM Lab into Recovery; existing checkpoint and recovery behaviour is unchanged.

- Add a narrow-screen Return to Emulator link to the Patchbay, keeping the current cartridge, faults, and pause state intact.

## v0.5.4 - Final release preparation

- Promote the verified v0.5.3f candidate to the next unlettered version, retaining the accepted runtime and approved cartridges.
- Include pointer-operated game focus recovery, optional scanlines with raw-output bypass, and Demo Cart v0.4.1 with the corrected Sakura header. Colour Test v1 is unchanged.
- Support owner-approved stable packaging, publication and staging without replacing previous releases. Publication and deployment remain separate.

- Use ordinary punctuation in the interface, generated website labels, and documentation.
- Use the reusable prerelease publisher and website staging workflows to prepare releases without local compilation. Publication and website deployment remain separate decisions.

## Development Update - Optional Scanlines and Game Focus

- Return keyboard focus to the emulator after pointer-operated Sound, Pause, and Fullscreen controls; direct screen clicks and Tab can reach game input. Preserve native keyboard activation of focused controls and avoid asynchronous audio focus theft.

- Restore optional Off, Subtle, and Classic display scanlines, aligned to active source rows without modifying native canvas pixels, emulator state, or fault diagnostics. Raw Emulator Output bypasses the effect; undersampled displays suppress it automatically. No new dependency or release change.

## Development Update - Demo Cart v0.4.1

- Promote the verified Sakura header correction to the default built-in cartridge; retain Colour Test and original artwork, and leave application VERSION at 0.5.3.
- Include the improved Enable Sound control and purpose-based CI artifact organisation from #197 and #198. Public release and website deployment remain separate.

## Development Update - CI and Opt-In Sakura Correction

- Retain authenticated SDK and browser dependency verification, same-run package provenance, independent source rebuild, and all existing protected checks.
- Integrate opt-in v0.4.1 Sakura piano roll header spacing with NTSC/PAL framebuffer and complete playback verification; approved v0.4.0 remains unchanged.
- Add diagnostic-only tracked-source fingerprints and observed build environment/output evidence. Compiled-output reuse remains disabled.
- See [development status](docs/DEVELOPMENT-STATUS.md) for exact checkpoint evidence and [component pipeline evidence](docs/COMPONENT-PIPELINES.md) for acceptance boundaries. No version bump, ROM promotion, release, or deployment.

## v0.5.3 — Demo Cart v0.4.0

See [release notes](docs/RELEASE-NOTES-v0.5.3.md) and [controls](docs/INTERACTIVE-CART.md).

## Development Update — Guided First Experiment

- Add compact, keyboard-operable first-experiment help with flashing/audio warnings,
  a reversible VRAM contact exercise, and Patchbay/Recovery navigation.
- Explain that disconnecting faults does not repair corrupted memory or chip state.
- Add a browser regression for keyboard activation, narrow layout, and inert help.
  Development source only; no release or cartridge changes.

## Development Update — Demo Cart v0.3.9h

- Add Spiral Tunnel, Midnight Cat, a 48-sprite planetary orbit and Prism Reactor.

## Local preview — Demo Cart v0.3.9g

- Add Afterburn as option 07 and replace both title holds with sunset and night highway sequences.

## Local preview — Demo Cart v0.3.9f

- Switch between Brass Transit and Night Drive with Left or Right in FM Music Loop.

## Local preview — Demo Cart v0.3.9e

- Audition Night Drive, a three-minute FM score with dedicated kick and snare voices.

## Local preview — Demo Cart v0.3.9d

- Highlight the selected row, align controller hints and give FM Music Loop a dedicated panel.

## Development Update — Browser Patchbay

- Explain why Show VRAM Activity is unavailable and offer a shortcut to switch
  to Transaction mode and start monitoring when supported.
- Group the chip controls and keyboard shortcuts and simplify the header.
- Return keyboard input to the emulator after choosing a cartridge.

## Development Update — Demo Cart v0.3.9c

- Frame the title menu and FM Music Loop controls with a double border.
- Keep the options and controller instructions on a solid black panel.

## Development Update — Demo Cart v0.3.9b

- Restore the frame around the lower title-screen instructions.
- Start v0.3.9b by default, retire the earlier Demo Cart entries from new
  bundles, and show the cartridge version once in the chooser.

## Development Update — Workbench Fault Status

- Mark the keyboard target and active faults on their chip cards.
- Show the first pin of a pending bridge and distinguish recent pin activity
  from bit changes with hollow and filled dots.

## Development Update — Bus Activity and Demo Cart Controls

- Show recent FM and PSG input writes and bit changes in the audio chip panels.
- Show recent address or data-line activity in Work RAM for the selected access
  direction. In VRAM Transaction mode, show address-line changes from modelled
  CPU and DMA accesses.
- Build the opt-in Demo Cart v0.3.9a with FM at startup, D-pad scene skipping,
  and separate PSG Sound and FM Music Loop menu entries.
- Support letter suffixes for prerelease cartridge and website versions.

## v0.5.2 — Full Demo Cart and Browser Stabilisation

- Promote the owner-approved full Demo Cart v0.3.8 from PR #106 to the manifest
  default: the 180-second show with original native FM/PSG music. Keep the
  20-second hook audition separate and preserve Colour Test, the original v0.1
  kit, captain portrait and logo.
- Include Discrete/Integrated FM output-model selection, applied on Clean
  Restart or a new cartridge while CPU Reset/Restore retain the active model.
- Include the owner-accepted direct Safari ROM-picker action, visible keyboard
  file actions, hidden-tab held-input cleanup, policy-safe gamepad handling and
  interrupted/suspended audio resume with muted retry after failure.
- Align the complete browser package, corresponding-source archive, checksum
  and release draft workflow at v0.5.2. Preserve earlier public assets and source/
  licence obligations. Final release checks are recorded in development status;
  this release approval does not authorize McRetro.net deployment.

## Development Documentation — Current Handoffs

- Keep concise current priorities and verification status in place, with complete
  earlier checkpoints preserved through immutable original-path Git snapshots.
- Point historical testing, runtime and recovery references directly to their
  verified source/checksum records, avoiding completed work appearing unfinished.

## Development Fix — Interrupted Audio Resume

- Resume Safari's interrupted audio context from Enable Sound, alongside the
  existing suspended-state path. Verify that audio is running before enabling it;
  rejected or ineffective resumes stay muted and can be retried.
- Use browser-neutral error text and retain native queue/gesture checks. Clarify
  the completed v0.5.1 release and approved-cartridge requirements in handoff docs.

## Development Fix — Gamepad Input Boundaries

- Keep keyboard input and completed frames working when browser policy blocks
  gamepad access. Select the first available controller after disconnected slots.
- Complete standard A-button and D-pad mapping, preserving analog-stick priority,
  short-controller safety and checkpoint suppression until a readable neutral poll.
- Cover policy denial, input release, checkpoint boundaries and actual-core A/D-pad
  input. Correct the local guide's stale claim that approved packages contain no ROMs.

## Development Fix — Keyboard File Actions

- Remove invisible duplicate tab stops from the configuration/export file inputs,
  retaining the visible Load Configuration and Load Export A/B controls.
- Verify forward/reverse focus, click/Enter/Space picker activation and inert
  configuration staging. Preserve the existing native file-loading handlers.

## Development Fix — Hidden-Tab Held Inputs

- Release held RAM contacts and keyboard inputs when the document becomes
  hidden, reusing the existing blur cleanup. Keep latched faults and recovery
  preferences; cancel recovery after contact release so it cannot rearm itself.
- Cover hidden-without-blur input release and persistent-HALT recovery, retaining
  the key press until after resumed input is checked. No native core, version,
  approved cartridge, release or website change is included.

## Development Verification — Rejected ROM Read Recovery

- Add an actual-core browser regression for delayed local-file read rejection
  while FM/region changes are pending and an accepted checkpoint exists.
- Compare copied video and stereo PCM bytes against a pre-failure baseline;
  verify active/pending settings, pause state, current/stale errors and restart
  checkpoint invalidation. Preserve existing assertions and runtime behavior.
- Keep the feature freeze active; no application, native core, version, approved
  cartridge, published release or website change is included.

## Development Instructions — Ponytail Full Mode

- Pin the existing single Ponytail rules block to upstream v5.3.3 and retain its
  MIT licence. Preserve project-specific instructions and required safety gates.
- Enable Full Mode by default for subsequent development tasks and verify actual
  Codex instruction loading from root and nested directories.
- Record the owner's Safari acceptance of PR #109; no runtime, version, release
  or website change accompanies this instruction update.

## Development Source — Direct Cartridge Picker Actions

- Keep one Choose Cartridge control with both approved built-ins and a direct
  Load Your Own ROM… button, avoiding the native-select-to-file-dialog handoff
  reported to fail in Safari. Preserve the existing validated load/recovery path.
- Test real button/keyboard picker activation, dismissal, focus and selection
  races without weakening existing cartridge or layout assertions. Native macOS
  Safari confirmation remains separate from Linux WebKit automation.
- Keep VERSION, published downloads, approved cartridges and the live site
  unchanged; this source correction requires separate publication approval.

## Development Source — FM Output Model Selector

- Add a compact Discrete/Integrated choice beside Region, retaining Discrete as
  the default MAME output model. Show active and pending identity; apply changes
  only with Clean Restart or a new cartridge.
- Preserve the active model, sound and checkpoint through pending/rejected
  choices, CPU Reset and Restore. Keep older cores usable with an unavailable
  control, and record versioned model/backend identity in exports/comparison.
- Reuse the original native proof against the production API, including both
  models under NTSC-U/PAL and real-browser checkpoint/restart behavior. Preserve
  normal hashes, VERSION, approved cartridges, releases and the live website.

## Development Proof — FM Output Models

- Verify MAME Discrete/Integrated native PCM, DAC/status, chip-local CPU/Z80
  fault routing and fixed-model save/reset/restore/restart in an isolated WASM proof.
- Keep the proof isolated from public controls and production defaults; preserve
  v0.5.1, its approved cartridges and the website. Retain matching proof source
  and notices; independently verify exact rebuilding and checkpoint replay.

## v0.5.1 — Lightweight Website Packaging

- Prepare a runtime-only website layout with approved original cartridges and
  one complete version-matched corresponding-source archive, retaining notices.
- Add source/binary/checksum verification, archive rebuild proof and footprint
  comparison. Keep current emulator controls and behavior unchanged.
- Document custom non-commercial, source-delivery and LGPL obligations and
  remaining limits on future arrangements. Record owner-approved non-commercial
  hosting, the GX default FM grant and Musashi notice inside WASM metadata.

## Development Source — Unified Cartridge Selection

- Add Choose Cartridge for the latest approved Demo Cart, original Colour Test
  and local ROMs; explicit choices cancel older asynchronous loads.
- Make one approved manifest authoritative for browser metadata, reproducible
  cartridge builds, checksums, packaging and future release gates. Include
  matching cartridge sources and notices in complete browser/static bundles.
- Preserve the app version, published releases, original artwork and separate
  website deployment approval.

# Changelog

## Development Source — Work RAM Write Inhibit

- Add independent lower/upper byte write inhibition through the compact SRAM Writes view, retaining old data while selected stores are suppressed.
- Reuse fault replacement and recovery, retain sound/checkpoint semantics, and record strict optional API state in schema-6 configurations and logic-v3 exports/comparison.
- Verify literal CPU and banked-Z80 byte lanes, counters/control traces and native normal/runtime builds. Preserve normal hashes, VERSION, releases and the website.

## Research — Work RAM Write Enables and FM Models

- Define a bounded write-only upper/lower RAM inhibit proposal, separating retained old data from data cuts and active-low control polarity from a floating wire.
- Audit exact pinned FM engine/model behavior and checkpoint constraints; add a reproducible native DAC-mode characterization probe. These research files do not change the app, native runtime, public interfaces, release or website.

## Development Source — Work RAM Data Lines

- Add runtime-only D0–D15 cuts across independent byte lanes, sharing the compact Address/Data signal view and existing fault lifecycle. Address cuts, data cuts and byte-local bridges replace one another.
- Save data masks in circuit schema 5, retain versions 1–4 imports, and export observed masks/reference identity with unavailable legacy state marked Unknown.
- Use the documented PAL Model 1 VA6.5 topology as a bounded reference; keep exact NTSC VA6 validation optional and defer additional physical-model choices until evidenced differences exist.

## Hardware Evidence — Replacement Manuals and ConsoleMods

- Review the three accessible replacement PDFs as Model II VA0/VA1 references, preserving exact source/page identities and an apparent Work RAM/serial-VRAM diagram mismatch. Index the supplied ConsoleMods leads and conflicting connector numbering; keep the target NTSC Model 1 VA6 mapping unverified. No emulator behavior, release or website changes.

## Demo Cart — Development Merge Authorized

- Correct the staging helper's review list to match its `vrampage-md` destination. Record the authorized development merge and defer full Demo Cart acceptance until around v0.6.0; preserve its original assets, published releases and separate website approval.

## Draft Demo Cart — Actual-Core Test Fixtures

- Give manual-cartridge browser tests an explicit empty startup using the existing session preference, retaining disabled-control checks and accepted-ROM identity checks.
- Keep the genuine built-in Demo Cart boot/render/override test and auto-load race coverage. No app, original asset, release or deployment change; PR #90 remains under its explicit merge hold.

## Hardware Evidence — Supplied Sega Manuals

- Record Sega developer errata, a qualified NEC Work RAM map for PAL VA6.5, Model 2 memory/encoder differences and fresh pinned MiSTer comparisons. Keep the NTSC VA6 mapping in #73 unverified.
- Extend the existing actual-WASM region test with documented ASCII hardware-enable masks and software-visible identity checks. Preserve production code, binaries, versions, release assets and website deployment.

## Development Source — Region Selection

- Add staged runtime region choices with NTSC-U as the default. Load ROM/Clean Restart applies the choice; CPU Reset retains the active region and checkpoint.
- Drive frame cadence, viewport and status from native observations; include requested/effective region identity in exports and comparison, with unavailable legacy values shown as Unknown.
- Verify software-visible regions, PAL/NTSC video/audio, exact native-frame pulses and unchanged default output. Keep the normal core fixed NTSC-U and published downloads intact; physical VA profiles remain research.

## Development Maintenance — Actions

- Upgrade setup-node, checkout, upload-artifact and setup-python to v7 and download-artifact to v8. Preserve explicit toolchain versions and archived artifacts; verify all seven PR/main checks after each individual integration.

## Development Maintenance — Dependency Updates

- Schedule weekly GitHub Actions and browser-test dependency updates; group compatible Action updates and retain separate major-version reviews and the existing CI gates.

## Development Source — Mixed-Fault Stability

- Exercise combined memory, sound-input and RGB contacts with repeated recovery/checkpoint/restart lifecycles using original cartridges and actual browser cores.
- Remove the obsolete 0 shortcut from the VRAM Reconnect All label; retain 0 chip-target cycling. Add consolidated draft candidate notes without publishing a release or website update.

## Development Source — Export Availability

- Mark VRAM runtime metadata unavailable when its optional getter returns null or throws. Preserve the legacy display fallback and tracked contacts while experiment comparisons show Unknown instead of a false frame-model match.

## Development Source — RGB Encoder Input Contacts

- Add off-by-default RGB cuts and one equal-impedance joined pair as an explicit output approximation, separate from native memory/audio faults. Raw output bypasses it; CPU Reset retains contacts and Clean Restart clears them.
- Include RGB in verified disconnect/checkpoint handling, configuration v4 with v1/v2/v3 imports, and experiment export/comparison. Preserve native cores, published versions and website deployment.

## Video Encoder Research — 27 October 2026

- Research CXA1145 RGB/composite/sync and mono-buffer paths, related encoder differences and the current RGBA browser boundary. Record a bounded RGB-input candidate and future acceptance gates; no runtime feature, version, release or deployment change.

## Development Source — Z80 RAM Write Bridge

- Add an optional, off-by-default A0–A12 write-address pair within Z80 sound RAM, preserving native bus ownership and read/fetch behavior.
- Add compact controls, exact per-owner counters, experiment comparison and configuration v3 with v1/v2 imports. Include the independent memory domain in verified disconnect, CPU recovery and checkpoint handling; preserve published versions and sound-chip reset semantics.

## Hardware Research — 27 October 2026

- Map pinned Z80 RAM, fetch, bus ownership and reset paths; specify a separate write-only RAM alias candidate and meaningful original-cartridge tests before implementation.
- Compare physical HM53461 serial-buffer capabilities, a pinned MiSTer Genesis revision and current VRAM scheduling; identify missing timing evidence and bounded fixtures.
- Record a candidate HM65256B pin map and PAL VA6.5 reference while leaving target NTSC VA6 validation open. No runtime, version, release or website changes.

## Repository Presentation — 27 October 2026

- Add restrained README section icons, a native GitHub test-ROM Tip and a chip/features table; preserve all links, credits, terms and release assets.
- Simplify the README around the hosted app, current browser download, original free colour-test ROM and upstream source credits; retain detailed guides and historical evidence.
- Record the completed, separately approved hosted deployment and link its original test-ROM/source downloads without adding a ROM to the emulator repository or changing the app version.
- Keep every release and archived download; correct obsolete latest-version routing through guarded metadata-only curation, preserving protected milestone notes and all binary/tag identities.

## v0.5.0 — Cross-Platform Browser Build

- Package the complete browser app with neutral filenames, checksums and Windows/macOS/Linux launch instructions. Keep the Mac launcher as a convenience. Prepare releases as drafts; preserve immutable v0.4.1.

- Keep chip bodies abbreviated as SRAM and VRAM; expand the headings to SRAM (Work RAM) and VRAM (Video RAM).

- Label the console memory chip SRAM (Work RAM), distinguishing its role from cartridge save SRAM; preserve existing fault models and saved-data identifiers.

- Add default-On Force Resume and CPU Recovery switches beside Randomiser. Confirm HALT for two frames, attempt Force Resume once, and permit one CPU-only reset after eight further HALT frames. Preserve user preferences, bound retries per explicit fault experiment and export policy/stage metadata; both Off selects unassisted operation.

- Keep all three Randomiser buttons visually unchanged during held or eight-frame RAM Write contacts, including VRAM text colour. Retain native blocking of conflicting VRAM actions and ordinary unavailable styling before ROM load or unsupported profiles.

- Add explicit session-only Save Checkpoint / Restore Checkpoint controls with verified fault clearing, paused immediate-image restore, held-input release and metadata-only history segments. Bound support to ordinary Mega Drive/3–6-button/SRAM profiles; preserve CPU Reset retention and Clean Restart invalidation. Keep normal-core binaries and public v0.4.1 unchanged.

- Add a developer-only checkpoint replay proof with guarded same-instance audio snapshots. Replace undefined signed shifts in the existing Blip high-pass filter with equivalent defined arithmetic; verify unchanged synthetic PCM/pixels and native sanitizer checks.

- Use Title Case consistently for buttons and labels, preserving acronyms and Work RAM naming.

- Initially add an opt-in, single armed CPU-only reset attempt after two HALT frames; the ordered default-On switches above supersede that interface and preference.

- Design the v0.5.0 opt-in single-attempt CPU recovery and explicit one-slot session checkpoint, with native state/capacity verification gates. No runtime behavior or version change in the design checkpoint.

- Remove the VRAM-only dotted disabled-button styling; retain consistent unavailable controls and RAM/VRAM safety guards. Verify CPU-only reset preserves audio fault configuration while Clean restart clears it.

- Default RAM WRITE to Hold while pressed; retain explicit eight-frame pulses and their exact timing. Fill active fault chips pale green while keeping their green outline and readable pin labels.

- Show active faults with pale green chip fills and outlines; prevent fault digits on a focused Work RAM preset from activating global VRAM.

- Add a compact Clean restart copy, optional sustained A11–A15 write contacts, and chip-targeted 1–9 shortcuts with 0 cycling VRAM/WRAM/FM/PSG and a separate keyboard-target label.
- Record user-reported Mac Safari audio, tab/app switching, randomiser, RAM pulse and recovery acceptance.

- Stage cartridge replacements so rejected or stale file reads cannot poison the running cartridge, Clean restart or export identity; stop truthfully if core activation fails after mutation.

- Stop stale queued audio across pause/mute/visibility/restart boundaries and avoid accumulating buffers while the browser AudioContext is suspended, without changing emulated sound or fault state.

- Add compact CPU reset and ten individual A11–A15 write-only RAM pair buttons. Each lasts eight emulated frames and disconnects without automatic CPU recovery; these replace the earlier random eight-write/one-frame shortcut.
- Add a Randomiser row with separate PSG, FM and VRAM buttons for chip-local cuts or bridges, reusing existing models and exports.
- Compare two saved experiment exports locally without changing emulation; distinguish matching, different and unavailable identities and inspect recorded settings, counters and recovery outcomes.
- Add all-domain disconnection with pulse/held-action cancellation and partial-failure reporting. Preserve play/pause on confirmed complete clears; pause failed or unverified clears for inspection.
- Clarify that CPU recovery clears RAM/VRAM faults while leaving audio faults unchanged. Preserve explicit resume and clean restart as separate actions.
- Keep the public v0.4.1 package and historical evidence unchanged.
- Complete combined workbench acceptance across configuration, presets, chip randomisation, eight-frame contacts, removal, recovery, restart, export and comparison; enter feature freeze for stabilisation.
- Ignore Ctrl/Meta/Alt modified keyboard events in game controls so browser shortcuts do not pause, change faults or press controller buttons; retain unmodified keys and Shift momentary presets.

## v0.4.1 - compact chip workbench

- Bring the four modeled circuits into a compact chip-local workbench, retaining VRAM/Work RAM controls and adding FM/PSG leg controls.
- Add runtime-only FM/PSG stuck-low data masks alongside existing pair bridges, preserving normal synthesis and reset semantics.
- Save stable VRAM, RAM, PSG and FM settings in a strict versioned JSON file, separate from experiment exports and ROM/memory data.
- Preview imports without changing the circuit; explicitly apply after capability and pulse checks. Retain existing memory-domain handoffs and independent audio controls.
- Preserve counters when configurations differ only in bridge endpoint order. Pause on later rejected or throwing core operations and report unavailable state honestly.
- Make future release dispatch create only an absent tag before verifying its source commit; never move existing tags or replace public releases.
- Keep the published v0.4.0 package unchanged.

## v0.4.0 - audio input bridges

- Add an off-by-default PSG input-data bridge in the optional runtime, before register decoding and synthesis.
- Add browser pair controls, truthful support/reset status and exact decimal counters in experiment exports; retain clean normal audio and legacy-core fallback.
- Add an independent FM write-input bridge for YM2612 and YM3438, covering address and data bytes while preserving native port, cycle and busy-status handling. Full sound reset clears it; Z80-only partial reset preserves the configured bridge and counters.
- Verify original synthetic Z80-to-PSG traffic through BUSREQ/RESET, with exactly three writes and two changed bytes. Compare generated FM samples against matching normal cores for both backends.
- Verify actual Z80 FM/PSG mixed writes, isolated and simultaneous counters, and exact repeated output for both FM backends. Observe native stereo 44.1 kHz scheduling bounds, pause/resume and a synthetic visibility event.
- Package the audio-input milestone with matching modified source and Mac launcher. Preserve the original v0.3.0 download. Z80 RAM/arbitration faults, audible/native Mac and physical validation remain outside this release.

## v0.3.0 - transaction-level VRAM

- Select frame projection or logical-byte transaction VRAM in the browser and use the existing legs, bridges and presets. Preserve the default frame-model fallback.
- Coordinate RAM/VRAM handoffs with prevalidation, rollback, pulse-budget protection and truthful recovery status. Export separate model metadata, transaction counts and transition results without rewriting historical records.
- Ship the reviewed runtime with matching source and test the extracted package in Firefox/WebKit plus actual-core Chromium. Preserve normal fallback binaries.
- Snapshot inactive render state once per synchronous renderer call; keep active mapping unchanged. Preserve the first failed performance measurement and require the unchanged gate before publication.

## Post-v0.2.8 optional runtime build

- Add an explicit transaction-runtime core build with isolated source, flags and outputs, preserving the normal app and release.
- Include matching modified source, API shim and rebuild instructions. Reject invalid profiles before mutation and protect existing output data.
- Exercise the production builder and normal/runtime/normal switching through the actual-WASM CI suite. UI selection, experiment exports and v0.3.0 acceptance remain separate work.

## Post-v0.2.8 safe VRAM model API groundwork

- Separate an optional runtime API from diagnostic handler/memory/cache test exports. Preserve the normal build and immutable v0.2.8 download.
- Validate public JavaScript arguments before WASM coercion and numeric C arguments before narrowing; reject invalid/unsupported changes atomically.
- Expose model/support metadata and completed-frame byte counts, preserving legacy controls and application-owned RAM/VRAM orchestration.
- Cover real five-profile WASM, module callbacks, counter snapshots and strict previous-vendor guard upgrades. The production runtime builder, UI and experiment-export integration remain future work.

## Post-v0.2.8 renderer diagnostic groundwork

- Preserve the complete failed first performance record and independent audit. Skip redundant inactive CPU/DMA mode synchronization with a reviewed cached flag and focused strict/sanitizer coverage; the corrected 91-test integration and separate fixed-protocol performance run pass, with both measurement records retained.

- Route all pinned Mode 5 renderer/cache reads in the separately compiled diagnostic, preserving original normal-build loads.
- Add strict source-drift rejection, endian/wrap helper tests and four-core visible/cache/SAT/lifecycle fixtures with independent pixel oracles.
- Add a fixed, provenance-checked recurring-DMA performance protocol; final performance and CI acceptance remain separate gates.
- Keep full timing archives at an immutable Git commit with linked summaries in the Mac package, preserving nested-archive rejection and every recorded measurement.
- Keep the public frame-scoped VRAM model and v0.2.8 release unchanged.

## v0.2.8 release inventory

- Record the verified public package and exact source commit in the release catalog.
- Direct new users from older editorial release notes to v0.2.8 while preserving original notes, tags, binaries and checksums.

## v0.2.8 CI provisioning repair

- Use the standard signed Ubuntu package mirror for browser system libraries after repeated slow Azure-mirror downloads.
- Bound idle transfers, retries and setup time while retaining pinned browsers, dependency lists and all required tests.

## v0.2.8 - compact work-RAM chip layout

- Reduce the work-RAM chip height to fit more comfortably in a 13-inch MacBook
  Air browser window. Keep labels inside the body, short legs, crosses and
  keyboard operation intact. The VRAM chip keeps its existing dimensions.
- Add synthetic browser layout checks at 1280×720 and 1280×800 alongside the
  existing 1366×768 viewport. These checks do not represent native Mac testing.

## Post-v0.2.7 renderer helper checkpoint

- Add ordered, wrapped renderer byte-read helpers with host-layout packing and an inactive direct-load path, ready for separately reviewed renderer routing.
- Test literal endian expectations and host-lane conversion with strict and sanitizer builds.
- Preserve worktrees and source checkpoints under `/workspace` after temporary uncommitted renderer work was lost. Public renderer behavior and release remain unchanged.

## Post-v0.2.7 VDP access integration

- Add a developer-only transaction path for Mode 5 CPU/Z80 ports and VRAM DMA endpoints, preserving legacy frame-scoped behavior by default.
- Access the real core VRAM store through logical-byte mapping and host-lane conversion, with bounded reverse cache bookkeeping.
- Keep renderer mapping, public model selection, release acceptance and physical fidelity as separate unfinished work.

## Post-v0.2.7 native VRAM transaction groundwork

- Define logical-byte mapping, supported-mode gating, DMA lanes and mapped sprite-table policy with explicit fidelity limits.
- Specify reverse tile-cache dependencies, model/API compatibility, counter meanings and lifecycle rules before native-helper implementation.
- Add an isolated native helper for ordered byte access, bounded reverse cache dependencies, lifecycle state and per-frame counters, with exhaustive mapping and strict/sanitizer tests.
- Record independent source/code review and scalar examples; preserve the frame-scoped runtime and public v0.2.7 package.

## Post-v0.2.7 transaction-level VRAM planning

- Map the pinned CPU/Z80, DMA, renderer, cache and sprite-table access paths before runtime changes.
- Define staged semantics, compatibility, cache-alias, boundary, actual-WASM/browser and performance gates.
- Retain the current frame-scoped app and public v0.2.7 download; v0.3.0 remains a future acceptance milestone.

## Post-v0.2.7 eight-write follow-up

- Define one separately named A12/A13 eight-write trial with the existing public core, activation timing and trajectory criteria.
- Reuse the bounded observer and report gates without changing historical defaults, fault models, runtime API or published app.
- Extend clean-source provenance to the new entry point and its self-contained tests.
- Record independently reproduced same-input-phase player-position divergence: 594 of 596 ticks differ by at least one pixel, longest run 432; all protocol and recorded safety gates pass.

## Post-v0.2.7 configured object-alias experiment

- Reuse the bounded observer driver for separately named, validated write-pulse experiments while preserving its default scenarios and historical records.
- Define one A12/A13 object-memory alias candidate with separate protocol integrity, source hypothesis and phase-aligned trajectory criteria; retain negative outcomes honestly.
- Record a repeated D022-to-C022 status-byte alias with continuing demo input and no monitored trajectory divergence; preserve actual legacy baseline/A10/A11 observations exactly.
- Keep the normal emulator, public v0.2.7 package, fault models and runtime API unchanged.
- Make package-validation fixtures self-contained for clean CI checkouts, preserving positive validation and independent JS/WASM hash-rejection coverage.

## Post-v0.2.7 bounded wait diagnostic

- Add an isolated, default-disabled developer diagnostic for bounded actual-bus flag classes and wait-loop milestones. Keep the normal app, runtime API and public download unchanged.
- Match the instruction profile to a complete Revision 0 source build with the supported cartridge fingerprint; reject malformed records, wrong profiles, overflow and mismatched provenance.
- Reuse one staged compilation for existing origin tests and new CPU regressions, including disabled and non-RAM IO paths.
- Record repeated tick-1801 failed clear and tick-1802 wait/caller release with public-core equivalence; sustained gameplay divergence remains unproven.
- Record efficient execution rules for checkpoints, bounded worker context, focused iteration checks and one CI watcher.

## Post-v0.2.7 CI browser reuse

- Cache pinned Playwright browser binaries across eligible GitHub Actions runs and share the Chromium key between UI and actual-core jobs.
- Save browser downloads before tests, cache build-job Python dependencies, and separate OS dependency installation from binary verification without skipping checks.
- Check and reuse available build tools before invoking apt; retain installation fallback for missing CMake, Python, Git or Make.

## Post-v0.2.7 instruction-origin diagnostic

- Add isolated developer-only staging and scalar instruction-origin diagnostics without changing the normal emulator, runtime API, app version or public package.
- Verify instruction-start PC with synthetic CPU tests, preserve unknown PC for address-error exception writes, and test pulse cutoff, disabled tracing and record reset.
- Record repeatable zero-write classification at PC `$B46` for the VBlank flag alias, with fresh-core observational equivalence against public v0.2.7. Sustained gameplay divergence remains unproven.

## Post-v0.2.7 RAM alias investigation

- Correct the living source annotation: `$F62A` is the VBlank routine flag, not a sprite-buffer entry. Preserve the original generic trace and all historical JSON.
- Add a separate read-only developer protocol comparing generated audio and named state against phase-aligned demo/player observations. The application and published v0.2.7 core remain unchanged.

- Record eight repeatable actual-core trials: one-tick demo/player shift persists, with no audio hash alignment at the five tested offsets. Exact causality and audibility remain unproven.

## v0.2.7 - optional first affected RAM write trace

- Publish and freshly verify the complete Mac ZIP, and advance the release catalog/download links while preserving previous binaries, tags and original-description archives.

- Add a default-disabled metadata-only first-write diagnostic without changing the fault model or write budgets.
- Add native and actual-WASM regression coverage and a bounded traced/untraced experiment runner.
- Record user-reported Mac Firefox sound, USB keyboard, resize, fullscreen and restart behaviour; physical gamepad remains untested.
- Preserve existing releases, pinned observer profiles and experiment records.
- Read clean-restart browser-test counters atomically so animation ticks cannot split the exact reset assertion; application behaviour is unchanged.

## Post-v0.2.6 experiment tooling

- Add a read-only, pinned-ROM/core demo-state observer with byte-lane, field-width,
  timing, provenance and pre-fault comparison tests. Emulator behaviour is unchanged.
- Preserve separate six-trial protocol 1 and protocol 2 records. Add phase-aligned
  player/demo comparisons that distinguish the observed one-tick delay from
  still-unproven sustained gameplay divergence. Earlier records remain unchanged.

## Development coordination

- Add permanent agent instructions, prioritised work queue and verified status checkpoint.
- Record fresh v0.2.4 download/launcher checks and qualified Mac feedback separately
  from synthetic browser/core evidence. Keep v2.4.0 deleted as requested.
- Require specialist review for demanding emulator work and direct demo-playback
  evidence before claiming the RAM attract-mode milestone.

## v0.2.6 - experiment build identification

- Add export schema version 1 and application version/source commit metadata.
- Load package metadata in the background; missing, invalid or pending metadata
  exports an explicit unavailable status and null source commit without blocking use.
- Generate identical root and browser-readable build manifests in the complete ZIP.
- Preserve fault models, existing export fields and historical experiment records.

## Release-history maintenance

- Add missing canonical historical releases from v0.1.0 through v0.2.3 at
  their original commits, with explicit source-only status and current download links.
- Remove the superseded v2.4.0 release entry while retaining its Git tag and commit.
- Keep v0.2.5 as the latest runnable release and preserve v0.2.4 assets.
- Use plain hyphens in release titles and notes. Application version is unchanged.


## v0.2.5 - independent VRAM leg switches

- Toggle AD0-AD7 address nets independently with mouse or Enter/Space; × marks
  a stuck-low line. Reconnect one leg or all contacts without undoing stored writes.
- Preserve paired bridges in explicit Bridge mode and via existing presets/shortcuts.
- Keep VRAM masks, bridges and work-RAM faults exclusive; recovery/restart clears masks.
- Export VRAM mask/bridge state and line-transition history; legacy cores retain bridges.
- Upgrade already-patched vendor sources safely so rebuilds include the new API.
- Keep v0.2.4 and older recorded experiments/releases intact. This remains a
  frame-scoped approximation, not the planned v0.3.0 transaction-level model.


## v0.2.4 - consolidated runnable release

- Consolidate the linear source-import, display and v0.2.4 development history.
- Provide a versioned complete Mac ZIP containing the compiled emulator,
  corresponding source, licence notices and double-click launcher.
- Put download and launch instructions first; retain technical/history records.
- Preserve existing fault models, recovery, pulses, exports and display behavior.

### Compact-diagram follow-up

- Compact both chip diagrams, especially VRAM, with internal signal labels and
  short external legs. Preserve work-RAM disabled-line crosses and all bridge,
  keyboard, recovery and export controls.

## v0.2.4 - chip-style address-line switches, 22 October 2026

- Add keyboard/mouse wire buttons on a conceptual work-RAM chip. Crosses mark
  independently forced-low A1-A15 signals; multiple lines may be disabled.
- Add deterministic address masks with read/write direction, persistent aliasing
  writes, transition metadata and reset/recovery/domain exclusivity.
- Preserve paired faults and pulses; older cores disable only the new switches.
- Document the stuck-low assumption and unverified physical pin arrangement in
  [Address-line chip](docs/ADDRESS-LINE-CHIP.md).

## v0.2.3 - affected-write pulse limits, 22 October 2026

- Add core-enforced 1/2/4/8 affected-write limits with a one-frame cutoff and
  release-reason exports. Preserve existing frame controls on older cores.
- Fix the missing RAM-fault hook on the first half of a 32-bit write, exposed
  by the new actual-WASM cutoff regression. Ordinary faulted longwords change.
- Record corrected-core frame/write surveys and activation-specific outcomes;
  one affected write does not guarantee small or recoverable corruption.
- See [Affected-write pulses](docs/ACCESS-LIMITED-PULSES.md) for semantics,
  test evidence and the historical-survey caveat.

## v0.2.2 - experimental RAM pulses, 22 October 2026

- Add a deterministic 14-pair pulse survey, independent protocol tests and
  repeated actual-cartridge scalar/hash results. Record smaller-change and
  divergent-output candidates without claiming successful demo desynchronisation.

- Apply selected RAM faults for 1/2/4/8 emulated frames, then disconnect and
  attempt force resume. Add 14 adjacent-address write-pulse buttons.
- Record pulse timing, configuration, cancellation and recovery linkage in JSON.
- Cancel pending pulses on explicit replacement/disconnect/restart; retain
  frame-based timing during pause or hidden tabs. Older cores disable pulses.
- Document that a frame may corrupt many accesses; small or recoverable
  corruption is not guaranteed. See [RAM pulses](docs/RAM-PULSES.md).

## v0.2.1 - experimental CPU recovery, 22 October 2026

- Add explicit disconnect-and-force-resume and CPU-only reset actions. Preserve
  RAM and fault counters; neither action guarantees recovered gameplay.
- Record intervention frames and before/after CPU flags in experiment JSON.
- Preserve older-core support with recovery disabled when its export is absent.
- Add actual-WASM STOP/HALT/reset checks and browser recovery/metadata regressions.
  See [CPU recovery](docs/CPU-RECOVERY.md) for semantics and acceptance limits.

## v0.2.0 - work RAM integration (in progress)

- Extend the 64 KiB big-endian work-RAM model to byte and word transactions with
  byte-lane constraints and a low-dominant digital fault rule.
- Integrate CPU data/fetch, VDP DMA and Z80 bank access paths; add a separate RAM
  fault panel, CPU STOP/HALT monitor and experiment metadata export.
- Verify 50 Python tests, nine actual-WASM original-cartridge checks and six
  synthetic logic UI checks on Chromium. Record repeated actual-cartridge faults,
  including HALT/static-output outcomes; continued demo input remains unverified.
- No physical
  pin map or Sonic-specific outcome is claimed; see [Logic bending](docs/LOGIC-BENDING.md)
  and the [experiment procedure](docs/EXPERIMENTS.md).

- Provide a ready-built local review ZIP through the manual GitHub Actions build,
  with pinned Emscripten 4.0.23, so downloads work independently of cloud workspace connectivity.
- Add `START.command` and a Python local launcher for ready-built review bundles;
  no Emscripten installation is needed to play the bundled app.

## v0.1.4 - review candidate, 22 October 2026

- Fit the normal-window picture to the measured space below the header and above
  the game controls/help, including wrapped controls. Remove the 570-pixel cap.
- Preserve the 320×224 canvas and 10:7 picture proportions independently of CSS
  sizing; retain fullscreen repainting and legacy raw/recovery output.
- Correct the pinned WebAssembly custom blitter's doubled row address and
  byte-pitch-as-pixel indexing. A rebuilt core is required. Emscripten build,
  guard tests and a Chromium cartridge smoke test passed; see the test record.
- Restore Enter/Space activation of focused patchbay buttons and other controls.
- Add optional Playwright regression tests using an original synthetic core,
  screenshot artifacts and a three-engine CI job. Local Chromium results and
  outstanding manual/other-engine checks are recorded in [Testing](docs/TESTING.md).
- Keep `framebuffer.js` recovery unchanged for legacy cores. This correction is
  in the core output path; it does not change emulation timing, audio or faults.

## v0.1.3 - existing prototype

- Automatic OS Light/Dark appearance and display-only missing-row recovery,
  including mixed-parity gaps; raw emulator output remains selectable.
- Documentation/testing foundation describes modelling limits and release gates.
- Historical local gameplay observations are not new cross-browser verification.
