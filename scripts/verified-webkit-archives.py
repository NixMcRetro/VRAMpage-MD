#!/usr/bin/env python3
"""Verify WebKit archive cache against current signed Noble metadata."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import stat
import subprocess
import sys
import tempfile
import time
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
APT = "/usr/bin/apt-get"
ENV = dict(os.environ, LC_ALL="C", LANG="C")


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def run(args, **kwargs):
    return subprocess.run(args, env=ENV, check=True, text=True,
                          stdout=subprocess.PIPE, **kwargs).stdout


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def package_plan(work):
    # Capture ONLY the argument list of Playwright's own non-mutating dry run.
    # Refuse unexpected arguments before invoking real APT.
    shim = work / "apt-get"
    shim.write_text("""#!/usr/bin/python3
import json, os, re, sys
from pathlib import Path
args = sys.argv[1:]
if (args[:3] != ['install', '-s', '--no-install-recommends']
        or not args[3:]
        or any(not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*', x) for x in args[3:])):
    raise SystemExit('Unexpected Playwright dry-run command')
with open(os.environ['VRAMPAGE_PROBE_CAPTURE'], 'x') as out:
    json.dump(args, out)
os.execv('/usr/bin/apt-get', ['/usr/bin/apt-get', *args])
""")
    shim.chmod(0o700)
    capture = work / "arguments.json"
    result = subprocess.run(
        [sys.executable, "-m", "playwright", "install-deps", "--dry-run", "webkit"],
        env=dict(ENV, PATH=str(work) + ":" + ENV["PATH"],
                 VRAMPAGE_PROBE_CAPTURE=str(capture)),
        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(result.stdout, flush=True)
    require(result.returncode == 1 and capture.is_file()
            and "Missing system dependencies (" in result.stdout,
            "Expected nonempty Playwright dry-run dependency plan")
    args = json.loads(capture.read_text())
    require(args[:3] == ["install", "-s", "--no-install-recommends"],
            "Unexpected captured arguments")
    names = args[3:]
    require(all(re.fullmatch(r"[a-z0-9][a-z0-9+.-]*", n) for n in names),
            "Unsafe package name")
    simulation = run([APT, *args])
    require(not any(line.startswith(("Remv ", "Purg ")) for line in simulation.splitlines()),
            "Unexpected package removal")
    installs = [line for line in simulation.splitlines() if line.startswith("Inst ")]
    planned = []
    for line in installs:
        match = re.fullmatch(r"Inst (\S+)(?: \[[^\]]+\])? \((\S+) .* \[([a-z0-9-]+)\]\)(?: \[[a-z0-9+.: -]*\])?", line)
        require(match is not None, "Unrecognised simulation record: " + line)
        name, version, arch = match.groups()
        package = name.split(":")[0]
        require(arch in ("amd64", "all"), "Unexpected architecture")
        planned.append((package, version, arch))
    require(planned and len(set(planned)) == len(planned), "Empty or duplicate plan")
    reported = re.search(r"Missing system dependencies \((\d+)\):", result.stdout)
    require(reported and int(reported.group(1)) == len(planned), "Dry-run count mismatch")
    specs = [p + (":" + a if a != "all" else "") + "=" + v for p, v, a in planned]
    metadata = run(["/usr/bin/apt-cache", "show", *specs])
    records = {}
    for stanza in metadata.split("\n\n"):
        fields = dict(line.split(": ", 1) for line in stanza.splitlines()
                      if line and not line[0].isspace() and ": " in line)
        key = tuple(fields.get(k) for k in ("Package", "Version", "Architecture"))
        if key not in planned or "Filename" not in fields:
            continue
        path = fields["Filename"]
        digest = fields.get("SHA256", "")
        size = fields.get("Size", "")
        require(re.fullmatch(r"pool/[A-Za-z0-9+._~%/-]+\.deb", path)
                and ".." not in path.split("/") and re.fullmatch(r"[0-9a-f]{64}", digest)
                and size.isdecimal() and int(size) > 0,
                "Missing or invalid authenticated package metadata")
        records.setdefault(key, set()).add((path, int(size), digest))
    require(set(records) == set(planned)
            and all(len(v) == 1 for v in records.values()),
            "Missing or ambiguous signed package records")
    archive_dir = work / "empty-archives"
    archive_dir.mkdir()
    printed = run([APT, "-o", "Debug::NoLocking=true", "-o",
                   "Dir::Cache::archives=" + str(archive_dir),
                   "--print-uris", "--download-only", "-y",
                   "--no-install-recommends", "install", *names])
    expected = {}
    for key, values in records.items():
        path, size, digest = next(iter(values))
        require(path not in expected, "Duplicate archive path")
        expected[path] = (key, size, digest)
    manifest = {}
    for line in printed.splitlines():
        if not line.startswith("'"):
            continue
        parts = shlex.split(line)
        require(len(parts) in (3, 4), "Unexpected APT URI record")
        uri, filename, size = parts[:3]
        # mirror+file URLs can remain unresolved in print-only mode.
        require(uri.startswith(("https://archive.ubuntu.com/ubuntu/",
                                "https://security.ubuntu.com/ubuntu/",
                                "mirror+file:/etc/apt/apt-mirrors.txt/",
                                "mirror+file:/etc/apt/apt-security-mirrors.txt/")),
                "Unexpected archive URI: " + uri)
        path = "pool/" + unquote(urlsplit(uri).path).split("/pool/", 1)[-1]
        require(path in expected, "URI not in signed package plan: " + path)
        key, expected_size, digest = expected.pop(path)
        require(re.fullmatch(r"[A-Za-z0-9+._~%:-]+\.deb", filename)
                and filename not in manifest and size.isdecimal()
                and int(size) == expected_size, "Archive name/size mismatch")
        if len(parts) == 4 and parts[3].startswith("SHA256:"):
            require(parts[3][7:] == digest, "APT SHA256 disagrees with signed metadata")
        package, version, arch = key
        manifest[filename] = dict(package=package, version=version, arch=arch,
                                  size=expected_size, sha256=digest, path=path)
    require(not expected and len(manifest) == len(planned),
            "Incomplete URI plan")
    return manifest, names


def verify_directory(directory, manifest):
    require(directory.is_dir() and not directory.is_symlink(), "Invalid archive directory")
    require(set(p.name for p in directory.iterdir()) == set(manifest),
            "Missing or extra archive")
    for name, record in manifest.items():
        require(re.fullmatch(r"[A-Za-z0-9+._~%:-]+\.deb", name), "Unsafe archive name")
        path = directory / name
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                "Archive is not an independent regular file")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                    and info.st_size == record["size"], "Archive type or size mismatch")
            require(hashlib.file_digest(stream, "sha256").hexdigest() == record["sha256"],
                    "Archive SHA256 mismatch")


def sample_fixtures(work, manifest):
    # One real authenticated archive only. No package installation or cache save.
    name, record = min(manifest.items(), key=lambda item: item[1]["size"])
    sample = work / "sample"
    sample.mkdir()
    spec = record["package"] + (":" + record["arch"] if record["arch"] != "all" else "")
    print(run([APT, "download", spec + "=" + record["version"]], cwd=sample), flush=True)
    require(len(list(sample.iterdir())) == 1, "Unexpected sample download contents")
    actual = next(sample.iterdir())
    require(actual.name == name, "Download filename differs from plan")
    subset = {name: record}
    verify_directory(sample, subset)
    original = actual.read_bytes()
    require(original, "Empty sample")

    def rejects(label):
        try:
            verify_directory(sample, subset)
        except RuntimeError as error:
            print("REJECT", label, str(error), flush=True)
        else:
            raise RuntimeError("Accepted invalid fixture: " + label)

    actual.write_bytes(bytes([original[0] ^ 1]) + original[1:])
    rejects("same-size corruption")
    actual.write_bytes(original[:-1])
    rejects("truncation")
    actual.unlink()
    rejects("missing file")
    outside = work / "outside.deb"
    outside.write_bytes(original)
    actual.symlink_to(outside)
    rejects("symlink")
    actual.unlink()
    os.link(outside, actual)
    rejects("hardlink")
    actual.unlink()
    os.mkfifo(actual)
    rejects("FIFO")
    actual.unlink()
    actual.write_bytes(original)
    extra = sample / "extra.deb"
    extra.write_bytes(original)
    rejects("extra file")
    extra.unlink()
    verify_directory(sample, subset)
    print("Real authenticated archive and seven rejection fixtures PASS", flush=True)


def benchmark_state():
    root = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    return root / "vrampage-verified-webkit"


def verify_restored(expected):
    state = benchmark_state()
    require(re.fullmatch(r"[0-9a-f]{64}", expected), "Invalid expected fingerprint")
    require(state.is_dir() and not state.is_symlink(), "Invalid benchmark state")
    identity = json.loads((state / "manifest.json").read_text())
    require(hashlib.sha256(canonical(identity)).hexdigest() == expected,
            "Local freshly generated manifest changed")
    before = (state / "dpkg-status.sha256").read_text().strip()
    require(sha(Path("/var/lib/dpkg/status")) == before, "Installed package status changed")
    started = time.monotonic()
    verify_directory(state / "archives", identity["packages"])
    print("WARM ARCHIVE VERIFICATION PASS", len(identity["packages"]),
          "packages", sum(x["size"] for x in identity["packages"].values()),
          "bytes", round(time.monotonic() - started, 3), "seconds", flush=True)
    require(sha(Path("/var/lib/dpkg/status")) == before, "Installed package status changed")


def installed_versions():
    result = {}
    listing = run(["/usr/bin/dpkg-query", "-W",
                   "-f=${Package}\t${Architecture}\t${Version}\t${db:Status-Status}\n"])
    for line in listing.splitlines():
        package, arch, version, status = line.split("\t")
        if status == "installed":
            result[(package, arch)] = version
    return result


def install_restored(expected):
    # No reuse of the system APT cache.
    # The caller reapplies the same signed-source scope without refreshing the
    # indexes between the independently authenticated plan and installation.
    verify_restored(expected)
    state = benchmark_state()
    identity = json.loads((state / "manifest.json").read_text())
    require(hashlib.sha256(canonical(identity)).hexdigest() == expected,
            "Local freshly generated manifest changed")
    manifest = identity["packages"]
    with tempfile.TemporaryDirectory(prefix="vrampage-install-plan-") as tmp:
        resolved, names = package_plan(Path(tmp))
    require(resolved == manifest and names == identity["requested"],
            "Package plan changed before installation")
    before = installed_versions()
    planned = {(x["package"], x["arch"]): x["version"] for x in manifest.values()}
    require(all(before.get(key) != version for key, version in planned.items()),
            "Unexpected already-installed candidate")
    require(sha(Path("/var/lib/dpkg/status")) ==
            (state / "dpkg-status.sha256").read_text().strip(),
            "Installed package status changed before installation")
    stage = Path(run(["sudo", "/usr/bin/mktemp", "-d",
                      "/var/tmp/vrampage-verified-archives.XXXXXXXX"]).strip())
    require(stage.parent == Path("/var/tmp") and
            re.fullmatch(r"vrampage-verified-archives\.[A-Za-z0-9]{8}", stage.name),
            "Unexpected privileged staging directory")
    try:
        started = time.monotonic()
        subprocess.run(["sudo", "/usr/bin/chmod", "0755", str(stage)], check=True)
        subprocess.run(["sudo", "/usr/bin/install", "-o", "root", "-g", "root",
                        "-m", "0644", "-t", str(stage), "--",
                        *[str(state / "archives" / name) for name in manifest]], check=True)
        require(stage.lstat().st_uid == 0 and not stage.is_symlink() and
                not stage.lstat().st_mode & 0o022, "Unsafe privileged staging directory")
        verify_directory(stage, manifest)
        require(all(p.lstat().st_uid == 0 and not p.lstat().st_mode & 0o022
                    for p in stage.iterdir()), "Unsafe privileged archive ownership")
        print("ROOT STAGING AND SHA256 PASS", len(manifest),
              round(time.monotonic() - started, 3), "seconds", flush=True)
        started = time.monotonic()
        # No download fallback: every required archive must already be present
        # and authenticated. Preserve Playwright's requested packages and
        # --no-install-recommends policy. Explicitly disallow removals.
        subprocess.run(["sudo", "/usr/bin/env", "LC_ALL=C", APT,
                        "-o", "Dir::Cache::archives=" + str(stage),
                        "--no-download", "--no-remove", "-y",
                        "--no-install-recommends", "install", *names], check=True)
        after = installed_versions()
        changes = {key: version for key, version in after.items()
                   if before.get(key) != version}
        require(not set(before) - set(after) and changes == planned,
                "Installed package delta does not equal the authenticated plan")
        print("CACHE-ONLY INSTALL PASS", len(changes), "exact package changes",
              round(time.monotonic() - started, 3), "seconds", flush=True)
    finally:
        subprocess.run(["sudo", "/usr/bin/rm", "-rf", "--", str(stage)], check=True)


def save_plan(identity, before):
    state = benchmark_state()
    state.mkdir(mode=0o700)
    fingerprint = hashlib.sha256(canonical(identity)).hexdigest()
    (state / "manifest.json").write_bytes(canonical(identity))
    (state / "dpkg-status.sha256").write_text(before + "\n")
    require(sha(Path("/var/lib/dpkg/status")) == before, "Installed package status changed")
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        out.write("fingerprint=" + fingerprint + "\n")


def download_missing(expected):
    state = benchmark_state()
    require(re.fullmatch(r"[0-9a-f]{64}", expected), "Invalid expected fingerprint")
    require(state.is_dir() and not state.is_symlink(), "Invalid cache state")
    identity = json.loads((state / "manifest.json").read_text())
    require(hashlib.sha256(canonical(identity)).hexdigest() == expected,
            "Freshly generated manifest changed")
    require(sha(Path("/var/lib/dpkg/status")) ==
            (state / "dpkg-status.sha256").read_text().strip(),
            "Installed package status changed")
    manifest = identity["packages"]
    archives = state / "archives"
    # A non-exact restore is never a source of package bytes.
    require(not archives.exists() and not archives.is_symlink(),
            "Unexpected archive directory on cache miss")
    archives.mkdir(mode=0o700)
    specs = [x["package"] + (":" + x["arch"] if x["arch"] != "all" else "")
             + "=" + x["version"] for x in manifest.values()]
    started = time.monotonic()
    print(run([APT, "download", *specs], cwd=archives), flush=True)
    print("COLD DOWNLOAD", len(manifest), "packages",
          round(time.monotonic() - started, 3), "seconds", flush=True)
    verify_restored(expected)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--download-missing")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--verify-restored")
    parser.add_argument("--install-restored")
    options = parser.parse_args()
    require(sum((options.plan, options.self_test, options.download_missing is not None,
                 options.verify_restored is not None, options.install_restored is not None)) == 1,
            "Choose exactly one mode")
    started = time.monotonic()
    require(os.geteuid() != 0, "Probe must run unprivileged")
    require("VERSION_ID=\"24.04\"" in Path("/etc/os-release").read_text()
            and run(["/usr/bin/dpkg", "--print-architecture"]).strip() == "amd64",
            "Expected Noble amd64 runner")
    if options.download_missing is not None:
        download_missing(options.download_missing)
        return
    if options.install_restored is not None:
        install_restored(options.install_restored)
        return
    if options.verify_restored is not None:
        verify_restored(options.verify_restored)
        return
    before = sha(Path("/var/lib/dpkg/status"))
    # The existing wrapper establishes the original signed Ubuntu-only sources.
    # No package installation: only authenticate refreshed metadata.
    subprocess.run(["sudo", APT, "update"], env=ENV, check=True)
    with tempfile.TemporaryDirectory(prefix="vrampage-archive-probe-") as tmp:
        work = Path(tmp)
        manifest, names = package_plan(work)
        identity = dict(schema=1, image=os.environ.get("ImageVersion", ""),
                        architecture="amd64", apt=run([APT, "--version"]).splitlines()[0],
                        playwright=run([sys.executable, "-m", "playwright", "--version"]).strip(),
                        requirements=sha(ROOT / "tests/requirements-browser.txt"),
                        wrapper=sha(ROOT / "scripts/prepare-browser-deps.sh"),
                        verifier=sha(Path(__file__)), packages=manifest, requested=names)
        require(identity["image"] and identity["playwright"] == "Version 1.65.3",
                "Missing runner image identity or changed Playwright")
        print("PLAN", canonical(identity).decode(), flush=True)
        print("PLAN SHA256", hashlib.sha256(canonical(identity)).hexdigest(), flush=True)
        print("PLAN packages", len(manifest), "bytes", sum(x["size"] for x in manifest.values()),
              "elapsed", round(time.monotonic() - started, 2), flush=True)
        if options.self_test:
            sample_fixtures(work, manifest)
        else:
            save_plan(identity, before)
    require(sha(Path("/var/lib/dpkg/status")) == before, "Installed package status changed")
    print("NON-INSTALLING PROBE PASS", round(time.monotonic() - started, 2), "seconds")


if __name__ == "__main__":
    main()
