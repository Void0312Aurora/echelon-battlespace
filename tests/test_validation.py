"""Change routing, Git comparison and validation outcome contracts."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.maintenance import validate


class ValidationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def project(self):
        path = self.root / "game/project.godot"
        path.parent.mkdir(exist_ok=True)
        path.write_text("", encoding="utf-8")

    def states(self, paths):
        return {lane: row[0] for lane, row in validate.select(paths, self.root).items()}

    def test_docs_only_does_not_require_source_or_engine(self):
        self.project()
        self.assertEqual(self.states(["README.md", "docs/architecture/overview.md"]),
                         {"documents": "required", "source": "not-applicable",
                          "engine": "not-applicable", "visual_assets": "not-applicable"})

    def test_source_changes_without_project_and_engine_inputs(self):
        self.assertEqual(self.states(["tools/art/prepare_replay.py"]),
                         {"documents": "required", "source": "required",
                          "engine": "not-applicable", "visual_assets": "not-applicable"})
        initial = self.states([".github/workflows/quality.yml"])
        self.assertEqual(initial["source"], "required")
        self.assertEqual(initial["engine"], "pending")
        self.project()
        self.assertEqual(self.states([".github/workflows/quality.yml"])["engine"], "required")

    def test_engine_build_and_visual_fixtures_route_separately(self):
        self.project()
        self.assertEqual(self.states(["game/project.godot", "game/export_presets.cfg"]),
                         {"documents": "required", "source": "not-applicable",
                          "engine": "required", "visual_assets": "not-applicable"})
        fixture = self.states(["game/fixtures/room/surface.png"])
        self.assertEqual(fixture["engine"], "required")
        self.assertEqual(fixture["visual_assets"], "pending")

    def test_deleted_engine_project_does_not_silently_skip(self):
        result = self.states(["game/project.godot"])
        self.assertEqual(result["engine"], "required")
        outcome = validate.execute(validate.select(["game/project.godot"], self.root),
                                   "engine", self.root)
        self.assertEqual(outcome["engine"]["status"], "failed")

    def test_full_check_and_no_changes_are_distinct(self):
        self.assertEqual(self.states(None)["source"], "required")
        self.assertEqual(self.states(None)["engine"], "pending")
        self.assertTrue(all(state == "not-applicable" for state in self.states([]).values()))

    def test_change_routing_uses_merge_base_and_detects_rename(self):
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()

        git("init", "-q")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.invalid")
        (self.root / "old path.md").write_text("# before", encoding="utf-8")
        git("add", ".")
        git("commit", "-qm", "before")
        before = git("rev-parse", "HEAD")
        git("mv", "old path.md", "new path.md")
        git("commit", "-qm", "rename")
        self.assertEqual(set(validate.changed_paths(before, self.root)),
                         {"old path.md", "new path.md"})

    def test_required_command_failures_are_not_passed(self):
        plan = validate.select(["README.md"], self.root)
        with patch.object(validate, "run", side_effect=ValueError("failed fixture command")):
            self.assertEqual(validate.execute(plan, "all", self.root)["documents"]["status"],
                             "failed")
        self.assertEqual(validate.execute(plan, "engine", self.root)["documents"]["status"],
                         "pending")

    def test_headless_requires_exact_version_marker_and_no_runtime_error(self):
        self.project()
        pin = ("4.8-stable", "4.8.stable.official.6b1d9928d", {}, set())
        cases = [
            (["4.7.stable.official.aaaaaaaaa\n"], "version output"),
            ([pin[1], "ERROR: import failure", ""], "reported an engine"),
            ([pin[1], "import OK", "app started without marker"], "startup marker"),
            ([pin[1], "import OK", "SCRIPT ERROR: broken\n" + validate.MARKER], "reported an engine"),
        ]
        with patch.object(validate, "engine_pin", return_value=pin), patch.object(validate, "host_target", return_value="linux-x86_64"):
            for outputs, error in cases:
                with self.subTest(error=error), patch.object(validate, "run", side_effect=outputs):
                    with self.assertRaisesRegex(ValueError, error):
                        validate.check_engine(self.root, executable="godot")
            with patch.object(validate, "run", side_effect=[pin[1], "import OK", validate.MARKER]):
                validate.check_engine(self.root, executable="godot")

    def test_ansi_styled_runtime_error_cannot_mask_startup_failure(self):
        self.project()
        pin = ("4.8-stable", "4.8.stable.official.6b1d9928d", {}, set())
        output = "\x1b[1m\x1b[91mSCRIPT ERROR:\x1b[0m broken\n" + validate.MARKER
        with patch.object(validate, "engine_pin", return_value=pin), patch.object(validate, "host_target", return_value="linux-x86_64"):
            with patch.object(validate, "run", side_effect=[pin[1], "import OK", output]):
                with self.assertRaisesRegex(ValueError, "reported an engine"):
                    validate.check_engine(self.root, executable="godot")

    def test_pin_rejects_unsafe_or_mismatched_binary(self):
        self.project()
        path = self.root / "game/toolchain.json"
        pin = {
            "godot_version": "4.8.stable.official.6b1d9928d", "release": "4.8-stable",
            "binaries": {"linux-x86_64": {
                "asset": "Godot_v4.8-stable_linux.x86_64.zip", "sha256": "0" * 64,
                "executable": "Godot_v4.8-stable_linux.x86_64"
            }}
        }
        path.write_text(json.dumps(pin), encoding="utf-8")
        self.assertEqual(validate.engine_pin(self.root, "linux-x86_64")[0], "4.8-stable")
        pin["binaries"]["linux-x86_64"]["executable"] = "../escaped"
        path.write_text(json.dumps(pin), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "binary pin"):
            validate.engine_pin(self.root, "linux-x86_64")


if __name__ == "__main__":
    unittest.main()
