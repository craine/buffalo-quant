# Quant review (stage 2, round 2): 2026-wk13-ne-preview

**Verdict: publish with fixes, but issue 1 must be fixed first: the lede, chart title and hero describe the wrong timing.**
**The Ledger side is clear. I verified 0.60, 0.66 and 0.59 independently, and `clean_drives` is now complete. The logger's numbers are right (I didn't run it).**

Round-1 issues 1, 2, 5, 6, 7, 8, 9, 10, 11, 12 and 13 are resolved correctly. Issue 3 (timing and schedule) is only partly resolved, and checking it on competitive snaps turned up the new issue 1 below. Issue 4 is resolved; issue 7 below has a small wording problem.

## Ranked issues

### 1. "Since the Week 4 loss" gets the timing wrong for both teams. (must fix before publishing)
- Text: lede "Since then, Buffalo's pass defense has turned around, from 17th in the NFL to 3rd on competitive snaps"; chart title "Since the Patriots beat Buffalo, the Bills' pass defense has turned around"; hero "3rd: where the Bills' pass defense ranks since that Week 4 loss"; bullet "The Patriots' passing game: +0.01 in Weeks 1-4, +0.19 since (5th)".
- Evidence (raw_pbp, my own week-by-week loop):
  - Bills' pass defense, competitive snaps, allowed per dropback: Weeks 1-4 +0.067 (17th, 122 dropbacks). **Weeks 5-6 (the two games right after the loss; Week 7 bye) +0.239, 30th (94 dropbacks).** **Weeks 8-12 -0.321, 1st (121 dropbacks).** All snaps: +0.269 (31st), then -0.355 (1st, 181). By game: LA +0.30, LV +0.15, then BAL -0.59, MIN -0.82, NYJ -0.04, MIA -0.45, KC +0.02. It holds against schedule: relative to what each offense gains in its other games, it went +0.04 (Weeks 1-4), +0.18 (5-6), -0.40 (8-12). The defense got worse after the Patriots game and turned around after the bye. A 4-vs-7-game permutation of the competitive-snap split gives p = 0.55: the Week 4 cut isn't where the change happened.
  - Patriots' passing, competitive snaps: Weeks 1-4 +0.015 (20th); **Weeks 5-7 +0.418, 1st (71 dropbacks)**; **Weeks 8-12 -0.002, 19th (81)**. All snaps: Weeks 8-12 -0.032 (21st, 133). Weeks 9-12 competitive: -0.125 on 57 dropbacks (GB -0.14, DET -0.38, LAC +0.14). The "+0.19 since (5th)" is a three-game spike averaged with a below-average month. A reader will take it as current form.
- Fix: describe the stretches as they happened. For example: "It didn't happen right away. In the two games after that loss, Buffalo's pass defense was among the worst in the league. Since the Week 7 bye it has been the best: -0.32 a dropback on competitive snaps over five games (121 dropbacks)." And: "New England's passing peaked in Weeks 5-7, then cooled to about average (19th since Week 8)." Retitle the chart and hero to match, e.g. "Since its bye, the Bills' pass defense ranks 1st". Or plot three stretches (1-4, 5-7, 8-12). Say plainly that we picked the Week 8 break after looking at the weekly numbers, so it describes what happened and doesn't predict anything. The full-season inputs for the calls are unchanged. The generator must compute and pin these numbers; mine are only my own check.

### 2. "Lists him as active" reads as game-day status, and it isn't. (substance)
- Text: lede "while the Patriots' Week 13 roster lists him as active, we can't confirm he'll start"; stat-heads "ACT for Week 13".
- Evidence: `raw_rosters_weekly` week 13 has INA rows only for KC and LA (12 rows), the teams that played Thursday, Dec. 3. Every Sunday team's players show the pre-game default. DeVito also shows ACT for Week 13. So ACT tells us only that Maye is on the 53-man roster and not on injured reserve (his status is never RES). It says nothing about whether he'll be active Sunday. The Week 12 INA was set on game day.
- Fix: "He hasn't been put on injured reserve, but game-day inactives aren't announced until about 90 minutes before kickoff, so we can't say whether he'll play." Stat-heads: "Week 13 ACT is the pre-game default; game-day inactives are set Sunday."

### 3. "If he doesn't play, treat 59% as too high" goes further than our data, and 66 dropbacks needs a small-sample label.
- Text: "with anyone else, -0.09 (66)"; call 3 "if he doesn't play, treat 59% as too high."
- Evidence: the 66 non-Maye dropbacks are DeVito: 31 in relief at DET in Week 10 at -0.364, his Week 12 start at LAC on 25 at +0.226, and 9 more in Weeks 3 and 9, plus 1 trick-play dropback. Feeding the model DeVito's one start (+0.226) gives 68%. Feeding it the backups' total (-0.086) gives 45%. Maye only (+0.130) gives 61%. My computation, same coefficients (2.927, 1.254, 0.111). The data can't settle which way a backup moves the call. CLAUDE.md requires an explicit label under ~100 plays.
- Fix: "(66, too few to judge; DeVito's only start went +0.23)". Replace the "too high" line with a computed range the generator produces, or with "our numbers can't say how much a backup would change it."

### 4. The schedule caveat understates. (minor, stat-heads)
- Text: "part of its gain is schedule."
- Evidence: on competitive snaps, NE's opponents in Weeks 1-4 allowed -0.057 a dropback in their other games, and its Weeks 5-12 opponents allowed +0.059. Relative to opponent, NE went +0.072 to +0.135: a gain of 0.063 against the raw 0.179, so about two-thirds is schedule. All snaps it's about 60%.
- Fix: "most of its gain (about two-thirds) is schedule", computed in the generator. Better still, fold it into issue 1's rewrite.

### 5. The last-4 test's description is slightly off. (minor)
- Text: stat-heads "(578 calls, week 5 on)"; body "season-long numbers predicted better than each team's last four games did."
- Evidence: I reproduced 578 calls, 289 games, 0.2372 vs 0.2325 exactly. Because `games()` drops each team's first game before the rolling window, a call needs 5 prior games. The earliest test week is therefore **6**, not 5. `last4_test()` calls `dropbacks()` with no `thru`, so the test includes the two Week 13 rows (LA-KC, Thursday). That isn't leakage for this call, but it's outside "numbers through Week 12". Size of the gap: 0.0047, game-clustered bootstrap 95% CI [-0.0001, 0.0093], one-sided p ≈ 0.03. It holds in both 2025 (0.2395 vs 0.2351) and 2026 (0.2329 vs 0.2276). With a clean 4-prior-games window: 648 calls, 0.2355 vs 0.2315, same conclusion.
- Fix: "week 6 on"; pass `thru=THRU`; body "a little better, in both seasons".

### 6. "50/50 = 0.25" is 0.2493. (nit)
- Evidence: ties are scored as half, so a 50% guess scores 0 on the 2 ties. On these 675 games, 50/50 gives 0.2493. Fix: print the computed value.

### 7. The grader should be in this PR. (recommended, not a publish blocker)
- No grader exists for `BUF_pass_epa_pos` / `NE_pass_epa_pos`. The claim text now pins the definition, which is good. But writing the grader code before kickoff is what makes the receipt credible: it fixes the filter before anyone knows the outcome. It's small: reuse `pass_game_model.dropbacks()` and `games()` for the game_id, outcome = mean EPA > 0. Add a test that grades a 2025 game against a hand-computed value. If it doesn't go in this PR, it needs a tracked follow-up that lands before Monday.

## Round-1 issues: resolution check
1. Stale drives: fixed. `clean_drives` games per week equal final games in `raw_schedules` for weeks 1-13. The stored table gives the same result as my in-memory rebuild from raw_pbp: BUF 26.34, NE 23.61, **p_win 0.601**. Freshness asserts are in both generator and logger. The logger assert is 0.60.
2. Maye injury: now disclosed. Verified: 5 dropbacks in Week 10, all in Q1, the 5th the Hutchinson sack at 9:43 ("NE-10-D.Maye was injured during the play"). He has no plays after it; his 6th Week 10 row is a designed run at 14:55. NE has no Week 11 game (bye). Week 12: no Maye plays and roster INA. Wording problem in issue 2.
3. "Taken off": the phrase is gone, but the split still mis-times both trends (issue 1). The schedule caveat appears only in stat-heads (issue 4).
4. Small split: resolved, with a real check behind it (issue 5 has minor details).
5. Garbage time: resolved. The body and chart use competitive snaps and say so. All-snap splits are in stat-heads.
6. Calls vs games: resolved (710 calls, 355 games).
7. Calibration: both buckets shown and correct.
8. Call-3 reasoning: "two reasons of about equal size" holds. The log-odds gap is 0.298: 0.158 from offense, 0.140 from defense.
9. Hero: reads on its own now, but it carries issue 1's framing.
10. Claim text: definition pinned. Grader: issue 7.
11. 7 of 11 / 6 of 11: correct.
12. Week 2+ and Brier: correct, apart from the issue 6 nit.
13. Weather wording: fixed.

## What I verified (independently, read-only)
- Win: 26.34 / 23.61, 60.1%. MAE 7.48 vs 7.93, test weeks 2+ in 2024, 2025 and 2026. Favored team won 63.7% of 673 games (2 ties excluded). Brier 0.2232.
- Competitive-snap splits and ranks, all match: BUF pass def +0.067 (17th) to -0.076 (3rd), 122/215 dropbacks. NE pass off +0.015 to +0.194 (5th), 128/152. NE pass def -0.053 to +0.211 (30th). BUF pass off +0.218 to +0.124 (9th). League competitive average Weeks 5-12 +0.036. Chart footer range 115-215. All-snap splits in stat-heads match round 1.
- Maye 323 dropbacks at +0.130; others 66 at -0.086 (gsis id, COALESCE for scrambles).
- Pass model: coefficients 2.927 / 1.254 / 0.111. Calls 0.6556 and 0.5856. Buckets: 50-60% mean 0.555, observed 0.528 (267 calls); 60-70% mean 0.646, observed 0.686 (242 calls). Test: 710 calls, 355 games.
- Last-4 test: 578 / 289 / 0.2372 vs 0.2325 reproduced (issue 5).
- Full-season table and full-season competitive values: unchanged from round 1, still match.
- Chart: values match the body. The title has issue 1's problem. Footer has source, filter and sample range. Colours are right.
- No betting language. No jargon in the body.
- Scratch scripts: /tmp/qa-ne/r2/{fresh,v1,v2,v3}.py
