# Prospective protocol • musical-ii-blind-1

**Status** • design frozen before recruitment. No held-out observations. The six
historical recordings, all derivatives, three development pairings and all lab
fixtures are ineligible. No cloud operation is part of this protocol.

## Custody and precommitment

1. Before generation an independent custodian registers the first four eligible
   source blocks, in acquisition order. Each block has four distinct, previously
   unseen sonifications with one synthesis family, the same floor(BPM/10)
   and the same floor(log2(median event Hz / 55)). Require a 25 s source
   and a score with at least four distinct onsets in its first four seconds.
   Choose by metadata only. Every other source in the same block is a
   distractor. Require four blocks even if a small subset looks persuasive.
2. Use one owner-authorized generator and fixed version, settings, prompt
   template and seed policy recorded privately before generation. Ask for a
   composition at least 25 s long that includes material from the opening.
   Randomly permute the four requests within each block once with a recorded
   private seed. Request original tempo and pitch, duration factor 6/7 alone,
   transposition +3 semitones alone, or both. These strata measure responses to
   requests. Actual transformations may differ. Keep the first response to
   every request. Log all attempts, opaque IDs, request text, hashes, tool
   versions, settings, authorization and failures. No retries for poor results.
   Missing or short inputs leave an incomplete cohort. Retain the failed study,
   report the denominator and do not issue the primary endpoint.
3. Use native 48 kHz stereo PCM16 WAV masters, or keep the original bytes
   plus an explicit FFmpeg 8.0.1 decode to that format for native stereo
   48 kHz compressed masters (no resampling or remixing). Preserve and hash
   both stages and the exact commands. Apply development.opening to the
   interleaved decoded PCM bytes. Use just the left channel and floor the
   average of each six consecutive samples over the first 25 s. Pack as
   200000 signed little-endian int16 values. This lossy box filter may alias.
   Reject other formats. The custodian independently verifies all preparation,
   uniqueness and exclusions, including re-encodes and repeated masters.
   Automated checks cover analysis bytes and known hashes only.
4. Use independent random 16-lowercase-hex IDs for every clip. Rename the
   raw derivatives ID.s16le and remove identifying metadata. Shuffle sources
   and songs independently. Keep the key, raw provenance and randomization
   seeds away from the analyst and any model. Only the roster and blinded PCM
   travel to the measurement lane. Bind the entire private provenance ledger
   with its SHA-256. Capture full Git commit and tree of the clean checkout,
   freeze digest, runtime manifest, roster and key commitments before analysis
   in an independent dated record. A trusted custodian is required. Hashes
   alone cannot establish blindness, chronology or authenticity.

The roster contains only the following fields. Example notation is schematic.
Use the keys exactly, replacing each ellipsis with all required entries.

    {"blocks":[{"sources":{"<id>":"<pcm sha256>", ...},"songs":{"<id>":"<pcm sha256>", ...}}, ...],
     "key_sha256":"<sha256 of encoded key>","provenance_sha256":"<sha256 of private ledger bytes>"}

The sealed key has a random secret 32-byte salt encoded as lowercase hex.
Each block is a bijection with one instance of each condition in prospective.json.

    {"salt":"<64 hex>","pairs":{"<song id>":["<source id>","tempo"], ...}}

Use records.encode for study JSON commitments (sorted, compact ASCII JSON
plus one LF, no nonfinite numbers). Use the literal bytes for PCM, code,
the freeze file and private provenance. Bind the exact PR commit separately.
Never replace a mismatching freeze with a recomputed one.

## Frozen decisions

The source opening is four seconds. Search eleven four-second song windows
at 0, 2, …, 20 s. Repeat **all** steps with both starts moved 250 ms later.
The zero-offset joint decision is primary. The shifted grid is a sensitivity
analysis and cannot rescue the primary. Profile equations and limits are in
the accompanying methods and frozen Python sources. The secondary low-band
grid uses its own five time scales and 145 starts spaced 125 ms from 0 to
18 s. It has more search opportunities. No best-of-methods endpoint.

Use the maximum available score over the specified windows per candidate,
rounded at each comparison to nine decimal places. Missing scores cannot
pass or win. Count them separately. Require the stated cutoff (inclusive)
and a margin of at least 0.05 above the next available score. Use the
difference of the nine-place scores in integer billionths. One eligible
candidate can pass alone. Below cutoff or no scores means abstention.
Report sub-margin winners above cutoff as ambiguous. Keep all 16 queries
in the denominator. Top-1 and top-2 use ranks before thresholds with ties
assigned the worst tied rank. An unavailable target misses both. Report
incorrect decisions separately from pairwise false hits, defined as any
unpaired candidate clearing cutoff even without winning (48 negatives).
Report eligible and missing counts alongside each rate. Count differences
in correct identifications versus both baselines, outcome changes on shifting
boundaries and full results by requested condition. No p-values, independence
assumption, retraining, dropping blocks, tuning or substitution.

## Optional model lane

Use only an authorized audio-capable model, with no key, filenames from the
originals, song titles, generator requests, deterministic scores or outside
retrieval. Use a fresh context per block. Present the eight blinded clips
in an independently shuffled order with their roles and opaque IDs. The
hashed mono PCM is the audio payload. Record any wrapping and the bytes
actually supplied in the configuration. Use prompt.txt exactly and retain
the first unedited response, including refusals. Before inspecting scores,
seal the SHA-256 of records.encode applied to the ordered list of four
records. For each record use these fields.

- designation gives the exact available model name and revision.
- configuration records the runtime, decoding settings, seed, modalities,
  wrappers and unavailable details explicitly. Keep weight hashes if available.
- inputs equals the roster block. presentation_order lists the eight IDs.
- prompt and raw_response are verbatim strings.
- predictions maps every song ID to one proposed source ID or null for
  ambiguity, nonresponse or abstention. Transcribe only explicit choices.

Astra compares the nominated pair's joint and low-band threshold hits with
the three other candidates' hit counts before unblinding. Keep misses and
unavailable comparisons distinct. Phrase, instrument, time and transformation
suggestions remain descriptive hypotheses. No inference of hidden tokens,
subjective experience or causation. Store the semantic records privately and
separately. Skip without penalty when unavailable.

## Offline operation

Run from repository root with the independently registered freeze digest in
F, the sealed score digest in S after measurement and the prior model digest
in M if applicable. All outputs must be new. The custodian keeps the key
offline until scores and model records have been committed. Retain the entire
output directory, including failed or partial blocks and diagnostics. A failed
call is never an accepted score commitment.

    export UV_OFFLINE=1 UV_PYTHON=3.12
    uv run --no-project python -m research.musical_ii.blind "$F" roster.json measure clips run1
    sha256sum run1/scores.json
    uv run --no-project python -m research.musical_ii.astra "$F" roster.json observations.json "$M" run1/scores.json "$S" predictions.json
    uv run --no-project python -m research.musical_ii.blind "$F" roster.json evaluate run1/scores.json "$S" key.json reveal1
