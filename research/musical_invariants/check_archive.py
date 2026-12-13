"""Verify the specific ETQ-303 deposit snapshot and reconstruct its event and edge tables."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(workbook, sheet):
    # Fixed, hash-checked workbook layout. Numeric and plain string cells only.
    data = ET.fromstring(workbook.read(f"xl/worksheets/sheet{sheet}.xml")).find("{*}sheetData")
    return [tuple(int(cell.findtext("{*}v")) if cell.get("t") == "n"
                  else cell.findtext("{*}v") for cell in row) for row in data[1:]]


def tensor(n):
    return 3 * (n % 101) + n % 3


def check_tables(sites, events, edges):
    require((len(sites), len(events), len(edges)) == (101, 303, 5364), "table lengths")
    roots = [s[1:9] for s in sites]
    require(len(set(roots)) == 101, "duplicate root")
    # Coordinates are doubled, so dot product 1 becomes 4.
    base = {(i, j) for i, j in combinations(range(101), 2)
            if sum(a * b for a, b in zip(roots[i], roots[j])) == 4}
    require(len(base) == 1687, "base graph")
    degrees = Counter(v for edge in base for v in edge)
    expected = {(3*i+a, 3*j+a, "base-e8-edge", i, a, j, a)
                for i, j in base for a in range(3)}
    for i, site in enumerate(sites):
        d = degrees[i]
        require(site[0] == i and site[15:18] == (d, d + 2, 101*d - 3374), f"site {i}")
        for a, b in combinations(range(3), 2):
            expected.add((3*i+a, 3*i+b, "fibre-c3-edge", i, a, i, b))
    require(set(edges) == expected, "lifted edges")
    for n, event in enumerate(events):
        i, a, nxt = n % 101, n % 3, (n + 1) % 303
        exponent = (3, 2, 3)[a]
        symbol = ("-i", "-1", "-i")[a]
        require(event == (n, tensor(n), i, a, exponent, symbol, nxt, tensor(nxt), sites[i][19], a),
                f"event {n}")
    require(len({e[1] for e in events}) == 303 and sum(e[4] for e in events) % 4 == 0,
            "orbit coverage and phase closure")


def main(folder):
    manifest = Path(__file__).with_name("ETQ303.sha256")
    for line in manifest.read_text().splitlines():
        sha, filename = line.split("  ")
        require(hashlib.sha256((folder / filename).read_bytes()).hexdigest() == sha, filename)
    record = json.loads((folder / "21494678.json").read_bytes())
    entries = record["files"]["entries"]
    require(len(entries) == 7 and record["pids"]["doi"]["identifier"] == "10.5281/zenodo.21494678",
            "record identity")
    for name, entry in entries.items():
        data = (folder / name).read_bytes()
        md5 = hashlib.md5(data, usedforsecurity=False).hexdigest()
        require(len(data) == entry["size"] and entry["checksum"] == "md5:" + md5, name)
    archive = "ETQ-303_Zenodo_Submission_v3.0.1.zip"
    with ZipFile(folder / archive) as z:
        require(sorted(z.namelist()) == sorted(set(entries) - {archive}), "ZIP inventory")
        for name in z.namelist():
            require(z.read(name) == (folder / name).read_bytes(), name)
    for line in (folder / "UPLOAD_SHA256SUMS.txt").read_text().splitlines():
        sha, name = line.split("  ")
        require(hashlib.sha256((folder / name).read_bytes()).hexdigest() == sha, name)
    with ZipFile(folder / "ETQ-303_data_table_v3.0.0.xlsx") as workbook:
        check_tables(*(rows(workbook, sheet) for sheet in (3, 4, 5)))
    print("PASS  7 record files, 6 ZIP members, 101 sites, 303 events, 5364 edges")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
