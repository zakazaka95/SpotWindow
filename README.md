# SpotWindow — Catch the ad break hidden across a playlist loop

[Studio contract](https://explorer-studio-dev.genlayer.com/address/0xd8688214b152a2E5FB573FF186157824945e81f2) · [Finalized transactions](DEPLOYMENT.md) · [Recorded case](evidence/basic-demo.json)

An 81-second station loop finishes with a 9-second ad and starts with a 12-second ad. A listener can hear 21 seconds of advertising in 30 seconds, even when the editor checks only the visible timeline.

[Contract](SpotWindow.py) · [Example](example.json) · [Studio walkthrough](STUDIO-TEST.md) · [Final local state](evidence/local-demo.json)

## Who decides what

The reviewer signs the full reel, including timing. Consensus classifies only the scripts. For the lower bound only PROMO contributes. For the upper bound every clip except STORY contributes. A known breach produces OVER. A possible breach produces REVIEW. Release requires CLEAR under the upper bound.

## How to check the result

The overlap of an interval with the promotional timeline changes linearly until a clip edge crosses either end of the window. Test each edge and each edge minus the window remainder, modulo the period. Complete loops contribute a fixed amount. Ties keep the earliest start. A reorder must be a permutation of the original indices. The layout digest binds that order to the assessment.

**Sample outcome** — 21 s in a 30 s window across the loop. The same four clips in a different order peak at 12 s.

1. A calls `register_reel(B, json(reel))`. Read `get_reel(i)`. B checks the timings and calls `attest(i, reel_hash)`.
2. Inspect the original interval `[63,93)` on an 81-second loop. It crosses the seam and contains 21 seconds of ads. Read `preview(i, json(order))` for `[0,1,3,2]`.
3. A calls `release(i, assessment_hash, json(order))`. Use the saved `release.layout_hash` for `playlist(i, layout_hash)`. The new upper peak is 12 seconds.

In these steps `json(field)` means JSON.stringify of that field in the example's inputs. The result ID comes from the opening call. Always read the current state with `get_reel(i)`.

## Consensus boundary

The opening record binds chain, deployment, case number and the named accounts. The model receives only the relevant written evidence. A full prompt over 12,288 UTF-8 bytes is rejected before evaluation. Every validator evaluates that same input independently and compares a canonical receipt including every operational label, the evidence commitment, the prompt byte count and its digest. A different classification cannot pass simply because the final outcome happens to match. All calculations after that comparison use deterministic Python. The input is public. Use fictional or approved public material only.

## Reproduce the evidence

Use Python 3.12. The first two commands require only the standard library. They run the contract with simulated accounts and controlled classifications, compare every stage of the walkthrough and check the named test results against the saved reports.

```sh
python -B check_tests.py
python -B local_demo.py
```

2,808 windows compared to an expanded clock across all three-clip lengths from 1 to 3, eight flag patterns and widths through two loops plus one.

For the second check, install the pinned test packages in an isolated environment. [GenLayer Direct Mode](https://docs.genlayer.com/developers/intelligent-contracts/testing) uses the SDK named in the contract header. The first SDK setup can download a public runner bundle unless GENVM_PREBUILT_DIR points to an extracted copy. The recorded checks used the v0.6.0-rc20 release.

```sh
python -m pip install -r requirements-direct.txt
python -B direct_check.py
python -B interface_check.py
```

Direct Mode checks persisted state after each write, round-trips return values and replays the captured validator. The Windows adapter passes the SDK startup message over a pipe because Windows cannot unlink an open file. The model responses remain controlled. These reports make no claim about a live model, validator majority or finalized transaction.

- [Named unit results and source hashes](evidence/unit-tests.json)
- [Inputs, method arguments and saved state](evidence/local-demo.json)
- [Direct Mode checks](evidence/direct-mode.json)
- [SDK interface and verified views](evidence/interface.json)

## Boundary of the claim

This is a station's own airtime rule, not a legal compliance opinion. It counts a mixed promotional clip in full. It depends on accurate supplied transcripts and integer durations. The player still has to respect the released playlist.
