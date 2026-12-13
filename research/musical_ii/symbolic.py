"""Exact event signatures for paired, strictly ordered rational scores."""
from fractions import Fraction
from itertools import pairwise


def exact(x):
    if type(x) not in (int, Fraction):
        raise TypeError("plain integer or Fraction required")
    return Fraction(x)


def signature(events):
    """Consecutive normalized gaps and directed frequency ratios."""
    rows = [(exact(t), exact(f)) for t, f in events]
    if len(rows) < 2 or any(f <= 0 for _, f in rows):
        raise ValueError("need at least two events with positive pitch")
    if any(t >= u for (t, _), (u, _) in pairwise(rows)):
        raise ValueError("unordered or coincident times")
    span = rows[-1][0] - rows[0][0]
    return tuple(((u - t) / span, g / f) for (t, f), (u, g) in pairwise(rows))


def contour(key):
    return tuple((ratio > 1) - (ratio < 1) for _, ratio in key)


def repeats(events, width):
    """All repeated exact contiguous words, including overlaps, by start index."""
    if type(width) is not int or not 2 <= width <= len(events):
        raise ValueError("invalid motif width")
    signature(events)
    groups = {}
    for i in range(len(events) - width + 1):
        groups.setdefault(signature(events[i:i + width]), []).append(i)
    return [indices for indices in groups.values() if len(indices) > 1]
