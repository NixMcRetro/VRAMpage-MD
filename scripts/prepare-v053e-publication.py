"""Validate exact, independently accepted lettered package bytes; never publish."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tarfile
import zipfile

from website_bundle import verify_source_archive

REPO = "NixMcRetro/VRAMpage-MD"
BETA = "0.5.3e"
BROWSER = f"VRAMpage-MD-v{BETA}-browser.zip"
SOURCE = f"VRAMpage-MD-v{BETA}-corresponding-source.zip"
STATIC = "VRAMpage-MD-static-site.tar.gz"
SUMS = "SHA256SUMS.txt"
ROM = "demo/VRAMpage-MD-Demo-Cart-v0.4.1.bin"
ROM_SHA = "c63bce91b062e93892eaa3217ddddf6cab03b6b9aaeb507ea09aabbe7def5e4b"
COLOUR = "demo/VRAMpage-MD-Colour-Test.bin"
COLOUR_SHA = "b919f0dede640f699b9fec17e826de13a2f8d661d81616fbb6903a9a7e1d40c9"
CORE = {"genplus.js": "ebd881431310f53a168279b2851da61b3eb745a2e5cc3ba0f157220ea5a93384",
        "genplus.wasm": "3167411f2ade7513766a75126b59cf13ff10c2f4235ca6ef5c09a2b29c29f6d7"}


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


def verify_payloads(files, commit):
    expected = {BROWSER, SOURCE, STATIC, SUMS}
    require(set(files) == expected, "Wrong distribution inventory")
    require(files[SUMS].decode().splitlines() == [f"{sha(files[n])}  {n}" for n in (BROWSER, SOURCE)], "Package checksums disagree")
    source_info = verify_source_archive(files[SOURCE])
    require(source_info["source_commit"] == commit and source_info["version"] == "0.5.3" and source_info.get("beta_version") == BETA and source_info.get("published_beta") is True and source_info["core_sha256"] == CORE, "Corresponding-source identity mismatch")
    with zipfile.ZipFile(io.BytesIO(files[BROWSER])) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)), "Duplicate browser ZIP members")
        require(archive.testzip() is None, "Corrupt browser ZIP")
        metadata = [json.loads(archive.read(n)) for n in ("VRAMpage-MD/BUILD-INFO.json", "VRAMpage-MD/site/build-info.json")]
        require(metadata[0] == metadata[1] and all(m["source_commit"] == commit and m["application_version"] == "0.5.3" and m.get("beta_version") == BETA for m in metadata), "Browser package identity mismatch")
        for relative, digest in {ROM: ROM_SHA, COLOUR: COLOUR_SHA, **{f"core/{n}": h for n,h in CORE.items()}}.items():
            require(sha(archive.read("VRAMpage-MD/site/" + relative)) == digest, "Browser payload identity mismatch: " + relative)
    with tarfile.open(fileobj=io.BytesIO(files[STATIC]), mode="r:gz") as archive:
        members = archive.getmembers()
        require(all(m.isdir() or m.isfile() for m in members), "Unsafe static tar member")
        names = [m.name for m in members]
        require(len(names) == len(set(names)) and all(n == "vrampage" or n.startswith("vrampage/") and ".." not in n.split("/") for n in names), "Unsafe static paths")
        require(sum(m.size for m in members) <= 128 * 1024 * 1024, "Oversized static archive")
        payload = {m.name.removeprefix("vrampage/"): archive.extractfile(m).read() for m in members if m.isfile()}
        info = json.loads(payload["build-info.json"])
        require(info["source_commit"] == commit and info["version"] == "0.5.3" and info.get("beta_version") == BETA and info.get("published_beta") is True and info["core_sha256"] == CORE, "Static build identity mismatch")
        require(payload["source/" + SOURCE] == files[SOURCE], "Static source differs from distributed source")
        require(sha(payload[ROM]) == ROM_SHA and sha(payload[COLOUR]) == COLOUR_SHA, "Static ROM identity mismatch")
        require(all(sha(payload["core/" + n]) == h for n,h in CORE.items()), "Static core identity mismatch")
        lines = payload[SUMS].decode().splitlines()
        verified = {}
        for line in lines:
            digest, name = line.split("  ", 1)
            require(name not in verified and name != SUMS and name in payload and sha(payload[name]) == digest, "Static checksum mismatch")
            verified[name] = digest
        require(set(verified) == set(payload) - {SUMS}, "Static checksum coverage incomplete")


def main():
    commit = os.environ["SOURCE_COMMIT"]
    run = os.environ["PACKAGE_RUN"]
    require(re.fullmatch(r"[a-f0-9]{40}", commit) and re.fullmatch(r"[0-9]+", run), "Invalid inputs")
    require(commit == os.environ["GITHUB_SHA"] == obj("git/ref/heads/main")["object"]["sha"], "Source must be exact current main")
    require(obj("git/commits/" + commit)["author"]["name"] == "Nix McRetro", "Unexpected human author")
    main_runs = obj(f"actions/workflows/392072725/runs?head_sha={commit}&event=push&status=success")
    require(any(r["head_sha"] == commit and r["head_branch"] == "main" and r["conclusion"] == "success" for r in main_runs["workflow_runs"]), "Independent main CI not successful")
    checks = obj(f"commits/{commit}/check-runs?per_page=100")
    required = {"source-tests", "browser-tests (chromium)", "browser-tests (firefox)", "browser-tests (webkit)", "review-bundle / build-site", "review-bundle / packaged-transaction-browsers (firefox)", "review-bundle / packaged-transaction-browsers (webkit)", "Analyze (actions)", "Analyze (c-cpp)", "Analyze (javascript-typescript)", "Analyze (python)"}
    require(required <= {c["name"] for c in checks["check_runs"] if c["status"] == "completed" and c["conclusion"] == "success"}, "Protected check or CodeQL missing")
    candidate = obj(f"actions/runs/{run}")
    require(candidate["workflow_id"] == 392665433 and candidate["event"] == "workflow_dispatch" and candidate["head_sha"] == commit and candidate["head_branch"] == "main" and candidate["conclusion"] == "success" and candidate["status"] == "completed" and candidate["head_repository"]["full_name"] == REPO and candidate["run_attempt"] == 1, "Wrong lettered package run (fresh first attempt required)")
    jobs = obj(f"actions/runs/{run}/attempts/{candidate['run_attempt']}/jobs?per_page=100")
    required_jobs = {"build-verified-core", "assemble-site", "wasm-diagnostics", "verify-demo-carts", "packaged-transaction-browsers (firefox)", "packaged-transaction-browsers (webkit)", "build-site"}
    require(required_jobs <= {j["name"] for j in jobs["jobs"] if j["conclusion"] == "success"} and all(j["conclusion"] == "success" for j in jobs["jobs"]), "Incomplete package verification")
    artifacts = obj(f"actions/runs/{run}/artifacts?per_page=100")["artifacts"]
    files = {}
    for name, expected in {"distribution-browser-app": [BROWSER, SUMS], "distribution-corresponding-source": [SOURCE], "distribution-static-website": [STATIC]}.items():
        matches = [a for a in artifacts if a["name"] == name]
        require(len(matches) == 1 and not matches[0]["expired"], "Missing/ambiguous artifact " + name)
        a = matches[0]
        data = api(f"actions/artifacts/{a['id']}/zip")
        require(a["digest"] == "sha256:" + sha(data), "Provider artifact digest mismatch")
        files.update(exact_zip(data, expected))
    verify_payloads(files, commit)
    out = Path(os.environ["RUNNER_TEMP"]) / "verified-publication"
    out.mkdir(exist_ok=False)
    for name, data in files.items():
        (out / name).write_bytes(data)
    (out / "PUBLICATION-SHA256SUMS.txt").write_text("".join(f"{sha(files[n])}  {n}\n" for n in sorted(files)))
    print("Exact verified release payloads ready; no publication performed.")


if __name__ == "__main__":
    main()
