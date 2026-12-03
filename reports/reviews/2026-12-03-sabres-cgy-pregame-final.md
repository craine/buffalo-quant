# Quant final check (stage 4): 2026-12-03-sabres-cgy-pregame

**Verdict: PASS.** Every new or reworded number and claim re-derives from the read-only DB. The stage-2 fixes landed correctly, the Editor's edits changed no numbers, and the logger is unchanged and still matches the story. Nothing blocks publishing. One publishing step is still open: the chart isn't in `reports/published_images.json` yet (see below).

## Checked against raw data (scripts in /tmp/qa-cgy/final/)

| Claim in story / hero | Re-derived | Result |
|---|---|---|
| "73 in 29 games, a hair below Columbus (63 in 25)"; hero note "fewest goals a game" | CGY 73/29 = 2.5172, CBJ 63/25 = 2.5200, DET 2.593 next. Official goals, 447 games through Dec. 2 | OK. True at three decimals, and the near-tie is now disclosed. The hero no longer prints 2.52. |
| Hero big number 2.47, "30th of 32" | CGY chances 71.62 in 29 games = 2.470; 3rd-lowest (CHI, VAN lower) | OK |
| "Tage Thompson has 17, tied for 6th" | `raw_nhl_plays` goals, shootouts excluded (2,795): Draisaitl 26, Gauthier 24, Connor 22, Kaprizov 20, Lehkonen 18, McDavid 17, Thompson 17 | OK |
| "Leading goal scorer is Joel Farabee with 9" | Farabee 9, Coronato 7 | OK |
| "average team... about 85", "about 14 goals short", "about 6 short" | League chances 2.9452 a game x 29 = 85.41; 85.41 - 71.62 = 13.79; 66 - 71.62 = -5.62. League xG 2633.0 = goals 2633 (rescale holds) | OK. 85 - 72 reads as 13, but the unrounded figure is 13.8, so "about 14" is correct (the Editor flagged this as FYI). Acceptable. |
| Carry-over bullet: bottom quarter for chances, about 12 behind -> still about 11 behind, n 24 | 96 team-seasons, games 1-41 vs 42-82, deviation from each season's mean: -11.82 -> -10.59, n 24 (stat-heads -11.8 -> -10.6) | OK. Measured against the pooled 3-season mean it is -12.9 -> -9.6. Either way "chances last longer" holds; the story's version is labeled "vs. season mean". |
| "24th" finishing (lede), Buffalo goalies "23rd of 32", Calgary goalies "14th" | Season-total ranks: CGY G - xG -5.62 is 24th (PHI -5.80 25th); BUF GSAx -3.19 is 23rd (STL -3.26 22nd); CGY +1.62 is 14th. Per-game ranks 25 / 24 / 14 | OK. Body uses totals; stat-heads labels both. Consistent now. |
| "Calgary comes home from a five-game road trip in the East" | CGY: home vs CHI Nov 21, then at OTT Nov 23, PIT 25, NJD 27, NYR 28, DET Dec 1; home Dec 3 | OK. Stage 2 said four; that was my miscount (I missed OTT). The generator asserts this set (line 156). |
| "On neutral ice it would favor Buffalo... home ice narrows that to close to even" | Stage-2 rebuild: neutral 57.3%, with home ice 52.1% | OK. Directional only; no number printed. |
| "about a 16% chance the game goes to overtime" | Tie after 60 minutes = 0.164; in the regular season a regulation tie goes to OT | OK |
| Method sentence: "tested ... on a full season it wasn't built on (2025-26) ... this season's shots are never used to build the model ... adjust the values so ... add up" | `src/metrics/nhl_xg.py`: TRAIN 2023-24 + 2024-25, VALID 2025-26; 2026-27 never in training; per-season rescale (factor 0.998). Same substance as Dec. 1 lines 17-18 | OK. Restored as asked. |
| Stat-heads "League xGF/gp 2.945" | 2.9452 | OK |

## Logger (`src/ledger/log_sabres_cgy_dec3.py`, not run)
- No changes since stage 2 (`git diff HEAD~2 -- src/ledger src/metrics` is empty).
- Claim "Sabres beat the Flames in Calgary (any result: regulation, OT or shootout)" is unchanged.
- `assert round(p_b,2) == 0.52`; ratings through "2026-12-03" (games before Dec 3); puck drop 01:00 UTC Dec 4. All match the story's 52%/48%, the hero's 52%, and "8 p.m. ET (6 p.m. in Calgary)".
- Generator pins `model [0.521, 3.18, 3.0, 0.164]` agree.

## Chart (sabres-cgy-dec3-chances.png, viewed)
- Title and subtitle read on their own.
- Flames are at (2.47, 3.16) and Sabres at (2.96, 3.18); dashed averages are at about 2.945.
- The y axis is inverted and labeled "(higher = fewer allowed)". The corner labels are consistent with it.
- The footer reads "Buffalo Quant Desk chance model", with no jargon, and shows 32 teams and 447 games.
- Brand colors are used.

## Brand and overclaim scan of the changed text
- No betting language.
- No jargon in the body (stat terms appear only in "For the stat-heads").
- Buffalo isn't called a favorite. The headline "Buffalo 52%" matches the logged probability.

## Not blocking / before publish
1. **Freeze the image.** The chart's SHA-256 (44a49cf3...) isn't in `reports/published_images.json` yet. Run `python3 scripts/freeze_images.py` and commit the manifest as part of publishing. `make test` will otherwise fail.
2. **Optional.** "On neutral ice it would favor Buffalo" has no computed value or assert in the generator. The claim is true (57.3% in the stage-2 rebuild), but an assert would make it traceable like the trip claim.
