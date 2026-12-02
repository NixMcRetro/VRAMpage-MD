#!/usr/bin/env python3
"""Build and verify the thin static VRAMpage MD deployment bundle."""
import argparse
from pathlib import Path
import sys

from cartridges import CartridgeError
from website_bundle import BundleError, build, verify_website


ROOT = Path(__file__).resolve().parents[1]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path,
                        help="new or empty directory for the website bundle")
    parser.add_argument("--beta-version", help="footer beta identifier, such as 0.5.3a")
    parser.add_argument("--published-beta", action="store_true",
                        help="link to the GitHub source mirror for the supplied beta version")
    args = parser.parse_args(argv)
    destination = args.output.expanduser().absolute()
    try:
        result = build(ROOT, destination, beta_version=args.beta_version, published_beta=args.published_beta)
        verify_website(destination, ROOT)
    except (BundleError, CartridgeError, OSError, ValueError) as error:
        print(f"Cannot build website bundle: {error}", file=sys.stderr)
        return 1
    print(f"Created and verified {destination} ({result['files']} files).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
