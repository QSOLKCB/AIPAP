# The Musical Invariant: Temporal, Melodic and Structural Correspondence Under Generative Musical Transformation

QSOL-IMC research programme  /  INV-011  /  Working manuscript  /  13 December 2026

## Abstract

Can a supplied sonification be identified in a finished song after its tempo, pitch or arrangement changes? We distinguish two questions. Given the pairing of events, which transformations preserve their relationships? Given two recordings, can we establish such a pairing?

For strictly increasing, paired times, the complete vector of normalized coordinates characterizes a single positive affine change of clock. Ratios of positive frequencies similarly characterize a common frequency multiplier. These established identities supply exact tests on symbolic scores. Neither identity finds events in a mixture.

In a controlled laboratory of four scores and 72 rendered cases, a joint timing and pitch rule correctly selected the source in 34 of 41 queries with exact symbolic matches. Absolute zero-lag waveform correlation selected 21 under its own cutoff. The joint rule also accepted four deliberately non-affine pairs and lost seven exact matches. In three artist-reported source and composition pairs it abstained throughout. A second method for continuous sound ranked a distractor first in every case.

## The local result

The most informative positive observation is short. In three selected passes of Pursuit Night, the first two relative pitch intervals were within 21 cents of the supplied phrase. In the fourth, both errors exceeded 125 cents. The following interval differed by over 115 cents in every pass. Selected after inspection, this is a candidate fragment for prospective work.

## Scope

The recordings are development material. The analyses address measurable relationships between files. The generation process, the mathematical ancestry of the recordings and listeners' experiences remain unverified. A prospective protocol is frozen. Its held-out and model lanes are unexecuted.

---

# When two clocks agree

## Temporal ratio preservation

Fix corresponding events with strictly increasing real times t[0] through t[n-1], n at least two. Replace every time t by F(t) = at + b with a positive. Each gap gains the same factor a. For any three times x, y, z with x different from z, the common offset disappears and the scale cancels.

    (F(y) - F(x)) / (F(z) - F(x)) = a(y - x) / a(z - x) = (y - x) / (z - x)

The sign of each gap is preserved. Negative a would reverse order while preserving the ratio. Zero a destroys the anchors. Applying a second clock G(t) = ct + d gives G(F(t)) = cat + cb + d. The inverse is (t - b)/a.

## The converse

Let D be the span from first to last event. Set u[i] = (t[i] - t[0])/D. The preceding identity preserves every coordinate. Conversely, if s has the same ordered vector and span E, then s[i] = s[0] + E u[i]. This forces a = E/D and b = s[0] - a t[0]. Thus vector equality is necessary and sufficient. Any increasing vector from zero to one gives a unique reconstruction once the endpoints are specified. Prefix sums of normalized consecutive gaps recover the same vector.

Two events always fit. A triple can agree while a fourth event drifts. Deleting opposite endpoints of (0,1,2,3) yields (0,1,2) and (1,2,3). They fit perfectly, even though index pairing assigns different events to each other. Quantising half of (0,2,5,9) down to integer ticks changes the first interior coordinate from 2/9 to 1/4.

## The pitch counterpart

For positive frequencies, multiplying every f by the same positive factor preserves every directed ratio f[j]/f[i]. Equality of ratios to the first pitch forces the common multiplier. Adjacent ratios suffice by telescoping products. A uniform octave shift therefore passes. Doubling one note generally changes adjacent intervals. Replacing a fundamental with a harmonic can mimic that error. Rising contours alone discard interval size.

A repeated motif can be tested on contiguous subsequences by renormalizing time within each one. Inserting a note can destroy this joint signature while leaving a shorter motif intact. Together, the gap and ratio sequences characterize paired scores under these two independent global changes. They say nothing about timbre, dynamics, events between samples or the identity of the players.

---

# Three original comparisons

## A replay of the supplied files

All six SHA-256 file identities matched the AIPAP v0.3.0 archive. We checked decoded stereo PCM and WAV hashes at 48 kHz, regenerated the six compact observation packets and replayed the numerical comparisons, including controls. The artist supplied the pairings. We have no event-to-render certificates. The separate ETQ-303 workbook check reproduced its 303-event traversal and 5,364 lifted edges. It supplies no mapping to these recordings.

| Pair | Source | Max abs. r | Peaks of 16 | Shifts at least as high |
| --- | ---: | ---: | ---: | ---: |
| NGC 3603 | 28 s | 0.02568 | 3 | 5 / 24 |
| Pursuit Night | 32 s | 0.05399 | 2 | 15 / 24 |
| Ride On | 120 s | 0.00651 | 0 | 24 / 24 |

Table 1. Whole-source, native-speed waveform search over corresponding song channels. Peak comparisons use equal-length openings and a 20-cent tolerance. Controls shift the source peaks by each nonzero integer semitone from -12 through +12.

The third strongest separated source peak of NGC 3603 was 496.14 Hz. The song opening peaked at 495 Hz. Five shifts tied or beat the three original matches. An isolated near-match has limited identifying power.

## Ride On and the choice of boundary

The timing test compared upper-band change envelopes at every complete alignment. Each of 119 alternative orders of five equal source blocks received the same search. After removing ten seconds at each end, we formed new blocks and repeated all comparisons.

| Song against Ride On source | Full r | Alternatives | Trimmed r | Alternatives |
| --- | ---: | ---: | ---: | ---: |
| Ride On | 0.05145 | 1 / 119 | 0.04469 | 30 / 119 |
| Pursuit Night | 0.03899 | 83 / 119 | 0.04141 | 12 / 119 |
| NGC song (test) | 0.03373 | 84 / 119 | 0.03627 | 72 / 119 |

Table 2. Counts include ties. After trimming, the mismatched Pursuit Night comparison ranked better despite a lower absolute correlation. These descriptive ranks depend on the analysis window. No exchangeability assumption or probability of derivation is asserted.

---

# How far does the phrase travel?

## Pursuit Night

The source has prominent periods near 250 and 500 ms. In the song they are near 214 and 428 ms. Treating the shorter period as an eighth note suggests 120 and 140 BPM, respectively. Other metrical readings remain possible. These periods motivate a duration multiplier of 6/7.

The archived analysis imposed sixteen steps at 250 ms in the source and 3/14 s in the song. Each step used a Hann window and the strongest 80-155 Hz component on a zero-padded 0.5 Hz grid. We used the four group medians, each covering four steps. Equal normalized boundaries follow by construction. They cannot confirm that performed onsets followed the imposed clock.

| Start | Group 1 | Group 2 | Group 3 | Group 4 |
| --- | ---: | ---: | ---: | ---: |
| Source 0 s | 110.00 | 130.00 | 146.00 | 98.00 |
| Song 7.34 s | 109.50 | 129.50 | 145.25 | 90.25 |
| Song 10.77 s | 110.00 | 129.00 | 146.00 | 108.75 |
| Song 14.20 s | 108.75 | 130.00 | 147.75 | 92.75 |
| Song 17.63 s | 110.75 | 121.00 | 146.25 | 108.50 |

Table 3. Measured medians in Hz. The first three source groups suggest A, C and D. Note names are interpretations of estimates. A spectral maximum need not be the fundamental.

## Testing relative intervals

For adjacent medians we computed 1200 log2 of the song ratio divided by the corresponding source ratio. A uniform frequency multiplier would give zero throughout under error-free measurement.

| Pass | First interval | Second interval | Third interval |
| --- | ---: | ---: | ---: |
| 1 | +1.2 | -2.2 | -133.7 |
| 2 | -13.4 | +13.4 | +180.2 |
| 3 | +19.8 | +20.6 | -115.9 |
| 4 | -136.0 | +127.2 | +173.2 |

Table 4. Signed differences in cents. The fourth pass still rises twice, concealing the weakened middle component if only contour is retained. Grid spacing supplies no error bar. Post hoc phrase selection and possible harmonic competition limit the inference.

---

# A laboratory with known answers

## Construction and measurement

We fixed four eight-event scores with the same pitch histogram. An integer oracle tested time determinants and every pitch cross-product before any audio was rendered. The joint symbolic signature agreed throughout. Independently, the rational time reference passed 7,350 transformed triples and 14,400 ordered sequence pairs from an integer grid. Finite testing checks implementation. The general result follows from the derivation.

We rendered 18 interventions per score at 8 kHz using deterministic triangle waves. The cases include a copy, global tempo and pitch shifts, their combination, changes in level, silence, local drift, two noise levels, edits, a motif swap, octave and harmonic controls and an unrelated permutation. Swapping identical motifs preserves one complete score. Of 72 logical cases, 68 have distinct WAV hashes. Counts describe this construction and reuse related material.

The attack detector groups consecutive 10 ms energy frames. Each run must sustain an 80 ms dominant-frequency probe. We compare normalized inter-onset gaps and directed intervals in cents. The joint rule requires at least four events, equal counts and bounded global scales. Its cutoff permits a maximum gap error of 0.04 of the span and a maximum adjacent interval error of 55 cents. We require scores of at least 0.50 for the joint rule, 0.60 for absolute correlation and 0.90 for spectral cosine. The winner must lead any runner-up by at least 0.05.

| Method | Top 1 | Top 2 | Correct | Ambiguous | Abstained |
| --- | ---: | ---: | ---: | ---: | ---: |
| Joint intervals | 34 | 36 | 34 | 0 | 7 |
| Absolute waveform | 30 | 31 | 21 | 0 | 20 |
| Spectral cosine | 26 | 29 | 0 | 33 | 8 |

Table 5. Each row covers the same 41 queries with exact symbolic matches and three distractors each. Top ranks precede cutoffs and penalize ties. No method made an accepted wrong choice in this subset. The simple waveform baseline has no lag search. The matching pitch histograms challenge spectral discrimination by design.

## Where each method wins

The joint rule correctly accepted all 16 tempo, transposition and combined cases. Waveform correlation ranked nine first but accepted none. For the eight high-noise and harmonic overlays, waveform correlation correctly accepted all eight. The joint rule accepted just one. Neither method dominates across disturbances.

---

# Failure under transfer

## A tolerance can admit an exact counterexample

Across all 288 source-query pairs there were 41 exact joint matches and 247 negatives. Moving one onset by 15 ms broke affine equivalence in all four parent scores. The joint rule accepted all four, its only false hits. Forty-six other negatives lacked a joint score. Heavy noise removed four positives from eligibility. A louder third harmonic disrupted three more. Reporting only eligible pairs would hide important failures.

| Method | Positive hits | Negative hits | Missing positives | Missing negatives |
| --- | ---: | ---: | ---: | ---: |
| Joint intervals | 34 / 41 | 4 / 247 | 4 | 46 |
| Absolute waveform | 21 / 41 | 20 / 247 | 0 | 0 |
| Spectral cosine | 33 / 41 | 223 / 247 | 0 | 0 |

Table 6. Pairwise threshold crossings precede any margin rule. The three cutoffs are engineering choices. The comparison does not equate false-positive operating points or establish statistical superiority.

## Applying the rule to finished music

Using distinct, hashed 8 kHz derivatives, we compared each four-second opening with eleven windows of each finished song. The source event counts were 1, 16 and 2 for NGC 3603, Pursuit Night and Ride On. No song window produced 16 qualifying attacks. The joint rule returned no score for any of the nine pairings. Both simple baselines abstained too. Moving all windows 250 ms later preserved those failures.

We then tried a secondary low-band search for sustained mixtures. It fit a common pitch offset across sixteen cells, penalized differences in relative level and searched five duration factors over 145 starts. It yielded scores for every pairing. All winners were below the secondary cutoff of 0.50, and every winner was a distractor at both boundaries.

| Song | Reported source | Best other | Winning other source |
| --- | ---: | ---: | --- |
| NGC song (test) | 0.299 | 0.377 | Ride On |
| Pursuit Night | 0.175 | 0.372 | NGC 3603 |
| Ride On | 0.224 | 0.304 | NGC 3603 |

Table 7. Secondary scores at the original boundary. The larger search and broader 80-400 Hz band give this follow-up a different target from the selected Pursuit Night comparison. No general identification claim survives.

---

# A prospective test

## Evidence still needed

Freeze the source code, score definitions, thresholds and custody procedure before collection. In each of four matched blocks, compare four new compositions against four unseen sources. Match synthesis family, source length, tempo bin and pitch register. Assign one request per block to each of four conditions covering unchanged tempo and pitch, tempo change alone, transposition alone and both. Record what was requested separately from what was realized.

An independent custodian retains the salted key. The analyst commits all scores before unblinding. The primary endpoint is the number of correct joint decisions among sixteen queries. Report top-1 and top-2, false hits among the 48 distractor pairs, ambiguous decisions, missing scores, abstentions and sensitivity to the shifted boundary. Report the differences from both baselines and retain every failure. A rehearsal using known copies exercised the software only.

## Evidence layers

File hashes and decoded samples bind the signal. Deterministic spectral observations and auxiliary features describe measurements under their own rules. A learned representation would require independent evidence of the model and encoding. No such tokens were observed. The optional blinded model lane would seal verbal hypotheses and proposed pairings before comparing them to measured hits. Instrument labels, musical intent and listener experience require separate evidence. No listening panel or audio model was used here.

## Conclusion

A clock change has a complete exact test once events are paired. The hard empirical problem is establishing that pairing. The local rising figure deserves follow-up because its first two intervals recur and its continuation repeatedly diverges. Automatic retrieval on the three exploratory compositions failed. The frozen design leaves that failure visible and gives future recordings a separate test.

## Research materials

The QSOLKCB repositories contain the AIPAP v0.3.0 archive under research/musical_invariants, the new methods and receipts under research/musical_ii, and the derivation in INVARIANT PR 16. SONIFICATION documents the ETQ-303 event protocol separately. Exact revisions, commands, numerical tolerances and exclusions accompany this manuscript in the dossier. The prospective study and Astra lane remain NOT RUN. AI assistance was used for implementation, checks and drafting. This working manuscript awaits review.
