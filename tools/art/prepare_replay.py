"""Restore the tested community-model experiment into a fresh local workspace."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import zipfile

REPO = Path(__file__).resolve().parents[2]
EXPERIMENT = 'community-tank-render-20261215'
ZIP_SHA256 = 'b271f08468b9949e9d97c1e03e8df461e0a2da9b99ac8909f681bde743a8cfcc'
MOTHER_SHA256 = '9118e1039bd90b7fd5f9880a42f8ce228189ab383f5b413480e93375ccbebc68'
REQUIRED_FILES = (
    'render_views.py', 'audit_final_scene.py', 'inspect_asset.py', 'build_delivery.py',
    'README.md', 'PLAN.md', 'import-inventory.json', 'asset-manifest.json',
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validated_members(archive):
    """Validate names before normalizing or reading this known archive format."""
    members, names, total = [], set(), 0
    for item in archive.infolist():
        raw = item.filename.replace('\\', '/')
        path = PurePosixPath(raw)
        if not path.parts or path.is_absolute() or '..' in path.parts or ':' in raw:
            raise ValueError(f'Invalid ZIP path: {item.filename}')
        key = path.as_posix().casefold()
        if key in names or stat.S_ISLNK(item.external_attr >> 16):
            raise ValueError(f'Duplicate or linked ZIP entry: {item.filename}')
        names.add(key)
        total += item.file_size
        if item.file_size > 64 * 1024 * 1024 or total > 128 * 1024 * 1024:
            raise ValueError('ZIP exceeds this experiment\'s size bounds')
        if not item.is_dir():
            members.append((path, item))
    bad_entry = archive.testzip()
    if bad_entry is not None:
        raise ValueError(f'ZIP CRC mismatch: {bad_entry}')
    return members


def prepare(asset_zip, workspace, *, repo_root=REPO):
    repo_root = repo_root.resolve()
    workspace = workspace.resolve()
    scratch = (repo_root / 'tmp').resolve()
    if not workspace.is_relative_to(scratch) or workspace == scratch:
        raise ValueError('Workspace must be a new directory inside repository tmp/')
    if workspace.exists():
        raise FileExistsError('Choose a fresh workspace; existing outputs are not overwritten')
    archive_root = repo_root / 'artifacts' / EXPERIMENT
    mother = repo_root / 'artifacts/hei-comfy-depth-ip-study-20261215/inputs/mother-original-untouched.png'
    # Stage required local inputs in memory before creating the destination.
    # Missing evidence is an error, not a download or a partial success.
    local_inputs = {}
    for name in REQUIRED_FILES:
        path = archive_root / name
        if not path.is_file():
            raise FileNotFoundError(f'Required local experiment input missing: {path}')
        local_inputs[name] = path.read_bytes()
    if not mother.is_file():
        raise FileNotFoundError(f'Required local mother image missing: {mother}')
    mother_data = mother.read_bytes()
    if digest(mother_data) != MOTHER_SHA256:
        raise ValueError('Mother image identity differs from the tested input')
    asset_zip = asset_zip.resolve(strict=True)
    data = asset_zip.read_bytes()
    if digest(data) != ZIP_SHA256:
        raise ValueError('Source ZIP identity differs from the tested asset')
    with zipfile.ZipFile(io.BytesIO(data)) as outer:
        validated_members(outer)
        try:
            nested_data = outer.read('source/m1a2-sepv2.zip')
        except KeyError as error:
            raise ValueError('Source ZIP is missing source/m1a2-sepv2.zip') from error
    with zipfile.ZipFile(io.BytesIO(nested_data)) as inner:
        extracted = [(name, inner.read(item)) for name, item in validated_members(inner)]
    # All known input failures above leave the destination untouched. Reserve
    # the root exclusively before writing so an existing workspace is never reused.
    workspace.mkdir(parents=True, exist_ok=False)
    run = workspace / 'tmp' / EXPERIMENT
    run.mkdir(parents=True)
    for name, content in local_inputs.items():
        (run / name).write_bytes(content)
    for name, content in extracted:
        target = run / 'asset/source' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    mother_target = workspace / 'tmp/hei-comfy-depth-ip-study-20261215/inputs' / mother.name
    mother_target.parent.mkdir(parents=True)
    mother_target.write_bytes(mother_data)
    record = {'source_archive': str(asset_zip), 'source_sha256': ZIP_SHA256,
              'workspace': str(workspace), 'experiment': EXPERIMENT,
              'prepared_only': True, 'render_executed': False,
              'source_script_sha256': {name: digest(content) for name, content in local_inputs.items()}}
    (workspace / 'replay-preparation.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    return workspace, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asset-zip', type=Path, required=True)
    parser.add_argument('--workspace', type=Path, required=True)
    args = parser.parse_args()
    try:
        workspace, run = prepare(args.asset_zip, REPO / args.workspace)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(f'Preparation failed: {error}', file=sys.stderr)
        return 1
    print('PREPARED_ONLY; no render or service started')
    print(f'Working directory: {workspace}')
    print(f'Experiment scripts: {run}')
    print('Use the manual sample/render/audit/build steps in tools/art/README.md.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
