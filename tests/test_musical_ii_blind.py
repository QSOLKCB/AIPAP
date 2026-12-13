import copy
import tempfile
from pathlib import Path
import unittest

from research.musical_ii import astra, blind, dense, metrics, search
from research.musical_ii.records import HERE, digest, encode, load


class BlindTests(unittest.TestCase):
    def setUp(self):
        self.roster = dict(blocks=[], provenance_sha256="1"*64)
        self.key = dict(salt="2"*64, pairs={})
        self.results = []
        for i in range(4):
            group = {"sources": {}, "songs": {}}
            scores = {}
            for j, condition in enumerate(blind.PLAN["conditions_per_block"]):
                n = 8*i + 2*j
                src, song = f"{n:016x}", f"{n+1:016x}"
                group["sources"][src] = digest(src.encode())
                group["songs"][song] = digest(song.encode())
                self.key["pairs"][song] = [src, condition]
            for q in group["songs"]:
                true = self.key["pairs"][q][0]
                scores[q] = {k: dict.fromkeys(metrics.WITH_GRID, float(k == true))
                             for k in group["sources"]}
            self.roster["blocks"].append(group)
            self.results.append(dict(scores={"0": scores, "2000": copy.deepcopy(scores)}))
        self.roster["key_sha256"] = digest(encode(self.key))

    def test_frozen_configuration(self):
        blind.check_freeze("06606b21c5b1c877e68b4b5dd3543595f6d8625e263b886fbb71d7285853abc5")
        with self.assertRaises(ValueError):
            blind.check_freeze("0"*64)
        c = blind.PLAN["analysis"]
        self.assertEqual(c["offsets"], list(search.OFFSETS))
        self.assertEqual(c["window"], search.WINDOW)
        self.assertEqual(c["cutoffs"], metrics.WITH_GRID)
        self.assertEqual(c["minimum_margin"], metrics.MARGIN)
        self.assertEqual(c["dense_time_scales"], list(map(list, dense.SCALES)))

    def test_reject_duplicates_known_audio_and_labels(self):
        blind.validate(self.roster)
        first = self.roster["blocks"][0]
        name = next(iter(first["sources"]))
        original = first["sources"][name]
        known = load(HERE/"receipts/development.json")["inputs"]["ride-song"]["derived"]
        for invalid in (known, "bad", next(iter(first["songs"].values()))):
            first["sources"][name] = invalid
            with self.assertRaises(ValueError):
                blind.validate(self.roster)
        first["sources"][name] = original
        first["pairs"] = self.key["pairs"]
        with self.assertRaises(ValueError):
            blind.validate(self.roster)

    def test_reveal_and_boundary_change(self):
        q = next(iter(self.key["pairs"]))
        src = self.key["pairs"][q][0]
        self.results[0]["scores"]["2000"][q][src]["joint"] = None
        report = blind.evaluate(self.roster, self.results, self.key)
        self.assertEqual(report["0"]["total"]["joint"]["correct"], 16)
        self.assertEqual(report["0"]["total"]["joint"]["negatives"], 48)
        self.assertEqual(report["2000"]["total"]["joint"]["abstain"], 1)
        self.assertEqual(report["changed_outcomes"]["joint"], 1)
        self.assertEqual(report["2000"]["joint_correct_minus"]["waveform"], -1)
        with self.assertRaises(ValueError):
            blind.evaluate(self.roster, self.results[:-1], self.key)
        self.key["pairs"][q][1] = "pitch"
        with self.assertRaises(ValueError):
            blind.unseal(self.roster, self.key)
        self.roster["key_sha256"] = digest(encode(self.key))
        with self.assertRaises(ValueError):
            blind.unseal(self.roster, self.key)

    def test_model_lane_is_separate(self):
        records = []
        for group in self.roster["blocks"]:
            src = next(iter(group["sources"]))
            predictions = dict.fromkeys(group["songs"], src)
            predictions[list(predictions)[-1]] = None
            records.append(dict(designation="TEST DOUBLE", configuration={"test": True},
                                prompt=(HERE/"prompt.txt").read_text(), inputs=group,
                                presentation_order=[*group["songs"], *group["sources"]],
                                raw_response="unit test only", predictions=predictions))
        results = astra.compare(self.roster, self.results, records)
        self.assertTrue(results[0]["tests"]["joint"]["hit"])
        self.assertEqual(results[1]["tests"]["joint"]["other_hits"], 1)
        self.assertIsNone(results[3]["prediction"])
        records[0]["prompt"] += "extra context"
        with self.assertRaises(ValueError):
            astra.compare(self.roster, self.results, records)

    def test_fail_closed_on_bad_pcm_or_duplicate_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"x.s16le"
            path.write_bytes(b'{"x":1,"x":2}')
            with self.assertRaises(ValueError):
                load(path)
            with self.assertRaises(ValueError):
                blind.pcm(Path(tmp), {"x": digest(path.read_bytes())})
            path.write_bytes(bytes(400000))
            with self.assertRaises(ValueError):
                blind.pcm(Path(tmp), {"x": "0"*64})
