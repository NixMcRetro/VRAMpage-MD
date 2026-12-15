# VRAMpage MD v0.5.5

This stable milestone brings the latest workbench and recovery improvements together. Demo Cart v0.4.1 and Colour Test v1 are unchanged.

- Prefer Transaction VRAM during supported clean startup. Frame remains selectable and is the compatibility fallback.
- Enable the VRAM, Work RAM, FM and PSG activity preferences by default where supported. VRAM monitoring requires Transaction mode.
- Use Subtle scanlines by default, with Off and Classic still available and raw output unaffected.
- Find Session Checkpoints in Recovery. Read-only Work RAM activity does not prevent an otherwise safe native checkpoint; existing active-fault safety checks remain.
- Return to Emulator from the mobile Patchbay without losing the current session.

Complete browser and static packages retain the exact corresponding emulator source, approved cartridges and licence notices. VRAMpage MD remains an experimental digital circuit-bending model, not a claim of physical hardware equivalence.

Published and deployed on 16th December 2026, following separate owner approvals. All 17 live files matched their approved checksums, and the owner confirmed all nine live acceptance checks. [Published release](https://github.com/NixMcRetro/VRAMpage-MD/releases/tag/v0.5.5) | [Hosted app](https://mcretro.net/projects/vrampage-md/). This completes the development milestone.
