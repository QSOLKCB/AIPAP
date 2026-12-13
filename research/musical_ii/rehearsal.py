"""Synthetic plumbing check only. Never include these files in a real cohort."""
import argparse
from pathlib import Path
import struct
import subprocess
import sys

from .blind import PLAN
from .fixtures import triangle
from .records import HERE, digest, encode, load, write


def simulate(folder):
    folder.mkdir()
    clips = folder/"clips"
    clips.mkdir()
    roster = dict(blocks=[], provenance_sha256=digest(b"synthetic rehearsal only"))
    key = dict(salt="0"*64, pairs={})
    for i in range(4):
        group = dict(sources={}, songs={})
        for j, condition in enumerate(PLAN["conditions_per_block"]):
            index = 4*i+j
            src, song = f"{2*index:016x}", f"{2*index+1:016x}"
            key["pairs"][song] = [src, condition]
            # Only the labels exercise the condition strata. All pairs are copies
            # with distinct trailing sample markers outside the analysis windows.
            first = [triangle(t, hz) for hz in (150, 200+10*j, 250, 300, 350)
                     for t in range(960)]
            clip = [0]*200000
            for n in range(5):
                start = 3200 + n*4000
                clip[start:start+960] = first[n*960:n*960+960]
            for name, role in ((src, "sources"), (song, "songs")):
                clip[-1] = int(name, 16)
                data = struct.pack("<200000h", *clip)
                write(clips/(name+".s16le"), data)
                group[role][name] = digest(data)
        roster["blocks"].append(group)
    roster["key_sha256"] = digest(encode(key))
    write(folder/"key.json", encode(key))
    write(folder/"roster.json", encode(roster))
    base = [sys.executable, "-m", "research.musical_ii.blind",
            digest((HERE/"freeze.json").read_bytes()), folder/"roster.json"]
    subprocess.run([*base, "measure", clips, folder/"run"], check=True)
    scores = folder/"run/scores.json"
    subprocess.run([*base, "evaluate", scores, digest(scores.read_bytes()),
                    folder/"key.json", folder/"reveal"], check=True)
    report = load(folder/"reveal/evaluation.json")["report"]
    if report["0"]["total"]["joint"]["correct"] != 16:
        raise ValueError("rehearsal failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fresh_directory", type=Path)
    simulate(parser.parse_args().fresh_directory)
