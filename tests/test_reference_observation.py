"""Source-only checks for the bounded observation receipt, not graphical acceptance."""
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from assets.source.reference_room.build_surface_pattern import chunk
from tools.maintenance import observe_reference_room as observation, validate

PIN = "4.8.stable.official.6b1d9928d"


class ObservationTests(unittest.TestCase):
    def test_summary_uses_all_samples_and_nearest_rank(self):
        self.assertEqual(observation.series(list(range(1, 121)), 120, True),
                         {"min": 1, "median": 60.5, "p95_nearest_rank": 114, "max": 120})
        for invalid in ([], [1] * 119, [0] * 120, [float("nan")] * 120, [True] * 120):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                observation.series(invalid, 120, True)

    def fixture(self, output):
        log = "\n".join((*observation.MARKERS, *(m for _, m in validate.REFERENCE_SLICES)))
        data = {"scene": "material_slice", "warmup_frames": 60, "sample_frames": 120,
                "max_fps": 0, "renderer": "gl_compatibility", "display_backend": "X11",
                "adapter": "synthetic", "frame_interval_ms": [1.0] * 120,
                "engine_process_ms": [0.5] * 120, "width": 32, "height": 32,
                "cpu": "synthetic", "logical_cpu_count": 4, "os": "Linux",
                "version": "4.8-stable (official)", "engine_hash": "6b1d9928d" + "0" * 31,
                "vsync_mode": 1, "static_memory_bytes": 10, "draw_calls": 4,
                "rendered_primitives": 10, "reported_video_memory_bytes": 0}
        for i, name in enumerate(observation.CAPTURES):
            rows = (b"\x00" + bytes([i + 1, 50, 200]) * 32) * 32
            png = (b"\x89PNG\r\n\x1a\n"
                   + chunk(b"IHDR", struct.pack(">IIBBBBB", 32, 32, 8, 2, 0, 0, 0))
                   + chunk(b"IDAT", zlib.compress(rows))
                   + chunk(b"IEND", b""))
            (output / (name + ".png")).write_bytes(png)
        return log, data

    def test_valid_bounded_receipt_and_required_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            log, data = self.fixture(output)
            (output / "baseline.json").write_text(json.dumps(data))
            result = observation.verify_observation(output, log, "test", PIN)
            self.assertEqual(result["frame_interval_ms"]["median"], 1.0)
            self.assertEqual(len(result["frame_sha256"]), 6)
            for field in ("cpu", "os", "vsync_mode", "static_memory_bytes",
                          "draw_calls", "engine_hash", "reported_video_memory_bytes"):
                with self.subTest(field=field), self.assertRaisesRegex(ValueError, "hardware"):
                    (output / "baseline.json").write_text(json.dumps({k:v for k,v in data.items() if k != field}))
                    observation.verify_observation(output, log, "test", PIN)

    def test_missing_or_invalid_observation_witness_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "Missing graphical"):
                observation.verify_observation(Path(temp), "", "test", PIN)

    def test_headless_and_identical_frame_receipts_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            log, data = self.fixture(output)
            (output / "baseline.json").write_text(json.dumps({**data, "display_backend": "Headless"}))
            with self.assertRaisesRegex(ValueError, "Unexpected baseline"):
                observation.verify_observation(output, log, "test", PIN)
            (output / "baseline.json").write_text(json.dumps(data))
            for first, second in (("import", "material"), ("animation-positive", "animation-negative"),
                                  ("inspection-lamp", "inspection-sphere")):
                path = output / (second + ".png")
                contents = path.read_bytes()
                path.write_bytes((output / (first + ".png")).read_bytes())
                with self.subTest(pair=(first,second)), self.assertRaisesRegex(ValueError, "identical frames"):
                    observation.verify_observation(output, log, "test", PIN)
                path.write_bytes(contents)


if __name__ == "__main__":
    unittest.main()
