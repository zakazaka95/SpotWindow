# SpotWindow | Studio walkthrough

Deploy [the exact standalone source](SpotWindow.py) with an empty constructor on Studio Devnet. Use two distinct test accounts A and B, with zero value on every call and test network fees only. Wait for finality after each write. Use the actual ID returned by the opening write for i. The local fixture uses case 0.

Open [example.json](example.json). Let `json(field)` mean `JSON.stringify(example.inputs[field])`. Only inputs, account addresses, the case number and actual readback values belong in the calls. The labels and expected outputs are solely for checking the result. Do not send them to the contract.

1. A calls `register_reel(B, json(reel))`. Read `get_reel(i)`. B checks the timings and calls `attest(i, reel_hash)`.
2. Inspect the original interval `[63,93)` on an 81-second loop. It crosses the seam and contains 21 seconds of ads. Read `preview(i, json(order))` for `[0,1,3,2]`.
3. A calls `release(i, assessment_hash, json(order))`. Use the saved `release.layout_hash` for `playlist(i, layout_hash)`. The new upper peak is 12 seconds.

## Record the observed result

Use the unwrapped interval, the proposed permutation, both peaks and the released playlist. Save the deployed source comparison, chain ID, Explorer contract URL, finalized transaction hashes and the final `get_reel(i)` response. If the real model produces a different receipt, preserve it and report the difference. A synthetic local report is never a substitute for a transaction.

Expected local outcome — 21 s in a 30 s window across the loop. The same four clips in a different order peak at 12 s.
