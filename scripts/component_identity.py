#!/usr/bin/env python3
"""Report conservative tracked-source identities; never authorise binary reuse."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

SCHEMA = 1
GROUPS = ("core", "cartridges", "frontend", "policy", "other")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True).encode("ascii")).hexdigest()


def classify(path):
    groups = []
    if (path.startswith(("scripts/", "licences/"))
            or path in ("README.md", "THIRD-PARTY-NOTICES.md")):
        groups.append("core")
    if (path.startswith(("demo-cart/", "site/demo/"))
            or path in ("scripts/build-demo-cart.py", "scripts/cartridges.py",
                        "site/cartridges.json")):
        groups.append("cartridges")
    if path.startswith("site/") and not path.startswith(("site/demo/", "site/core/")):
        groups.append("frontend")
    if path.startswith((".github/", "tests/")) or path in ("AGENTS.md", ".gitignore"):
        groups.append("policy")
    return groups or ["other"]


def snapshot(root, ref="HEAD", include_inventory=False):
    commit = git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode("ascii").strip()
    entries = {}
    for record in git(root, "ls-tree", "-r", "-z", commit).split(b"\0"):
        if not record:
            continue
        metadata, path_bytes = record.split(b"\t", 1)
        mode, kind, oid = metadata.decode("ascii").split()
        path = path_bytes.decode("utf-8", errors="strict")
        if (kind != "blob" or mode not in ("100644", "100755") or path in entries):
            raise ValueError("Unsupported or duplicate tracked entry: " + path)
        data = git(root, "cat-file", "blob", oid)
        entries[path] = {"mode": mode, "size": len(data),
                         "sha256": hashlib.sha256(data).hexdigest()}
    if not entries:
        raise ValueError("Empty tracked tree")
    grouped = {name: {} for name in GROUPS}
    for path, entry in entries.items():
        for name in classify(path):
            grouped[name][path] = entry
    report = {
        "schema": SCHEMA,
        "source_commit": commit,
        "reuse_eligible": False,
        "scope": "tracked repository source only; not a cache key",
        "missing_reuse_evidence": [
            "complete transitive input and upstream/submodule identity",
            "authenticated toolchain and actual runner/build environment",
            "exact output inventory, checksums and trusted build provenance",
            "cold versus reused equivalence and independent source rebuild",
        ],
        "snapshot_sha256": digest({"schema": SCHEMA, "entries": entries}),
        "groups": {name: {
            "files": len(items),
            "sha256": digest({"schema": SCHEMA, "group": name, "entries": items}),
        } for name, items in grouped.items()},
    }
    if include_inventory:
        report["inventory"] = grouped
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="HEAD", help="Exact Git commit or ref to inspect")
    parser.add_argument("--inventory", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        report = snapshot(root, args.ref, args.inventory)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, "Component identity rejected: " + str(error) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
