"""Restore archive-v1 into a checkout. Python 3.10+, no third-party packages."""
import os
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = '34fdsf232sa/HATSUNE-Industry-Art-Design-2D-3D'
TAG = 'archive-v1'


def digest(path):
    sha = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            sha.update(block)
    return sha.hexdigest()


def target(name):
    path = ROOT / name
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError(name)
    return path


def matches(row):
    path = target(row['path'])
    return path.is_file() and path.stat().st_size == int(row['bytes']) and digest(path) == row['sha256']


def restore(package, expected, rows, local):
    pending = [r for r in rows if not matches(r)]
    if not pending:
        return
    with tempfile.TemporaryDirectory() as tmp:
        if not local:
            subprocess.run(['gh', 'release', 'download', TAG, '-R', REPO, '-p', package,
                            '-D', tmp], check=True)
        file = (local or Path(tmp)) / package
        if digest(file) != expected:
            raise ValueError(f'Package SHA-256 mismatch: {package}')
        with zipfile.ZipFile(file) as z:
            for row in pending:
                path = target(row['path'])
                if path.exists():
                    print('Preserved local change:', path)
                    continue
                path.parent.mkdir(parents=True, exist_ok=True)
                content = z.read(row['path'])
                if hashlib.sha256(content).hexdigest() != row['sha256']:
                    raise ValueError(path)
                # Publish only a complete file and never replace local artwork.
                with tempfile.TemporaryDirectory(dir=path.parent) as folder:
                    staged = Path(folder) / 'data'
                    staged.write_bytes(content)
                    del content
                    if os.name == 'nt':
                        staged.rename(path)
                    else:
                        os.link(staged, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--from-dir', type=Path, help='Use ZIPs already downloaded')
    ap.add_argument('--verify-only', action='store_true', help='Do not download or write')
    ap.add_argument('--section', help='Limit to a directory number, e.g. 10')
    args = ap.parse_args()
    with (HERE / 'files.csv').open(encoding='utf-8-sig', newline='') as stream:
        rows = [r for r in csv.DictReader(stream)
                if not args.section or r['path'].startswith(args.section + '_')]
    if not rows:
        ap.error('No matching section')
    if not args.verify_only:
        for name, sha in json.loads((HERE / 'packages.json').read_text()).items():
            members = [r for r in rows if r['storage'] == name]
            if members:
                print(name, flush=True)
                restore(name, sha, members, args.from_dir)
    bad = [r['path'] for r in rows if not matches(r)]
    print(f'{len(rows)-len(bad)}/{len(rows)} SHA-256 OK')
    if bad:
        print(*bad, sep='\n')
        raise SystemExit(1)


if __name__ == '__main__':
    main()
