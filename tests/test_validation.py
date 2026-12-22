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

    def test_engine_and_fixture_route_when_shared_project_inputs_change(self):
        self.project()
        self.assertEqual(self.states(["game/project.godot", "game/export_presets.cfg"]),
                         {"documents": "required", "source": "not-applicable",
                          "engine": "required", "visual_assets": "required"})
        fixture = self.states(["game/fixtures/room/surface.png"])
        self.assertEqual(fixture["engine"], "required")
        self.assertEqual(fixture["visual_assets"], "required")
        self.assertEqual(self.states(["game/scenes/foundation_room.gd"])["visual_assets"], "required")
        self.assertEqual(self.states(["game/toolchain.json"])["visual_assets"], "required")

    def test_reference_texture_source_and_output_route_to_source_tests(self):
        self.project()
        for path in ("assets/source/reference_room/build_surface_pattern.py",
                     "game/fixtures/reference_room/surface_pattern.png"):
            with self.subTest(path=path):
                self.assertEqual(self.states([path]),
                                 {"documents": "required", "source": "required",
                                  "engine": "required", "visual_assets": "required"})
        self.assertEqual(self.states(["game/fixtures/reference_room/lamp.glb"])["source"],
                         "not-applicable")

    def test_deleted_engine_project_does_not_silently_skip(self):
        result = self.states(["game/project.godot"])
        self.assertEqual(result["engine"], "required")
        outcome = validate.execute(validate.select(["game/project.godot"], self.root),
                                   "engine", self.root)
        self.assertEqual(outcome["engine"]["status"], "failed")

    def test_reference_fixture_routes_and_fails_closed(self):
        self.project()
        fixture = self.root / validate.REFERENCE_SCENE
        fixture.parent.mkdir(parents=True)
        fixture.write_text("", encoding="utf-8")
        paths = [validate.REFERENCE_SCENE]
        plan = validate.select(paths, self.root)
        self.assertEqual(plan["visual_assets"][0], "required")
        with patch.object(validate, "check_engine", return_value=("passed", "fixture marker")):
            outcome = validate.execute(plan, "engine", self.root)
        self.assertEqual(outcome["visual_assets"]["status"], "passed")
        with patch.object(validate, "run", return_value="links OK"):
            self.assertEqual(validate.execute(plan, "source", self.root)["visual_assets"]["status"], "pending")
        with patch.object(validate, "check_engine", return_value=("failed", "fixture error")):
            self.assertEqual(validate.execute(plan, "engine", self.root)["visual_assets"]["status"], "failed")
        fixture.unlink()
        self.assertEqual(validate.select(paths, self.root)["visual_assets"][0], "required")
        self.assertEqual(validate.select(None, self.root)["visual_assets"][0], "required")

    def test_each_reference_slice_requires_its_own_marker(self):
        self.project()
        for scene, _ in validate.REFERENCE_SLICES:
            fixture = self.root / scene
            fixture.parent.mkdir(parents=True, exist_ok=True)
            fixture.write_text("", encoding="utf-8")
        pin = ("4.8-stable", "4.8.stable.official.6b1d9928d", {}, set())
        markers = [marker for _, marker in validate.REFERENCE_SLICES]
        prefix = [pin[1], "import OK", validate.MARKER]
        with patch.object(validate, "engine_pin", return_value=pin), patch.object(validate, "host_target", return_value="linux-x86_64"):
            with patch.object(validate, "run", side_effect=prefix + markers) as runner:
                self.assertEqual(validate.check_engine(self.root, executable="godot", reference=True)[0], "passed")
                self.assertEqual(runner.call_count, 3 + len(markers))
            for i, marker in enumerate(markers):
                for bad_output in (validate.MARKER, "ERROR: fixture broken\n" + marker,
                                   "SHADER ERROR: fixture broken\n" + marker):
                    with self.subTest(slice=i, output=bad_output), patch.object(validate, "run", side_effect=prefix + markers[:i] + [bad_output]):
                        self.assertEqual(validate.check_engine(self.root, executable="godot", reference=True)[0], "failed")
            (self.root / validate.REFERENCE_SLICES[-1][0]).unlink()
            with patch.object(validate, "run", side_effect=prefix + markers[:-1]):
                self.assertEqual(validate.check_engine(self.root, executable="godot", reference=True)[0], "failed")

    def test_full_check_and_no_changes_are_distinct(self):
        self.assertEqual(self.states(None)["source"], "required")
        self.assertEqual(self.states(None)["engine"], "required")
        self.assertEqual(self.states(None)["visual_assets"], "required")
        self.assertEqual(validate.execute(validate.select(None, self.root), "engine", self.root)["engine"]["status"], "failed")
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
