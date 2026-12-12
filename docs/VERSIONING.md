# Versioning policy

`VERSION` is **0.5.2**, the [latest published application release](https://github.com/NixMcRetro/VRAMpage-MD/releases/tag/v0.5.2).
It bundles the full Demo Cart v0.3.8. The [release audit](https://github.com/NixMcRetro/VRAMpage-MD/pull/118)
records verification, published checksums and publication. McRetro.net serves
the [v0.5.3c prerelease](https://github.com/NixMcRetro/VRAMpage-MD/releases/tag/v0.5.3c).

## Lettered beta builds

Start each new base version with suffix `a` and advance through `b`, `c`
and subsequent lowercase letters. For example, Demo Cart betas can progress
through `v0.3.9a`, `v0.3.9b` and `v0.3.9c`. Include the letter in the firmware
title, ROM filename and build report. The suffix alone marks the beta in both
the ROM title and website footer. Build betas to their own paths for local loading.

Website betas use the application's independent version series, for example
`v0.5.3a`. Display the full beta identifier in the footer and keep the canonical
application version and source commit in build metadata. Build a [labelled static preview](https://github.com/NixMcRetro/VRAMpage-MD/pull/127)
with `python3 scripts/package-website.py --output DIR --beta-version 0.5.3a`.
For an approved GitHub prerelease, dispatch **Build VRAMpage MD website bundle**
on verified main with `beta_version=0.5.3a`. The workflow names both release ZIPs
with the lettered identifier, verifies the source rebuild and tests the static
bundle. The static source page links to the same-origin archive and the matching
GitHub prerelease asset. Use that exact static artifact for an approved deployment.

VRAMpage MD is experimental, **not version 2.x**. Use semantic-looking
`MAJOR.MINOR.PATCH` identifiers with leading `0` until a deliberately
approved stable release. The delivered VRAM milestone is `v0.3.0`; the audio-input milestone is
`v0.4.0`. Later workbench improvements retain experimental 0.x numbering.
Do not declare `v1.0.0` solely because a new patchbay control was added.

## Corrected feature history

| Feature | Canonical version | Earlier provisional wording |
|---|---|---|
| Initial working emulator, UI and video recovery | v0.1.0-v0.1.3 | unchanged |
| Native blitter repair and browser-window sizing | v0.1.4 | unchanged |
| 68000 work-RAM fault model and integration | v0.2.0 | v0.2 (experimental) |
| Explicit CPU recovery | v0.2.1 | v2.1 |
| Short fault pulses | v0.2.2 | v2.2 |
| Write-limited pulse and 32-bit write repair | v0.2.3 | v2.3 |
| Chip-style address-line controls and consolidated Mac download | **v0.2.4** | v2.4 / v2.4.0 |

The `v0.2.4` release includes all preceding milestones; it does **not**
imply the attract-mode desynchronisation acceptance criterion is complete.

v0.2.5 adds independent VRAM AD0-AD7 leg switches within the current
frame-scoped model. v0.2.6 adds build identification to experiment exports.
v0.2.7 adds a default-disabled metadata-only first-affected-write diagnostic.
v0.2.8 compacts the work-RAM chip layout without changing the VRAM chip.
Further incremental RAM-stage improvements use v0.2.9, etc. The transaction-VRAM milestone uses v0.3.0; the audio-input milestone
uses v0.4.0. A leg switch does not advance either milestone.

## What changes and what remains historical

- New app titles, export `modelVersion`, generated protocols, release assets,
  download URLs, GitHub release titles/tags and living documentation use the
  canonical version in `VERSION`.
- Past commits, pull request numbers/titles, closed branches, already recorded
  experimental JSON files, original tool outputs and old review artifacts
  are immutable historical evidence. Their old `2.1-experimental`,
  `2.2`, `2.3-experimental`, etc. labels mean the corresponding
  **v0.2.x** development stage; do not rewrite or regenerate those files.
- The older `v2.4.0` GitHub release was published before this correction.
  Its superseded release entry and attached assets have been removed. Its original
  Git tag and commit remain as source-history references. The corrected `v0.2.4`
  and subsequent `v0.2.x` downloads remain available. Never silently retag a public
  historical release.
- Historical release entries for v0.1.0 through v0.2.3 refer to their original
  development commits. They provide source archives, not newly verified Mac
  binaries. See [Release history](RELEASE-HISTORY.md) for the exact mapping.
- Version labels alone cannot prove two experiment reports have equivalent
  emulator behaviour. Always retain and compare source commit, core revision,
  protocol version, ROM hash and experimental settings.

Experiment tools can have separate schema, protocol and tool versions; protocol
2 does not mean application v2.x. A runner pinned to an immutable released core
must retain that core's actual application/model version and source identity,
with the runner commit/hash recorded separately. Developer-tooling and evidence
updates do not rebuild or retag an unchanged public application release.

## Required checks for a release

1. Update `VERSION`, the app/version export, documentation and release workflows
   together, and test the published package's source-commit metadata.
2. Run `bash scripts/test.sh`, full native/actual-WASM cartridge checks under
   NTSC/PAL, browser/package CI and CodeQL. Verify exact JS/WASM rebuilding from
   the final corresponding-source archive using the pinned toolchain.
3. Publish only the exact built/tested `main` commit; include only manifest-approved cartridges,
   corresponding modified emulator source, a SHA-256 file and a matching tag.
4. Keep VRAMpage-MD `main` independent from `mcretro.net/main`.

## Independent Cartridge Versions

The browser application's `VERSION` does not follow Demo Cart revisions. The
approved [cartridge manifest](../site/cartridges.json) is authoritative for all
future bundled cartridge metadata and default selection. Follow the
[permanent packaging gates](BUILT-IN-CARTRIDGES.md); do not replace old release
assets when a new cartridge is approved.
