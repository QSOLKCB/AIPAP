"""Optional numerical checks with synthetic waveforms only."""
import unittest

import numpy as np

from .measure import block_check, correlations, flux, FS


class MeasurementTests(unittest.TestCase):
    def test_correlation_against_direct_pearson(self):
        x = np.array([1, 5, 2, 4, 7])
        y = np.r_[4, 1, 3, 12 - 3 * x, 2, 4]
        expected = [np.corrcoef(x, y[i:i + len(x)])[0, 1] for i in range(len(y) - len(x) + 1)]
        actual = correlations(x, y)
        np.testing.assert_allclose(actual, expected, atol=1e-12)
        self.assertAlmostEqual(actual[3], -1)
        with self.assertRaises(ValueError):
            correlations(x, np.zeros(20))

    def test_temporal_order_positive_control(self):
        x = np.random.default_rng(19).normal(size=100)
        result = block_check(x, np.r_[1, 2, x, 4, 7])
        self.assertAlmostEqual(result["original"], 1)
        self.assertEqual(result["controls_at_least_as_high"], 0)

    def test_chunk_boundary_and_upper_band(self):
        x = np.zeros((8 * FS + 1920, 2), dtype=np.int16)
        x[8 * FS] = 2000
        frames = np.lib.stride_tricks.sliding_window_view(x.mean(axis=1) / 32768, 960)[::96]
        amps = np.abs(np.fft.rfft(frames * np.hanning(960)))[:, 40:111]
        reference = np.maximum(0, np.diff(np.log1p(1000 * amps / 480), axis=0)).mean(axis=1)
        np.testing.assert_allclose(flux(x, True), reference)


if __name__ == "__main__":
    unittest.main()
