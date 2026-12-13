import io
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

from research.musical_ii import dense, fixtures, lab, profile
from research.musical_ii.metrics import decision
from research.musical_ii.records import HERE, digest, encode, load, write

RECEIPTS = HERE / "receipts"


class ObservationTests(unittest.TestCase):
    def test_direct_dft_and_pearson(self):
        x = [1, -5, 3, 7, 4, -1]
        omega = math.tau * 230 / profile.RATE
        expected = abs(sum(v * complex(math.cos(i*omega), math.sin(i*omega))
                           for i, v in enumerate(x)))**2
        self.assertAlmostEqual(profile.power(x, 2*math.cos(omega)), expected)
        self.assertEqual(profile.waveform(x, [10-3*t for t in x]), 1)
        self.assertIsNone(profile.waveform(x, [7]*len(x)))
        self.assertIsNone(profile.cosine((0,), (0,)))
        self.assertEqual(profile.attacks([0]*32000), ())

    def test_separated_thresholds_and_scale_boundaries(self):
        a = [(0, 100), (10, 150), (20, 100), (30, 200)]
        self.assertEqual(profile.joint(a, [(3*t//2+200, 2*f) for t, f in a]), 1)
        self.assertIsNone(profile.joint(a, [(2*t, f) for t, f in a]))
        self.assertIsNone(profile.joint(a, [(t, 3*f) for t, f in a]))
        self.assertIsNone(profile.joint(a, a[:-1]))
        self.assertIsNone(profile.joint(a[:3], a[:3]))
        self.assertLess(profile.joint(a, [(0, 100), (10, 155), *a[2:]]), 0.5)

    def test_sustained_grid_controls(self):
        def cell_pitch(seq):
            pcm = [fixtures.triangle(i, hz) for hz in seq for i in range(2000)]
            return dense.cells(dense.track(pcm), 0, (1, 1))

        x = [100, 150, 200, 150] * 4
        a = cell_pitch(x)
        b = cell_pitch([v*3//2 for v in x])
        self.assertGreater(dense.fit(a, b)["score"], 0.95)
        self.assertLess(dense.fit(a, cell_pitch(x[::-1]))["score"], 0.5)
        self.assertIsNone(cell_pitch([100]*16))
        self.assertIsNone(dense.fit(None, b))
        with self.assertRaises(ValueError):
            dense.cells([], 0, (1, 1))

    def test_no_implicit_channel_or_rate_conversion(self):
        for params in ((2, 2, 8000), (1, 1, 8000), (1, 2, 48000)):
            data = io.BytesIO()
            with wave.open(data, "wb") as w:
                w.setparams((*params, 0, "NONE", "not compressed"))
                w.writeframes(bytes(100))
            with self.assertRaises(ValueError):
                profile.read_wav(data.getvalue())

    def test_truth_precedes_wav_and_counterexamples_survive(self):
        ground = fixtures.truth()
        receipt = load(RECEIPTS/"synthetic.json")
        self.assertEqual(encode(ground), (RECEIPTS/"truth.json").read_bytes())
        self.assertEqual(digest(encode(ground)), receipt["truth_sha256"])
        self.assertEqual(len(ground["cases"]), 72)
        rows = {}
        for spec, observed in zip(ground["cases"], receipt["trials"], strict=True):
            self.assertEqual(spec["case"], observed["case"])
            self.assertEqual(spec["relationships"], observed["relationships"])
            self.assertEqual(digest(fixtures.render(spec)), observed["wav_sha256"])
            rows[spec["case"]] = observed
        self.assertEqual(len(rows), 72)
        self.assertFalse(rows["A/tiny_drift"]["relationships"]["A"]["time"])
        self.assertTrue(rows["A/swap_motifs"]["relationships"]["A"]["pitch"])
        self.assertFalse(rows["B/swap_motifs"]["relationships"]["B"]["pitch"])
        for k, v in lab.report(receipt["trials"]).items():
            self.assertEqual(receipt[k], v)
        self.assertEqual(receipt["all_pairs"]["joint"]["negative_hit"], 4)
        self.assertEqual(receipt["all_pairs"]["joint"]["positive_missing"], 4)

    def test_acoustic_replay_selected_variants(self):
        samples = {}
        for spec in fixtures.designs():
            if spec["source"] == "A":
                pcm = profile.read_wav(fixtures.render(spec))
                samples[spec["variant"]] = profile.attacks(pcm)
        for k in ("copy", "combined", "noise", "leading_silence", "gain"):
            self.assertEqual(profile.joint(samples["copy"], samples[k]), 1)
        for k in ("third_harmonic", "octave", "local", "unrelated"):
            self.assertLess(profile.joint(samples["copy"], samples[k]), 0.5)
        for k in ("missing", "duplicate", "buried"):
            self.assertIsNone(profile.joint(samples["copy"], samples[k]))

    def test_identity_isolation_and_exclusive_paths(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/"receipt"
            write(p, b"old")
            with self.assertRaises(FileExistsError):
                write(p, b"replacement")
            self.assertEqual(p.read_bytes(), b"old")
            with self.assertRaises(FileExistsError):
                lab.run(Path(folder))
            # The child emits a checksum-shaped diagnostic. Only the file is evidence.
            program = ("import sys; from pathlib import Path; "
                       "from research.musical_ii.records import encode,write; "
                       "print('0'*64,sys.argv[1],file=sys.stderr); "
                       "write(Path(sys.argv[1]),encode({'case':'A/copy'}))")
            for name in ("one", "another"):
                path = Path(folder)/name
                result = subprocess.run([sys.executable, "-c", program, str(path)],
                                        capture_output=True, check=True)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"0"*64, result.stderr)
                self.assertEqual(path.read_bytes(), b'{"case":"A/copy"}\n')

    def test_ties_missing_and_margin(self):
        def check(x, y):
            return decision({"a": x, "b": y}, "a", "joint")
        self.assertEqual(check(0.7, 0.65)["outcome"], "correct")
        self.assertEqual(check(0.7, 0.650000001)["outcome"], "ambiguous")
        self.assertEqual(check(1, 1)["rank"], 2)
        self.assertEqual(check(None, 0.5)["false_hits"], 1)
        self.assertEqual(check(None, None)["outcome"], "abstain")
        self.assertEqual(check(0.3, 0.4)["outcome"], "abstain")
