"""Label-free measurement followed by separate, commitment-checked unblinding."""
import argparse
from pathlib import Path
import re
import struct

from .dense import dense_block
from .metrics import WITH_GRID, decision, summarize
from .profile import RATE
from .records import HERE, digest, encode, load, write
from .search import OFFSETS, block

PLAN = load(HERE / "prospective.json")
FROZEN = ("prospective.json", "protocol.md", "development.py", "records.py", "profile.py", "dense.py",
          "metrics.py", "search.py", "blind.py", "astra.py", "prompt.txt",
          "receipts/development.json", "receipts/synthetic.json")


def check_freeze(expected):
    data = encode({name: digest((HERE/name).read_bytes()) for name in FROZEN})
    if data != (HERE/"freeze.json").read_bytes() or digest(data) != expected:
        raise ValueError("freeze mismatch")


def require_hash(value):
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
        raise ValueError("SHA-256 required")


def validate(roster):
    """One distinct opaque ID per clip. No filenames, pair labels or conditions."""
    if set(roster) != {"blocks", "key_sha256", "provenance_sha256"}:
        raise ValueError("unexpected roster fields")
    require_hash(roster["key_sha256"])
    require_hash(roster["provenance_sha256"])
    if len(roster["blocks"]) != PLAN["blocks"]:
        raise ValueError("incomplete cohort")
    forbidden = {x["wav_sha256"] for x in load(HERE/"receipts/synthetic.json")["trials"]}
    for row in load(HERE/"receipts/development.json")["inputs"].values():
        forbidden.update(row.values())
    ids = set()
    for group in roster["blocks"]:
        if set(group) != {"sources", "songs"}:
            raise ValueError("unexpected block fields")
        for clips in group.values():
            if len(clips) != PLAN["pairs_per_block"]:
                raise ValueError("wrong block size")
            for name, sha in clips.items():
                require_hash(sha)
                if not re.fullmatch("[0-9a-f]{16}", name) or name in ids or sha in forbidden:
                    raise ValueError("nonopaque, repeated or development clip")
                ids.add(name)
                forbidden.add(sha)


def pcm(folder, clips):
    out = {}
    for name, sha in sorted(clips.items()):
        data = (folder / (name + ".s16le")).read_bytes()
        if len(data) != RATE*25*2 or digest(data) != sha:
            raise ValueError("clip hash or length mismatch")
        out[name] = struct.unpack(f"<{RATE*25}h", data)
    return out


def measure(folder, roster, out):
    """No access to the key. Persist each completed block, even on later failure."""
    results = []
    for i, group in enumerate(roster["blocks"]):
        sources = pcm(folder, group["sources"])
        songs = pcm(folder, group["songs"])
        grid = block(sources, songs)
        extra = dense_block(sources, songs, OFFSETS)
        scores = {}
        for offset, trial in grid.items():
            scores[offset] = {}
            for q, row in trial["queries"].items():
                scores[offset][q] = {
                    k: dict(values, dense=extra[offset][q]["scores"][k])
                    for k, values in row["scores"].items()}
        detail = encode(dict(attacks=grid, dense=extra))
        write(out / f"block-{i}.json", detail)
        results.append(dict(detail_sha256=digest(detail), scores=scores))
    return results


def unseal(roster, key):
    if set(key) != {"salt", "pairs"} or roster["key_sha256"] != digest(encode(key)):
        raise ValueError("wrong key commitment")
    require_hash(key["salt"])
    pairs = key["pairs"]
    if set(pairs) != {q for g in roster["blocks"] for q in g["songs"]}:
        raise ValueError("wrong query set")
    for g in roster["blocks"]:
        values = [pairs[q] for q in g["songs"]]
        if (any(type(v) is not list or len(v) != 2 for v in values)
                or sorted(v[0] for v in values) != sorted(g["sources"])
                or sorted(v[1] for v in values) != sorted(PLAN["conditions_per_block"])):
            raise ValueError("wrong source or condition allocation")
    return pairs


def evaluate(roster, results, key):
    pairs = unseal(roster, key)
    report = {}
    for offset in map(str, OFFSETS):
        cases, individual = [], {}
        for group, result in zip(roster["blocks"], results, strict=True):
            rows = result["scores"][offset]
            if rows.keys() != group["songs"].keys():
                raise ValueError("incomplete query scores")
            for q, candidates in rows.items():
                if candidates.keys() != group["sources"].keys():
                    raise ValueError("incomplete candidate scores")
                src, condition = pairs[q]
                cases.append(dict(source=src, condition=condition, scores=candidates))
                individual[q] = {m: decision({k: v[m] for k, v in candidates.items()}, src, m)
                                 for m in WITH_GRID}
        total = summarize(cases, WITH_GRID)
        differences = {m: total["joint"]["correct"] - total[m]["correct"]
                       for m in ("waveform", "spectral")}
        report[offset] = dict(total=total, individual=individual, joint_correct_minus=differences,
                              by_request={c: summarize([x for x in cases if x["condition"] == c],
                                                       WITH_GRID)
                                          for c in PLAN["conditions_per_block"]})
    a, b = (report[str(i)]["individual"] for i in OFFSETS)
    report["changed_outcomes"] = {
        m: sum(a[q][m]["outcome"] != b[q][m]["outcome"] for q in a) for m in WITH_GRID}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("freeze_sha256")
    parser.add_argument("roster", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    first = actions.add_parser("measure")
    first.add_argument("clips", type=Path)
    first.add_argument("fresh_directory", type=Path)
    second = actions.add_parser("evaluate")
    second.add_argument("scores", type=Path)
    second.add_argument("scores_sha256")
    second.add_argument("key", type=Path)
    second.add_argument("fresh_directory", type=Path)
    args = parser.parse_args()
    out = args.fresh_directory
    out.mkdir()
    try:
        check_freeze(args.freeze_sha256)
        roster = load(args.roster)
        validate(roster)
        binding = dict(roster_sha256=digest(encode(roster)), freeze_sha256=args.freeze_sha256)
        write(out/"binding.json", encode(binding))
        if args.action == "measure":
            result = measure(args.clips, roster, out)
            write(out/"scores.json", encode(dict(binding, results=result)))
        else:
            data = load(args.scores)
            if digest(encode(data)) != args.scores_sha256 or data.keys() != binding.keys() | {"results"}:
                raise ValueError("wrong score commitment")
            if any(data[k] != v for k, v in binding.items()):
                raise ValueError("different roster or experiment")
            report = evaluate(roster, data["results"], load(args.key))
            write(out/"evaluation.json", encode(dict(binding, scores_sha256=args.scores_sha256,
                                                     report=report)))
    except Exception as exc:
        write(out/"failure.txt", (type(exc).__name__ + ": " + str(exc)).encode())
        raise


if __name__ == "__main__":
    main()
