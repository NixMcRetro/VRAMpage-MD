# Owner's Release Procedure

Use GitHub in your browser, not a local compilation environment.

1. Review and merge the development PR, then require successful independent main CI and CodeQL on the exact commit.
2. Run [Build VRAMpage MD website bundle](https://github.com/NixMcRetro/VRAMpage-MD/actions/workflows/build-website.yml) on main, with a new unused lettered beta_version matching VERSION. Require a successful first attempt. Copy the run ID from the URL.
3. Run [Publish verified VRAMpage MD prerelease](https://github.com/NixMcRetro/VRAMpage-MD/actions/workflows/publish-prerelease.yml) on main, with package_run and check-only. The workflow derives commit and lettered version from the accepted run and actual verified payloads. Review the logged identity. No release is changed.
4. Only when you intend to publish, run the same workflow with the same package_run and publish-prerelease. Verify both jobs pass, the exact tag and four release assets exist, and stable Latest is unchanged. Never overwrite or retag a release. A failed write may leave a draft or tag for manual inspection. The independently accepted main source artefact must still be available; if expired, stop and obtain a newly accepted main build before release.
5. Stage the published release in the separate website repository and review its package-only PR. Merge only when you intend to deploy. Require the website build, release-source, deploy and live verification jobs. Test the live site at https://mcretro.net/homepages/vrampage-md/.

The reusable publisher is limited to lettered prereleases. It accepts only owner-dispatched first-attempt packages on exact current main with successful independent main CI and CodeQL. Approved ROM hashes come from the accepted checkout manifest, core hashes must also match the independently accepted main build's corresponding-source archive and trusted fresh package rebuild; the browser and static outputs must agree. It does not reuse compiled binaries or grant cross-repository credentials. Stable releases require separate review.

If Ubuntu dependency installation times out, retry failed source CI jobs once; for a lettered package, start a fresh full manual build. Stop on a real regression, checksum mismatch or unexpected tag. Roll back a bad website update via a reviewed revert PR, leaving existing public releases intact.

The older fixed v0.5.3e publisher is retained in Git history at the [published commit](https://github.com/NixMcRetro/VRAMpage-MD/tree/7cab0b69ae59f40ed0ac93dfdef3946565dcae09). See [deployment details](DEPLOYMENT.md) and [versioning](VERSIONING.md). The current website staging process still uses a version-specific branch-only workflow; reusable staging is a separate follow-up.
