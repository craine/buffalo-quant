# Quant final check (stage 4): Oilers 3, Sabres 2 (SO), Dec. 1, 2026

Scope: the diff HEAD~2..HEAD (Quant fixes, then Editor fixes) to the story .md, the hero JSON, the chart PNG and the generator. All numbers come from the DB, opened read-only. Scripts: /tmp/qa-edm/final/f1.py and f3.py.

## Verdict: FAIL. One wording fix needed. Every number is correct.

### 1. (Must fix) "We tested the shot model on a full season it wasn't built on (2025-26)."
- Evidence: src/metrics/nhl_xg.py, lines 4-5 and 19, says: "Train 2023-24 + 2024-25, validate out-of-sample on 2025-26. Final model refit on all three full seasons". config/xg_fingerprint.json lists 2025-26 as a training season. The out-of-sample test was run on an earlier fit. The model that valued these shots was built with 2025-26 data, so this sentence is false as worded. The Dec. 1 preview avoided the problem: "We checked the method on a full season it wasn't built on (2025-26), this season's shots are never used to build it". CLAUDE.md says "Validated out of sample on 2025-26."
- Fix (here and in the generator): "We tested the method on a full season it wasn't built on (2025-26), and this season's shots are never used to build the model." This matches the preview and is true.

### 2. (Nit, optional) The chart title says "7 shots to 0"
"Shots" here means shots on goal. Edmonton had 1 missed shot in overtime, and Buffalo had 9 attempts. The x-axis label below says "Shots on goal 7-0", and "shots" is the NHL's usual meaning, so the title is acceptable. "7 shots on goal to 0" would be airtight if the title travels without the chart.

## Verified (all match)
- **"Add up all 40 of Edmonton's unblocked shots ... about 3.4 goals. They scored 2."** EDM had 40 unblocked shots, none at an empty net (the game has no empty-net rows), worth xG 3.362 after the 2026-27 rescale (0.997743). 2 goals. Correct.
- **45% coin-flip line (lede, body, hero, stat-heads).** I recomputed it from raw_nhl_plays: OT shot-on-goal and goal events in the 314 regular-season shootout games through 12-01 (82/77/119/36 by season). One team had more OT shots on goal in 260 games, and that team won 116 (0.446). 54 games were tied. 260 + 54 = 314. Games with an edge of 7 or more: MTL (+8, lost), PHI (+8, lost), TBL (+9, won), BUF (-7 vs EDM, lost). "Buffalo's included, and only one, Tampa Bay" is correct. "About a coin flip" is the right framing (95% CI about 0.38-0.51).
- **Chart.** The title fits the data: regulation chances 1.92 to 3.32 in Edmonton's favor, overtime shots on goal 7-0. The subtitle "(Oilers won 3-2 in a shootout)" is correct. Footer: 78 = 38 BUF + 40 EDM unblocked. Shootout excluded. Bars unchanged from stage 2.
- **Overtime situations** (situationCode is away/BUF goalie, BUF skaters, EDM skaters, EDM goalie). BUF shots on goal: 0:41 at 0431, then 1:08, 1:24, 1:50, 2:26, 2:32 at 1431, so 6 of 7 came with an extra skater. 4:48 came at 1341 (BUF shorthanded), so "Buffalo's last shot on goal came while the Sabres were a man short" is correct. EDM had the extra skater from 3:31 to 5:00 (1:29) and got 1 missed shot (4:03) and 0 shots on goal, so "even when it had the extra skater late in overtime" is correct. Hero "6 with an extra skater" is correct. No penalty counts are published.
- **Goalies.** Ellis faced 22 shots on goal (20 saves + 2 goals) and chances worth 3.36, so about 1.4 fewer goals than average. Levi faced 31 shots on goal, chances worth 2.85, rounded to 2.9. Totals 31-22 match.
- **"Whether a team is on a power play counts too."** skaters_for and skaters_against are in FEATURES. Draisaitl's goal: 11.2 ft at 5v4, xG 0.200, so "about 20% of the time" is right. Norris's: 34.7 ft, xG 0.039, so "about 4%" is right.
- **Rest of the text.** "Oilers won 3-2" is right. "11-11-5, 27 points in 27 games: a point a game" is right. Edmonton's finishing went from +0.743 to +0.673 and is still 1st (verified at stage 2, wording only changed). Ledger wording "43% chance to win ... correct call", Brier 0.18 and 16 of 26 are unchanged and match.
- **Overclaims and brand.** "still" was dropped from the headline. "Told you nothing about who would win the shootout" is supported (the CI covers 50%). Dropping "One game doesn't settle it either way" adds no claim, and the receipts bullet still carries the caveat. No jargon in the body. No betting language. The n = 4 sample is labeled ("far too few to prove anything").

After fix 1, this passes. It needs no re-run of the numbers.
