#!/usr/bin/env python3
"""Diagnostic only: separate signed Noble security traffic onto its official host."""
import re
import sys
from pathlib import Path

def split_security(text):
    paragraphs = re.split(r"\n[ \t]*\n", text.strip())
    security, ordinary, seen = [], [], []
    def field(stanza, name):
        matches = list(re.finditer(r"(?m)^" + re.escape(name) + r":[ \t]*([^\n]+)$", stanza))
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one {name} field")
        match = matches[0]
        if re.match(r"\n[ \t]+\S", stanza[match.end():]):
            raise ValueError(f"Unsupported multiline {name}")
        return match
    def replace(stanza, name, value):
        match = field(stanza, name)
        return stanza[:match.start()] + name + ": " + value + stanza[match.end():]
    for stanza in paragraphs:
        if all(not line.strip() or line.lstrip().startswith("#") for line in stanza.splitlines()):
            ordinary.append(stanza)
            continue
        suites = field(stanza, "Suites").group(1).split()
        field(stanza, "URIs")
        if field(stanza, "Signed-By").group(1).strip() != "/usr/share/keyrings/ubuntu-archive-keyring.gpg":
            raise ValueError("Unexpected Ubuntu signing key")
        if re.search(r"(?mi)^Enabled:[ \t]*no[ \t]*$", stanza):
            raise ValueError("Unexpected disabled Ubuntu source")
        seen.extend(suites)
        if "noble-security" not in suites:
            ordinary.append(stanza)
            continue
        security.append(replace(replace(stanza, "Suites", "noble-security"),
                                "URIs", "https://security.ubuntu.com/ubuntu/"))
        remaining = [suite for suite in suites if suite != "noble-security"]
        if remaining:
            ordinary.append(replace(stanza, "Suites", " ".join(remaining)))
    if sorted(seen) != sorted(["noble", "noble-updates", "noble-backports", "noble-security"]) or len(security) != 1:
        raise ValueError("Unexpected Ubuntu suite inventory")
    return "\n\n".join(security + ordinary) + "\n"

if __name__ == "__main__":
    path = Path(sys.argv[1])
    original = path.read_text()
    result = split_security(original)
    path.write_text(result)
    print("Diagnostic: signed noble-security first at https://security.ubuntu.com/ubuntu/; other suites and signing fields unchanged.")
