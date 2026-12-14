#!/usr/bin/env bash
# Ubuntu 24.04 x86_64 CI only. Authenticate and extract fresh SDK inputs on each runner.
# No cache, installed SDK transfer, vendor state transfer or compiled output reuse.
set -euo pipefail
export LC_ALL=C
umask 077
test "$(uname -s)" = Linux
test "$(uname -m)" = x86_64
sdk="${RUNNER_TEMP:?}/emsdk"
test ! -e "$sdk" && test ! -L "$sdk" || exit 1
work="$(mktemp -d "$RUNNER_TEMP/verified-emsdk.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
installer=5ae2b4675db7bf3f066f9b2c74f6e45837e2c0dd
keyring_commit=55afc97b126f104b8d265b4501f0b945230a33f0
node=node-v24.19.0-linux-x64.tar.xz
release=aaa43392544d695232b70eda706d751f18980c2a
wasm="$release-wasm-binaries.tar.xz"
node_sha=14b342e71204f811bde6153be8e04b62aef63c236fef92b55f9c83154b409647
wasm_sha=5f1565fe45a1223cedf3b0300f5089c2c64954d2895b2aaedc85043c719be965
curl_https() { curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 --connect-timeout 20 --max-time 120 "$@"; }
verify() {
  python3 - "$sdk/downloads" "$node" "$node_sha" "$wasm" "$wasm_sha" <<'PY'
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

# Re-check publisher evidence independently in each build job.
curl_https -o "$work/node-keyring.kbx" "https://raw.githubusercontent.com/nodejs/release-keys/$keyring_commit/gpg/pubring.kbx"
curl_https -o "$work/SHASUMS256.txt.asc" "https://nodejs.org/dist/v24.19.0/SHASUMS256.txt.asc"
gpgv --keyring "$work/node-keyring.kbx" --status-fd 1 --output "$work/SHASUMS256.txt" "$work/SHASUMS256.txt.asc" > "$work/signature-status"
grep -E '^\[GNUPG:\] VALIDSIG 5BE8A3F6C8A5C01D106C0AD820B1A390B168D356 ' "$work/signature-status"
grep -Fx "$node_sha  $node" "$work/SHASUMS256.txt"
git init -q "$sdk"
git -C "$sdk" remote add origin https://github.com/emscripten-core/emsdk.git
git -C "$sdk" fetch -q --depth=1 origin "$installer"
git -C "$sdk" checkout -q --detach FETCH_HEAD
test "$(git -C "$sdk" rev-parse HEAD)" = "$installer"
python3 - "$sdk" "$release" "$wasm_sha" <<'PY'
import json, pathlib, re, sys
sdk, release, digest = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
tags = json.loads((sdk / "emscripten-releases-tags.json").read_text())
if tags["releases"]["4.0.23"] != release:
    raise SystemExit("Unexpected SDK release")
manifest = json.loads((sdk / "emsdk_manifest.json").read_text())
if not any(t.get("deps_linux") == ["node-24.19.0-64bit", "releases-%releases-tag%-64bit"] for t in manifest["sdks"]):
    raise SystemExit("Unexpected SDK dependencies")
match = re.search(r'"4\.0\.23": struct\(\s*hash = "([0-9a-f]+)",\s*sha_linux = "([0-9a-f]+)"', (sdk / "bazel/revisions.bzl").read_text())
if not match or match.groups() != (release, digest):
    raise SystemExit("Unexpected upstream SHA256")
print("PINNED_UPSTREAM_SDK_SHA256_PASS")
PY
mkdir "$sdk/downloads" "$work/wrappers"
# Fetch into the fresh private SDK directory; never accept an existing archive.
curl_https -o "$sdk/downloads/$node" "https://storage.googleapis.com/webassembly/emscripten-releases-builds/deps/$node?generation=1785869421663551"
curl_https -o "$sdk/downloads/$wasm" "https://storage.googleapis.com/webassembly/emscripten-releases-builds/linux/$release/wasm-binaries.tar.xz?generation=1767983697312747"
verify

# Only the two authenticated archive paths may reach this temporary tar wrapper.
# Keep the installer's original GNU tar arguments; change only XZ thread count.
cat > "$work/wrappers/tar" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
[[ "$#" == 4 && "$1" == -xf && "$3" == --strip && "$4" == 1 ]] || exit 2
case "$2" in
  "$VERIFIED_EMSDK"/downloads/node-v24.19.0-linux-x64.tar.xz|"$VERIFIED_EMSDK"/downloads/aaa43392544d695232b70eda706d751f18980c2a-wasm-binaries.tar.xz) ;;
  *) exit 2 ;;
esac
exec /usr/bin/time -f 'VERIFIED_PARALLEL_EXTRACTION %e seconds' /usr/bin/tar --use-compress-program='xz -T4' "$@"
SH
chmod 700 "$work/wrappers/tar"

# Fail closed if network isolation or the pinned install fails; no fallback download.
sudo unshare --net -- sudo -u "$(id -un)" -- env HOME="$HOME" PATH="$work/wrappers:$PATH" EMSDK_KEEP_DOWNLOADS=1 EMSDK_NOTTY=1 VERIFIED_EMSDK="$sdk" bash -eu -o pipefail -c '
  sdk="$1"
  umask 022
  /usr/bin/time -f "VERIFIED_OFFLINE_INSTALL %e seconds" "$sdk/emsdk" install 4.0.23
  "$sdk/emsdk" activate 4.0.23
  source "$sdk/emsdk_env.sh"
  emcc --version | tee "$2/emcc-version"
  grep -F "4.0.23 (7a5d93b50f6a3a35e85a0d2fc9e667b8498e6aed)" "$2/emcc-version"
  test "$("$EMSDK_NODE" --version)" = v24.19.0
' bash "$sdk" "$work"
verify
rm -- "$sdk/downloads/$node" "$sdk/downloads/$wasm"
echo 'VERIFIED FRESH EMSDK INSTALL PASS'
