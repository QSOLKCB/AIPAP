"""Check the public research tables without a decoder, private audio or SciPy."""
import hashlib
import json
import math
import unittest
from pathlib import Path

from research.musical_invariants.replay import CASES, HERE, compare


class MusicStudyTests(unittest.TestCase):
    def setUp(self):
        self.rows = {case: json.loads((HERE / f"{case}.json").read_bytes()) for case in CASES}

    def test_published_evidence_hashes(self):
        for line in (HERE / "SHA256SUMS").read_text().splitlines():
            expected, name = line.split("  ")
            self.assertEqual(hashlib.sha256((HERE / name).read_bytes()).hexdigest(), expected, name)

    def test_identities_and_domains(self):
        ids = set()
        for case, row in self.rows.items():
            self.assertEqual(case, row["case"])
            n = row["source"]["decoded_frames"]
            self.assertEqual(n, {"ngc": 28, "pursuit": 32, "ride": 120}[case] * 48000)
            self.assertEqual(row["source"]["decoded_pcm_sha256"], row["source"]["packet_pcm_sha256"])
            for item in (row["source"], row["song"]):
                for key in ("sha256", "decoded_wav_sha256", "decoded_pcm_sha256",
                            "packet_wav_sha256", "packet_pcm_sha256", "percept_sha256"):
                    self.assertRegex(item[key], r"^[a-f0-9]{64}$")
                ids.add(item["percept_sha256"])
                gram = item["channel_gram"]
                a, b, d = (int(gram[k]) for k in ("left_sum_squares", "right_sum_squares", "dot_product"))
                self.assertLessEqual(d * d, a * b)
                self.assertEqual(a + b - 2 * d, int(gram["difference_sum_squares"]))
            for channel in row["exploratory"]["native_waveform"].values():
                self.assertEqual(channel["windows"], row["song"]["decoded_frames"] - n + 1)
                self.assertTrue(0 <= channel["start_sample"] < channel["windows"])
                self.assertLessEqual(abs(channel["best_signed"]), 1)
        self.assertEqual(len(ids), 6)

    def test_peak_counts_from_frequency_lists(self):
        for row in self.rows.values():
            for key in ("pitch", "upper_pitch"):
                p = row["exploratory"].get(key)
                if p is None:
                    continue
                counts = {}
                for i in range(-12, 13):
                    counts[str(i)] = sum(
                        any(abs(1200 * math.log2(y / x) - 100 * i) <= 20 for y in p["opening_hz"])
                        for x in p["source_hz"]
                    )
                self.assertEqual(counts, p["matches_by_semitone"])
                self.assertEqual(sum(c >= counts["0"] for c in counts.values()) - 1,
                                 p["controls_at_least_as_high"])

    def test_order_sensitivity(self):
        r = self.rows["ride"]["exploratory"]["upper_timing"]
        values = r["scores_lexicographic"]
        self.assertEqual(len(values), 120)
        self.assertEqual(values[0], r["original"])
        self.assertEqual(sum(v >= values[0] for v in values[1:]), r["controls_at_least_as_high"])
        controls = json.loads((HERE / "timing.json").read_bytes())
        self.assertEqual(controls["ride"]["full"]["best_alternative"], max(values[1:]))
        self.assertEqual(controls["ride"]["full"]["controls_at_least_as_high"], 1)
        self.assertEqual(controls["ride"]["trim10"]["controls_at_least_as_high"], 30)

    def test_replay_refuses_drift(self):
        for altered in ({"n": True}, {"n": 1.0}, {"n": 2}, {}, {"n": 1, "extra": 0}):
            with self.assertRaises(ValueError):
                compare({"n": 1}, altered, "fixture")
        for value in (float("nan"), float("inf"), 1.1):
            with self.assertRaises(ValueError):
                compare(1.0, value, "fixture")
