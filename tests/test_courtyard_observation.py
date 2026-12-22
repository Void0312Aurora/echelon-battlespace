"""Source-only receipt checks; these do not substitute for rendered observation."""
# SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from assets.source.reference_room.build_surface_pattern import chunk
from tools.maintenance import observe_courtyard as observation

PIN = "4.8.stable.official.6b1d9928d"
SOURCE = {"source_commit": "a" * 40, "source_tree": "b" * 40}


class CourtyardObservationTests(unittest.TestCase):
    def fixture(self, output):
        frames = {}
        for i, (name, (phase, color)) in enumerate(observation.CAPTURES.items()):
            rows = (b"\x00" + bytes([i + 1, 50, 200]) * 16 + b"\x00\x00\x00" * 16) * 32
            png = (b"\x89PNG\r\n\x1a\n"
                   + chunk(b"IHDR", struct.pack(">IIBBBBB", 32, 32, 8, 2, 0, 0, 0))
                   + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
            (output / (name + ".png")).write_bytes(png)
            frames[name] = {"phase": phase, "albedo": color, "rotation": [phase / 10, 0.2, 0.3],
                            "width": 32, "height": 32}
        metadata = {"scene": observation.SCENE, "renderer": "gl_compatibility", "display_backend": "X11",
                    "adapter": "synthetic", "os": "Linux", "version": "4.8-stable (official)",
                    "engine_hash": "6b1d9928d" + "0" * 31, "overlay_hidden": True,
                    "animation_clip": "sway", "frames": frames}
        return "\n".join(observation.MARKERS), metadata

    def verify(self, output, log, metadata):
        (output / "observation.json").write_text(json.dumps(metadata), encoding="utf-8")
        return observation.verify_observation(output, log, SOURCE, PIN)

    def test_valid_receipt_records_source_and_four_frames(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            log, data = self.fixture(output)
            result = self.verify(output, log, data)
            self.assertEqual(result["source_commit"], SOURCE["source_commit"])
            self.assertEqual(result["source_tree"], SOURCE["source_tree"])
            self.assertEqual(len(result["frame_sha256"]), 4)
            self.assertEqual(result["observation"]["adapter"], "synthetic")

    def test_unwitnessed_headless_and_wrong_engine_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            log, data = self.fixture(output)
            for field, value in (("display_backend", "Headless"), ("engine_hash", "0" * 40),
                                 ("adapter", ""), ("overlay_hidden", False)):
                with self.subTest(field=field), self.assertRaisesRegex(ValueError, "configuration"):
                    self.verify(output, log, {**data, field: value})
            with self.assertRaisesRegex(ValueError, "Missing courtyard"):
                self.verify(output, "", data)
            with self.assertRaisesRegex(ValueError, "engine or script error"):
                self.verify(output, log + "\nSCRIPT ERROR: failed", data)

    def test_wrong_material_phase_pose_dimensions_or_duplicate_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            log, data = self.fixture(output)
            frame = data["frames"]["appearance-teal"]
            for field, bad in (("albedo", observation.WOOD), ("phase", 1),
                               ("rotation", [1, 2, 3]), ("width", 64)):
                prior = frame[field]
                frame[field] = bad
                with self.subTest(field=field), self.assertRaises(ValueError):
                    self.verify(output, log, data)
                frame[field] = prior
            data["frames"]["animation-negative"]["rotation"] = data["frames"]["animation-positive"]["rotation"]
            with self.assertRaisesRegex(ValueError, "poses"):
                self.verify(output, log, data)
            log, data = self.fixture(output)
            (output / "animation-negative.png").write_bytes((output / "animation-positive.png").read_bytes())
            with self.assertRaisesRegex(ValueError, "identical frames"):
                self.verify(output, log, data)


if __name__ == "__main__":
    unittest.main()
