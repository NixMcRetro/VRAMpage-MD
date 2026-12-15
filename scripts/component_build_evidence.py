#!/usr/bin/env python3
"""Observe build environment and staged output identity, never authorise reuse."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
import sys

from component_identity import digest, git, snapshot

# Never dump the process environment, credentials, PATH, or raw flag values.
SETTINGS = (
    "CC", "CXX", "CPPFLAGS", "CFLAGS", "CXXFLAGS", "LDFLAGS",
    "CMAKE_GENERATOR", "CMAKE_BUILD_TYPE", "CMAKE_TOOLCHAIN_FILE",
    "EMCC_CFLAGS", "EMCC_DEBUG", "EM_CONFIG", "EM_CACHE",
    "SOURCE_DATE_EPOCH", "LANG", "LC_ALL", "TZ",
    "VRAMPAGE_WASM_GENPLUS", "VRAM_RUNTIME_OUTPUT_DIR", "VRAM_BUILD_JOBS",
)
TOOLS = {
    "git": ("git", "--version"), "python3": ("python3", "--version"),
    "cmake": ("cmake", "--version"), "make": ("make", "--version"),
    "emcc": ("emcc", "--version"), "node": ("node", "--version"),
    "emcmake": ("emcmake",), "emmake": ("emmake",),
}


def file_identity(path):
    path = Path(path)
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode):
        raise ValueError("Not a regular evidence file: " + str(path))
    with path.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"size": st.st_size, "sha256": sha,
            "mode": format(stat.S_IMODE(st.st_mode), "04o")}


def inventory(root):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Invalid evidence directory: " + str(root))
    entries = {}
    for parent, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            if (Path(parent) / name).is_symlink():
                raise ValueError("Symlink in evidence directory")
        for name in files:
            path = Path(parent) / name
            entries[path.relative_to(root).as_posix()] = file_identity(path)
    if not entries:
        raise ValueError("Empty evidence directory: " + str(root))
    return {"files": len(entries), "sha256": digest(entries)}


def settings(environ):
    return {name: ({"present": True,
                    "sha256": hashlib.sha256(environ[name].encode(
                        "utf-8", errors="surrogateescape")).hexdigest()}
                   if name in environ else {"present": False})
            for name in SETTINGS}


def observe_tool(command):
    executable = shutil.which(command[0])
    if not executable:
        raise ValueError("Missing observed tool: " + command[0])
    resolved = Path(executable).resolve(strict=True)
    evidence = file_identity(resolved)
    if len(command) > 1:
        output = subprocess.check_output([executable, *command[1:]],
                                         stderr=subprocess.STDOUT, text=True,
                                         timeout=30)
        evidence["version_sha256"] = hashlib.sha256(output.encode()).hexdigest()
        evidence["version_first_line"] = output.splitlines()[0]
    return evidence


def environment(root):
    sdk = Path(os.environ["RUNNER_TEMP"]) / "emsdk"
    report = snapshot(root)
    tools = {name: observe_tool(command) for name, command in TOOLS.items()}
    # The SDK Node used by emcc may differ from the node on PATH.
    tools["sdk_node"] = observe_tool((os.environ["EMSDK_NODE"], "--version"))
    evidence = {
        "platform": {"system": platform.system(), "machine": platform.machine(),
                     "release": platform.release()},
        "runner_image": {name: os.environ.get(name) for name in
                         ("ImageOS", "ImageVersion", "RUNNER_OS", "RUNNER_ARCH")},
        "os_release": file_identity(Path("/etc/os-release").resolve(strict=True)),
        "sdk_installer_commit": git(sdk, "rev-parse", "HEAD").decode().strip(),
        "sdk_authentication_script": file_identity(root / "scripts/install-verified-emsdk-ci.sh"),
        "tools": tools,
        "selected_settings": settings(os.environ),
        "core_source_sha256": report["groups"]["core"]["sha256"],
    }
    return {"schema": 1, "phase": "before-core-build",
            "source_commit": report["source_commit"], "reuse_eligible": False,
            "observed_environment_sha256": digest(evidence), "evidence": evidence,
            "limitations": "Selected tools/settings only; not all transitive compiler inputs, libraries or environment."}


def upstream(root):
    vendor = root / "vendor/wasm-genplus"
    raw = git(vendor, "submodule", "status", "--recursive")
    lines = raw.splitlines()
    # Leading space denotes a checked-out submodule at its recorded revision.
    return {"commit": git(vendor, "rev-parse", "HEAD").decode().strip(),
            "committed_tree": git(vendor, "rev-parse", "HEAD^{tree}").decode().strip(),
            "recursive_submodule_count": len(lines),
            "recursive_submodule_status_sha256": hashlib.sha256(raw).hexdigest(),
            "all_submodules_at_expected_revision": all(line.startswith(b" ") for line in lines)}


def outputs(root, normal_core):
    evidence = {
        "upstream": upstream(root),
        "normal_core": {name: file_identity(normal_core / name)
                        for name in ("genplus.js", "genplus.wasm")},
        "runtime_core": {name: file_identity(root / "site/core" / name)
                         for name in ("genplus.js", "genplus.wasm")},
        "staged_corresponding_source": inventory(root / "site/source"),
    }
    return {"schema": 1, "phase": "after-core-build",
            "source_commit": git(root, "rev-parse", "HEAD").decode().strip(),
            "reuse_eligible": False, "observed_outputs_sha256": digest(evidence),
            "evidence": evidence,
            "limitations": "Post-build staged inventory, not a pre-build transitive input proof or trusted attestation."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("environment", "outputs"))
    parser.add_argument("--normal-core", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        if args.phase == "environment":
            if args.normal_core is not None:
                parser.error("--normal-core is for outputs only")
            report = environment(root)
        else:
            if args.normal_core is None:
                parser.error("outputs requires --normal-core")
            report = outputs(root, args.normal_core)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, "Build evidence diagnostic rejected: " + str(error) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
