# The musical invariant

**Three exploratory studies • Trent Slade / QSOL-IMC • 13 December 2026**

Can we recognise a sonification in a finished song when the arrangement, tempo and vocals change? The clearest local resemblance is the rising figure in *Pursuit Night*. The strongest apparent timing result in *Ride On* weakens when the window changes. None of the three pairs establishes an invariant of generative music.

## Recordings and provenance

| Supplied sonification | Finished file | Published song by Trent Slade | Evidence |
|---|---|---|---|
| NGC3603_E8_Fractal_Sonification.wav | test.mp3 | [test on Suno](https://suno.com/s/CHvVOCY5yUSNqBwo) | [NGC 3603](ngc.json) |
| pursuit-night-shift.mp3 | Pursuit Night.mp3 | [Suno](https://suno.com/s/LZYBjqUtjUe7oM3M) · [YouTube](https://www.youtube.com/watch?v=LrFE0bzP0VE) | [Pursuit Night](pursuit.json) |
| source.mp3 (embedded title `akashic_sonification`) | Ride On.mp3 | [Suno](https://suno.com/s/JqUG3szveCOqZciN) · [YouTube](https://www.youtube.com/watch?v=h46VPcjxUVs) | [Ride On](ride.json) |

The artist supplied these pairings and reported the same voice for the first two songs and no personal vocal input for *Ride On*. All three songs contain vocals. Voice identity was outside the study. The first song's embedded title differs from the public title. Each Suno share page resolved to the song UUID embedded in its finished MP3. The two YouTube titles and displayed durations agree at player precision. These checks establish publication references. Only the six submitted files were measured.

All six inputs contain Suno metadata. “Source” denotes the supplied comparison recording. Original render bytes, event-to-render receipts, generation settings and causal attribution remain unverified. The source recordings may themselves be exports. Stream downloads may differ. This deposit contains hashes and selected aggregates, with audio, complete packets and spectral sidecars excluded.

## What the measurements show

| Pair | Source and equal-length song opening | Full song | Largest absolute waveform r | Peak matches out of 16 | Shifts tying or beating that count out of 24 |
|---|---:|---:|---:|---:|---:|
| NGC 3603 | 28 s | 236.80 s | 0.02568 | 3 | 5 |
| Pursuit Night | 32 s | 231.60 s | 0.05399 | 2 | 15 |
| Ride On | 120 s | 270.68 s | 0.00651 | 0 | 24 |

The waveform search uses each entire source against its entire song, at native speed. The pitch test uses equal-length openings. The low correlations give little support for a prominent intact copy at the original speed. They leave shorter samples, quiet layers, altered timing and rearrangement open.

### NGC 3603

The source's third strongest separated peak is 496.14 Hz. The opening of *test* has its strongest peak at 495 Hz, about four cents lower. Five shifted comparisons tie or exceed the original three matches. The nearby pitch is a useful listening cue with limited discriminatory value. A peak near 430.96 Hz in the supplied WAV describes that render alone.

### Pursuit Night

Listen to 0–4 s of the source and 7.34–10.77 s of the song. The strongest low-frequency components rise through roughly A, C and D, then diverge. In the last group the source sits near G while the song moves from near F towards G. The source has recurring intervals of 250 and 500 ms. The song has strong periods near 214 and 428 ms. An eighth-note interpretation suggests roughly 120 and 140 BPM. Other metrical readings are possible.

| Selected start | First three group medians in Hz |
|---|---|
| Source 0 s | 110.00 · 130.00 · 146.00 |
| Song 7.34 s | 109.50 · 129.50 · 145.25 |
| Song 10.77 s | 110.00 · 129.00 · 146.00 |
| Song 14.20 s | 108.75 · 130.00 · 147.75 |
| Song 17.63 s | 110.75 · 121.00 · 146.25 |

The fourth pass weakens the middle-note correspondence. The phrase and step lengths were selected after inspection. Each group contains four steps. A Hann window per step feeds a zero-padded FFT on a 0.5 Hz grid, keeping the strongest 80–155 Hz bin. These are grid estimates with limited resolution. Harmonics can dominate, and similar phrases can occur independently.

### Ride On

The first six seconds of the supplied source include strong components at 108, 162, 216, 324, 432 and 648 Hz. Bell-like attacks emerge around 11.5 s. The finished song opens with alternating plucked and distorted sounds and brings in the low vocal around 0:43. These descriptions are listening interpretations. The song's measured change envelope repeats strongly near 310 and 156 ms. In the separate 2–5.5 kHz peak comparison, 4 of 16 peaks matched and 11 of 24 pitch shifts tied or exceeded that count.

**Does the sequence of bright attacks line up?** For each song we measured the largest positive correlation between its upper-band change envelope and that of the *Ride On* source over every complete alignment. We repeated the search after each of the other 119 orderings of five equal source blocks. This preserves timing inside each block. We then removed ten seconds from both ends of the source envelope and repeated the entire procedure, including new block boundaries.

| Song compared with the same source | Full r | Other orders ≥ original | Trimmed r | Other orders ≥ original |
|---|---:|---:|---:|---:|
| Ride On | 0.05145 | 1/119 | 0.04469 | 30/119 |
| Pursuit Night | 0.03899 | 83/119 | 0.04141 | 12/119 |
| test | 0.03373 | 84/119 | 0.03627 | 72/119 |

[Timing results](timing.json) include the two mismatched songs. The full-length rank looks distinctive but the absolute correlation is small. Trimming changes the rank substantially, and the mismatched *Pursuit Night* then scores better by rank. The test measures all energy changes in this band, including percussion. The ordering counts are descriptive sensitivity checks. No probability of derivation follows from them.

## Evidence boundaries

1. [QSOL-IMC archive](https://qsol-imc.com/#collection-sonification) and [its pinned index](https://github.com/QSOLKCB/QSOL-IMC/blob/f155bfd0bcbb50644eded0b493c98eee3600a419/index.html) identify SONIFICATION revision `2ca65c6540d7051a77ed571b83f5a9df453094ec`. [ETQ-303 v3.0.1](https://github.com/QSOLKCB/SONIFICATION/blob/2ca65c6540d7051a77ed571b83f5a9df453094ec/docs/ETQ_V3_EVENT_PROTOCOL.md) specifies an exact 303-event traversal with symbolic receivers. [Formal model](https://doi.org/10.5281/zenodo.21494678) · [FORMAL-001](https://github.com/QSOLKCB/SONIFICATION/blob/2ca65c6540d7051a77ed571b83f5a9df453094ec/formal/sonification/README.md) · [Proof inventory](https://github.com/QSOLKCB/SONIFICATION/blob/2ca65c6540d7051a77ed571b83f5a9df453094ec/formal/sonification/PROOF_INVENTORY.md). The formal work has bounded coverage. No ETQ origin or formal guarantee is claimed for these recordings.
2. [AIPAP reference](https://github.com/QSOLKCB/AIPAP/tree/4e199215d6108c6e253822b7356dd7c3689af78a) provides six verified v0.2 compact L1 identities. Each case records file, WAV, PCM and percept hashes separately, plus channel relationships and energy-rise counts. The L1 window starts at frame zero and lasts the source duration. A detected rise need not be a played note. No full sidecar verification was performed.
3. [INVARIANT methodology](https://github.com/QSOLKCB/INVARIANT/blob/ccbe80553955ee124d8e02a21eee53e8126ba11b/METHODOLOGY.md) requires a stated domain and transformation. Here the candidate is preservation of ordered pitch or timing structure under a reported generative rearrangement. The transformation is only partially documented. These are post hoc examples with counterchecks. Mathematical proof, implementation equivalence and independent validation remain open.

An audio-capable model can suggest descriptions and candidate timestamps. Those are semantic interpretations. No model token stream, controlled human listening panel, or model-to-human agreement score was collected. A stronger follow-up would freeze features on these examples and rank unseen source candidates against matched distractors, with variation in tempo and pitch specified before generation.

## Reproduce

From the repository root with Python 3.12 and FFmpeg available, put the six exact inputs in a private directory with the filenames above. Keep the packet directory outside the checkout. The original run used Python 3.12.16, FFmpeg 7.1.6, NumPy 2.3.5 and SciPy 1.17.0. The standard tests require no media or optional packages.

```bash
(cd research/musical_invariants && sha256sum -c SHA256SUMS)
uv run --no-project python -m unittest discover -s tests -v

inputs="$HOME/Audio/aipap-inputs"
packets="$HOME/Audio/aipap-packets"
uv run --no-project python -m research.musical_invariants.replay "$inputs" "$packets"

# Optional measurements with locally cached packages
uv run --offline --no-project --with numpy==2.3.5 --with scipy==1.17.0 \
  python -m research.musical_invariants.check_dsp
uv run --offline --no-project --with numpy==2.3.5 --with scipy==1.17.0 \
  python -m research.musical_invariants.replay "$inputs" "$packets" --measure
```

The replay checks the supplied file hashes before use. It decodes MP3 to stereo PCM16 at the original 48 kHz and retains the NGC WAV as supplied. It checks the complete decode and the opening against pinned identities, builds missing packets, then verifies all six. Use an empty packet directory to force regeneration. Decoder builds and WAV headers can change hashes. The optional measurements compare floats at absolute and relative tolerance 1e-9. All other fields compare exactly.

[Measurement code](measure.py) keeps the auxiliary floating-point results outside percept identity. Waveform searches use Pearson correlation per corresponding channel at every sample offset. Other comparisons explicitly average channels. The peak test uses one Hann window per excerpt, ranks local maxima from 20–2000 Hz, requires separation greater than 40 cents, and counts source peaks within 20 cents of a song peak. It shifts the fixed source list by each nonzero whole semitone from −12 through +12. The upper-band variant uses the same rule. Spectral change is the mean positive difference of log-scaled magnitudes in 20 ms Hann windows at 2 ms hops. The timing test drops up to four trailing change samples for equal blocks. Controls search the same offsets as their corresponding original. These analysis choices are independent of the canonical L1 transforms.

## Recovered ETQ-303 deposit

The saved Zenodo record for [10.5281/zenodo.21494678](https://doi.org/10.5281/zenodo.21494678) records publication on 22 July 2026. Its v3.0.1 clarification retains the v3.0.0 runtime and data tables. This is a separate check of the research lineage. The deposit does not supply a mapping to any of the six audio files.

All seven files match the sizes and MD5 values in the submitted record snapshot. All six ZIP members match their standalone copies byte for byte. The original upload manifest covers the PDF, TeX and bibliography. All three SHA-256 values match. [Recovery hashes](ETQ303.sha256) cover those seven files and the metadata snapshot. The snapshot establishes what was recorded at recovery, without asserting current service availability or independently authenticating Zenodo.

The [pinned repository manifest](https://github.com/QSOLKCB/SONIFICATION/blob/2ca65c6540d7051a77ed571b83f5a9df453094ec/docs/etq-303/v3.0.1/UPLOAD_SHA256SUMS.txt) gives different PDF and TeX digests. The uploaded TeX has a pending DOI field. The repository TeX updates three lines about publication and DOI assignment (112, 159, 673). The bibliography matches. Keep the two editions distinct. We did not assume the PDFs have identical contents.

[Independent workbook check](check_archive.py) takes the 101 supplied site labels as its starting point. Dot product 4 on doubled coordinates gives 1,687 base edges. Their three copies plus 303 fibre edges reproduce the complete lifted edge set. For each sequence index n, the verifier computes site n mod 101, fibre n mod 3 and tensor address 3 × site + fibre. It checks all 303 rows including successor, symbolic note lookup, channel, phase exponent and symbol. The last event returns to address zero and the accumulated exponent is 808, divisible by four. Deliberately duplicating a site, event or edge was rejected in separate local checks. This exercise does not rederive the root selector or rerun historical formal proofs.

To check the snapshot, put the original seven files and `21494678.json` together and run the following from the repository root. The script reads the pinned workbook XML directly without saving a modified spreadsheet.

```bash
uv run --no-project python -m research.musical_invariants.check_archive "$HOME/ETQ-303-recovered"
```
