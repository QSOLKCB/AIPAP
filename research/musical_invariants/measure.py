"""Optional exploratory measurements on admitted stereo arrays, outside AIPAP L1."""
from itertools import permutations

import numpy as np
from scipy import signal

FS = 48000


def correlations(source, song):
    """Pearson r for every complete overlap, without rescaling time."""
    x = source.astype(float)
    x -= x.mean()
    y = song.astype(float)
    n = len(x)

    def rolling_sum(v):
        total = np.cumsum(np.r_[0., v])
        return total[n:] - total[:-n]

    energy = rolling_sum(y * y) - rolling_sum(y) ** 2 / n
    if not x.any() or np.any(energy <= 0):
        raise ValueError("undefined correlation for constant input")
    dots = signal.oaconvolve(y, x[::-1], mode="valid")
    return dots / np.sqrt(np.sum(x * x) * energy)


def waveform(x, y):
    result = {}
    for c, name in enumerate(("left", "right")):
        r = correlations(x[:, c], y[:, c])
        k = int(np.argmax(abs(r)))
        result[name] = dict(at_zero=float(r[0]), best_signed=float(r[k]),
                            start_sample=k, windows=len(r))
    return result


def peaks(a, low=20, high=2000):
    mono = a.mean(axis=1)
    amp = abs(np.fft.rfft(mono * np.hanning(len(mono))))
    indices = signal.find_peaks(amp)[0]
    indices = indices[(indices >= low * len(a) / FS) & (indices <= high * len(a) / FS)]
    selected = []
    for k in indices[np.argsort(-amp[indices])]:
        f = float(k * FS / len(a))
        if all(abs(1200 * np.log2(f / b)) > 40 for b in selected):
            selected.append(f)
        if len(selected) == 16:
            return np.array(selected)
    raise ValueError("insufficient peaks")


def pitch_check(x, y, low=20, high=2000):
    a, b = peaks(x, low, high), peaks(y[:len(x)], low, high)
    cents = 1200 * np.log2(b[:, None] / a)
    counts = {str(i): int((abs(cents - 100 * i) <= 20).any(axis=0).sum())
              for i in range(-12, 13)}
    return dict(source_hz=a.tolist(), opening_hz=b.tolist(), matches_by_semitone=counts,
                controls_at_least_as_high=sum(v >= counts["0"] for k, v in counts.items() if k != "0"))


def flux(a, upper=False):
    """Positive log-magnitude differences in 20 ms windows, sampled every 2 ms."""
    mono = a.mean(axis=1) / 32768
    parts = []
    window = np.hanning(960)
    previous = None
    for i in range(0, len(mono) - 959, 8 * FS):
        batch = mono[i:i + 8 * FS + 960 - 96]
        frames = np.lib.stride_tricks.sliding_window_view(batch, 960)[::96]
        amps = abs(np.fft.rfft(frames * window))
        if upper:
            amps = amps[:, 40:111]  # 2–5.5 kHz inclusive
        values = np.log1p(1000 * amps / 480)
        if previous is not None:
            values = np.vstack((previous, values))
        parts.append(np.maximum(0, np.diff(values, axis=0)).mean(axis=1))
        previous = values[-1]
    return np.concatenate(parts)


def cycles(a):
    x = flux(a)
    x -= x.mean()
    ac = signal.correlate(x, x)[len(x) - 1:]
    ac /= ac[0]
    p = signal.find_peaks(ac, distance=8)[0]
    p = p[(p > 30) & (p < 4000)]
    return [[float(k / 500), float(ac[k])] for k in p[np.argsort(-ac[p])[:12]]]


def contour(a, start, step):
    out = []
    for i in range(16):
        t = start + i * step
        w = a[round(t * FS):round((t + step) * FS)].mean(axis=1)
        amp = abs(np.fft.rfft(w * np.hanning(len(w)), n=FS * 2))
        out.append(float((np.argmax(amp[160:311]) + 160) / 2))
    groups = np.median(np.reshape(out, (4, 4)), axis=1)
    return dict(start_s=start, step_s=step, hz=out, medians_hz=groups.tolist())


def block_check(x, y):
    """Compare the original order with all 119 other orders of five equal blocks."""
    chunks = np.asarray(x[:len(x) // 5 * 5]).reshape(5, -1)
    scores = []
    for order in permutations(range(5)):
        r = correlations(chunks[list(order)].ravel(), y)
        scores.append(float(r.max()))
    return dict(original=scores[0], controls_at_least_as_high=sum(s >= scores[0] for s in scores[1:]),
                scores_lexicographic=scores, samples_per_block=chunks.shape[1])


def measurements(case, x, y):
    result = dict(native_waveform=waveform(x, y), pitch=pitch_check(x, y))
    if case == "pursuit":
        result["source_periods_s_r"] = cycles(x)
        result["song_periods_s_r"] = cycles(y)
        result["source_phrase"] = contour(x, 0, 0.25)
        result["song_phrases"] = [contour(y, 7.34 + i * 16 * (3 / 14), 3 / 14) for i in range(4)]
    if case == "ride":
        result["song_periods_s_r"] = cycles(y)
        result["upper_timing"] = block_check(flux(x, True), flux(y, True))
        result["upper_pitch"] = pitch_check(x, y, 2000, 5500)
        result["drone_hz"] = peaks(x[:6 * FS])[:8].tolist()
    return result


def timing_controls(source, songs):
    x = flux(source, True)
    result = {}
    for case, song in songs.items():
        y = flux(song, True)
        result[case] = {}
        for name, segment in (("full", x), ("trim10", x[5000:-5000])):
            r = block_check(segment, y)
            scores = r.pop("scores_lexicographic")
            r["best_alternative"] = max(scores[1:])
            result[case][name] = r
    return result
