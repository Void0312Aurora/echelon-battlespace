"""Test only the product wrapper, with a stand-in local EF CLI."""

import json
from pathlib import Path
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
