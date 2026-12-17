"""Verify selected local art results against their own frozen manifests."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import zipfile

REPO = Path(__file__).resolve().parents[2]


def load(path):
    if not path.is_file():
        raise FileNotFoundError(f'Required local evidence missing: {path}')
    return json.loads(path.read_text(encoding='utf-8-sig'))


def evidence_path(root, raw):
    if not isinstance(raw, str) or not raw:
        raise ValueError('Manifest file paths must be nonempty relative strings')
    raw = raw.replace('\\', '/')
    relative = PurePosixPath(raw)
    if relative.is_absolute() or '..' in relative.parts or ':' in raw:
        raise ValueError(f'Manifest path escapes its experiment: {raw}')
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()) or path == root.resolve():
        raise ValueError(f'Manifest path escapes its experiment: {raw}')
    return path


def check_file(path, expected_hash, expected_bytes=None):
    if not path.is_file():
        raise FileNotFoundError(f'Required local evidence missing: {path}')
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
        raise ValueError(f'Evidence hash mismatch: {path}')
    if expected_bytes is not None and path.stat().st_size != expected_bytes:
        raise ValueError(f'Evidence byte count mismatch: {path}')


def community_records(root):
    views = load(root / 'view-records.json')
    if not isinstance(views, list) or len(views) != 14:
        raise ValueError('Community manifest must contain fourteen views')
    names, paths, hashes = set(), set(), set()
    for view in views:
        name = view['name']
        path = evidence_path(root, view['path'])
        if name in names or path in paths:
            raise ValueError('Duplicate community view name or file path')
        names.add(name)
        paths.add(path)
        check_file(path, view['sha256'])
        hashes.update([view['mesh_pose_hash_before'], view['mesh_pose_hash_after']])
        camera = view['camera']
        if camera['type'] != 'ORTHO' or camera['perspective_K'] is not None:
            raise ValueError('Community view camera differs from recorded orthographic contract')
    if len(hashes) != 1:
        raise ValueError('Community views do not share one mesh/pose identity')
    scene = load(root / 'final-scene-audit.json')
    if (scene['identical_geometry_to_native_fbx'] is not True
            or scene['mesh_pose_sha256'] != next(iter(hashes))
            or scene['camera_projection_check_points'] != 56
            or not 0 <= scene['camera_projection_check_max_error_px'] < 0.005):
        raise ValueError('Saved scene audit differs from the recorded view contract')
    return views, paths


def comfy_records(root):
    sources = load(root / 'analysis/sources.json')['samples']
    manifest = load(root / 'output-manifest.json')
    outputs = manifest['images']
    if len(sources) != 12 or manifest['output_count'] != 12 or len(outputs) != 12:
        raise ValueError('Comfy manifests must describe twelve output cells')
    source_paths, sample_names = {}, set()
    expected_samples = {f'{mode}{az:03d}-{slot}' for mode in 'ABC' for az in (45, 315) for slot in (1, 2)}
    for row in sources:
        path = evidence_path(root, row['source'])
        if path in source_paths or row['sample'] in sample_names:
            raise ValueError('Duplicate Comfy source sample or file path')
        source_paths[path] = row
        sample_names.add(row['sample'])
    if sample_names != expected_samples:
        raise ValueError('Comfy source cells differ from the recorded experiment')
    output_paths, keys, cells = set(), set(), set()
    for row in outputs:
        path = evidence_path(root, row['path'])
        cell = (row['mode'], row['angle'], row['seed'])
        if path in output_paths or row['key'] in keys or cell in cells:
            raise ValueError('Duplicate Comfy output cell, key, or file path')
        output_paths.add(path)
        keys.add(row['key'])
        cells.add(cell)
        source = source_paths.get(path)
        if source is None or source['source_sha256'] != row['sha256'] or source['seed'] != row['seed']:
            raise ValueError(f'Comfy source/output manifest disagreement: {row["path"]}')
        modes = {'A': 'A_depth', 'B': 'B_depth_ip', 'C': 'C_ip'}
        sample = source['sample']
        expected_cell = (modes[sample[0]], int(sample[1:4]), 20261214 + int(sample[-1]))
        if cell != expected_cell:
            raise ValueError(f'Comfy output condition differs from source sample: {sample}')
        check_file(path, row['sha256'], row['bytes'])
    if output_paths != set(source_paths):
        raise ValueError('Comfy source/output paths differ')
    return len(outputs)


def verify(*, repo_root=REPO):
    community = repo_root / 'artifacts/community-tank-render-20261215'
    comfy = repo_root / 'artifacts/hei-comfy-depth-ip-study-20261215'
    # Missing local inputs fail before optional image dependencies are imported.
    views, paths = community_records(community)
    comfy_count = comfy_records(comfy)
    final_zip = community / 'community-tank-render-results.zip'
    package = load(community / 'package-verification.json')
    check_file(final_zip, package['sha256'], package['bytes'])
    with zipfile.ZipFile(final_zip) as archive:
        if archive.testzip() is not None:
            raise ValueError('Community delivery ZIP failed CRC verification')
        entries = [n for n in archive.namelist() if n.startswith('renders/') and not n.endswith('/')]
        if set(entries) != {p.relative_to(community.resolve()).as_posix() for p in paths} or len(entries) != 14:
            raise ValueError('Community delivery ZIP view names differ from the manifest')
        if any(Path(n).suffix.lower() in ('.fbx', '.blend', '.bmp') for n in archive.namelist()):
            raise ValueError('Community delivery ZIP unexpectedly includes source geometry/textures')
    try:
        from PIL import Image
    except ModuleNotFoundError as error:
        if error.name != 'PIL':
            raise
        raise ValueError('Image verification requires the existing Pillow dependency') from error
    for path in paths:
        with Image.open(path) as image:
            if image.size != (768, 768) or image.mode != 'RGBA':
                raise ValueError(f'Community image size/mode mismatch: {path}')
            box = image.getchannel('A').getbbox()
            if not box or min(box[:2]) <= 0 or max(box[2:]) >= 768:
                raise ValueError(f'Community foreground is empty or clipped: {path}')
    return {'status': 'passed', 'community_original_views_verified': len(views),
            'comfy_original_outputs_verified': comfy_count, 'community_zip_matches_recorded_hash': True,
            'validation_scope': 'Selected experiment manifests, bytes and image bounds; not fresh scene execution or production QA',
            'new_generation_or_remote_execution': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        if args.output:
            output = args.output.resolve()
            scratch = (REPO / 'tmp').resolve()
            if not output.is_relative_to(scratch) or output == scratch:
                raise ValueError('Receipt path must be inside repository tmp/')
            if output.exists():
                raise FileExistsError('Choose a fresh receipt path')
        result = verify()
        if args.output:
            output.parent.mkdir(parents=True, exist_ok=True)
            with output.open('x', encoding='utf-8') as stream:
                stream.write(json.dumps(result, indent=2) + '\n')
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as error:
        print(f'Verification failed: {error}', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
