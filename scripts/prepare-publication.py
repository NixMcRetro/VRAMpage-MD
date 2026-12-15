"""Validate exact, independently accepted release package bytes; never publish."""
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import tarfile
import zipfile

from website_bundle import verify_source_archive, _expected_runtime_paths, _render_index
from cartridges import load_manifest

REPO = "NixMcRetro/VRAMpage-MD"
STATIC = "VRAMpage-MD-static-site.tar.gz"
SUMS = "SHA256SUMS.txt"
ROOT = Path(__file__).resolve().parents[1]


def asset_names(beta):
    require(isinstance(beta, str) and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+[a-z]?", beta), "Invalid release version")
    return f"VRAMpage-MD-v{beta}-browser.zip", f"VRAMpage-MD-v{beta}-corresponding-source.zip"


def safe_path(name):
    path = PurePosixPath(name)
    return bool(name and path.parts and not path.is_absolute() and path.as_posix() == name
                and ".." not in path.parts and "\\" not in name and ":" not in name)


def artifact_version(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        require(len(names) == 2 and SUMS in names, "Unexpected browser artifact inventory")
        browser = next(n for n in names if n != SUMS)
        match = re.fullmatch(r"VRAMpage-MD-v([0-9]+\.[0-9]+\.[0-9]+[a-z]?)-browser\.zip", browser)
        require(match is not None, "Expected versioned browser artifact")
        return match.group(1)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def api(path):
    return subprocess.check_output(["gh", "api", f"repos/{REPO}/{path}"])


def obj(path):
    return json.loads(api(path))


def exact_zip(data, expected):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = archive.infolist()
        require(len(members) == len(expected) and {m.filename for m in members} == set(expected), "Unexpected artifact ZIP members")
        require(all(not m.is_dir() and not stat.S_ISLNK(m.external_attr >> 16) and m.file_size <= 64 * 1024 * 1024 for m in members), "Unsafe ZIP member")
        return {m.filename: archive.read(m) for m in members}


def verify_payloads(files, commit, release_version, root=ROOT, independent_core=None):
    browser, source = asset_names(release_version)
    beta = release_version if release_version[-1].isalpha() else None
    require(set(files) == {browser, source, STATIC, SUMS}, "Wrong distribution inventory")
    require(files[SUMS].decode().splitlines() == [f"{sha(files[n])}  {n}" for n in (browser, source)], "Package checksums disagree")
    version = (root / "VERSION").read_text().strip()
    require((beta[:-1] if beta else release_version) == version, "Release version does not match checkout VERSION")
    manifest = load_manifest(root)
    manifest_bytes = (root / "site/cartridges.json").read_bytes()
    source_info = verify_source_archive(files[source])
    require(source_info["source_commit"] == commit and source_info["version"] == version and source_info.get("beta_version") == beta and source_info.get("published_beta", False) is (beta is not None), "Corresponding-source identity mismatch")
    core = source_info["core_sha256"]
    if independent_core is not None:
        require(core == independent_core, "Core differs from independently accepted main build")
    expected_payloads = {c["path"]: c["sha256"] for c in manifest["cartridges"]}
    expected_payloads.update({f"core/{n}": h for n, h in core.items()})
    with zipfile.ZipFile(io.BytesIO(files[source])) as archive:
        require(archive.read("project/site/cartridges.json") == manifest_bytes, "Source manifest differs from accepted checkout")
        source_index = archive.read("project/site/index.html")
    require(source_index == _render_index((root / "site/index.html").read_bytes(), beta), "Source index differs from accepted checkout rendering")
    with zipfile.ZipFile(io.BytesIO(files[browser])) as archive:
        members = archive.infolist()
        names = [m.filename for m in members]
        require(len(names) == len(set(names)) and len(names) <= 10000 and sum(m.file_size for m in members) <= 128 * 1024 * 1024, "Unsafe browser ZIP inventory")
        require(all(safe_path(n) and n.startswith("VRAMpage-MD/") and not m.is_dir() and not stat.S_ISLNK(m.external_attr >> 16) for n,m in zip(names,members)), "Unsafe browser ZIP member")
        require(archive.testzip() is None, "Corrupt browser ZIP")
        metadata = [json.loads(archive.read(n)) for n in ("VRAMpage-MD/BUILD-INFO.json", "VRAMpage-MD/site/build-info.json")]
        require(metadata[0] == metadata[1] and all(m["source_commit"] == commit and m["application_version"] == version and m.get("beta_version") == beta for m in metadata), "Browser package identity mismatch")
        require(archive.read("VRAMpage-MD/site/cartridges.json") == manifest_bytes, "Browser manifest differs from accepted checkout")
        require(archive.read("VRAMpage-MD/site/index.html") == source_index, "Browser index differs from corresponding source")
        for relative, digest in expected_payloads.items():
            require(sha(archive.read("VRAMpage-MD/site/" + relative)) == digest, "Browser payload identity mismatch: " + relative)
    with tarfile.open(fileobj=io.BytesIO(files[STATIC]), mode="r:gz") as archive:
        members = archive.getmembers()
        require(all(m.isdir() or m.isfile() for m in members), "Unsafe static tar member")
        names = [m.name for m in members]
        require(len(names) == len(set(names)) and len(names) <= 100 and all(safe_path(n) and (n == "vrampage" and m.isdir() or n.startswith("vrampage/")) for n,m in zip(names,members)), "Unsafe static paths")
        require(sum(m.size for m in members) <= 128 * 1024 * 1024, "Oversized static archive")
        payload = {m.name.removeprefix("vrampage/"): archive.extractfile(m).read() for m in members if m.isfile()}
        require(set(payload) == _expected_runtime_paths(manifest, source), "Static inventory differs from approved runtime")
        info = json.loads(payload["build-info.json"])
        require(info["source_commit"] == commit and info["version"] == version and info["application_version"] == version and info.get("beta_version") == beta and info.get("published_beta", False) is (beta is not None) and info["core_sha256"] == core, "Static build identity mismatch")
        require(info["source_archive"] == {"path": "source/" + source, "sha256": sha(files[source]), "size": len(files[source])}, "Static source metadata mismatch")
        require(payload["source/" + source] == files[source], "Static source differs from distributed source")
        require(payload["cartridges.json"] == manifest_bytes and payload["index.html"] == source_index, "Static source identity mismatch")
        with zipfile.ZipFile(io.BytesIO(files[browser])) as browser_archive:
            for relative, data in payload.items():
                require(browser_archive.read("VRAMpage-MD/site/" + relative) == data, "Browser and static runtime differ: " + relative)
        for relative, digest in expected_payloads.items():
            require(sha(payload[relative]) == digest, "Static payload identity mismatch: " + relative)
        with zipfile.ZipFile(io.BytesIO(files[source])) as archive:
            for relative in payload:
                if relative in {"index.html", "cartridges.json", "build-info.json", SUMS, "source-and-licences.html"} or relative.startswith(("core/", "demo/", "source/")):
                    continue
                require(payload[relative] == archive.read("project/site/" + relative) == (root / "site" / relative).read_bytes(), "Static frontend differs from accepted checkout: " + relative)
        verified = {}
        for line in payload[SUMS].decode().splitlines():
            digest, name = line.split("  ", 1)
            require(name not in verified and name != SUMS and name in payload and sha(payload[name]) == digest, "Static checksum mismatch")
            verified[name] = digest
        require(set(verified) == set(payload) - {SUMS}, "Static checksum coverage incomplete")
    return {"version": release_version, "beta": beta, "commit": commit, "core_sha256": core}


def main():
    run = os.environ["PACKAGE_RUN"]
    require(re.fullmatch(r"[0-9]+", run), "Invalid inputs")
    candidate = obj(f"actions/runs/{run}")
    commit = candidate["head_sha"]
    require(re.fullmatch(r"[a-f0-9]{40}", commit), "Invalid source commit")
    require(commit == os.environ["GITHUB_SHA"] == obj("git/ref/heads/main")["object"]["sha"], "Source must be exact current main")
    require(obj("git/commits/" + commit)["author"]["name"] == "Nix McRetro", "Unexpected human author")
    main_runs = obj(f"actions/workflows/392072725/runs?head_sha={commit}&event=push&status=success")
    accepted = [r for r in main_runs["workflow_runs"] if r["head_sha"] == commit and r["head_branch"] == "main" and r["conclusion"] == "success"]
    require(bool(accepted), "Independent main CI not successful")
    checks = obj(f"commits/{commit}/check-runs?per_page=100")
    required = {"source-tests", "browser-tests (chromium)", "browser-tests (firefox)", "browser-tests (webkit)", "review-bundle / build-site", "review-bundle / packaged-transaction-browsers (firefox)", "review-bundle / packaged-transaction-browsers (webkit)", "Analyze (actions)", "Analyze (c-cpp)", "Analyze (javascript-typescript)", "Analyze (python)"}
    require(required <= {c["name"] for c in checks["check_runs"] if c["status"] == "completed" and c["conclusion"] == "success"}, "Protected check or CodeQL missing")
    require(candidate["actor"]["login"] == "NixMcRetro" and candidate["workflow_id"] == 392665433 and candidate["event"] == "workflow_dispatch" and candidate["head_sha"] == commit and candidate["head_branch"] == "main" and candidate["conclusion"] == "success" and candidate["status"] == "completed" and candidate["head_repository"]["full_name"] == REPO and candidate["run_attempt"] == 1, "Wrong release package run (fresh first attempt required)")
    jobs = obj(f"actions/runs/{run}/attempts/{candidate['run_attempt']}/jobs?per_page=100")
    required_jobs = {"build-verified-core", "assemble-site", "wasm-diagnostics", "verify-demo-carts", "packaged-transaction-browsers (firefox)", "packaged-transaction-browsers (webkit)", "build-site"}
    require(required_jobs <= {j["name"] for j in jobs["jobs"] if j["conclusion"] == "success"} and all(j["conclusion"] == "success" for j in jobs["jobs"]), "Incomplete package verification")
    def download(name, run_id=run):
        artifacts = obj(f"actions/runs/{run_id}/artifacts?per_page=100")["artifacts"]
        matches = [a for a in artifacts if a["name"] == name]
        require(len(matches) == 1 and not matches[0]["expired"], "Missing/ambiguous artifact " + name)
        a = matches[0]
        data = api(f"actions/artifacts/{a['id']}/zip")
        require(a["digest"] == "sha256:" + sha(data), "Provider artifact digest mismatch")
        return data
    browser_data = download("distribution-browser-app")
    release_version = artifact_version(browser_data)
    beta = release_version[-1].isalpha()
    approval = os.environ.get("APPROVAL", "check-only")
    require(approval == "check-only" or approval == ("publish-prerelease" if beta else "publish-stable"), "Approval does not match package type")
    if not beta:
        latest = obj("releases/latest")["tag_name"]
        require(re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", latest) and
                tuple(map(int, release_version.split("."))) > tuple(map(int, latest[1:].split("."))),
                "Stable release must advance Latest")
    browser, source = asset_names(release_version)
    files = exact_zip(browser_data, [browser, SUMS])
    files.update(exact_zip(download("distribution-corresponding-source"), [source]))
    files.update(exact_zip(download("distribution-static-website"), [STATIC]))
    # Compare independently built main core, not just the self-consistency of the release package.
    version = (ROOT / "VERSION").read_text().strip()
    main_source = f"VRAMpage-MD-v{version}-corresponding-source.zip"
    main_bytes = exact_zip(download("distribution-corresponding-source", accepted[0]["id"]), [main_source])[main_source]
    main_info = verify_source_archive(main_bytes, {"source_commit": commit, "version": version})
    identity = verify_payloads(files, commit, release_version, independent_core=main_info["core_sha256"])

    out = Path(os.environ["RUNNER_TEMP"]) / "verified-publication"
    out.mkdir(exist_ok=False)
    for name, data in files.items():
        (out / name).write_bytes(data)
    (out / "PUBLICATION-SHA256SUMS.txt").write_text("".join(f"{sha(files[n])}  {n}\n" for n in sorted(files)))
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        output.write(f"tag=v{release_version}\ncommit={commit}\n")
    print(json.dumps(identity, sort_keys=True))
    print("Exact verified release payloads ready; no publication performed.")


if __name__ == "__main__":
    main()
