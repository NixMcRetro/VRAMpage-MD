#!/usr/bin/env python3
"""Transfer only approved generated ROMs between jobs in one CI run."""
import argparse
from pathlib import Path

from cartridges import (ROOT, CartridgeError, approved_assets, load_manifest,
                        repo_file, verify_asset, verify_site)


def separate_directory(root, directory):
    root, directory = Path(root).resolve(), Path(directory).absolute()
    if (any(p.is_symlink() for p in (directory, *directory.parents))
            or directory.resolve().is_relative_to(root)
            or root.is_relative_to(directory.resolve())):
        raise CartridgeError('Cartridge artifact must be outside the source checkout')
    return directory


def export_roms(directory, root=ROOT):
    directory = separate_directory(root, directory)
    manifest = verify_site(root)
    directory.mkdir(parents=True, exist_ok=False)
    for cart in manifest['cartridges']:
        relative = cart['path']
        destination = directory / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(repo_file(root, 'site/' + relative).read_bytes())


def import_roms(directory, root=ROOT):
    root = Path(root)
    directory = separate_directory(root, directory)
    manifest = load_manifest(root)
    assets = approved_assets(manifest)
    expected = {cart['path'] for cart in manifest['cartridges']}
    actual = set()
    for path in directory.rglob('*'):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise CartridgeError('Invalid cartridge artifact entry')
        if path.is_file():
            actual.add(path.relative_to(directory).as_posix())
    if actual != expected:
        raise CartridgeError('Cartridge artifact inventory differs from approved manifest')
    pending = []
    for relative in sorted(expected):
        source = repo_file(directory, relative)
        if source.stat().st_size != assets['site/' + relative]['size']:
            raise CartridgeError('Cartridge artifact size differs from approved manifest')
        data = source.read_bytes()
        verify_asset('site/' + relative, data, assets)
        target = root / 'site' / relative
        if any(p.is_symlink() for p in (target, target.parent, root / 'site')):
            raise CartridgeError('Invalid cartridge artifact destination')
        if target.exists() and not target.is_file():
            raise CartridgeError('Invalid cartridge artifact destination')
        pending.append((target, data))
    # Validate all incoming bytes before writing any generated file.
    for target, data in pending:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    verify_site(root, manifest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=('export', 'import'))
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    try:
        (export_roms if args.operation == 'export' else import_roms)(args.directory)
    except (CartridgeError, OSError) as error:
        parser.exit(1, f'Cartridge artifact rejected: {error}\n')
