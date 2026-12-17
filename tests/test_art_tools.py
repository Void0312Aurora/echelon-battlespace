"""Bounded tool contracts using small local fixtures, never real ignored evidence."""
import copy
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from tools.art import prepare_replay as replay
from tools.art import verify_artifacts as verifier


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding='utf-8')


def zip_bytes(entries):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as archive:
        for name, content in entries:
            archive.writestr(name, content)
    return stream.getvalue()


class TemporaryRepository(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def copy_cli(self, name):
        path = self.root / 'tools/art' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(replay.__file__).with_name(name), path)
        return path


class PreparationTests(TemporaryRepository):
    def inputs(self):
        archive_root = self.root / 'artifacts' / replay.EXPERIMENT
        archive_root.mkdir(parents=True)
        originals = {}
        for name in replay.REQUIRED_FILES:
            data = (name + '\nfixture').encode()
            (archive_root / name).write_bytes(data)
            originals[name] = data
        mother = self.root / 'artifacts/hei-comfy-depth-ip-study-20261215/inputs/mother-original-untouched.png'
        mother.parent.mkdir(parents=True)
        mother.write_bytes(b'fixture mother bytes; not decoded by preparation')
        asset = self.root / 'source.zip'
        asset.write_bytes(zip_bytes([('source/m1a2-sepv2.zip', zip_bytes([('fixture.fbx', b'mesh'), ('map.bmp', b'texture')]))]))
        return asset, mother, originals

    def test_preparation_preserves_inputs_and_does_not_run_renderer(self):
        asset, mother, originals = self.inputs()
        workspace = self.root / 'tmp/replay'
        with patch.object(replay, 'ZIP_SHA256', sha(asset.read_bytes())), patch.object(replay, 'MOTHER_SHA256', sha(mother.read_bytes())):
            workspace, run = replay.prepare(asset, workspace, repo_root=self.root)
        for name, content in originals.items():
            self.assertEqual((run / name).read_bytes(), content)
        self.assertEqual((run / 'asset/source/fixture.fbx').read_bytes(), b'mesh')
        result = json.loads((workspace / 'replay-preparation.json').read_text())
        self.assertTrue(result['prepared_only'])
        self.assertFalse(result['render_executed'])

    def test_invalid_or_missing_inputs_do_not_create_workspace(self):
        asset, mother, _ = self.inputs()
        workspace = self.root / 'tmp/replay'
        with patch.object(replay, 'MOTHER_SHA256', sha(mother.read_bytes())):
            with self.assertRaisesRegex(ValueError, 'ZIP identity'):
                replay.prepare(asset, workspace, repo_root=self.root)
        self.assertFalse(workspace.exists())
        (self.root / 'artifacts' / replay.EXPERIMENT / 'render_views.py').unlink()
        with self.assertRaisesRegex(FileNotFoundError, 'local experiment input missing'):
            replay.prepare(asset, workspace, repo_root=self.root)
        self.assertFalse(workspace.exists())

    def test_workspace_boundaries_precede_input_access(self):
        for destination in (self.root / 'artifacts/new', self.root / 'tmp'):
            with self.assertRaisesRegex(ValueError, 'inside repository tmp'):
                replay.prepare(self.root / 'missing.zip', destination, repo_root=self.root)
        existing = self.root / 'tmp/existing'
        existing.mkdir(parents=True)
        with self.assertRaises(FileExistsError):
            replay.prepare(self.root / 'missing.zip', existing, repo_root=self.root)
        self.assertEqual(list(existing.iterdir()), [])

    def test_zip_path_validation_and_duplicate_names(self):
        for name in ('../escape.bmp', '/absolute.bmp', 'C:/drive.bmp', '..\\escape.bmp'):
            with self.subTest(name=name), zipfile.ZipFile(io.BytesIO(zip_bytes([(name, b'data')]))) as archive:
                with self.assertRaises(ValueError):
                    replay.validated_members(archive)
        with zipfile.ZipFile(io.BytesIO(zip_bytes([('map.bmp', b'a'), ('MAP.bmp', b'b')]))) as archive:
            with self.assertRaisesRegex(ValueError, 'Duplicate'):
                replay.validated_members(archive)

    def test_optimized_cli_still_rejects_outside_workspace(self):
        cli = self.copy_cli('prepare_replay.py')
        outside = self.root / 'artifacts/forbidden'
        result = subprocess.run([sys.executable, '-B', '-O', str(cli), '--asset-zip', 'missing.zip',
                                 '--workspace', str(outside)], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('inside repository tmp', result.stderr)
        self.assertFalse(outside.exists())


class EvidenceTests(TemporaryRepository):
    def community(self):
        root = self.root / 'artifacts/community-tank-render-20261215'
        rows = []
        for i in range(14):
            path = root / f'renders/{i:02d}.png'
            path.parent.mkdir(parents=True, exist_ok=True)
            # These tests exercise manifest/byte contracts only. Full image
            # integration below uses Pillow-created PNGs, not mock decoding.
            path.write_bytes(f'view {i}'.encode())
            rows.append({'name': f'view-{i}', 'path': f'renders/{i:02d}.png', 'sha256': sha(path.read_bytes()),
                         'mesh_pose_hash_before': 'mesh', 'mesh_pose_hash_after': 'mesh',
                         'camera': {'type': 'ORTHO', 'perspective_K': None}})
        write_json(root / 'view-records.json', rows)
        write_json(root / 'final-scene-audit.json', {'identical_geometry_to_native_fbx': True,
                   'mesh_pose_sha256': 'mesh', 'camera_projection_check_points': 56,
                   'camera_projection_check_max_error_px': 0.0002})
        return root, rows

    def comfy(self):
        root = self.root / 'artifacts/hei-comfy-depth-ip-study-20261215'
        sources, outputs = [], []
        for mode, prefix in [('A_depth', 'A'), ('B_depth_ip', 'B'), ('C_ip', 'C')]:
            for angle in (45, 315):
                for slot, seed in [(1, 20261215), (2, 20261216)]:
                    name = f'output/{mode}/{angle}-{slot}.png'
                    path = root / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(name.encode())
                    sources.append({'sample': f'{prefix}{angle:03d}-{slot}', 'seed': seed,
                                    'source': name, 'source_sha256': sha(path.read_bytes())})
                    outputs.append({'key': f'{mode}-{angle}-{slot}', 'mode': mode, 'angle': angle,
                                    'seed': seed, 'path': name.replace('/', '\\'),
                                    'sha256': sha(path.read_bytes()), 'bytes': path.stat().st_size})
        write_json(root / 'analysis/sources.json', {'samples': sources})
        write_json(root / 'output-manifest.json', {'output_count': 12, 'images': outputs})
        return root, sources, outputs

    def test_missing_evidence_does_not_require_pillow_or_report_success(self):
        with self.assertRaisesRegex(FileNotFoundError, 'local evidence missing'):
            verifier.verify(repo_root=self.root)

    def test_community_contract_and_hash_failure(self):
        root, rows = self.community()
        self.assertEqual(len(verifier.community_records(root)[0]), 14)
        (root / rows[0]['path']).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            verifier.community_records(root)

    def test_community_duplicate_and_escaping_paths_fail(self):
        root, rows = self.community()
        duplicate = copy.deepcopy(rows)
        duplicate[1]['path'] = duplicate[0]['path']
        for case, bad in [('duplicate-name', copy.deepcopy([rows[0]] * 14)),
                          ('duplicate-path', duplicate), ('escape', copy.deepcopy(rows))]:
            if case == 'escape':
                bad[0]['path'] = '../outside.png'
            write_json(root / 'view-records.json', bad)
            with self.assertRaises(ValueError):
                verifier.community_records(root)

    def test_comfy_path_by_path_agreement_and_duplicate_rejection(self):
        root, sources, outputs = self.comfy()
        self.assertEqual(verifier.comfy_records(root), 12)
        write_json(root / 'output-manifest.json', {'output_count': 12, 'images': [outputs[0]] * 12})
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            verifier.comfy_records(root)
        altered = copy.deepcopy(outputs)
        altered[0]['sha256'] = altered[1]['sha256']
        write_json(root / 'output-manifest.json', {'output_count': 12, 'images': altered})
        with self.assertRaisesRegex(ValueError, 'disagreement'):
            verifier.comfy_records(root)
        altered = copy.deepcopy(outputs)
        altered[0]['angle'] = 90
        write_json(root / 'output-manifest.json', {'output_count': 12, 'images': altered})
        with self.assertRaisesRegex(ValueError, 'condition differs'):
            verifier.comfy_records(root)

    def test_optimized_cli_rejects_missing_evidence_and_writes_no_receipt(self):
        cli = self.copy_cli('verify_artifacts.py')
        receipt = self.root / 'tmp/receipt.json'
        result = subprocess.run([sys.executable, '-B', '-O', str(cli), '--output', str(receipt)],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Required local evidence missing', result.stderr)
        self.assertNotIn('"status": "passed"', result.stdout)
        self.assertFalse(receipt.exists())

    def test_full_image_verification_when_pillow_is_available(self):
        try:
            from PIL import Image
        except ModuleNotFoundError:
            self.skipTest('Full PNG integration needs Pillow; other contract tests are stdlib')
        root, rows = self.community()
        self.comfy()
        for row in rows:
            image = Image.new('RGBA', (768, 768), (0, 0, 0, 0))
            image.paste((20, 40, 60, 255), (100, 100, 200, 200))
            image.save(root / row['path'])
            row['sha256'] = sha((root / row['path']).read_bytes())
        write_json(root / 'view-records.json', rows)
        archive = root / 'community-tank-render-results.zip'
        with zipfile.ZipFile(archive, 'w') as stream:
            for row in rows:
                stream.write(root / row['path'], row['path'])
        write_json(root / 'package-verification.json', {'sha256': sha(archive.read_bytes()), 'bytes': archive.stat().st_size})
        result = verifier.verify(repo_root=self.root)
        self.assertEqual(result['community_original_views_verified'], 14)
        self.assertEqual(result['comfy_original_outputs_verified'], 12)


if __name__ == '__main__':
    unittest.main()
