# AIPAP · AI Perception Audio Protocol

[![Reference tests](https://github.com/QSOLKCB/AIPAP/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/QSOLKCB/AIPAP/actions/workflows/test.yml?query=branch%3Amain)
[![Licence](https://img.shields.io/badge/licence-Apache%202.0-blue.svg)](LICENSE)

**AIPAP turns a PCM16 WAV file into a reproducible record of what a machine can measure in the signal.** Run the same profile on the same bytes and you can compare the resulting JSON and SHA-256 digest across runs. The Python reference runs offline using only the standard library.

[Quick start](#quick-start) · [Three music studies](#the-musical-invariant) · [Verification](#what-verification-establishes) · [Specification](spec/AIPAP-MULTIRES-v0.2.md) · [Roadmap](ROADMAP.md)

**v0.3.0 · [The Musical Invariant](#the-musical-invariant)** brings three paired audio studies and ETQ-303 archive checks to AIPAP. The package retains the v0.1 and v0.2 observation profiles and their original hashes. Learned tokenisation remains [planned work](ROADMAP.md).

The v0.2 profile measures spectra at two time scales, detects short rises in energy and compares channels without downmixing. It calls the resulting record a **percept**. A percept can tell you where energy rose in a recording. Identifying a banjo, describing a mood or asking what a listener heard requires different evidence.

[The Musical Invariant II](research/musical_ii/README.md) tests an experimental pitch and timing signature. It distinguished many controlled phrases and abstained on all three finished songs. The [working manuscript](research/musical_ii/manuscript.md) includes the negative controls and the boundaries of the exact time result.

## Quick start

### Reproduce a known result

Run these commands in Bash from the repository root. The example uses Python 3.12 and `uv`. If you already have Python installed, you can replace `uv run --no-project python` with `python3`.

This creates the [v0.2 test signal](tests/test_multiresolution.py) in a fresh temporary directory. It needs no music download, microphone or model weights.

```bash
demo=$(mktemp -d)
uv run --no-project python - "$demo/fixture.wav" <<'PY'
import struct
import sys
import wave

samples = [((i * 53 + 17) % 4093) - 2046 for i in range(1408)]
with wave.open(sys.argv[1], "wb") as out:
    out.setparams((1, 2, 96000, 0, "NONE", "not compressed"))
    out.writeframes(struct.pack("<1408h", *samples))
PY

uv run --no-project python -m aipap analyze-v0.2 "$demo/fixture.wav" -o "$demo/percept.json"
uv run --no-project python -m aipap verify-v0.2 "$demo/percept.json"
```

The verifier prints the fixture’s **percept SHA-256**.

```text
c167694d60661ceac1d01d6504cbd8b5db77286ce09b28a342629b03046735d7
```

This digest covers the canonical percept core with a version-specific prefix. The WAV file, PCM samples and JSON file each have their own byte representation. Running `sha256sum` on the JSON file will give a different result.

### Analyse your own recording

Use a short clip first. Replace `input.wav` with your file and choose fresh output paths.

```bash
uv run --no-project python -m aipap analyze-v0.2 input.wav -o percept.json
uv run --no-project python -m aipap verify-v0.2 percept.json
```

The [WAV reader](aipap/wav.py) accepts little-endian RIFF/WAVE, uncompressed PCM format 1, an exact 16-byte `fmt ` chunk, signed 16-bit samples, 1–8 channels and sample rates from 1 to 768,000 Hz. Supply at least one complete sample frame. The reader rejects unsupported formats and preserves the sample rate, channel data and levels.

For an MP3, decode it explicitly before analysis. This optional step requires FFmpeg. Retain the original file, decoder version and decoded WAV if you need to reproduce the result.

```bash
ffmpeg -n -i input.mp3 -vn -c:a pcm_s16le -bitexact input.wav
```

## The musical invariant

**What survives when a sonification becomes a song?** Trent Slade supplied three pairs of recordings. We verified six compact v0.2 percepts, one for each complete source and one for the equal-length opening of each finished song. Separate exploratory scripts compared the waveforms, pitch patterns and timing.

| Recording | What to look for | What limited the result |
|---|---|---|
| [NGC 3603 → *test*](https://suno.com/s/CHvVOCY5yUSNqBwo) · [data](research/musical_invariants/ngc.json) | A 496.14 Hz source peak sits close to the song’s 495 Hz peak. | Five of 24 pitch shifts matched or beat the original overlap count. |
| [*Pursuit Night*](https://www.youtube.com/watch?v=LrFE0bzP0VE&t=7s) · [data](research/musical_invariants/pursuit.json) | At 7.34–10.77 s, the song follows the source’s approximate A–C–D rise at a faster pulse. | The phrase was chosen after listening. The fourth pass weakens the middle-note match. |
| [*Ride On*](https://www.youtube.com/watch?v=h46VPcjxUVs) · [data](research/musical_invariants/ride.json) | Only one of 119 alternative block orders matched or beat the original upper-band timing score. | Trimming ten seconds from each end of the source raised that count to 30. |

The strongest local resemblance was in *Pursuit Night*. These three examples leave open whether any particular musical structure reliably survives generation. The optional scripts use floating-point calculations and explicit channel averaging for some comparisons. Those estimates stay outside the deterministic percept.

[Read the studies and replay instructions](research/musical_invariants/README.md) · [Inspect the timing controls](research/musical_invariants/timing.json) · [Check the recovered ETQ-303 deposit](research/musical_invariants/README.md#recovered-etq-303-deposit)

You can inspect the public tables and run the standard tests without audio. Full replay needs the six original files. The archive includes hashes and selected measurements. It excludes recordings, complete percepts and spectral sidecars.

## What verification establishes

| Question | Evidence to use |
|---|---|
| Did I receive the same WAV file? | Compare the SHA-256 of the file with a trusted `percept.source.wav_sha256`. |
| Are the interleaved sample bytes identical? | Compare `percept.source.pcm_s16le_sha256`. Check sample rate and channel count separately. |
| Is the compact record internally consistent? | `verify-v0.2` checks the schema, arithmetic constraints and percept digest. |
| Do the full spectra reconstruct the same samples at both resolutions? | `verify-sidecar-v0.2` reconstructs the PCM, compares its digest and rebuilds the reported observations. |

A compact packet contains hashes of the full complex and power matrices. Some coefficients are omitted. Compact verification alone cannot establish that every omitted value came from a realisable waveform. Neither verification path authenticates the recording’s origin or establishes how a person experienced it.

### Verify a full spectral sidecar

**Treat a full sidecar like the recording itself.** It carries enough information to recover the PCM samples and can be much larger than the WAV. Run this in the same shell as the quick start so that `$demo` still points to the small fixture.

```bash
uv run --no-project python -m aipap analyze-v0.2 "$demo/fixture.wav" \
  -o "$demo/full.json" --sidecar "$demo/spectra.ndjson"
uv run --no-project python -m aipap verify-sidecar-v0.2 "$demo/full.json" "$demo/spectra.ndjson"
cmp "$demo/percept.json" "$demo/full.json"
```

The verifier reconstructs the samples internally and prints the same percept digest as before. A silent `cmp` with exit status zero confirms that requesting a sidecar left the compact packet byte-identical.

<details>
<summary>Sidecar format, reconstruction and output safety</summary>

The `qsol-map-spectral-sidecar-v0.2` stream contains a header, all short rows, all long rows and a receipt trailer. Each UTF-8 NDJSON record ends in one LF byte. Each coefficient is a triple of decimal strings `["real","imag","power"]` satisfying `power = real² + imag²`.

The verifier checks positions, order, arithmetic, matrix hashes and receipts. It inverts both transforms, checks overlapping windows and padded tails, and requires one shared PCM16 waveform. It then checks the PCM digest, frozen short percept, long events, transients and channel relationships. RIFF metadata cannot be recovered from PCM alone.

The v0.2 CLI rejects aliases between its input, packet and sidecar. It writes through reserved file handles. A failed multi-file write can leave partial output. For stream positions, newline handling, partial writes and writer validation, see [sections 11–12 of the specification](spec/AIPAP-MULTIRES-v0.2.md#11-optional-full-spectral-sidecar).

</details>

## How AIPAP measures sound

The short transform samples changes more often. The long transform separates frequency bins more finely. Both use integer triangular windows, fixed Q15 twiddle tables and exact Python integer arithmetic.

| Transform | Window | Hop | Retained bins | Bin spacing at 48 kHz |
|---|---:|---:|---:|---:|
| Frozen v0.1 short | 256 samples | 128 samples | 0–128 | 187.5 Hz |
| v0.2 long | 1,024 samples | 512 samples | 0–512 | 46.875 Hz |

The v0.2 profile `qsol-map-multiresolution-v0.2` carries forward the v0.1 percept and matrix hashes and adds `qsol-map-fixed-fft-1024-v0.2`. The original `qsol-map` identifiers preserve compatibility with earlier records.

- **Frequency support.** Long bin `k` represents `k × sample_rate / 1024` Hz. All represented bins through Nyquist are retained. The packet groups power below 20 kHz, from 20 to below 40 kHz, and from 40 kHz through Nyquist where available. Sample rate alone cannot establish the physical bandwidth of a recording chain.
- **Energy rises.** A short frame qualifies when `current > previous` and `2 × current >= 3 × previous`. A rise from zero has a null ratio. The packet counts qualifying transitions and lists up to 16 of the strongest. A sustained sound can trigger this rule repeatedly.
- **Channel relationships.** Each pair retains signed dot products, channel energies, sum and difference energies, and squared zero-lag correlation when defined. These describe relationships between sample sequences. Spatial position and perceived width need further evidence.

<details>
<summary>Compact verifier rules for implementers</summary>

The [v0.2 specification](spec/AIPAP-MULTIRES-v0.2.md) defines the exact FFT schedule and table reconstruction in sections 4–4.1. Identity-bearing JSON excludes floats. Large integers use bounded canonical decimal strings. The verifier rejects negative zero and Boolean values in integer fields.

**Transform constraints.** Section 4.2 derives per-bin coefficient divisors from the frozen butterfly graph. These constrain reported real and imaginary components, aggregate power including multi-event sums, and the event total and weighted power. The total-power divisor is `2^64`. Exact endpoint square checks and the bounded two-square filter apply to single-event aggregates. Divisibility also survives summation.

**Omitted power.** Section 5.1 requires one joint allocation of residual power across events and bins after accounting for selected cells, deterministic ties and cutoff capacities. Integer max-flow checks feasibility. Separate bounds constrain each event’s spectral centroid.

**Transient consistency.** Sections 7–7.1 check frame bounds, ties, adjacent energies, omitted-candidate capacity and total positive energy changes. If every covering long frame has zero energy, all short-frame transient summaries must also be empty or zero.

**Channel consistency.** The complete Gram matrix must be positive semidefinite with rank at most the source frame count. Short sources also require signed PCM16 samples consistent with their endpoint and energy evidence. Section 8.2 requires a shared assignment across channels for complete three- and four-frame sources. Separate pairwise solutions cannot establish that joint assignment. Sections 8–8.1 cover the shorter cases and the mono three-frame check.

</details>

## From measurements to meaning

AIPAP keeps five kinds of evidence separate. Each answers a different question.

| Layer | Question | Current scope |
|---|---|---|
| L0 · Source | Which bytes and samples did we receive? | WAV and PCM identities, rate and channel count |
| L1 · Acoustic observation | What does the specified analysis measure? | Implemented v0.1 and v0.2 profiles |
| L2 · Learned representation | How does a particular model encode the signal? | Planned receiver with separate model and token identities |
| L3 · Interpretation | What instrument or musical pattern might explain it? | External interpretation |
| L4 · Human report | What did a listener report under stated conditions? | Separate listening evidence |

AIPAP makes no claim that an AI has subjective auditory experience. A future learned receiver could follow work such as [SoundStream](https://arxiv.org/abs/2107.03312). The repository includes no learned codec, model weights or codebooks.

[Architecture](docs/ARCHITECTURE.md) · [Claim boundaries](docs/CLAIM_BOUNDARIES.md) · [Guide for AI assistants](README4AI.md) · [Roadmap](ROADMAP.md)

## Tests and compatibility

Run the reference suite and the local benchmark from the repository root.

```bash
uv run --no-project python -m unittest discover -s tests -v
uv run --no-project python scripts/benchmark_v02.py
```

The suite covers golden vectors, replay, malformed inputs, contradictory evidence, sidecar reconstruction, output aliases and the published research tables. The benchmark records the environment, timings and percept hash for a generated fixture. Timings apply to that environment.

<details>
<summary>Frozen v0.1 commands and regression hashes</summary>

The original profile `qsol-map-fixed-fft-v0.1` remains available for existing records.

```bash
uv run --no-project python -m aipap analyze input.wav -o percept-v01.json
uv run --no-project python -m aipap verify percept-v01.json
```

The fixtures use different signals. Each digest belongs to its own test input.

| Fixture | Expected percept SHA-256 |
|---|---|
| [v0.1 · 384 samples at 48 kHz](tests/test_analysis.py) | `e7ec380529d01790981e819bf5f33f8c251a6c89caafe19458b9053ae573b49c` |
| [v0.2 · 1,408 samples at 96 kHz](tests/test_multiresolution.py) | `c167694d60661ceac1d01d6504cbd8b5db77286ce09b28a342629b03046735d7` |

[Core specification v0.1](spec/AIPAP-CORE-v0.1.md) · [Multi-resolution specification v0.2](spec/AIPAP-MULTIRES-v0.2.md)

</details>

## Research lineage and citation

[QSOL-IMC](https://qsol-imc.com/) connects three parts of this investigation. [SONIFICATION](https://github.com/QSOLKCB/SONIFICATION) defines reproducible symbolic events and mappings. AIPAP measures the supplied recordings. [INVARIANT](https://github.com/QSOLKCB/INVARIANT) provides a method for testing which properties survive a stated transformation.

The implementation also draws on [SPECTRAL](https://github.com/QSOLKCB/SPECTRAL) for signal processing, [E8_MUSIC](https://github.com/QSOLKCB/E8_MUSIC) for source-to-signal provenance and [OPT](https://github.com/QSOLKCB/OPT) for correctness-preserving optimisation.

For research use, cite [AIPAP](CITATION.cff) and include the revision, profile identifier and percept SHA-256 used in your experiment.

© 2026 Trent Slade / QSOL-IMC · [Apache License 2.0](LICENSE)
