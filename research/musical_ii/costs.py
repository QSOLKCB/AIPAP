"""Separate host observations. Timing never enters a correctness receipt."""
import argparse
from pathlib import Path
import platform
from time import perf_counter_ns

from .fixtures import PITCH, designs, render
from .profile import attacks, cosine, joint, read_wav, spectrum, waveform
from .records import HERE, digest, encode, load, write


def timed(fn, *args):
    start = perf_counter_ns()
    result = fn(*args)
    return result, perf_counter_ns() - start


def compare(fn, candidates, feature):
    return [fn(c, feature) for c in candidates]


def measure():
    expected = load(HERE/"receipts/synthetic.json")["trials"]
    bank = {}
    cases = []
    for spec, record in zip(designs(), expected, strict=True):
        wav = render(spec)
        if digest(wav) != record["wav_sha256"] or spec["case"] != record["case"]:
            raise ValueError("fixture mismatch")
        pcm = read_wav(wav)
        events, attack_ns = timed(attacks, pcm)
        power, spectrum_ns = timed(spectrum, pcm)
        if encode(events) != encode(record["events"]):
            raise ValueError("observation drift")
        if spec["variant"] == "copy":
            bank[spec["source"]] = (events, pcm, power)
        costs = dict(case=spec["case"], attack_ns=attack_ns, spectrum_ns=spectrum_ns,
                     pcm_bytes=2*len(pcm), events_bytes=len(encode(events)),
                     spectral_f64_bytes=8*len(power))
        cases.append((record, (events, pcm, power), costs))
    rows = []
    for record, features, costs in cases:
        for i, (method, fn) in enumerate((("joint", joint), ("waveform", waveform),
                                          ("spectral", cosine))):
            scores, ns = timed(compare, fn, [bank[k][i] for k in PITCH], features[i])
            for k, value in zip(PITCH, scores, strict=True):
                if (None if value is None else round(value, 9)) != record["scores"][k][method]:
                    raise ValueError("score drift")
            costs[method + "_four_ns"] = ns
        rows.append(costs)
    return dict(python=platform.python_version(), platform=platform.platform(), rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_file", type=Path)
    write(parser.parse_args().new_file, encode(measure()))
