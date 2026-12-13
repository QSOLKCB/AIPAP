"""Replay this fixed corpus offline. Invoke as a module from the AIPAP root."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

HERE = Path(__file__).resolve().parent
CASES = ("ngc", "pursuit", "ride")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def compare(expected, actual, label):
    require(type(expected) is type(actual), label)
    if isinstance(expected, dict):
        require(expected.keys() == actual.keys(), label)
        for k in expected:
            compare(expected[k], actual[k], f"{label}.{k}")
    elif isinstance(expected, list):
        require(len(expected) == len(actual), label)
        for i, value in enumerate(expected):
            compare(value, actual[i], f"{label}[{i}]")
    elif isinstance(expected, float):
        require(math.isfinite(actual) and math.isclose(expected, actual, rel_tol=1e-9, abs_tol=1e-9), label)
    else:
        require(expected == actual, label)


def ffmpeg(path, dest, *args):
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(path),
                    *args, "-bitexact", str(dest)], check=True)


def decode(folder, tmp, record, stem):
    file = record["file"]
    require(Path(file).name == file, "expected a basename")
    path = folder / file
    require(digest(path) == record["sha256"], f"input mismatch {file}")
    if path.suffix == ".mp3":
        wav = tmp / (stem + ".wav")
        ffmpeg(path, wav, "-vn", "-c:a", "pcm_s16le")
        path = wav
    require(digest(path) == record["decoded_wav_sha256"], f"WAV mismatch {file}")
    with wave.open(str(path)) as stream:
        require(stream.getparams()[:4] == (2, 2, 48000, record["decoded_frames"]), file)
        data = stream.readframes(stream.getnframes())
    require(hashlib.sha256(data).hexdigest() == record["decoded_pcm_sha256"], file)
    return path, data


def packet(path, record, frames, cache, stem):
    require(digest(path) == record["packet_wav_sha256"], stem)
    target = cache / (stem + ".json")
    if not target.exists():
        subprocess.run([sys.executable, "-m", "aipap", "analyze-v0.2",
                        str(path), "-o", str(target)], check=True)
    verified = subprocess.check_output([sys.executable, "-m", "aipap", "verify-v0.2",
                                        str(target)], text=True).strip()
    require(verified == record["percept_sha256"], f"percept mismatch {stem}")
    core = json.loads(target.read_bytes())["percept"]
    require(core["source"]["frame_count"] == frames, stem)
    require(core["source"]["wav_sha256"] == record["packet_wav_sha256"], stem)
    require(core["source"]["pcm_s16le_sha256"] == record["packet_pcm_sha256"], stem)
    compare(record["channel_gram"], core["channel_relationships"][0], stem)
    counts = [ch["transient"]["candidate_count"] for ch in core["channels"]]
    compare(record["energy_rise_candidates"], counts, stem)
    print(stem, verified, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("packets", type=Path, help="private output or previously generated packet directory")
    p.add_argument("--measure", action="store_true", help="also check floating-point comparisons")
    args = p.parse_args()
    args.packets.mkdir(parents=True, exist_ok=True)
    if args.measure:
        import numpy as np
        from .measure import measurements, timing_controls
    songs = {}
    for case in CASES:
        record = json.loads((HERE / (case + ".json")).read_bytes())
        frames = record["source"]["decoded_frames"]
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            for role in ("source", "song"):
                item = record[role]
                stem = case + "-" + role
                path, data = decode(args.inputs.resolve(), tmp, item, stem)
                if role == "song":
                    opening = tmp / "opening.wav"
                    ffmpeg(path, opening, "-t", str(frames // 48000))
                    path = opening
                require(hashlib.sha256(data[:frames * 4]).hexdigest() == item["packet_pcm_sha256"], stem)
                packet(path, item, frames, args.packets, stem)
                if args.measure:
                    audio = np.frombuffer(data, "<i2").reshape(-1, 2)
                    if role == "source":
                        source = audio
                    else:
                        songs[case] = audio
            if args.measure:
                compare(record["exploratory"], measurements(case, source, songs[case]), case)
                if case == "ride":
                    bell_source = source
                print(case, "comparison PASS", flush=True)
    if args.measure:
        controls = json.loads((HERE / "timing.json").read_bytes())
        compare(controls, timing_controls(bell_source, songs), "timing")
        print("timing controls PASS")


if __name__ == "__main__":
    main()
