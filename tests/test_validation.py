"""Change routing, Git comparison and validation outcome contracts."""
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import subprocess
import sys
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

    def viewer(self):
        for source in (validate.VIEWER_SCENE, validate.VIEWER_CHECK):
            path = self.root / source
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")

    def states(self, paths):
        return {lane: row[0] for lane, row in validate.select(paths).items()}

    def test_docs_only_does_not_require_source_or_engine(self):
        self.assertEqual(self.states(["README.md", "docs/architecture/overview.md",
                                      "game/fixtures/reference_room/README.md",
                                      ".github/pull_request_template.md"]),
                         {"documents": "required", "source": "not-applicable",
                          "engine": "not-applicable", "visual_assets": "not-applicable"})

    def test_known_offline_source_changes_do_not_require_engine(self):
        self.assertEqual(self.states(["tools/art/prepare_replay.py"]),
                         {"documents": "required", "source": "required",
                          "engine": "not-applicable", "visual_assets": "not-applicable"})
        self.assertEqual(self.states([".github/workflows/desktop-qualification.yml",
                                      "tools/maintenance/observe_reference_room.py"]),
                         {"documents": "required", "source": "required",
                          "engine": "not-applicable", "visual_assets": "not-applicable"})

    def test_known_optional_resource_metadata_and_wrapper_are_not_engine_inputs(self):
        paths = [
            "game/fixtures/reference_room/lamp.presentation-resource.json",
            "game/fixtures/reference_room/surface_pattern.presentation-resource.json",
            "tools/art/verify_reference_room_resource.py",
            "tests/test_reference_room_resource_tool.py",
        ]
        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(self.states([path]),
                                 {"documents": "required", "source": "required",
                                  "engine": "not-applicable", "visual_assets": "not-applicable"})
        self.assertEqual(self.states(paths + ["game/fixtures/reference_room/lamp.glb"]),
                         {lane: "required" for lane in validate.LANES})

    def test_unknown_paths_and_quality_changes_are_conservative(self):
        for path in ("scripts/new_tool.py", "tools/art/new_tool.py", "game/new_tool.py",
                     "game/fixtures/new.presentation-resource.json", "game/data/new.json",
                     "game/new_runtime_input.md", "tests/test_new_consumer.py",
                     ".github/workflows/new.yml", ".github/workflows/quality.yml",
                     "tools/maintenance/validate.py", "tests/test_validation.py"):
            with self.subTest(path=path):
                self.assertEqual(self.states([path]), {lane: "required" for lane in validate.LANES})
        # After M0, a workflow-only engine requirement is not an unavailable
        # project exception: absent required inputs fail like other engine changes.
        outcome = validate.execute(validate.select([".github/workflows/quality.yml"]),
                                   "engine", self.root)
        self.assertEqual(outcome["engine"]["status"], "failed")

    def test_engine_and_fixture_route_when_shared_project_inputs_change(self):
        self.assertEqual(self.states(["game/project.godot", "game/export_presets.cfg"]),
                         {"documents": "required", "source": "not-applicable",
                          "engine": "required", "visual_assets": "required"})
        fixture = self.states(["game/fixtures/room/surface.png"])
        self.assertEqual(fixture["engine"], "required")
        self.assertEqual(fixture["visual_assets"], "required")
        self.assertEqual(self.states(["game/scenes/foundation_room.gd"])["visual_assets"], "required")
        self.assertEqual(self.states(["game/toolchain.json"])["visual_assets"], "required")

    def test_reference_texture_source_and_output_route_to_source_tests(self):
        for path in ("assets/source/reference_room/build_surface_pattern.py",
                     "assets/source/reference_room/build_lamp.py",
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
        outcome = validate.execute(validate.select(["game/project.godot"]),
                                   "engine", self.root)
        self.assertEqual(outcome["engine"]["status"], "failed")

    def test_reference_fixture_routes_and_fails_closed(self):
        self.project()
        fixture = self.root / validate.REFERENCE_SCENE
        fixture.parent.mkdir(parents=True)
        fixture.write_text("", encoding="utf-8")
        paths = [validate.REFERENCE_SCENE]
        plan = validate.select(paths)
        self.assertEqual(plan["visual_assets"][0], "required")
        with patch.object(validate, "check_engine", return_value=("passed", "fixture marker")):
            outcome = validate.execute(plan, "engine", self.root)
        self.assertEqual(outcome["visual_assets"]["status"], "passed")
        with patch.object(validate, "run", return_value="links OK"):
            self.assertEqual(validate.execute(plan, "source", self.root)["visual_assets"]["status"], "pending")
        with patch.object(validate, "check_engine", return_value=("failed", "fixture error")):
            self.assertEqual(validate.execute(plan, "engine", self.root)["visual_assets"]["status"], "failed")
        fixture.unlink()
        self.assertEqual(validate.select(paths)["visual_assets"][0], "required")
        self.assertEqual(validate.select(None)["visual_assets"][0], "required")

    def test_each_reference_slice_requires_its_own_marker(self):
        self.project()
        self.viewer()
        for scene, _ in validate.REFERENCE_SLICES:
            fixture = self.root / scene
            fixture.parent.mkdir(parents=True, exist_ok=True)
            fixture.write_text("", encoding="utf-8")
        pin = ("4.8-stable", "4.8.stable.official.6b1d9928d", {}, set())
        markers = [marker for _, marker in validate.REFERENCE_SLICES]
        prefix = [pin[1], "import OK", validate.MARKER, "\n".join(validate.VIEWER_MARKERS)]
        with patch.object(validate, "engine_pin", return_value=pin), patch.object(validate, "host_target", return_value="linux-x86_64"):
            with patch.object(validate, "run", side_effect=prefix + markers) as runner:
                self.assertEqual(validate.check_engine(self.root, executable="godot", reference=True)[0], "passed")
                self.assertEqual(runner.call_count, 4 + len(markers))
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
        self.assertEqual(validate.execute(validate.select(None), "engine", self.root)["engine"]["status"], "failed")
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
        plan = validate.select(["README.md"])
        with patch.object(validate, "run", side_effect=ValueError("failed fixture command")):
            self.assertEqual(validate.execute(plan, "all", self.root)["documents"]["status"],
                             "failed")
        self.assertEqual(validate.execute(plan, "engine", self.root)["documents"]["status"],
                         "pending")

    def test_headless_requires_exact_version_marker_and_no_runtime_error(self):
        self.project()
        self.viewer()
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
            with patch.object(validate, "run", side_effect=[
                    pin[1], "import OK", validate.MARKER, "\n".join(validate.VIEWER_MARKERS)]):
                validate.check_engine(self.root, executable="godot")

    def test_viewer_inputs_route_to_engine(self):
        for path in (validate.VIEWER_SCENE, validate.VIEWER_CHECK, "game/scenes/showcase_courtyard.gd"):
            with self.subTest(path=path):
                self.assertEqual(self.states([path]),
                                 {"documents": "required", "source": "not-applicable",
                                  "engine": "required", "visual_assets": "required"})

    def test_viewer_check_requires_scene_script_and_both_clean_markers(self):
        self.project()
        self.viewer()
        pin = ("4.8-stable", "4.8.stable.official.6b1d9928d", {}, set())
        prefix = [pin[1], "import OK", validate.MARKER]
        witness = "\n".join(validate.VIEWER_MARKERS)
        with patch.object(validate, "engine_pin", return_value=pin), patch.object(validate, "host_target", return_value="linux-x86_64"):
            with patch.object(validate, "run", side_effect=prefix + [witness]) as runner:
                validate.check_engine(self.root, executable="godot")
                self.assertEqual(runner.call_args.args[0][-2:],
                                 ["--script", "res://" + validate.VIEWER_CHECK.removeprefix("game/")])
            for bad_output in (validate.MARKER, *validate.VIEWER_MARKERS,
                               "SCRIPT ERROR: viewer broken\n" + witness,
                               "\x1b[31mERROR:\x1b[0m viewer broken\n" + witness):
                with self.subTest(output=bad_output), patch.object(validate, "run", side_effect=prefix + [bad_output]):
                    with self.assertRaisesRegex(ValueError, "viewer"):
                        validate.check_engine(self.root, executable="godot")
            for path in (validate.VIEWER_SCENE, validate.VIEWER_CHECK):
                (self.root / path).unlink()
                with patch.object(validate, "run", side_effect=prefix):
                    with self.assertRaisesRegex(ValueError, "Required local viewer input"):
                        validate.check_engine(self.root, executable="godot")
                self.viewer()

    def test_ansi_styled_runtime_error_cannot_mask_startup_failure(self):
        self.project()
        pin = ("4.8-stable", "4.8.stable.official.6b1d9928d", {}, set())
        output = "\x1b[1m\x1b[91mSCRIPT ERROR:\x1b[0m broken\n" + validate.MARKER
        with patch.object(validate, "engine_pin", return_value=pin), patch.object(validate, "host_target", return_value="linux-x86_64"):
            with patch.object(validate, "run", side_effect=[pin[1], "import OK", output]):
                with self.assertRaisesRegex(ValueError, "reported an engine"):
                    validate.check_engine(self.root, executable="godot")

    def test_ci_gate_requires_exact_results_for_both_platforms(self):
        self.assertIn("succeeded", validate.ci_gate("success", "required", "success", "success"))
        self.assertIn("skipped, not passed",
                      validate.ci_gate("success", "not-applicable", "skipped", "skipped"))
        results = ("success", "failure", "cancelled", "skipped", "")
        for scope, expected in (("required", "success"), ("not-applicable", "skipped")):
            for linux in results:
                for windows in results:
                    if linux == windows == expected:
                        continue
                    with self.subTest(scope=scope, linux=linux, windows=windows):
                        with self.assertRaises(ValueError):
                            validate.ci_gate("success", scope, linux, windows)

    def test_ci_gate_rejects_unsuccessful_source_or_unknown_scope(self):
        for result in ("failure", "cancelled", "skipped", ""):
            with self.subTest(result=result), self.assertRaises(ValueError):
                validate.ci_gate(result, "not-applicable", "skipped", "skipped")
        for scope in ("pending", "true", "false", "", "unexpected"):
            with self.subTest(scope=scope), self.assertRaises(ValueError):
                validate.ci_gate("success", scope, "skipped", "skipped")

    def test_ci_gate_cli_exit_and_scope_output(self):
        for scope, linux, windows, expected in (
            ("required", "success", "success", 0),
            ("not-applicable", "skipped", "skipped", 0),
            ("required", "success", "skipped", 1),
            ("not-applicable", "skipped", "cancelled", 1),
        ):
            with self.subTest(scope=scope, linux=linux, windows=windows):
                argv = ["validate.py", "--ci-gate", "success", scope, linux, windows]
                with patch.object(sys, "argv", argv), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    self.assertEqual(validate.main(), expected)
        for paths, scope in ((["README.md"], "not-applicable"), (["game/project.godot"], "required")):
            with self.subTest(paths=paths):
                output = self.root / "github-output"
                output.unlink(missing_ok=True)
                argv = ["validate.py", "--base", "HEAD", "--plan-only", "--github-output", str(output)]
                with patch.object(sys, "argv", argv), patch.object(validate, "changed_paths", return_value=paths), redirect_stdout(io.StringIO()):
                    self.assertEqual(validate.main(), 0)
                self.assertEqual(output.read_text(encoding="utf-8"), "engine=" + scope + "\n")

    def test_timeout_preserves_partial_command_diagnostics(self):
        for output in (b"partial output", "partial output\n"):
            error = subprocess.TimeoutExpired(["fixture"], 1, output=output)
            stdout = io.StringIO()
            with self.subTest(output=output), patch.object(validate.subprocess, "run", side_effect=error), redirect_stdout(stdout):
                with self.assertRaises(subprocess.TimeoutExpired):
                    validate.run(["fixture"], self.root, timeout=1)
            self.assertIn("partial output\n", stdout.getvalue())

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
