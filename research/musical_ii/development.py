"""Exploratory only. Exact originals checked before explicit derived observations."""
import argparse
import math
from pathlib import Path
import struct
import tempfile

from research.musical_invariants.replay import CASES, HERE as ARCHIVE, decode

from .metrics import summarize
from .profile import PROFILE, RATE
from .records import digest, encode, load, write
from .search import block


def opening(pcm):
    """First 25 s. Left channel only, six-sample box average, floor to PCM16."""
    count = RATE * 25
    left = struct.unpack(f"<{count*12}h", pcm[:count*24])[::2]
    mono = tuple(sum(left[i:i+6])//6 for i in range(0, len(left), 6))
    return mono, digest(struct.pack(f"<{count}h", *mono))


def selected_phrases():
    data = load(ARCHIVE / "pursuit.json")["exploratory"]
    src = data["source_phrase"]["medians_hz"]
    observations = []
    for phrase in data["song_phrases"]:
        p = phrase["medians_hz"]
        cents = [round(1200*math.log2((p[i+1]/p[i])/(src[i+1]/src[i])), 3)
                 for i in range(3)]
        observations.append(dict(start_s=phrase["start_s"], signed_interval_error_cents=cents))
    return observations


def inputs(folder):
    sources, songs, ids = {}, {}, {}
    for k in CASES:
        record = load(ARCHIVE / (k + ".json"))
        for role, table in (("source", sources), ("song", songs)):
            item = record[role]
            with tempfile.TemporaryDirectory() as tmp:
                _, data = decode(folder, Path(tmp), item, k + role)
                table[k], sha = opening(data)
            ids[k + "-" + role] = dict(original=item["sha256"],
                                       decoded=item["decoded_pcm_sha256"], derived=sha)
    return sources, songs, ids


def study(folder):
    sources, songs, ids = inputs(folder)
    results = block(sources, songs)
    for trial in results.values():
        trial["descriptive"] = summarize([dict(source=k, scores=q["scores"])
                                          for k, q in trial["queries"].items()])
    return dict(profile=PROFILE, scope="exploratory development only", inputs=ids,
                grid=results, post_hoc_pursuit=selected_phrases())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("originals", type=Path)
    parser.add_argument("new_file", type=Path)
    args = parser.parse_args()
    write(args.new_file, encode(study(args.originals.resolve())))
