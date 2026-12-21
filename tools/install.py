#!/usr/bin/env python3
"""Install or update Ink Tools in an app: python3 tools/install.py path/to/app

Copies the files below into the app's scripts/ and records their version and SHA-256 in
scripts/ink_tools.lock.json. It refuses to overwrite files edited since the last install, or files it
did not install. The app's own store_shots_config.py and uitest.py are never touched. Python 3.9+.
"""
import argparse
import hashlib
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
LOCK = 'scripts/ink_tools.lock.json'
FILES = ['scripts/store_shots.py', 'scripts/ink_tools/__init__.py', 'scripts/ink_tools/store_shots.py',
         'scripts/ink_tools/acceptance.py']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def install(app, source=TOOLS):
    app = Path(app)
    if not app.is_dir():
        raise ValueError(f'{app}: not a directory')
    version = (source / 'VERSION').read_text(encoding='utf-8').strip()
    new = {name: (source / name.removeprefix('scripts/')).read_bytes() for name in FILES}
    lock = app / LOCK
    old = json.loads(lock.read_text(encoding='utf-8')) if lock.exists() else dict(version=None, files={})
    # Every check runs before the first write.
    for name in sorted(set(old['files']) | set(new)):
        if name not in FILES:
            raise ValueError(f'{name}: listed in {LOCK} but not part of Ink Tools {version}')
        path = app / name
        if path.is_symlink():
            raise ValueError(f'{name}: is a symbolic link')
        if name in old['files']:
            if not path.is_file() or sha(path.read_bytes()) != old['files'][name]:
                raise ValueError(f'{name}: changed since Ink Tools {old["version"]} was installed')
        elif path.exists():
            raise ValueError(f'{name}: exists and was not installed by Ink Tools')
    hashes = {name: sha(data) for name, data in new.items()}
    if old['version'] == version and any(hashes[name] != value for name, value in old['files'].items()):
        raise ValueError(f'version {version} is already installed with different content')
    for name, data in new.items():
        path = app / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    lock.write_bytes((json.dumps(dict(version=version, files=hashes), indent=2, sort_keys=True) + '\n').encode())
    return old['version'], version


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('app', type=Path, help='Root directory of the app')
    try:
        previous, version = install(parser.parse_args().app)
    except ValueError as error:
        parser.exit(1, f'{error}\n')
    print(f'Ink Tools {previous or "(none)"} -> {version}')
