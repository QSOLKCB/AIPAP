from fractions import Fraction as F
from itertools import product
import unittest

from research.musical_ii.symbolic import contour, repeats, signature


class ScoreTests(unittest.TestCase):
    def test_all_pitch_pairs(self):
        words = list(product((2, 3, 4, 6), repeat=3))
        for x, y in product(words, repeat=2):
            uniform = all(x[i]*y[j] == y[i]*x[j] for i, j in product(range(3), repeat=2))
            a = signature(zip([0, 1, 3], x))
            b = signature(zip([-3, -1, 3], y))
            self.assertEqual(a == b, uniform)
            self.assertEqual(a[0][1] * a[1][1], F(x[2], x[0]))

    def test_contour_is_lossy_and_octave_is_local_or_global(self):
        key = signature([(0, 2), (1, 3), (2, 5)])
        self.assertEqual(key, signature([(1, 4), (2, 6), (3, 10)]))
        for last in (6, 10, 15):
            other = signature([(0, 2), (1, 3), (2, last)])
            self.assertEqual(contour(key), contour(other))
            self.assertNotEqual(key, other)
        self.assertNotEqual(key, signature([(0, 2), (1, 3), (3, 5)]))

    def test_motif_positions_and_perturbations(self):
        notes = [(0, 4), (1, 6), (3, 5), (6, 8), (8, 12), (12, 10)]
        self.assertEqual(repeats(notes, 3), [[0, 3]])
        for alt in (notes[:-1], notes[:4] + [(7, 7)] + notes[4:], notes[:-1] + [(12, 11)]):
            self.assertNotEqual(signature(notes), signature(alt))
            self.assertNotIn([0, 3], repeats(alt, 3))

    def test_invalid(self):
        for bad in ([], [(0, 1)], [(0, 1), (0, 2)], [(0, 1), (1, 0)]):
            with self.assertRaises(ValueError):
                signature(bad)
        for bad in (True, 1.0, '1'):
            with self.assertRaises(TypeError):
                signature([(0, bad), (1, 2)])
