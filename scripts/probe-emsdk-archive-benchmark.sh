#!/usr/bin/env bash
# Diagnostic only. Never cache extracted SDKs, system directories, or build products.
set -euo pipefail
export LC_ALL=C
umask 077
variant="${PROBE_VARIANT:-legacy}"
case "$variant" in legacy|baseline|parallel) ;; *) exit 2 ;; esac
work="${RUNNER_TEMP:?}/emsdk-archive-benchmark"
if test "$variant" != legacy; then work="$work-$variant"; fi
archives="$work/archives"
sdk="$work/emsdk"
installer=5ae2b4675db7bf3f066f9b2c74f6e45837e2c0dd
keyring_commit=55afc97b126f104b8d265b4501f0b945230a33f0
node=node-v24.19.0-linux-x64.tar.xz
release=aaa43392544d695232b70eda706d751f18980c2a
wasm="$release-wasm-binaries.tar.xz"
node_sha=14b342e71204f811bde6153be8e04b62aef63c236fef92b55f9c83154b409647
wasm_sha=5f1565fe45a1223cedf3b0300f5089c2c64954d2895b2aaedc85043c719be965
curl_https() { curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$@"; }
verify() {
  python3 - "$1" "$node" "$node_sha" "$wasm" "$wasm_sha" <<'PY'
import hashlib, pathlib, stat, sys, time
root = pathlib.Path(sys.argv[1])
if root.is_symlink() or not root.is_dir():
    raise SystemExit("Invalid archive directory")
expected = {sys.argv[2]: (31633904, sys.argv[3]), sys.argv[4]: (356114228, sys.argv[5])}
if set(p.name for p in root.iterdir()) != set(expected):
    raise SystemExit("Unexpected archive inventory")
start = time.monotonic()
for name, (size, digest) in expected.items():
    p = root / name
    st = p.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size != size:
        raise SystemExit("Invalid archive type, link count or size: " + name)
    with p.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise SystemExit("SHA256 mismatch: " + name)
print("ARCHIVE_SHA256_PASS 2", round(time.monotonic() - start, 3), "seconds")
PY
}
case "${1:?fetch or verify or install}" in
  fetch)
    mkdir -p "$work"
    test ! -e "$archives"
    mkdir "$archives"
    /usr/bin/time -f 'NODE_DOWNLOAD %e seconds' curl --proto '=https' --proto-redir '=https' -fsSL -o "$archives/$node" "https://storage.googleapis.com/webassembly/emscripten-releases-builds/deps/$node?generation=1785869421663551"
    /usr/bin/time -f 'SDK_DOWNLOAD %e seconds' curl --proto '=https' --proto-redir '=https' -fsSL -o "$archives/$wasm" "https://storage.googleapis.com/webassembly/emscripten-releases-builds/linux/$release/wasm-binaries.tar.xz?generation=1767983697312747"
    verify "$archives"
    if test "$variant" != legacy; then
      xz --version
      nproc
      xz --list --verbose "$archives/$node" "$archives/$wasm"
    fi
    ;;
  verify)
    verify "$archives"
    ;;
  install)
    verify "$archives"
    # Cross-check both hashes against independently authenticated upstream records.
    curl_https -o "$work/node-keyring.kbx" "https://raw.githubusercontent.com/nodejs/release-keys/$keyring_commit/gpg/pubring.kbx"
    curl_https -o "$work/SHASUMS256.txt.asc" "https://nodejs.org/dist/v24.19.0/SHASUMS256.txt.asc"
    gpgv --keyring "$work/node-keyring.kbx" --status-fd 1 --output "$work/SHASUMS256.txt" "$work/SHASUMS256.txt.asc"
    grep -Fx "$node_sha  $node" "$work/SHASUMS256.txt"
    test ! -e "$sdk"
    git init -q "$sdk"
    git -C "$sdk" remote add origin https://github.com/emscripten-core/emsdk.git
    /usr/bin/time -f 'PINNED_INSTALLER_FETCH %e seconds' git -C "$sdk" fetch -q --depth=1 origin "$installer"
    git -C "$sdk" checkout -q --detach FETCH_HEAD
    test "$(git -C "$sdk" rev-parse HEAD)" = "$installer"
    python3 - "$sdk" "$release" "$wasm_sha" <<'PY'
import json, pathlib, re, sys
sdk, release, digest = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
tags = json.loads((sdk / "emscripten-releases-tags.json").read_text())
assert tags["releases"]["4.0.23"] == release
manifest = json.loads((sdk / "emsdk_manifest.json").read_text())
assert any(t.get("deps_linux") == ["node-24.19.0-64bit", "releases-%releases-tag%-64bit"] for t in manifest["sdks"])
match = re.search(r'"4\.0\.23": struct\(\s*hash = "([0-9a-f]+)",\s*sha_linux = "([0-9a-f]+)"', (sdk / "bazel/revisions.bzl").read_text())
assert match and match.groups() == (release, digest)
print("PINNED_UPSTREAM_SDK_SHA256_PASS")
PY
    mkdir "$sdk/downloads" "$work/wrappers"
    cp "$archives/$node" "$archives/$wasm" "$sdk/downloads/"
    verify "$sdk/downloads"
    cat > "$work/tree-inventory.py" <<'PY'
import hashlib
import json
import os
import pathlib
import stat
import sys
import time

start = time.monotonic()
root = pathlib.Path.cwd()
entries = sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix())
hardlinks = {}
digest = hashlib.sha256()
for p in entries:
    relative = p.relative_to(root).as_posix()
    st = p.lstat()
    record = [relative, st.st_mode, st.st_uid, st.st_gid, st.st_mtime_ns]
    if stat.S_ISREG(st.st_mode):
        with p.open("rb") as f:
            data = hashlib.file_digest(f, "sha256").hexdigest()
        group = hardlinks.setdefault((st.st_dev, st.st_ino), relative) if st.st_nlink > 1 else None
        record += [st.st_size, data, st.st_nlink, group]
    elif stat.S_ISLNK(st.st_mode):
        record += [os.readlink(p)]
    elif not stat.S_ISDIR(st.st_mode):
        raise SystemExit("Unexpected special file: " + relative)
    record += [[(key, os.getxattr(p, key, follow_symlinks=False).hex())
                for key in sorted(os.listxattr(p, follow_symlinks=False))]]
    digest.update(json.dumps(record, ensure_ascii=True, separators=(",", ":")).encode() + b"\n")
result = f"{len(entries)} {digest.hexdigest()}"
pathlib.Path(sys.argv[1]).write_text(result + "\n")
print("EXTRACTED_TREE", result, "inventory_seconds", round(time.monotonic() - start, 3), flush=True)
PY
    cat > "$work/wrappers/tar" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
case "${PROBE_VARIANT:?}" in
  legacy)
    exec /usr/bin/time -f 'ARCHIVE_EXTRACTION %e seconds' /usr/bin/tar "$@"
    ;;
  baseline|parallel)
    test "$#" = 4 && test "$1" = -xf && test "$3" = --strip && test "$4" = 1
    case "$2" in "$PROBE_WORK"/emsdk/downloads/*.tar.xz) ;; *) exit 2 ;; esac
    if test "$PROBE_VARIANT" = parallel; then
      /usr/bin/time -f 'PARALLEL_EXTRACTION %e seconds' /usr/bin/tar --use-compress-program='xz -T4' "$@"
    else
      /usr/bin/time -f 'BASELINE_EXTRACTION %e seconds' /usr/bin/tar "$@"
    fi
    python3 "$PROBE_WORK/tree-inventory.py" "$PROBE_WORK/tree-$(basename "$2").sha256"
    ;;
  *) exit 2 ;;
esac
SH
    chmod 700 "$work/wrappers/tar"
    # Fail closed if network isolation is unavailable. The SDK cannot download anything else.
    sudo unshare --net -- sudo -u "$(id -un)" -- env HOME="$HOME" PATH="$work/wrappers:$PATH" EMSDK_KEEP_DOWNLOADS=1 EMSDK_NOTTY=1 PROBE_VARIANT="$variant" PROBE_WORK="$work" bash -eu -o pipefail -c '
      sdk="$1"; work="$2"
      /usr/bin/time -f "OFFLINE_INSTALL %e seconds" "$sdk/emsdk" install 4.0.23
      /usr/bin/time -f "OFFLINE_ACTIVATION %e seconds" "$sdk/emsdk" activate 4.0.23
      source "$sdk/emsdk_env.sh"
      emcc --version | tee "$work/emcc-version"
      grep -F "4.0.23 (7a5d93b50f6a3a35e85a0d2fc9e667b8498e6aed)" "$work/emcc-version"
      test "$("$EMSDK_NODE" --version)" = v24.19.0
      printf "int main(void) { return 0; }\n" > "$work/smoke.c"
      /usr/bin/time -f "FRESH_SMOKE_COMPILE %e seconds" emcc "$work/smoke.c" -o "$work/smoke.js"
      test -s "$work/smoke.js" && test -s "$work/smoke.wasm"
      sha256sum "$work/smoke.js" "$work/smoke.wasm"
    ' bash "$sdk" "$work"
    verify "$sdk/downloads"
    if test "$variant" != legacy; then
      test -s "$work/tree-$node.sha256" && test -s "$work/tree-$wasm.sha256"
    fi
    echo 'DIAGNOSTIC INSTALL PASS - independent fresh extraction, no network'
    ;;
  *) exit 2 ;;
esac
