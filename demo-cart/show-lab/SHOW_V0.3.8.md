# Demo Cart v0.3.8

The owner approved the full three-minute cartridge on 30 October 2026 for
VRAMpage MD v0.5.2 and future bundles. The approved source is the default
full-show build from [PR #106](https://github.com/NixMcRetro/VRAMpage-MD/pull/106),
head `1a68c0d2c2f999af294e15364c8f06ed92db6b3a`, with its YM2612 pitch and
operator-order corrections. The separate 20-second Music Lab audition remains
experimental and is not an approved bundled cartridge.

## Build and Identity

`site/cartridges.json` is authoritative for the approved source, build output,
byte length, SHA-256, region metadata and redistribution notice. From the root:

```sh
python3 scripts/build-demo-cart.py
python3 scripts/cartridges.py verify-site
python3 -m unittest discover -s demo-cart/show-lab/tests -v
node tests/test_demo_cart_v038_wasm.cjs site/core/genplus.js
```

Generate ROMs from source; do not commit the outputs. Preserve all previously
published cartridges and the checksum-pinned v0.1 source kit. The approved
portrait, logo, title pattern data, tilemap and palette inputs remain unchanged.
Read [cartridge notices](../CARTRIDGE-NOTICES.md) and the
[permanent packaging policy](../../docs/BUILT-IN-CARTRIDGES.md).

## Full Show and Original Soundtrack

Six scenes run for 180 seconds under native NTSC/PAL VBlank timing: Captain
Intro, Chromatic Vortex, Neon Aurora, Sprite Storm, Chroma Reactor and Finale.
The original 150 BPM score contains 900 sixteen-byte tracker events, six YM2612
voices and quiet PSG percussion with bounded VBlank decay. Ten written musical
sections use independent brass lead/response, walking bass, offbeat chops,
organ accents, rests, held notes, transitions and a final cadence.

FM writes use both native banks and key-on channel codes 0, 1, 2, 4, 5, 6.
Logical operators S1/S2/S3/S4 map to register offsets 0/8/4/12. Pitch uses the
OPN2 `Hz * 144 * 2^(21-BLOCK) / clock` F-number relation. A high byte of `0xFF`
holds a note without a key-off; zero rests. Sound is synthesized inside the
cartridge through native chip registers. No commercial recording, transcribed
song, external synthesizer or emulator-mixer modification is used.

A cycles Chroma Reactor bend strength, B restores clean graphics, C selects
maximum distortion and START returns to the menu. Attract mode returns to the
original menu and starts another full show after its idle period.

## Playback Preview

The [playback preview](https://github.com/NixMcRetro/VRAMpage-MD/pull/125)
starts the FM score on the title screen. Use **Enable Sound** in the browser
to hear it. The visual show still starts after the menu idles.

- During a visual scene, **Up or Left** skips back and **Down or Right** skips
  forward. Each press advances one scene, with wraparound at the ends.
  The FM score continues through skips.
- Choose **05 PSG SOUND** to hear the PSG demo on its own, or **06 FM MUSIC
  LOOP** to listen without the visual show starting on idle.
- **Start** returns to the menu during playback. Chroma Reactor also retains
  its A, B and C controls.

Choose **VRAMpage MD Demo Cart v0.3.9a** in the development browser or the
v0.5.3a bundle. The playback build is also available for local ROM loading.

```sh
python3 demo-cart/show-lab/build_playback.py
node tests/test_demo_cart_playback_wasm.cjs site/core/genplus.js
```

The preview ROM is
`demo-cart/show-lab/build/playback-preview/VRAMpage-MD-Demo-Cart-v0.3.9a.bin`.
The optional test command uses the runtime core to verify the preview under
NTSC and PAL.

## Verification and Limits

The source suite verifies structure, checksum/header, manifest approval and
byte-exact original portrait/logo patterns. Actual Genesis Plus GX checks run
both regions, record six fourteen-second PCM excerpts per region, test a complete
show loop and compare A/B/C recovery against an unmodified VDP reference.
Historical v0.3.5 tests remain intact. Browser, package and corresponding-source
checks are separate required gates; no test is replaced by a soundtrack claim.
Technical output does not establish physical console performance or subjective
music quality. Website deployment requires separate approval.

## Next soundtrack listening review

The owner reported that the intended ska-punk style did not come through.
Use three separately named references for review: the approved v0.3.8
FM/PSG soundtrack, the FM-only playback beta from [#125](https://github.com/NixMcRetro/VRAMpage-MD/pull/125),
and the short [Music Lab audition](MUSIC_LAB_20SEC.md) from #106.

Capture the same-duration excerpts from Genesis Plus GX at equal playback
loudness. Record which arrangement, lead articulation, bass and rhythm
choices are audible and which need revision. Use that feedback to choose
one short passage for the next composition pass. Test the selected passage
in NTSC and PAL, then seek listening approval before extending it into the
full show.
