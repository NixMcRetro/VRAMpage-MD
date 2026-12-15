#!/usr/bin/env python3
"""Observe actual pre-compile inputs in isolated CI builds; never authorise reuse."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import stat

from component_build_evidence import file_identity
from component_identity import digest, git


def tree_entries(root, checkout=False):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Invalid input root")
    entries = {}
    for parent, dirs, files in os.walk(root, followlinks=False):
        parent = Path(parent)
        # Only the normal checkout's root Git database is excluded.
        if checkout and parent == root and ".git" in dirs:
            if (root / ".git").is_symlink():
                raise ValueError("Unexpected Git directory link")
            dirs.remove(".git")
        for name in dirs:
            if (parent / name).is_symlink():
                raise ValueError("Unexpected input directory link")
        for name in files:
            path = parent / name
            entries[path.relative_to(root).as_posix()] = file_identity(path)
    if not entries:
        raise ValueError("Empty input tree")
    return entries


def inventory(entries):
    return {"files": len(entries), "sha256": digest(entries)}


def compare_pinned(root, vendor, entries):
    expected = {}
    for record in git(vendor, "ls-tree", "-r", "-z", "HEAD").split(b"\0"):
        if not record:
            continue
        metadata, path = record.split(b"\t", 1)
        mode, kind, oid = metadata.decode("ascii").split()
        if kind != "blob" or mode not in ("100644", "100755"):
            raise ValueError("Unsupported pinned source entry")
        expected[path.decode("utf-8")] = (mode, oid)
    if not expected:
        raise ValueError("Empty pinned source")
    mismatches = sorted(set(expected) ^ set(entries))
    for name in sorted(set(expected) & set(entries)):
        data = (root / name).read_bytes()
        oid = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data,
                           usedforsecurity=False).hexdigest()
        mode = "100755" if int(entries[name]["mode"], 8) & stat.S_IXUSR else "100644"
        if (mode, oid) != expected[name]:
            mismatches.append(name)
    return {"pinned_files": len(expected), "matches_pinned_tree": not mismatches,
            "mismatch_count": len(mismatches),
            "mismatched_paths_sha256": digest(sorted(mismatches))}


def compiler_payload(sdk):
    sdk = Path(sdk).resolve(strict=True)
    paths = (
        "upstream/bin/clang", "upstream/bin/wasm-ld", "upstream/bin/llvm-ar",
        "upstream/bin/llvm-ranlib", "upstream/bin/wasm-opt",
        "upstream/emscripten/emcc.py",
    )
    result = {}
    for name in paths:
        path = (sdk / name).resolve(strict=True)
        if sdk not in path.parents:
            raise ValueError("Compiler payload escaped SDK")
        result[name] = file_identity(path)
    return result


def configured_inputs(build):
    build = Path(build)
    cache = build / "CMakeCache.txt"
    selected = {}
    prefixes = ("CMAKE_C_", "CMAKE_CXX_", "CMAKE_EXE_LINKER_", "CMAKE_SHARED_LINKER_")
    exact = {"CMAKE_BUILD_TYPE", "CMAKE_GENERATOR", "CMAKE_TOOLCHAIN_FILE",
             "CMAKE_MAKE_PROGRAM", "CMAKE_AR", "CMAKE_RANLIB", "CMAKE_LINKER",
             "CMAKE_SYSROOT", "CMAKE_POLICY_VERSION_MINIMUM"}
    for line in cache.read_text(encoding="utf-8").splitlines():
        if line.startswith(("#", "//")) or "=" not in line or ":" not in line.split("=", 1)[0]:
            continue
        key = line.split(":", 1)[0]
        if key in exact or key.startswith(prefixes):
            selected[key] = hashlib.sha256(line.encode("utf-8")).hexdigest()
    # Emscripten's toolchain can set CMAKE_C_COMPILER as a normal
    # variable rather than a cache entry. CMake records that compiler in
    # its generated per-language configuration. Require actual evidence
    # in either location, and fingerprint both whenever available.
    generated = {}
    compiler_recorded = False
    for path in sorted((build / "CMakeFiles").rglob("*")):
        if path.name in ("flags.make", "link.txt", "CMakeCCompiler.cmake",
                         "CMakeCXXCompiler.cmake"):
            generated[path.relative_to(build).as_posix()] = file_identity(path)
            if path.name == "CMakeCCompiler.cmake":
                text = path.read_text(encoding="utf-8")
                compiler_recorded |= bool(re.search(
                    r'(?m)^\s*set\(CMAKE_C_COMPILER\s+"[^"\n]+"\s*\)', text))
    if ("CMAKE_C_COMPILER" not in selected and not compiler_recorded
            or "CMAKE_GENERATOR" not in selected):
        raise ValueError("Missing CMake compiler configuration")
    if not any(name.endswith("/flags.make") for name in generated) or not any(
            name.endswith("/link.txt") for name in generated):
        raise ValueError("Missing generated compile/link configuration")
    return {"selected_cache_entries": selected, "generated": generated}


def observe(profile, phase, upstream, vendor=None, helpers=None, build=None):
    if phase == "configured":
        evidence = configured_inputs(build)
    elif phase == "compiler-payload":
        evidence = compiler_payload(Path(os.environ["RUNNER_TEMP"]) / "emsdk")
    else:
        entries = tree_entries(upstream, checkout=(profile == "normal"))
        evidence = {"upstream": inventory(entries)}
        if phase == "pre-patch":
            evidence["pinned_comparison"] = compare_pinned(upstream, vendor, entries)
        if helpers is not None:
            evidence["staged_helpers"] = inventory(tree_entries(helpers))
    return {"schema": 1, "profile": profile, "phase": phase,
            "observed_input_sha256": digest(evidence), "evidence": evidence,
            "reuse_eligible": False,
            "limitations": "Observed subset; not a complete transitive dependency key or producer attestation."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("normal", "runtime", "shared"))
    parser.add_argument("phase", choices=("pre-patch", "patched", "configured", "compiler-payload"))
    parser.add_argument("--upstream", type=Path)
    parser.add_argument("--vendor", type=Path)
    parser.add_argument("--helpers", type=Path)
    parser.add_argument("--build", type=Path)
    args = parser.parse_args()
    if args.phase in ("pre-patch", "patched") and args.upstream is None:
        parser.error("Source evidence requires --upstream")
    if args.phase == "pre-patch" and args.vendor is None:
        parser.error("Pre-patch comparison requires --vendor")
    if args.phase == "configured" and args.build is None:
        parser.error("Configured evidence requires --build")
    report = observe(args.profile, args.phase, args.upstream,
                     args.vendor, args.helpers, args.build)
    print("COMPONENT_COMPILE_INPUT " + json.dumps(report, sort_keys=True), flush=True)
    if args.phase == "configured":
        from component_sdk_state import emit
        emit(args.profile + "-configured")


if __name__ == "__main__":
    main()
