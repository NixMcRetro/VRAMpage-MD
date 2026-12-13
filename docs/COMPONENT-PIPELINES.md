# Component build pipelines

Approved direction, 14 December 2026 (Sydney). Keep the existing single
repository, separate the build products, and integrate only verified versions.
This is a staged implementation plan, not an authorization to publish a release,
promote a cartridge or change McRetro.net.

## Component boundaries

| Component | Authoritative inputs | Product | Focused verification |
| --- | --- | --- | --- |
| Demo Cart / Colour Test | `demo-cart/`, original source kit, manifest, cartridge builder and dependencies | Each approved `demo/*.bin`, source identity and checksums | Reproducible ROM digest, header, regional actual-core playback, input/audio and scene-specific tests |
| Emulator | Pinned upstream Git/submodules, Emscripten, all normal/runtime patches, installers, compiler/linker settings and source/notice inputs | Normal and runtime JS/WASM, full corresponding source, hashes | Native and actual-WASM tests, normal/runtime handoffs, source rebuild |
| Frontend | `site/` tracked HTML/CSS/JS, manifest, browser fixtures and tests | Static frontend and version metadata | Unit tests and Chromium/Firefox/WebKit with verified ROMs; actual-core integration |
| Assembly | Exact approved inputs from all components plus package scripts and licence files | Complete static package, offline browser ZIP, matching source ZIP, checksums | Package allowlist, archive reproduction, source mirror, all integration gates |
| Deployment | Published release assets and exact website release pin | Existing McRetro.net URL | Jekyll/Pagefind PR checks, CodeQL, live byte/MIME verification |

## Pilot: share approved ROMs within one workflow run

Add a cartridge-build job using the existing manifest builder. Export only the
generated manifest-approved ROMs to an isolated artifact directory. The three
browser matrix jobs consume the same-run artifact, check the exact inventory,
size, SHA-256 and headers, and verify the full site against the checked-out
manifest. Reject missing, extra, corrupted or symlinked files; never restore
unapproved ROMs or alter tracked source. This eliminates three independent
browser matrix builds in favour of one producer. Historical tracked assets
remain in each checkout. No cross-run cache, new release or altered test
assertion is introduced. Source-tests and full review-bundle continue rebuilding
and verifying independently; this intentionally trades some duplication for
safe migration. Compare job duration and runner minutes after the pilot.

## Next steps after the pilot passes

1. Make an independent normal/runtime core producer including the fallback
   and complete corresponding source. Inventory every transitive build input
   and pin runner architecture, toolchain and upstream revisions. Do not assume
   a glob is a complete dependency key.
2. Split focused ROM tests from source and browser tests. Feed the actual-core
   tests an exact verified core and ROM, preserving historic version-specific
   test fixtures. Keep the existing full gate and names until parity is shown.
3. Define content-addressed reuse across runs. Cache misses rebuild; restore
   only from trusted verified main artifacts, keyed by all inputs and output
   hashes, with provenance and source verification. Untrusted PR caches are
   never release evidence. Do not use broad restore-key fallbacks. Rebuild
   uncertain or incomplete inputs rather than guessing.
4. Consolidate release assembly and deployment. One explicitly approved
   release identifies the frontend commit, manifest ROM versions and hashes,
   core inputs/hashes, toolchain, matching source archive and test evidence.
   Use the existing package builders, public source mirror, immutable tags,
   and reviewed website PR. No cross-repository write secret added by default.
   Keep release publication and deployment approval separate from CI.

## Acceptance

Pilot: all existing protected checks and CodeQL pass; the browser jobs consume
the same verified ROM artifact without compiling it locally; negative transfer
tests reject corrupt, extra and missing bytes before staged writes. Compare
with the previous successful run and record evidence. A failed producer or
consumer must fail the run, never silently skip required coverage.

Later: demonstrate a frontend-only edit reuses unchanged verified components,
a ROM-only edit recompiles the ROM without recompiling unchanged core, a core
input edit invalidates the core key, and a missing or corrupted artifact fails
closed or triggers a verified rebuild. A complete cold build and reused build
must produce equivalent runtime bytes and matching source for the same source
identity. Full release integration and live verification stay mandatory.
