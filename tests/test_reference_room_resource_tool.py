"""Test only the product wrapper, with a stand-in local EF CLI."""

import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "tools" / "art" / "verify_reference_room_resource.py"
FIXTURE = REPO / "game" / "fixtures" / "reference_room"


class ReferenceRoomResourceToolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        self.ef_root = self.work / "local EF checkout"
        content = self.ef_root / "python" / "content"
        content.mkdir(parents=True)
        (content.parent / "__init__.py").touch()
        (content / "__init__.py").touch()
        self.module = content / "presentation_resource.py"

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.ef_root, check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit_stand_in(self):
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=Stand-in Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "Synthetic verifier")

    def fresh_receipt(self):
        scratch = REPO / "tmp"
        scratch.mkdir(exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(directory.cleanup)
        return Path(directory.name) / "receipt.json"

    def run_tool(self, *args):
        # Deliberately run from outside the product and EF checkout.
        return subprocess.run(
            [sys.executable, str(TOOL), *map(str, args)],
            cwd=self.work,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_explicit_local_checkout_and_independent_selection(self):
        self.module.write_text(
            "import json, os, sys\n"
            "print(json.dumps({'args': sys.argv[1:], 'cwd': os.getcwd(),"
            " 'executable': sys.executable}))\n",
            encoding="utf-8",
        )
        completed = self.run_tool("--ef-root", self.ef_root.name)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(completed.stderr, "")
        invocation = json.loads(completed.stdout)
        self.assertEqual(Path(invocation["cwd"]).resolve(), self.ef_root.resolve())
        self.assertEqual(Path(invocation["executable"]).resolve(), Path(sys.executable).resolve())
        self.assertEqual(
            invocation["args"],
            [
                "verify", "--manifest", str(FIXTURE / "lamp.presentation-resource.json"),
                "--asset", str(FIXTURE / "lamp.glb"),
                "--namespace", "battlespace.reference_room",
                "--local-id", "lamp",
                "--version", "1",
                "--owner-ref", "battlespace.assets.reference_room",
                "--media-type", "model/gltf-binary",
                "--format-version", "2.0",
            ],
        )
        explicit = self.run_tool("--ef-root", self.ef_root.name, "--resource", "lamp")
        self.assertEqual(explicit.returncode, 0, explicit.stderr)
        self.assertEqual(json.loads(explicit.stdout), invocation)

    def test_surface_pattern_uses_independent_fixed_selection(self):
        self.module.write_text(
            "import json, os, sys\n"
            "print(json.dumps({'args': sys.argv[1:], 'cwd': os.getcwd(),"
            " 'executable': sys.executable}))\n",
            encoding="utf-8",
        )
        completed = self.run_tool("--ef-root", self.ef_root, "--resource", "surface-pattern")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(completed.stderr, "")
        invocation = json.loads(completed.stdout)
        self.assertEqual(Path(invocation["cwd"]).resolve(), self.ef_root.resolve())
        self.assertEqual(Path(invocation["executable"]).resolve(), Path(sys.executable).resolve())
        self.assertEqual(
            invocation["args"],
            [
                "verify", "--manifest", str(FIXTURE / "surface_pattern.presentation-resource.json"),
                "--asset", str(FIXTURE / "surface_pattern.png"),
                "--namespace", "battlespace.reference_room",
                "--local-id", "surface-pattern",
                "--version", "1",
                "--owner-ref", "battlespace.assets.reference_room",
                "--media-type", "image/png",
                "--format-version", "png-rgb8.v1",
            ],
        )

    def test_verifier_failure_is_forwarded(self):
        self.module.write_text(
            "import sys\n"
            "print('stand-in verification rejected', file=sys.stderr)\n"
            "sys.exit(17)\n",
            encoding="utf-8",
        )
        for resource_args in ((), ("--resource", "surface-pattern")):
            with self.subTest(resource_args=resource_args):
                completed = self.run_tool("--ef-root", self.ef_root, *resource_args)
                self.assertEqual(completed.returncode, 17)
                self.assertEqual(completed.stdout, "")
                self.assertEqual(completed.stderr.strip(), "stand-in verification rejected")

    def test_receipt_records_actual_checkout_and_fixed_resource_bytes(self):
        # This deliberately exercises a synthetic CLI, not the real EF verifier.
        self.module.write_text("print('stand-in only')\n", encoding="utf-8")
        self.commit_stand_in()
        candidates = (("lamp", "lamp.glb", "lamp.presentation-resource.json"),
                      ("surface-pattern", "surface_pattern.png", "surface_pattern.presentation-resource.json"))
        for resource, asset, manifest in candidates:
            with self.subTest(resource=resource):
                path = self.fresh_receipt()
                completed = self.run_tool("--ef-root", self.ef_root, "--resource", resource,
                                          "--receipt", path)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertEqual(completed.stdout.strip(), "stand-in only")
                self.assertEqual(completed.stderr, "")
                receipt = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(receipt["python_version"], platform.python_version())
                self.assertEqual(receipt["resource"]["local_id"], resource)
                self.assertEqual(receipt["resource"]["exact_version"], "1")
                self.assertEqual(receipt["before"]["ef_checkout"],
                                 {"commit": self.git("rev-parse", "HEAD"),
                                  "tree": self.git("rev-parse", "HEAD^{tree}"), "dirty": False})
                self.assertTrue(receipt["recorded_snapshots_match"])
                self.assertTrue(receipt["ef_git_clean_before_and_after"])
                self.assertEqual(receipt["before"], receipt["after"])
                for field, filename in (("asset", asset), ("descriptor", manifest)):
                    actual = FIXTURE / filename
                    self.assertEqual(receipt["before"][field],
                                     {"path": actual.relative_to(REPO).as_posix(),
                                      "size_bytes": actual.stat().st_size,
                                      "sha256": hashlib.sha256(actual.read_bytes()).hexdigest()})
                self.assertEqual(receipt["verification_exit"], 0)
                self.assertEqual(receipt["verification_stdout"].strip(), "stand-in only")
                self.assertEqual(receipt["verification_stderr"], "")
                self.assertIsNone(receipt["execution_error"])
                self.assertIsNone(receipt["evidence_error"])

    def test_receipt_retains_dirty_and_failed_verifier_evidence(self):
        self.module.write_text("print('stand-in baseline')\n", encoding="utf-8")
        self.commit_stand_in()
        self.module.write_text("import sys\nprint('stand-in failed', file=sys.stderr)\nsys.exit(17)\n",
                               encoding="utf-8")
        path = self.fresh_receipt()
        completed = self.run_tool("--ef-root", self.ef_root, "--receipt", path)
        self.assertEqual(completed.returncode, 17)
        self.assertEqual(completed.stderr.strip(), "stand-in failed")
        receipt = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(receipt["before"]["ef_checkout"]["dirty"])
        self.assertTrue(receipt["after"]["ef_checkout"]["dirty"])
        self.assertFalse(receipt["ef_git_clean_before_and_after"])
        self.assertEqual(receipt["verification_exit"], 17)
        self.assertEqual(receipt["verification_stderr"].strip(), "stand-in failed")

    def test_receipt_detects_changed_checkout_even_if_verifier_exits_zero(self):
        self.module.write_text("from pathlib import Path\nPath('new-input.txt').touch()\nprint('stand-in only')\n",
                               encoding="utf-8")
        self.commit_stand_in()
        path = self.fresh_receipt()
        completed = self.run_tool("--ef-root", self.ef_root, "--receipt", path)
        self.assertNotEqual(completed.returncode, 0)
        self.assertIn("identity changed", completed.stderr)
        receipt = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(receipt["verification_exit"], 0)
        self.assertFalse(receipt["recorded_snapshots_match"])
        self.assertFalse(receipt["before"]["ef_checkout"]["dirty"])
        self.assertTrue(receipt["after"]["ef_checkout"]["dirty"])
        self.assertFalse(receipt["ef_git_clean_before_and_after"])

    def test_evidence_requires_git_root_and_fresh_local_path(self):
        self.module.write_text("print('must not run')\n", encoding="utf-8")
        path = self.fresh_receipt()
        # Legacy calls are covered above; recording version evidence requires Git.
        completed = self.run_tool("--ef-root", self.ef_root, "--receipt", path)
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(completed.stdout, "")
        self.assertIn("Git checkout", completed.stderr)
        self.assertFalse(path.exists())
        self.commit_stand_in()
        path.write_text("do not overwrite", encoding="utf-8")
        for output in (path, self.work / "outside.json"):
            with self.subTest(output=output):
                completed = self.run_tool("--ef-root", self.ef_root, "--receipt", output)
                self.assertNotEqual(completed.returncode, 0)
                self.assertEqual(completed.stdout, "")
        self.assertEqual(path.read_text(encoding="utf-8"), "do not overwrite")
        self.assertFalse((self.work / "outside.json").exists())

    def test_invalid_or_incomplete_local_checkout(self):
        file_path = self.work / "not-a-directory"
        file_path.touch()
        for path in (self.work / "missing", file_path, self.ef_root):
            with self.subTest(path=path):
                completed = self.run_tool("--ef-root", path)
                self.assertNotEqual(completed.returncode, 0)
                self.assertEqual(completed.stdout, "")
                self.assertIn("--ef-root", completed.stderr)

    def test_explicit_checkout_required_and_asset_override_rejected(self):
        self.module.write_text("raise SystemExit('unexpected invocation')\n", encoding="utf-8")
        for args in (
            (),
            ("--ef-root", self.ef_root, "--asset", self.work / "different.glb"),
            ("--ef-root", self.ef_root, "--resource", self.work / "surface_pattern.png"),
            ("--ef-root", self.ef_root, "--resource", "unmaintained-texture"),
        ):
            with self.subTest(args=args):
                completed = self.run_tool(*args)
                self.assertEqual(completed.returncode, 2)
                self.assertEqual(completed.stdout, "")
                self.assertNotIn("unexpected invocation", completed.stderr)


if __name__ == "__main__":
    unittest.main()
