"""Secondary grid search for sustained mixtures, separate from event matching."""
import math
from statistics import median

from .profile import RATE, HANN, PROBE, COEFFICIENTS, BINS, power

NAME = "musical-ii-low-band-grid-1"
SCALES = ((3, 4), (6, 7), (1, 1), (7, 6), (4, 3))
HOP = RATE//40
STEP = RATE//8
BAND = tuple(i for i, hz in enumerate(BINS) if 80 <= hz <= 400)


def track(pcm):
    out = []
    for i in range(0, len(pcm)-PROBE+1, HOP):
        frame = [x*h for x, h in zip(pcm[i:i+PROBE], HANN)]
        level = math.sqrt(sum(x*x for x in frame)/PROBE)
        peak = max(BAND, key=lambda k: power(frame, COEFFICIENTS[k]))
        out.append((BINS[peak], level))
    return out


def cells(frames, start, scale):
    """Sample the nearest frame centres at 1/4, 1/2, 3/4 of each grid cell."""
    a, b = scale
    pitches, levels = [], []
    for i in range(16):
        indices = [round(((start-PROBE//2)*16*b + (4*i+j)*RATE*a)/(16*b*HOP))
                   for j in (1, 2, 3)]
        if indices[0] < 0 or indices[-1] >= len(frames):
            raise ValueError("incomplete low-band probe")
        hz, amp = zip(*(frames[k] for k in indices))
        pitches.append(1200 * math.log2(median(hz) / 100))
        levels.append(median(amp))
    if min(levels) < 50 or max(pitches)-min(pitches) < 100:
        return None
    total = sum(levels)
    return pitches, [x/total for x in levels]


def fit(a, b):
    if a is None or b is None:
        return None
    delta = [y-x for x, y in zip(a[0], b[0])]
    shift = median(delta)
    if abs(shift) > 1200:
        return None
    mae = sum(abs(x-shift) for x in delta)/len(delta)
    tv = sum(abs(x-y) for x, y in zip(a[1], b[1]))/2
    return dict(score=round(1/(1+mae/100+tv/0.5), 9), shift_cents=round(shift, 3),
                mae_cents=round(mae, 3), level_tv=round(tv, 6))


def scan(sources, song, offset):
    """Retain winners per scale, eligibility counts and the entire score grid."""
    out = {k: [] for k in sources}
    for scale in SCALES:
        starts = range(offset, offset + 18*RATE + 1, STEP)
        probes = [cells(song, t, scale) for t in starts]
        for k, src in sources.items():
            fits = [fit(src, p) for p in probes]
            available = [i for i, f in enumerate(fits) if f is not None]
            best = None
            if available:
                i = max(available, key=lambda j: fits[j]["score"])
                best = dict(start_sample=starts[i], **fits[i])
            out[k].append(dict(scale=scale, best=best, eligible=len(available),
                               grid=[f["score"] if f else None for f in fits]))
    return out


def dense_block(sources, songs, offsets):
    left = {k: track(v[:5*RATE]) for k, v in sources.items()}
    right = {k: track(v[:24*RATE]) for k, v in songs.items()}
    results = {}
    for offset in offsets:
        fixed = {k: cells(v, offset, (1, 1)) for k, v in left.items()}
        results[str(offset)] = {}
        for q, song in right.items():
            grid = scan(fixed, song, offset)
            best = {k: max((v["best"]["score"] for v in values if v["best"]), default=None)
                    for k, values in grid.items()}
            results[str(offset)][q] = dict(scores=best, search=grid)
    return results
