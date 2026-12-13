# The Musical Invariant II

[Working manuscript](manuscript.md) · [Frozen prospective study](protocol.md) · [Revisions](receipts/revisions.json) · [Environment and replay](receipts/execution.json) · [Historical archive](../musical_invariants/README.md)

**Main result.** With fixed event correspondence, equality of the complete normalized time vector characterizes positive affine equivalence. The joint pitch and time method identified 34 of 41 exact synthetic matches by its decision rule. On all three development recordings it abstained. A secondary search ranked a distractor first for each. A general invariant of generative music remains unestablished.

This is an offline research directory. Neither method produces an AIPAP percept. It changes no released profile, FFT, schema, serializer, digest domain, sidecar, proof or historical gate. Numerical DSP packages are optional and used only for the original comparisons. AI assistance was used in drafting, implementation and verification.

## Chain of evidence

- The [release](https://github.com/QSOLKCB/AIPAP/releases/tag/v0.3.0) and AIPAP main resolved to commit `916d72eb3058af3d5e29f114d99a2e3f31737432`, tree `58b4e4b10fb44baac761504666b805ae9ddabbde`. All six supplied recordings matched their archived file, decoded WAV and PCM commitments. The recorded [replay output](receipts/replay.txt) follows fresh offline packet generation and a separate verification with the original measurement code. No downloads of songs, substitutions or uploads. Six compact packets stay private. Full spectral sidecars were outside the replay.
- The [original three records](../musical_invariants/) retain the exact per-channel and pitch controls, 120 Ride On scores and mismatched and trimmed summaries. The original archive checksum list and its own hash are bound in [execution.json](receipts/execution.json). The submitted ETQ-303 metadata snapshot was available separately from the Internet Archive upload. Replaying the pinned workbook and deposit verifies that lineage alone. The [SONIFICATION event protocol](https://github.com/QSOLKCB/SONIFICATION/blob/2ca65c6540d7051a77ed571b83f5a9df453094ec/docs/ETQ_V3_EVENT_PROTOCOL.md) does not bind events to any of these files.
- [INV-011](https://github.com/QSOLKCB/INVARIANT/blob/1be1c55a3c058f17dc8d7163b945d8caa6581bae/invariants/INV-011.md) supplies the exact time derivation and rational implementation. This repository uses an independent adjacent-gap representation in [symbolic.py](symbolic.py), with [integer product controls](fixtures.py). There is no import or run-time dependency on INVARIANT and no additional invariant ID.
- [Revision bindings](receipts/revisions.json) distinguish observed default heads, the historical tag, the tested implementation, cost code and the separate math PR. The final dossier commit contains additional documentation and receipts. Verify the current PR head and tree separately before review. Any changed commit requires a fresh review even at equal tree. The frozen release gate remains scoped to its own tag.
- Historical pairings, generation history and interpretation of voices were supplied or reported. File matches, auxiliary numerical replay, exact references, simulations, exploratory comparisons and the plumbing rehearsal were executed. Possible melodic resemblance is an inference. The prospective study, model lane, formalization of INV-011 and human listening panel are **NOT RUN**.

## Claims and counterexamples

| Evidence | Supported scope | Unresolved or rejected |
| --- | --- | --- |
| Exact score | Fixed correspondence, positive affine time and global positive pitch scaling | Unknown correspondence, arbitrary local warp, transposition of just one note |
| Symbolic motif | Equal contiguous signatures, including overlapping occurrences | Equal contour can hide different intervals. Reordering identical motifs is invisible |
| Acoustic estimates | Fixed windows, 8 kHz derivatives and declared tolerances | Four 15 ms perturbations pass despite exact failure. Octave and harmonic swaps can break a match |
| Synthetic retrieval | Joint rule beats the simple baselines in accepted count on this construction | Heavy noise and partial substitution favor waveform matching. Thresholds are uncalibrated |
| Development recordings | Local post hoc pitch correspondence and boundary-sensitive ranks | Global source identification, significance, causal derivation and ETQ preservation |
| Learned representations | No token measurements collected | Token identity, latent invariance and model internals |
| Semantic interpretation | Model suggestions could generate hypotheses | Instrument identity, causal understanding or author intent from a score |
| Subjective evidence | No listening panel collected | Human similarity, auditory consciousness or model-to-human agreement |

## Measurement contract

### Symbolic layer

A score has strictly increasing integer or rational times and positive integer or rational frequencies. The key consists of consecutive gaps divided by the endpoint span and consecutive directed frequency ratios. Its length retains cardinality. The direction sign of each ratio relative to one gives contour. All occurrences of each four-event key are retained by starting index. The separate time oracle cross-multiplies against the first gap, the pitch oracle compares every directed pair by integer products. A missing or inserted event fails the complete pairing contract. No time alignment is inferred by the exact functions.

### Synthetic layer

[truth.json](receipts/truth.json) records 72 case IDs, event lists in milliseconds and Hz, contour, motif starts, level, noise, seed, harmonic intervention and all expected relationships. It is written before rendering. IDs combine a score letter with an intervention under this versioned design. The truth digest binds parameters. Repeated WAV hashes are allowed because logical interventions can coincide. Repeated case names are rejected. Every source shares a pitch histogram and onset schedule. The fixture families deliberately favor a test of ordering.

Four-second mono 8 kHz PCM16 WAVs use 960-sample phase-reset integer triangle oscillators at each onset, without overlapping tones. Time gaps scale by 4/5 or 5/4 about the first event and pitch by 6/5 in the transposition cases. The combined case uses 4/5 and 6/5. The third harmonic component is added to the second tone while preserving its score. Noise uses the explicit 32-bit recurrence in [fixtures.py](fixtures.py), seeded 11011 through 11014. The expected relationship concerns event onsets and pitches. Tone duration is fixed.

[synthetic.json](receipts/synthetic.json) retains every WAV hash, measured event sequence in samples and Hz, maximum normalized gap and cents errors against the parent where defined, and all 288 pair scores. The four unrelated permutations intentionally reuse the same negative melody. One swap of identical motifs is a positive control. The 41 exact-positive queries include simple copies. Cases are dependent and descriptive.

### Separated attacks

[profile.py](profile.py) evaluates 10 ms frames whose sum of squares reaches both 80 × 50² and one thirty-sixth of the window maximum. Keep the first sample of each above-threshold run lasting at least 80 ms. Select the highest Goertzel power in its first Hann-weighted 80 ms over 75 to 1000 Hz in 5 Hz steps. Resolve exact ties downward. A grid maximum estimates a component. It is sensitive to harmonics, short notes, recording level, simultaneous sources and noise. If each individual estimate were within e cents of its target, the difference of two measured intervals could err by up to 4e cents by the triangle inequality. No such error guarantee is assumed.

Use at least four events, equal counts, a query/source span ratio in [2/3, 3/2] and a first-pitch ratio in [1/2, 2]. Compare by index. Let G be the maximum absolute difference of normalized gaps and P the maximum absolute difference of successive pitch intervals in cents. The joint score is 1 / (1 + max(G / 0.04, P / 55)). Ineligible comparisons are null. The compact representation stores events so interval, span and register constraints can all be recovered. The waveform score is absolute zero-lag Pearson correlation of equal windows. The spectral score is cosine similarity of summed rectangular 40 ms frame powers at 75 to 1000 Hz in 25 Hz steps. Undefined scores stay null. These are simple baselines, distinct from the historical full-lag waveform search.

Synthetic evaluation compares one whole window. [Development search](development.py) explicitly derives and separately hashes 25 seconds of 8 kHz left-channel PCM from verified originals by a six-sample box average with floor division. This can alias or discard stereo information. The [fixed search](search.py) uses 4 s sources and eleven song windows, then shifts both boundaries by 250 ms. [All trials](receipts/development.json) include event counts via the stored event lists. The separate Pursuit Night interval calculation uses the archived group medians. The archived times were selected after inspection.

### Continuous mixtures

After total abstention we evaluated a second method, [dense.py](dense.py), on the same development set. It uses 80 ms Hann probes every 25 ms in 80 to 400 Hz at 5 Hz spacing. In each of sixteen equal cells take the median peak pitch and median windowed RMS level at the nearest probe centers to the three interior quarter points. Reject phrases with any median level below 50 PCM units or a pitch range below 100 cents. The fitted transposition is the median cell difference in cents, limited to one octave either way. Let M be the mean absolute cents residual and V half the L1 distance between level vectors each normalized to unit sum. Score 1 / (1 + M / 100 + V / 0.5). This tests structure on an imposed grid. It cannot verify an onset-time invariant.

Keep [every score](receipts/secondary.json) including nulls for duration factors 3/4, 6/7, 1, 7/6 and 4/3. Within each scale search 145 starts in eighth-second steps from 0 to 18 s plus the fixed boundary shift. Earliest tied alignment wins within scale. Candidate scoring takes the maximum. The two acoustic methods have different search budgets. For all methods see [protocol.md](protocol.md) for cutoffs, abstention and ranking. No threshold was calibrated on blind outcomes.

### Resource measurements

[Combined timings](receipts/cost.json) and [per-method observations](receipts/feature-costs.json) are independent of correctness. The latter measured each of 72 queries once, in fixed order against four precomputed candidates, after loading PCM. All events and rounded scores were checked against the earlier receipt. Host-specific median elapsed observations follow.

| Representation | Size | Extraction | Four comparisons |
| --- | ---: | ---: | ---: |
| Separated events, compact JSON plus LF | 95 B median | 22.981 ms | 0.0193 ms |
| PCM16 payload | 64,000 B | already decoded | 10.862 ms |
| 38 powers, nominal binary64 payload | 304 B | 34.869 ms | 0.0175 ms |

The WAV container adds 44 bytes. Sizes exclude object overhead and provenance. Extraction can cost more than direct comparison. Cache effects, different representations, ineligible short circuits, fixed order and one machine limit comparison. No speedup or lossless compression is claimed.

## Reproduce offline

Use a complete checkout, Python 3.12 and uv. All code below runs from the repository root in Bash. The Python-only lane needs no numerical wheels, media or network. Always use a fresh output directory. Preserve failures and keep diagnostics separate. The checksum list covers this directory and the three new test modules except for the list itself.

```bash
set -euo pipefail
export UV_OFFLINE=1 UV_PYTHON=3.12
out=$(mktemp -d)
d=research/musical_ii
sha256sum -c "$d/SHA256SUMS"
(cd research/musical_invariants && sha256sum -c SHA256SUMS)
uv run --no-project python -m unittest discover -s tests -v
uv run --no-project python -m research.musical_ii.lab "$out/lab"
cmp "$out/lab/truth.json" "$d/receipts/truth.json"
cmp "$out/lab/synthetic.json" "$d/receipts/synthetic.json"
uv run --no-project python -m research.musical_ii.costs "$out/costs.json"
uv run --no-project python -m research.musical_ii.rehearsal "$out/rehearsal"
```

Rehearsal uses only labelled synthetic copies with unique trailing markers. It checks the command path including unblinding and has no value as a retrieval estimate. Performance samples will change. Exact WAV generation uses integer signals. Auxiliary binary64 results can vary across platforms. Retain a mismatch as a distinct run.

The real lane requires the exact six private files named in the [archive](../musical_invariants/README.md), FFmpeg and locally cached NumPy 2.3.5 and SciPy 1.17.0 for the original measurements. Set INPUTS and ETQ to private directories. The latter contains the seven deposit files and original 21494678.json. If unavailable mark the affected lane NOT RUN. The original replay uses strict file hashes, exact non-floating fields and its published tolerances of 1e-9 absolute and relative. A different decoder or a re-encode must not silently pass under a new identity.

```bash
uv run --no-project python -m research.musical_invariants.check_archive "$ETQ"
uv run --no-project --with numpy==2.3.5 --with scipy==1.17.0 \
  python -m research.musical_invariants.check_dsp
uv run --no-project --with numpy==2.3.5 --with scipy==1.17.0 \
  python -m research.musical_invariants.replay "$INPUTS" "$out/packets" --measure \
  > "$out/replay.txt" 2> "$out/diagnostics.txt"
cmp "$out/replay.txt" "$d/receipts/replay.txt"
for lane in development secondary; do
  uv run --no-project python -m "research.musical_ii.$lane" "$INPUTS" "$out/$lane.json"
  cmp "$out/$lane.json" "$d/receipts/$lane.json"
done
```

[The blind protocol](protocol.md) binds a future cohort to [prospective.json](prospective.json), a separate prediction channel and the exact frozen implementation. Its freeze SHA-256 is `06606b21c5b1c877e68b4b5dd3543595f6d8625e263b886fbb71d7285853abc5`. No model call, external generation or listener study is needed to replay this dossier.
