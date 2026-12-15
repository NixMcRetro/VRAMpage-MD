# GitHub Release Catalogue

The current published download is [v0.5.5](https://github.com/NixMcRetro/VRAMpage-MD/releases/tag/v0.5.5), also deployed on McRetro.net. The [catalogue](../release-notes/catalog.json) records all 23 stable releases and six prereleases, their original source commits and exact attached filenames. VERSION may be ahead of Latest during development.

## Preservation Rules

- Use the exact title VRAMpage MD v0.x.x (including a letter for prereleases) for new releases. Preserve existing published titles, including the historical v0.5.3 title, notes, timestamps, tags and assets.
- v0.5.3a through v0.5.3c have three assets; v0.5.3d through v0.5.3f and v0.5.4 through v0.5.5 have four, including the static website archive. Lettered releases never advance stable Latest.
- Historical Mac ZIPs and source-only milestones retain their own provenance and launch limitations. The historical v2.4.0 Git tag is not a published release entry.
- The fourteen repository-local curated notes point to v0.5.5 for new users. Updating these files does not rewrite GitHub release notes. The [original release-note archive](archive/original-release-notes/) is unchanged.

## Verification

Use the [owner's release procedure](OWNER-RELEASE.md) for new releases. After publication, reconcile the catalogue with exact public tag refs, assets and release status; never invent or move a tag. Review in a protected PR. The [catalogue workflow](../.github/workflows/curate-releases.yml) runs on main changes or dispatch with read-only permissions. It refuses missing or unexpected releases, changed tag identities, incorrect assets/status, incomplete listings or mismatched Latest. It does not fix mismatches automatically.

```sh
python3 scripts/curate_releases.py --check
python3 scripts/curate_releases.py --verify-remote
```

Remote verification requires authenticated GitHub CLI access. The legacy --apply implementation is retained for historical metadata tooling, but is no longer invoked by the workflow. Any future public note or Latest change requires a separate deliberate review and authorisation; never use it to publish or replace a package.
