# Component Pipeline Evidence

Keep one repository and independently verifiable Demo Cart, Colour Test, normal/runtime emulator, frontend and integrated distribution. No release or deployment authorisation is implied.

## Tracked-source identity diagnostic

Run `python3 scripts/component_identity.py --ref HEAD --inventory` in a Git checkout. This reports canonical SHA-256 hashes of committed file paths, modes, sizes and bytes, not mutable working-tree contents. Groups deliberately overlap: all scripts and licences plus README/notices conservatively enter core; cartridge sources, manifest and builder enter cartridges; tracked site application files and manifest enter frontend; workflow/test files enter policy. Remaining tracked files enter other. A complete snapshot digest includes every tracked regular file. Unsupported symlinks and Gitlinks fail closed. Changes to unknown inputs remain visible, not silently excluded from the snapshot. The diagnostic is not a complete dependency graph or a cache key and always reports reuse_eligible false.

Comparing verified main 177cc860188dde435d9d56ea68261fcd0a992b0e with b7711674a5d77b0c4c276595c76c30ebb02413d9 by tracked Git entries: 79 core and 9 frontend inputs identical; 45 cartridge inputs differ only in build_stable.py and garden.py; 98 policy inputs differ in the build workflow and playback test. The corresponding-source archive evidence is separately recorded in the permanent handovers. This supports further investigation, not binary reuse.

## Pilot decision

The earlier [PR #158](https://github.com/NixMcRetro/VRAMpage-MD/pull/158) contains a same-run manifest-validation prototype and negative artifact tests. Its original producer cost 7s plus 2s per consumer transfer. The current five browser builds cost 9s in total; adding a producer and five transfers projects 17s and a serial dependency. Do not restore that obsolete graph. Preserve the PR and validation code as a reference until a justified consumer exists.

## Observed build environment and outputs

After the authenticated fresh SDK install, the verified core producer reports selected executable byte hashes and version evidence, installer commit, OS/runner identity, the existing authentication-script identity, and presence/hash of allowlisted build settings immediately before the normal/runtime builds. It never dumps the environment, raw flag values or credentials. After the original core checks it reports the upstream commit and committed tree, recursive submodule status digest/count/alignment, the four normal/runtime JS/WASM identities, and a regular-file inventory digest of the staged corresponding source. Both reports always mark reuse ineligible. The environment digest is observational and deliberately not a cache key; actual transitive compiler/library inputs, pre-patch working-tree/submodule content and producer attestation remain unproved. Staged inventory includes generated source/output files and is not a pure input fingerprint. No builder, authentication, archive, independent rebuild or existing check is replaced. Four focused fixtures exercise settings, byte/name/mode changes, unsafe inventory entries and submodule status.

## Verified checkpoints

#192 candidate and independent main produced identical complete tracked-source snapshot and group digests. #193 candidate observed distinct PATH Node 22.23.5 and SDK Node 24.19.0, Emscripten 4.0.23, Ubuntu image 20261129.29.1, pinned upstream 6090aff9e9b2f578cd28882bd4571d2e35b1d674, zero recursive submodules, and 511 staged source files; all four normal/runtime binary hashes matched. Both reports marked reuse ineligible. The protected #193 merge and independent main success (226/1564 seconds) are recorded in [development status](DEVELOPMENT-STATUS.md). Candidate and main tracked-source snapshot SHA-256 `0ea05a21b328a55702b3f67b666467eba357ee02f1b17b3ae1b65c4bc519665d` and observed-output SHA-256 `ed19f015209b646c2c5d6bb8fa3fc8db6c705eb89b3345a87c1a3194bfca4090` match exactly. Environment digests differ (`3ebd8c16a0dc72dcafe6724a971011e76ed31c4b678876ed23f135ea1a092bb3` candidate; `c2e3ded5b78a3e43e4d1f0359fb104b61fd2e6527acdc8dbe4f91482d5510f88` main), solely because the reported kernel differs: 7.0.0-1018-aws vs 7.0.0-1020-azure. This is evidence of identical outputs in these two observations, not permission to exclude the kernel from any future reuse identity. Wrapper byte hashes do not establish full compiler identity, and post-build upstream status is not pre-patch content proof.

## Before enabling any reuse

Establish complete transitive build inputs, upstream Git/submodule revisions and actual checked-out content, compiler/linker settings, authenticated SDK archives and installer, runner and relevant environment identity. Include exact output inventory, hashes, corresponding-source and notices, and trusted producer provenance. Demonstrate cold/reused equivalence and rejection of corrupted/missing/mismatched inputs, without weakening the independent source rebuild or any protected check. Treat any unknown input or untrusted producer as a fresh-build requirement. Never accept untrusted PR compiled caches as release evidence.

The tracked-source and build-environment diagnostics run alongside existing checks only. No binary cache, artifact transfer, skipped build, changed test, publication or deployment is introduced.
