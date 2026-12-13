"""Only explicit, exclusive files carry research evidence."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, data):
    with path.open("xb") as out:
        out.write(data)


def unique(pairs):
    row = {}
    for key, value in pairs:
        if key in row:
            raise ValueError("duplicate field")
        row[key] = value
    return row


def load(path):
    value = json.loads(path.read_bytes(), object_pairs_hook=unique)
    encode(value)  # reject nonfinite numbers
    return value
