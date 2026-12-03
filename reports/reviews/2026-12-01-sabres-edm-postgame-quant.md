# Quant review (stage 2): Oilers 3, Sabres 2 (SO), Dec. 1, 2026

Story: reports/2026-12-01-sabres-edm-postgame.md, its hero JSON and sabres-edm-dec1-postgame.png. Generator read but not run. All numbers below were re-derived from the DB, opened read-only. Scripts are in /tmp/qa-edm/s1-s5.py.

## Verdict: PUBLISH WITH FIXES

Every number in the body, chart, hero and stat-heads section reproduces exactly. The fixes are about framing: a tiny sample that includes Buffalo's own game, a "worse than a coin flip" claim the data can't support, and one confusing shot count.

## Issues (ranked)

### 1. (Medium) The "4 teams" rarity stat counts Tuesday's game without saying so, and n = 4 isn't labeled
- Text (lede): "Since 2023-24, 4 teams have outshot their opponent by 7 or more in an overtime that went to a shootout. 3 of the 4 lost."
- Text (body): "A team outshot its opponent by 7 or more in only 4 of them, and only 1 of those 4 won the shootout."
- Text (hero): "1 of 4" / "teams that outshot their opponent by 7+ in overtime and won the shootout, since 2023-24"
- Evidence: I recomputed overtime shots on goal from raw_nhl_plays (period 4 shot-on-goal + goal events), separately from the clean shot table. The 4 cases are MTL 2023020442 (+8, lost), PHI 2024020338 (+8, lost), TBL 2025020873 (+9, won) and BUF 2026020441 (+7, lost). Buffalo is one of the 4. Before Tuesday it was 1 win in 3. The hero card travels on its own, and as written it reads like independent history.
- Fix: lede: "Counting Buffalo, 4 teams since 2023-24 have outshot their opponent by 7 or more in an overtime that went to a shootout, and 3 of the 4 lost. That's a tiny sample." Body: "...in only 4 of them, Buffalo's included, and only 1 of those 4 (Tampa Bay, 2025-26) won the shootout." Hero: "1 of 4" with "teams, Buffalo included, that outshot their opponent by 7+ in overtime and won the shootout, since 2023-24", or drop that hero tile.

### 2. (Medium) "A little worse than a coin flip" / "the overtime doesn't help" overclaims
- Text: "the team with more overtime shots on goal won the shootout 45% of the time, a little worse than a coin flip. Once the shootout starts, the overtime doesn't help."
- Evidence: 116 of 260 = 0.446. 54 of the 314 games had tied overtime shot counts and are dropped silently. The 95% interval is 38% to 51%, so this can't be told apart from 50%. By season: 39%, 48%, 47%, 44% (2026-27 is n = 25).
- Fix: "...won the shootout 116 times in 260 (45%), about a coin flip. How a team played in overtime told you nothing about who would win the shootout." In stat-heads, add "n = 260 with an OT SOG edge; 54 tied; 95% CI 0.38-0.51."

### 3. (Low-medium) Ellis's "40 shots" will be read as shots on goal
- Text: "Colten Ellis allowed 2 goals on 40 unblocked shots worth about 3.4... Levi... allowed 2 on 38 worth about 2.9."
- Evidence: 40 and 38 are unblocked attempts, misses included. Ellis faced 22 shots on goal and Levi faced 31, and the "How we checked it" paragraph uses 31 and 22. A fan will think Ellis faced 40 shots.
- Fix: "Colten Ellis allowed 2 goals on 22 shots on goal (40 counting misses), chances worth about 3.4: about 1.4 fewer goals than an average goalie would have allowed. Levi allowed 2 on 31 (38 with misses), worth about 2.9."

### 4. (Low) The overtime is told only one way
- Text: "In overtime, 6 of Buffalo's 7 shots on goal came with an extra skater... Edmonton didn't get a shot on goal." Hero: "7-0 / Buffalo's edge in overtime shots on goal."
- Evidence (situationCode): Buffalo had the extra skater from 0:41 to 2:56 (0431, then 1431 4v3). From 3:31 to the end, Buffalo was short 3-on-4 (1341). Edmonton got 1 missed shot and no shots on goal on that power play, and Buffalo's 7th shot on goal (4:48) came while shorthanded. The 7-0 headline and hero don't mention that most of it came on the power play.
- Fix: body: "Edmonton didn't get a shot on goal, even in the last minute and a half when it had the extra skater." Hero caption: "...6 of the 7 with an extra skater. Former Sabre Devon Levi stopped them all." Use skater counts, which are verified, rather than penalty counts, which are not (CLAUDE.md).

### 5. (Low) The method paragraph leaves out power plays
- Text: "based on distance, angle, shot type and whether it's a rebound or rush."
- Evidence: src/metrics/nhl_xg.py FEATURES also includes skaters_for/skaters_against, dt_prev, period, is_home and behind_net. The example given, Draisaitl's goal at about 20% from 11 ft, was a 5v4 power-play shot. The preview said "things like rebounds and power plays."
- Fix: "...shot type, whether it's a rebound or rush, and whether a team is on a power play." Optionally: "Draisaitl's power-play goal from 11 feet...".

### 6. (Nit) "still lost the shootout" in the headline
The word "still" implies the overtime edge should have helped, and the story's own finding (issue 2) is that it doesn't. You could drop "still". Editorial call.

### Not for this story (model backlog)
Josh Doan's goal, a rebound from 8 ft, is valued at 5%. The model has a cliff on dt_prev. For close rebounds (< 15 ft) at 1 second, 10,806 shots, the goal rate is 4.3% (model 4.4%). At 2 seconds it is 20.4%, at 3 seconds 38.8%. The model matches the data, so totals aren't biased, but the 1-second bucket looks like a timestamp or recording artifact. It is worth a look before any story quotes the value of a single rebound. The story doesn't quote this number.

## What I verified (all match)
- Game: EDM 3, BUF 2, SO, final (OFF). Tuesday. Doan 1st 15:31, Norris 2nd 3:59 (led 2-0 until 2nd 18:55). Draisaitl 2nd 18:55 (5v4), McDavid 3rd 0:37, 102 s apart.
- Chances (xG, rescale factor 0.99774 through 2026-12-01; all 444 2026-27 games in the shot table; no drop_late entries for 12-01; all 9 Dec. 1 games loaded): by period BUF 0.805/0.761/0.351/0.930, EDM 0.278/1.879/1.165/0.040. Regulation 1.92 vs 3.32 (EDM 63.4%). Totals 2.85 vs 3.36. The chart's bar labels match.
- Shots on goal by period, from raw plays and the clean table: 11-6, 9-8, 4-8, 7-0. Totals 31-22. The NHL counter at the last OT shot is 29/20, plus 2 goals each. Across all 447 games of 2026-27, the counter equals shot-on-goal events, not counting goals, in 100% of games, so "shots that were stopped" is accurate.
- OT: 6 of 7 BUF shots on goal at 4v3 (one 0431 with the goalie pulled). EDM 0 shots on goal, 1 miss.
- Goalies: Ellis (8481551) faced 40 unblocked, 2 GA, 3.36 → +1.36. Levi (8482221) faced 38, 2 GA, 2.85 → +0.85. One goalie each side. Levi's BUF seasons 2023-24 and 2024-25 match the preview.
- Shootout: McDavid scored, BUF miss, Draisaitl saved, Quinn saved, Nugent-Hopkins scored. 2-0, BUF 0 for 2. BUF shootouts this season: 0-2 (10-13 at MTL, 12-01).
- Rarity: 314 shootout games (82/77/119/36). Edge ≥ 7: 4 games, 1 won. Any edge: 116/260 = 0.446.
- Edmonton's finishing: before the game +0.743/gp (+0.741 if recalibrated only through 11-30), 1st, next COL +0.646. After: +0.673, 1st (ANA +0.645). Fewer goals than chances in 8 of 30. Consistent with the preview (+0.737 through 11-28; next best 0.64).
- BUF 11-11-5, 27 pts, 27 GP. The preview had 11-11-4 through Nov. 28, so this is consistent.
- Ledger P0027: logged 2026-11-30T19:49:31Z, before puck drop at 2026-12-02T01:00Z. p 0.43, outcome 0, Brier 0.1849 (= 0.43²). The claim ("any result") matches the hit. Record 16 of 26 graded (NFL + NHL combined; P0017 and P0028 unresolved, correctly). This follows the PIT postgame's "15 of 25" plus one hit. The expected goals in the Ledger notes (2.89/3.28) match the preview's 2.9/3.3.
- Receipts paraphrase of the preview ("not necessarily in one game") is fair. The preview said "None of that says it stops Tuesday."
- Brand: no betting language, no jargon in the body (stat terms only in stat-heads). No backtest, so no leakage question.
- Chart: values, titles, footer (source, "One game, 78 unblocked shots", shootout excluded) all correct and readable on its own.
