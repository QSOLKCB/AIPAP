"""Four fixed scores, explicit interventions and a separate integer oracle."""
import io
import struct
import wave

from .profile import RATE
from .symbolic import contour, repeats, signature

# Times in ms. Every source has the same pitch histogram and duration.
TIMES = (400, 700, 1100, 1400, 1900, 2200, 2600, 2900)
PITCH = {
    "A": (200, 250, 300, 400, 200, 250, 300, 400),
    "B": (400, 300, 250, 200, 200, 400, 300, 250),
    "C": (250, 200, 400, 300, 400, 250, 200, 300),
    "D": (300, 400, 200, 250, 300, 400, 250, 200),
}
LENGTH = RATE * 4
NOTE = 960
SEED = 11011


def oracle(left, right):
    """No normalization. Check all time determinants and frequency products."""
    if len(left) != len(right):
        return False, False
    x, y = zip(*left)
    u, v = zip(*right)
    time = all((x[i]-x[0])*(u[1]-u[0]) == (u[i]-u[0])*(x[1]-x[0])
               for i in range(len(x)))
    pitch = all(y[i]*v[j] == v[i]*y[j] for i in range(len(y)) for j in range(len(y)))
    return time, pitch


def designs():
    for index, (name, pitches) in enumerate(PITCH.items()):
        base = list(zip(TIMES, pitches, strict=True))
        for variant in ("copy", "faster", "slower", "transpose", "combined", "gain",
                        "leading_silence", "internal_silence", "local", "tiny_drift",
                        "noise", "buried", "missing", "duplicate", "swap_motifs",
                        "octave", "third_harmonic", "unrelated"):
            rows = base.copy()
            level, noise, harmonic = 12000, 0, 0
            if variant in ("faster", "slower", "combined"):
                a, b = (5, 4) if variant == "slower" else (4, 5)
                rows = [(400 + (t-400)*a//b, f) for t, f in rows]
            if variant in ("transpose", "combined"):
                rows = [(t, f*6//5) for t, f in rows]
            if variant == "gain":
                level = 3000
            if variant == "leading_silence":
                rows = [(t+300, f) for t, f in rows]
            if variant == "internal_silence":
                rows = [(t+200*(i >= 4), f) for i, (t, f) in enumerate(rows)]
            if variant in ("local", "tiny_drift"):
                rows[3] = (1400 + (150 if variant == "local" else 15), pitches[3])
            if variant == "noise":
                noise = 600
            if variant == "buried":
                noise = 7000
            if variant == "missing":
                rows.pop(3)
            if variant == "duplicate":
                rows.insert(4, (1650, pitches[3]))
            if variant == "swap_motifs":
                rows = list(zip(TIMES, pitches[4:] + pitches[:4]))
            if variant == "octave":
                rows[2] = (TIMES[2], pitches[2]*2)
            if variant == "third_harmonic":
                harmonic = 15000  # overlay on one event, retain fundamental score
            if variant == "unrelated":
                rows = list(zip(TIMES, (400, 250, 300, 200, 300, 200, 400, 250)))
            yield dict(case=f"{name}/{variant}", source=name, variant=variant, events=rows,
                       level=level, noise=noise, harmonic=harmonic, seed=SEED + index)


def truth():
    """Complete before rendering. Keep eligibility distinct from observed scores."""
    rows = list(designs())
    for row in rows:
        events = row["events"]
        key = signature(events)
        row["contour"] = contour(key)
        row["motifs4"] = repeats(events, 4)
        row["relationships"] = {}
        for name, pitches in PITCH.items():
            source = list(zip(TIMES, pitches))
            time, pitch = oracle(source, events)
            if (time and pitch) != (key == signature(source)):
                raise ValueError("oracle disagreement")
            row["relationships"][name] = dict(time=time, pitch=pitch)
    if len({r["case"] for r in rows}) != len(rows):
        raise ValueError("duplicate identity")
    return dict(rate=RATE, samples=LENGTH, note_samples=NOTE, cases=rows)


def triangle(i, hz):
    return RATE//4 - abs(i * hz % RATE - RATE//2)


def render(row):
    """Integer oscillators with phase reset and additive LCG noise."""
    state, noise = row["seed"], row["noise"]
    pcm = [0]*LENGTH
    if noise:
        for i in range(LENGTH):
            state = (1664525*state + 1013904223) % 2**32
            pcm[i] = (state >> 8) % (2*noise + 1) - noise
    for j, (ms, hz) in enumerate(row["events"]):
        for i in range(NOTE):
            value = row["level"] * triangle(i, hz)
            if j == 1:
                value += row["harmonic"] * triangle(i, 3*hz)
            pcm[ms*8+i] += value // (RATE//4)
    data = io.BytesIO()
    with wave.open(data, "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(struct.pack(f"<{LENGTH}h", *pcm))
    return data.getvalue()
