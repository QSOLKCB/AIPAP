"""Offline experimental observations. No imports from the percept implementation."""
from dataclasses import dataclass
import io
import math
import struct
import wave

PROFILE = "musical-ii-separated-attacks-1"
RATE = 8000
HOP = 80
PROBE = 640
BINS = tuple(range(75, 1001, 5))
COEFFICIENTS = tuple(2 * math.cos(math.tau * f / RATE) for f in BINS)
HANN = tuple(0.5 - 0.5 * math.cos(math.tau * i / (PROBE - 1)) for i in range(PROBE))


def read_wav(data):
    """Admit only the laboratory's mono, uncompressed, 16-bit 8 kHz input."""
    with wave.open(io.BytesIO(data)) as wav:
        if wav.getparams()[:3] != (1, 2, RATE) or wav.getcomptype() != "NONE":
            raise ValueError("expected 8 kHz mono PCM16")
        n = wav.getnframes()
        if not 0 < n <= 600 * RATE:
            raise ValueError("duration outside (0,600] seconds")
        raw = wav.readframes(n)
        if len(raw) != 2 * n:
            raise ValueError("short PCM")
        return struct.unpack(f"<{n}h", raw)


def power(samples, coeff):
    """Goertzel power at a single frequency."""
    u = v = 0.0
    for x in samples:
        u, v = x + coeff * u - v, u
    return max(0.0, u * u + v * v - coeff * u * v)


def attacks(pcm):
    """10 ms energy gate. An isolated run must support an 80 ms probe."""
    energy = [sum(x*x for x in pcm[i:i + HOP]) for i in range(0, len(pcm)-HOP+1, HOP)]
    floor = max(50**2 * HOP, max(energy, default=0) / 36)
    active = [e >= floor for e in energy]
    out = []
    for j, on in enumerate(active):
        if not on or (j and active[j-1]):
            continue
        if sum(active[j:j + PROBE//HOP]) < PROBE//HOP:
            continue
        i = j * HOP
        samples = [x*h for x, h in zip(pcm[i:i + PROBE], HANN, strict=True)]
        pitch = BINS[max(range(len(BINS)), key=lambda k: power(samples, COEFFICIENTS[k]))]
        out.append((i, pitch))
    return tuple(out)


def intervals(events):
    span = events[-1][0] - events[0][0]
    return tuple(((t - s) / span, 1200 * math.log2(g / f))
                 for (s, f), (t, g) in zip(events, events[1:]))


def errors(a, b):
    """Approximate maximum errors on adjacent intervals in paired sequences."""
    if len(a) != len(b) or len(a) < 2:
        return None
    diffs = [(abs(x-u), abs(y-v)) for (x, y), (u, v) in zip(intervals(a), intervals(b))]
    return tuple(map(max, zip(*diffs)))


def joint(a, b):
    if len(a) < 4 or len(a) != len(b):
        return None
    scale = (b[-1][0] - b[0][0]) / (a[-1][0] - a[0][0])
    shift = b[0][1] / a[0][1]
    if not (2/3 <= scale <= 1.5 and 0.5 <= shift <= 2):
        return None
    rhythm, cents = errors(a, b)
    return 1 / (1 + max(rhythm / 0.04, cents / 55))


def waveform(a, b):
    """Absolute zero-lag Pearson correlation on equal windows."""
    if len(a) != len(b) or not a:
        raise ValueError("need equal nonempty windows")
    n, x, y = len(a), sum(a), sum(b)
    product = (n*sum(i*i for i in a)-x*x) * (n*sum(i*i for i in b)-y*y)
    if not product:
        return None
    return min(1.0, abs(n*sum(i*j for i, j in zip(a, b))-x*y) / math.sqrt(product))


def spectrum(pcm):
    """Order-blind power in 25 Hz bins over disjoint 40 ms frames."""
    bins = [2*math.cos(math.tau*f/RATE) for f in range(75, 1001, 25)]
    frames = [pcm[i:i+320] for i in range(0, len(pcm)-319, 320)]
    return tuple(sum(power(frame, c) for frame in frames) for c in bins)


def cosine(a, b):
    norm = math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))
    return min(1.0, sum(x*y for x, y in zip(a, b, strict=True))/norm) if norm else None


@dataclass(frozen=True)
class Window:
    pcm: tuple
    events: tuple
    spectrum: tuple


def observe(pcm):
    return Window(pcm, attacks(pcm), spectrum(pcm))


def scores(source, query):
    return dict(joint=joint(source.events, query.events),
                waveform=waveform(source.pcm, query.pcm),
                spectral=cosine(source.spectrum, query.spectrum))
