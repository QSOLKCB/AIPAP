"""Higher scores are better. A missing feature cannot win or pass a cutoff."""
from collections import Counter

LIMITS = {"joint": 0.5, "waveform": 0.6, "spectral": 0.90}
WITH_GRID = dict(LIMITS, dense=0.5)
MARGIN = 0.05


def decision(scores, true_id, method):
    """Pessimistic ranks count all ties against the target."""
    target = scores[true_id]
    cutoff = WITH_GRID[method]
    available = sorted((s, k) for k, s in scores.items() if s is not None)
    false_hits = sum(s >= cutoff and k != true_id for s, k in available)
    rank = None if target is None else sum(s >= target for s, _ in available)
    if not available or available[-1][0] < cutoff:
        outcome = "abstain"
    elif len(available) > 1 and (round(available[-1][0]*10**9) -
                                round(available[-2][0]*10**9) < round(MARGIN*10**9)):
        outcome = "ambiguous"
    else:
        outcome = "correct" if available[-1][1] == true_id else "incorrect"
    return dict(rank=rank, outcome=outcome, false_hits=false_hits, negatives=len(scores)-1,
                missing=len(scores)-len(available))


def summarize(cases, methods=LIMITS):
    """Each row carries one known source and the complete candidate score map."""
    if not cases:
        raise ValueError("empty evaluation")
    report = {}
    for method in methods:
        decisions = [decision({k: v[method] for k, v in row["scores"].items()},
                              row["source"], method) for row in cases]
        counts = Counter(d["outcome"] for d in decisions)
        neg = sum(d["negatives"] for d in decisions)
        fp = sum(d["false_hits"] for d in decisions)
        report[method] = dict(
            queries=len(cases), negatives=neg, false_hits=fp, false_rate=round(fp/neg, 6),
            missing_pairs=sum(d["missing"] for d in decisions),
            top1=sum(d["rank"] == 1 for d in decisions),
            top2=sum(d["rank"] in (1, 2) for d in decisions),
            **{k: counts[k] for k in ("correct", "incorrect", "abstain", "ambiguous")})
    return report


def rounded(row):
    return {k: None if v is None else round(v, 9) for k, v in row.items()}
