"""Run synthetic observations into a new directory. Never overwrite receipts."""
from collections import Counter
import argparse
from pathlib import Path
import platform
from time import perf_counter_ns

from .fixtures import PITCH, render, truth
from .metrics import LIMITS, rounded, summarize
from .profile import PROFILE, errors, observe, read_wav, scores
from .records import digest, encode, write


def report(trials):
    rows = []
    table = {k: Counter() for k in LIMITS}
    for trial in trials:
        for candidate, rel in trial["relationships"].items():
            positive = rel["pitch"] and rel["time"]
            if positive:
                rows.append(dict(source=candidate, scores=trial["scores"]))
            for method, cutoff in LIMITS.items():
                score = trial["scores"][candidate][method]
                label = "positive" if positive else "negative"
                result = "missing" if score is None else "hit" if score >= cutoff else "below"
                table[method][label + "_" + result] += 1
    return dict(retrieval_on_exact_pairs=summarize(rows), all_pairs=table)


def run(folder):
    folder.mkdir()
    design = truth()
    ground = encode(design)
    write(folder / "truth.json", ground)
    sources = {}
    trials, costs = [], []
    for spec in design["cases"]:
        name = spec["case"]
        raw = render(spec)
        write(folder / (name.replace("/", "-") + ".wav"), raw)
        pcm = read_wav(raw)
        start = perf_counter_ns()
        obs = observe(pcm)
        elapsed = perf_counter_ns() - start
        if spec["variant"] == "copy":
            sources[spec["source"]] = obs
        trials.append((spec, obs, digest(raw)))
        costs.append(dict(case=name, wav_bytes=len(raw), event_json_bytes=len(encode(obs.events)),
                          observe_ns=elapsed))
    if set(sources) != set(PITCH):
        raise ValueError("incomplete roster")
    results = []
    for (spec, obs, sha), cost in zip(trials, costs, strict=True):
        start = perf_counter_ns()
        by_source = {k: rounded(scores(s, obs)) for k, s in sources.items()}
        cost["score_four_ns"] = perf_counter_ns() - start
        src = spec["source"]
        e = errors(sources[src].events, obs.events)
        results.append(dict(case=spec["case"], wav_sha256=sha, events=obs.events,
                            relationships=spec["relationships"], scores=by_source,
                            max_gap_and_cents_error_vs_parent=None if e is None else
                            [round(x, 6) for x in e]))
    evidence = dict(profile=PROFILE, truth_sha256=digest(ground), trials=results, **report(results))
    write(folder / "synthetic.json", encode(evidence))
    write(folder / "cost.json", encode(dict(python=platform.python_version(),
                                           platform=platform.platform(), samples=costs)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fresh_directory", type=Path)
    run(parser.parse_args().fresh_directory)
