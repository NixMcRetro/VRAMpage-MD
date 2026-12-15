# Component Pipeline Evidence

Keep one repository and independently verifiable Demo Cart, Colour Test, normal/runtime emulator, frontend and integrated distribution. No release or deployment authorisation is implied.

## Tracked-source identity diagnostic

Run `python3 scripts/component_identity.py --ref HEAD --inventory` in a Git checkout. This reports canonical SHA-256 hashes of committed file paths, modes, sizes and bytes, not mutable working-tree contents. Groups deliberately overlap: all scripts and licences plus README/notices conservatively enter core; cartridge sources, manifest and builder enter cartridges; tracked site application files and manifest enter frontend; workflow/test files enter policy. Remaining tracked files enter other. A complete snapshot digest includes every tracked regular file. Unsupported symlinks and Gitlinks fail closed. Changes to unknown inputs remain visible, not silently excluded from the snapshot. The diagnostic is not a complete dependency graph or a cache key and always reports reuse_eligible false.

Comparing verified main 177cc860188dde435d9d56ea68261fcd0a992b0e with b7711674a5d77b0c4c276595c76c30ebb02413d9 by tracked Git entries: 79 core and 9 frontend inputs identical; 45 cartridge inputs differ only in build_stable.py and garden.py; 98 policy inputs differ in the build workflow and playback test. The corresponding-source archive evidence is separately recorded in the permanent handovers. This supports further investigation, not binary reuse.

## Pilot decision

The earlier [PR #158](https://github.com/NixMcRetro/VRAMpage-MD/pull/158) contains a same-run manifest-validation prototype and negative artifact tests. Its original producer cost 7s plus 2s per consumer transfer. The current five browser builds cost 9s in total; adding a producer and five transfers projects 17s and a serial dependency. Do not restore that obsolete graph. Preserve the PR and validation code as a reference until a justified consumer exists.

## Before enabling any reuse

Establish complete transitive build inputs, upstream Git/submodule revisions and actual checked-out content, compiler/linker settings, authenticated SDK archives and installer, runner and relevant environment identity. Include exact output inventory, hashes, corresponding-source and notices, and trusted producer provenance. Demonstrate cold/reused equivalence and rejection of corrupted/missing/mismatched inputs, without weakening the independent source rebuild or any protected check. Treat any unknown input or untrusted producer as a fresh-build requirement. Never accept untrusted PR compiled caches as release evidence.

The first diagnostic runs alongside existing source checks only. No binary cache, artifact transfer, skipped build, changed test, publication or deployment is introduced.
