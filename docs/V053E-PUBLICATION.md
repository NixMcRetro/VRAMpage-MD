# v0.5.3e Publication Procedure

This narrowly scoped workflow does not build or deploy the website. It is disabled for automatic events and does not publish by default.

1. Accept protected main CI and CodeQL on the exact source commit.
2. In Actions, select Build VRAMpage MD website bundle, Run workflow on main, and enter beta_version 0.5.3e. Wait for every job to pass.
3. Run Publish verified VRAMpage MD v0.5.3e with the exact main commit and successful package run ID, using check-only. This verifies provider archive digests, ZIP inventories, corresponding source, browser/static identities, ROM/core hashes, and package checksums without changing releases.
4. After separate owner approval, run the same workflow with publish-v0.5.3e. It repeats verification, creates a new draft prerelease, uploads only the four expected assets, verifies provider asset digests, and publishes the draft. Existing releases and tags must remain untouched. The publisher creates the new tag atomically after draft asset verification; a failure can leave an unpublished draft and/or newly created tag for owner inspection, not an automatic deletion, replacement, or retry.
5. Verify the published release and tag independently. Production deployment is a separate approval and procedure.

Historical record: this one-release workflow succeeded on 15th December 2026 (check-only run 49525207218; publication run 49526268594). v0.5.3e is already published and must not be replaced. See [Owner's release procedure](OWNER-RELEASE.md) for the proposed replacement; the original implementation remains at the published tag.
