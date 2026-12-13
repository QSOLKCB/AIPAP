"""Offline evaluation of sealed semantic hypotheses. No inference or networking."""
import argparse
from pathlib import Path

from .blind import check_freeze, validate
from .metrics import WITH_GRID
from .records import HERE, digest, encode, load, write


def compare(roster, scores, records):
    """One complete observation per block. Test predictions before unblinding."""
    results = []
    for group, block, record in zip(roster["blocks"], scores, records, strict=True):
        required = {"designation", "configuration", "prompt", "inputs", "raw_response",
                    "predictions", "presentation_order"}
        if set(record) != required or record["inputs"] != group:
            raise ValueError("missing metadata or wrong audio identities")
        if record["prompt"] != (HERE/"prompt.txt").read_text():
            raise ValueError("prompt drift")
        for key in ("designation", "raw_response"):
            if not isinstance(record[key], str) or not record[key].strip():
                raise ValueError("missing model or response")
        if not isinstance(record["configuration"], dict) or not record["configuration"]:
            raise ValueError("missing model configuration")
        if sorted(record["presentation_order"]) != sorted([*group["sources"], *group["songs"]]):
            raise ValueError("presentation order mismatch")
        if record["predictions"].keys() != group["songs"].keys():
            raise ValueError("missing prediction or abstention")
        for q, candidate in record["predictions"].items():
            if candidate is None:
                results.append(dict(query=q, prediction=None))
                continue
            if candidate not in group["sources"]:
                raise ValueError("unknown candidate")
            scores_q = block["scores"]["0"][q]
            tests = {}
            for method in ("joint", "dense"):
                score = scores_q[candidate][method]
                hits = [k for k, v in scores_q.items()
                        if v[method] is not None and v[method] >= WITH_GRID[method]]
                tests[method] = dict(eligible=score is not None, hit=candidate in hits,
                                     other_hits=len(set(hits) - {candidate}))
            results.append(dict(query=q, prediction=candidate, tests=tests))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("freeze_sha256")
    parser.add_argument("roster", type=Path)
    parser.add_argument("observations", type=Path)
    parser.add_argument("observations_sha256")
    parser.add_argument("scores", type=Path)
    parser.add_argument("scores_sha256")
    parser.add_argument("new_file", type=Path)
    args = parser.parse_args()
    check_freeze(args.freeze_sha256)
    roster = load(args.roster)
    validate(roster)
    records = load(args.observations)
    data = load(args.scores)
    if (digest(encode(records)) != args.observations_sha256 or
            digest(encode(data)) != args.scores_sha256 or
            data["roster_sha256"] != digest(encode(roster)) or
            data["freeze_sha256"] != args.freeze_sha256):
        raise ValueError("input commitment mismatch")
    results = compare(roster, data["results"], records)
    write(args.new_file, encode(dict(observations_sha256=args.observations_sha256,
                                     scores_sha256=args.scores_sha256, predictions=results)))
