# SpotWindow on Studio Devnet

[Open the verified deployment](https://explorer-studio-dev.genlayer.com/address/0xd8688214b152a2E5FB573FF186157824945e81f2) · chain 61997 · case 0

The original playlist had 21 seconds of ads in a 30-second window spanning the loop. The station reordered the same four clips and released a 12-second peak.

The deployment and all 3 calls finalized with majority agreement. Each transaction carried zero value. Only devnet fees applied. Each participant is a separate synthetic test account.

| Account role | Transaction | Status | Initial validators |
| --- | --- | --- | ---: |
| owner | [deployment](https://explorer-studio-dev.genlayer.com/tx/0x4a12de8e356c9c4fc11732946956b7974355c385cbfd76d9d2602371915bbe35) | FINALIZED | 5 |
| owner | [step-1-register_reel](https://explorer-studio-dev.genlayer.com/tx/0x60920cae871cda6f61b807edd88c8cf1aa9b543cd87798b44eed89b77645c553) | FINALIZED | 5 |
| peer | [step-2-attest](https://explorer-studio-dev.genlayer.com/tx/0x08697ac0a39c15a95d5c2efb743a63542acfc9a7caf51346ab67c6ec1e34a132) | FINALIZED | 5 |
| owner | [step-3-release](https://explorer-studio-dev.genlayer.com/tx/0xe2b3db042882b1cf4c41ca558d597624f385b760528056a7c24dc5d8fb61d608) | FINALIZED | 5 |

## Inspect this case

Read `get_reel(0)` and compare the response with `finalState` in the [recorded demo](evidence/basic-demo.json). The checks array records the additional view calls, arguments and returned values.

The source bytes and SDK schema were compared with the Studio deployment. Run `python -B verify_studio.py` to recompute each transition locally from the recorded verdict. The transaction links above provide the independent network records.

Source SHA-256 `fa6aeb70de54be4c795615e22790b530426ec1cad0cccf294614b6f6aeed5033`

[Walkthrough](STUDIO-TEST.md) · [Contract source](SpotWindow.py)
