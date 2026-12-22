"""Bounded offline regressions for the manual native qualification inputs."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from tools.maintenance import qualify_desktop as desktop
from tools.maintenance import validate
from assets.source.reference_room.build_surface_pattern import build


class DesktopQualificationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit_source(self):
        self.git("add", ".")
        self.git("-c", "user.name=Native Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "Synthetic source")

    def init_source(self):
        self.git("init", "-q")
        (self.root / "tracked.txt").write_text("source", encoding="utf-8")
        (self.root / ".gitignore").write_text("/tmp/\n", encoding="utf-8")
        self.commit_source()

    def test_source_receipt_requires_clean_committed_checkout(self):
        self.init_source()
        expected = {"source_commit": self.git("rev-parse", "HEAD"),
                    "source_tree": self.git("rev-parse", "HEAD^{tree}")}
        self.assertEqual(desktop.clean_source(self.root), expected)
        (self.root / "tmp").mkdir()
        (self.root / "tmp" / "ignored.txt").touch()
        self.assertEqual(desktop.clean_source(self.root), expected)
        untracked = self.root / "other.txt"
        untracked.touch()
        with self.assertRaisesRegex(ValueError, "clean committed"):
            desktop.clean_source(self.root)
        untracked.unlink()
        tracked = self.root / "tracked.txt"
        tracked.write_text("changed", encoding="utf-8")
        # Dirty sources are rejected before reaching engine acquisition.
        with patch.object(validate, "install_engine") as download:
            with self.assertRaisesRegex(ValueError, "clean committed"):
                desktop.qualify(self.root)
            download.assert_not_called()
        self.git("add", "tracked.txt")
        with self.assertRaisesRegex(ValueError, "clean committed"):
            desktop.clean_source(self.root)
        self.commit_source()
        with self.assertRaisesRegex(ValueError, "commit or tree changed"):
            desktop.require_unchanged_source(self.root, expected)

    def test_native_receipt_binds_clean_commit_and_tree_without_engine_execution(self):
        self.init_source()
        expected = desktop.clean_source(self.root)
        # Mock the engine I/O and provide only synthetic output. This tests
        # receipt provenance, not actual native export or renderer behavior.
        version = "synthetic-version"
        def fake_run(command, cwd, timeout=180):
            if "--version" in command:
                return version
            if "--export-release" in command:
                Path(command[-1]).write_bytes(b"synthetic binary")
            if "--log-file" in command:
                Path(command[-1]).write_text(validate.MARKER, encoding="utf-8")
            return ""

        with patch.object(validate, "host_target", return_value="linux-x86_64"), \
             patch.object(desktop, "template_pin", return_value=("4.8-stable", version, {"sha256": "0" * 64})), \
             patch.object(validate, "install_engine", return_value="synthetic-editor"), \
             patch.object(desktop, "install_templates", return_value="synthetic-templates"), \
             patch.object(validate, "run", side_effect=fake_run), \
             patch("builtins.print"):
            result = desktop.qualify(self.root, archive=Path("synthetic.tpz"))
        for key, value in expected.items():
            self.assertEqual(result[key], value)
        self.assertIs(result["source_dirty"], False)

    def archive(self, target, version="4.8.stable", omit=None):
        archive = self.root / "templates.tpz"
        with zipfile.ZipFile(archive, "w") as bundle:
            bundle.writestr("templates/version.txt", version)
            for member in desktop.TEMPLATES[target]:
                if member != omit:
                    bundle.writestr("templates/" + member, b"synthetic test fixture")
            # Unrelated members are never extracted.
            bundle.writestr("../outside", b"not extracted")
        return archive, desktop.digest_file(archive)

    def test_extract_only_native_members_on_both_hosts(self):
        for target in desktop.TEMPLATES:
            with self.subTest(target=target):
                archive, digest = self.archive(target)
                editor = self.root / target
                destination = desktop.install_templates(archive, digest, "4.8.stable", target, editor)
                self.assertEqual(destination.relative_to(editor).as_posix(),
                                 "editor_data/export_templates/4.8.stable")
                self.assertEqual({x.name for x in destination.iterdir()},
                                 {"version.txt", *desktop.TEMPLATES[target]})
                self.assertFalse((self.root / "outside").exists())
                if target == "linux-x86_64" and os.name != "nt":
                    self.assertTrue((destination / "linux_release.x86_64").stat().st_mode & 0o111)

    def test_corruption_wrong_version_and_missing_debug_are_rejected(self):
        target = "linux-x86_64"
        archive, digest = self.archive(target)
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            desktop.install_templates(archive, "0" * 64, "4.8.stable", target, self.root)
        archive, digest = self.archive(target, version="4.7.stable")
        with self.assertRaisesRegex(ValueError, "version differs"):
            desktop.install_templates(archive, digest, "4.8.stable", target, self.root)
        archive, digest = self.archive(target, omit="linux_debug.x86_64")
        with self.assertRaisesRegex(ValueError, "missing or duplicated"):
            desktop.install_templates(archive, digest, "4.8.stable", target, self.root)

    def test_reference_texture_matches_editable_source(self):
        # Compare decoded scanline bytes, not the specific zlib compression
        # stream (which is not a portable content identity across zlib builds).
        import struct
        import zlib

        def content(png):
            offset = 8
            self.assertEqual(png[:offset], b"\x89PNG\r\n\x1a\n")
            header = None
            compressed = bytearray()
            while offset < len(png):
                length = struct.unpack_from(">I", png, offset)[0]
                kind = png[offset+4:offset+8]
                data = png[offset+8:offset+8+length]
                if kind == b"IHDR":
                    header = data
                elif kind == b"IDAT":
                    compressed.extend(data)
                offset += 12 + length
            return header, zlib.decompress(compressed)

        tracked = validate.ROOT / "game/fixtures/reference_room/surface_pattern.png"
        self.assertEqual(content(tracked.read_bytes()), content(build()))

    def test_ansi_errors_are_not_success(self):
        with self.assertRaises(ValueError):
            desktop.no_engine_errors("\x1b[91mERROR:\x1b[0m Broken")
        desktop.no_engine_errors(validate.MARKER)

    def test_graphical_receipt_requires_display_marker_and_actual_png_dimensions(self):
        image = self.root / "frame.png"
        image.write_bytes(build())
        metadata = {"display_backend": "X11", "renderer": "gl_compatibility",
                    "adapter": "synthetic test only", "width": 32, "height": 32}
        def log(data):
            return "\n".join([validate.MARKER, json.dumps(data), desktop.GRAPHICS_MARKER])
        self.assertEqual(desktop.verify_graphical_receipt(log(metadata), image, [validate.MARKER]), metadata)
        for changes, pattern in [
            ({"display_backend": "headless"}, "non-headless"),
            ({"renderer": "wrong"}, "renderer"),
            ({"width": 96}, "dimensions"),
        ]:
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, pattern):
                desktop.verify_graphical_receipt(log({**metadata, **changes}), image, [validate.MARKER])
        with self.assertRaisesRegex(ValueError, "Missing graphical launch witness"):
            desktop.verify_graphical_receipt(validate.MARKER, image, [validate.MARKER])
        for prefix in ("ERROR: shader error", "SHADER ERROR: shader error"):
            with self.subTest(prefix=prefix), self.assertRaisesRegex(ValueError, "engine or script error"):
                desktop.verify_graphical_receipt(prefix + "\n" + log(metadata), image, [validate.MARKER])
        image.write_bytes(b"not a PNG")
        with self.assertRaisesRegex(ValueError, "PNG frame"):
            desktop.verify_graphical_receipt(log(metadata), image, [validate.MARKER])

    def test_graphical_png_structure_rejects_truncation_and_crc_damage(self):
        png = build()
        self.assertEqual(desktop.png_frame_dimensions(png), (32, 32))
        # A plausible header/trailer without an IDAT used to pass.
        for damaged in (png[:33] + png[-12:],
                        png[:45] + png[-12:],
                        png[:42] + bytes([png[42] ^ 1]) + png[43:],
                        png + b"trailing"):
            with self.subTest(damaged=damaged), self.assertRaisesRegex(ValueError, "PNG frame"):
                desktop.png_frame_dimensions(damaged)

    def test_editor_zip_digest_and_members(self):
        archive = self.root / "editor.zip"
        target = "windows-x86_64"
        stem = "Godot_v4.8-stable"
        files = {stem + "_win64.exe", stem + "_win64_console.exe"}
        executable = stem + "_win64_console.exe"
        for unexpected in (False, True):
            with zipfile.ZipFile(archive, "w") as bundle:
                for member in files:
                    bundle.writestr(member, b"synthetic executable")
                if unexpected:
                    bundle.writestr("unexpected.txt", b"unexpected")
            data = archive.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            pin = {"asset": archive.name, "sha256": digest, "executable": executable}
            destination = self.root / ("bad" if unexpected else "good")
            destination.mkdir()
            with patch.object(validate, "engine_pin", return_value=("4.8-stable", "version", pin, files)), \
                 patch.object(validate.urllib.request, "urlopen", side_effect=lambda *a, **k: archive.open("rb")):
                if unexpected:
                    with self.assertRaisesRegex(ValueError, "members differ"):
                        validate.install_engine(self.root, target, destination)
                else:
                    self.assertEqual(Path(validate.install_engine(self.root, target, destination)).name, executable)
            pin["sha256"] = "0" * 64
            with patch.object(validate, "engine_pin", return_value=("4.8-stable", "version", pin, files)), \
                 patch.object(validate.urllib.request, "urlopen", side_effect=lambda *a, **k: archive.open("rb")):
                with self.assertRaisesRegex(ValueError, "digest mismatch"):
                    validate.install_engine(self.root, target, destination)


if __name__ == "__main__":
    unittest.main()
