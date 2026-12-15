#!/usr/bin/env python3
"""Bounded SDK-local observations; never a transitive key or reuse authority."""
import argparse
import json
import os
from pathlib import Path
import stat
import time

from component_build_evidence import file_identity
from component_identity import digest

MAX_ENTRIES = 60000
MAX_BYTES = 2 * 1024**3
PAYLOAD = (
    "upstream/lib", "upstream/emscripten/system", "upstream/emscripten/tools",
    "upstream/emscripten/src", "upstream/emscripten/cmake",
    "upstream/emscripten/emcc.py", "upstream/emscripten/emcc",
    "upstream/emscripten/em++", "upstream/emscripten/emcmake",
    "upstream/emscripten/emmake",
)


def within(sdk, path):
    target = path.resolve(strict=True)
    if target != sdk and sdk not in target.parents:
        raise ValueError("SDK evidence target escaped SDK")
    return target


def observe_path(sdk, path, budget):
    # Validate existing ancestors too, including when the requested leaf is absent.
    if not path.is_absolute() or not path.is_relative_to(sdk) or ".." in path.parts:
        raise ValueError("Invalid SDK evidence path")
    parent = path
    while not parent.exists() and not parent.is_symlink():
        parent = parent.parent
    within(sdk, parent)
    if not path.exists() and not path.is_symlink():
        return {"present": False}

    entries = {}

    def visit(item):
        st = item.lstat()
        budget[0] += 1
        if budget[0] > MAX_ENTRIES:
            raise ValueError("SDK evidence entry budget exceeded")
        name = item.relative_to(sdk).as_posix()
        if stat.S_ISLNK(st.st_mode):
            target = within(sdk, item)
            entries[name] = {
                "link_sha256": digest(os.readlink(item)),
                "resolved_path_sha256": digest(target.relative_to(sdk).as_posix()),
            }
        elif stat.S_ISDIR(st.st_mode):
            entries[name] = {"directory_mode": format(stat.S_IMODE(st.st_mode), "04o")}
            for child in sorted(item.iterdir()):
                visit(child)
        elif stat.S_ISREG(st.st_mode):
            budget[1] += st.st_size
            if budget[1] > MAX_BYTES:
                raise ValueError("SDK evidence byte budget exceeded")
            identity = file_identity(item)
            after = item.lstat()
            if (st.st_size, st.st_mtime_ns, st.st_ino, st.st_mode) != (
                    after.st_size, after.st_mtime_ns, after.st_ino, after.st_mode):
                raise ValueError("SDK evidence changed during observation")
            entries[name] = identity
        else:
            raise ValueError("Unsupported SDK evidence entry")

    # An observed subtree may not silently traverse a symlinked ancestor.
    if path.parent.resolve(strict=True) != path.parent:
        raise ValueError("SDK evidence has a linked ancestor")
    visit(path)
    return {"present": True, "entries": len(entries), "sha256": digest(entries)}


def observe(sdk, phase, environ):
    sdk = Path(sdk)
    if sdk.is_symlink() or not sdk.is_dir():
        raise ValueError("Invalid SDK evidence root")
    sdk = sdk.resolve(strict=True)
    budget = [0, 0]
    config = Path(environ.get("EM_CONFIG") or sdk / ".emscripten")
    cache = Path(environ.get("EM_CACHE") or sdk / "upstream/emscripten/cache")
    evidence = {
        "configuration": observe_path(sdk, config, budget),
        "cache": observe_path(sdk, cache, budget),
        "cache_location": "explicit EM_CACHE" if environ.get("EM_CACHE") else "SDK default candidate",
        "config_location": "explicit EM_CONFIG" if environ.get("EM_CONFIG") else "SDK local candidate",
    }
    if phase == "fresh":
        evidence["installed_payload_subset"] = {
            name: observe_path(sdk, sdk / name, budget) for name in PAYLOAD
        }
    return {"schema": 1, "phase": phase, "reuse_eligible": False,
            "observed_sdk_sha256": digest(evidence), "evidence": evidence,
            "entries_observed": budget[0], "bytes_hashed": budget[1],
            "limitations": "Selected SDK-local paths only; cache may contain shipped and generated files. "
                           "Effective config/cache resolution and host dependency closure not established. "
                           "Links recorded, not traversed; not an attestation."}


def emit(phase):
    start = time.monotonic()
    report = observe(Path(os.environ["RUNNER_TEMP"]) / "emsdk", phase, os.environ)
    report["elapsed_seconds"] = round(time.monotonic() - start, 3)
    print("COMPONENT_SDK_STATE " + json.dumps(report, sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fresh", "normal-configured",
                                         "runtime-configured", "runtime-built"))
    emit(parser.parse_args().phase)


if __name__ == "__main__":
    main()
