"""One fixed source opening versus an equal grid of query windows."""
from .metrics import LIMITS, rounded
from .profile import RATE, observe, scores

WINDOW = 4 * RATE
STARTS = tuple(range(0, 20*RATE + 1, 2*RATE))
OFFSETS = (0, RATE//4)


def window(pcm, start):
    clip = pcm[start:start + WINDOW]
    if len(clip) != WINDOW:
        raise ValueError("incomplete window")
    return observe(clip)


def search(sources, song, offset):
    """Retain every offset and abstention, including nonwinning alignments."""
    trials = []
    for start in STARTS:
        q = window(song, start + offset)
        trials.append(dict(start_sample=start + offset, events=q.events, scores={
            k: rounded(scores(s, q)) for k, s in sources.items()}))
    summary = {}
    for k in sources:
        summary[k] = {}
        for method in LIMITS:
            values = [r["scores"][k][method] for r in trials]
            summary[k][method] = max((v for v in values if v is not None), default=None)
    return dict(scores=summary, windows=trials)


def block(sources, songs):
    result = {}
    for offset in OFFSETS:
        candidates = {k: window(v, offset) for k, v in sources.items()}
        result[str(offset)] = dict(
            source_events={k: s.events for k, s in candidates.items()},
            queries={k: search(candidates, song, offset) for k, song in songs.items()})
    return result
