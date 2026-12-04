# Quant review (stage 2): 2026-wk13-ne-preview

**Verdict: don't publish, and don't run the logger, until issues 1 and 2 are fixed. After that it can publish with fixes 3-13.**

The play-by-play numbers re-derive exactly. Two problems are serious. The 64% win call was computed from a stale `clean_drives` table; on current data it's 60%. And the story is built around Drake Maye's improvement without saying he got hurt in Week 10 and sat out Week 12.

## Ranked issues

### 1. The win call uses stale drive data. With current data it's 60%, not 64%. (blocker: Ledger)
- Text: headline "Buffalo 64%"; lede "a 64% chance to win"; call 1 "Bills win, 64%... It has Buffalo 27.6, New England 23.5"; hero "64%"; stat-heads "projections 27.58 / 23.55".
- Evidence: `clean_drives` for 2026 has 8 of 13 Week 11 games and **no Week 12 games**. `raw_pbp` has all 16 Week 12 games. `points_model._drives()` reads `clean_drives`, so "ratings through week 12" really run through part of Week 11. It misses Buffalo's 13-10 win over KC and New England's 35-10 win at LAC. The generator's fingerprint check covers `raw_pbp` only, so it didn't catch this. I rebuilt drives in memory from raw_pbp with `src.clean.build.build_drives` on a read-only connection (2019-2025 totals match the stored table exactly). With those drives: **BUF 26.34, NE 23.61, Bills win 60.1%**. Backtest on fresh drives: MAE 7.48 vs 7.93 (unchanged), favored team won 63.7% of 673 games (still rounds to 64%).
- The logger asserts 0.64, so it would put the stale number on the permanent Ledger.
- Fix: run `make clean` (rebuild clean_*), regenerate, and change the logger assert to the new value. Add a freshness assert to both generator and logger: for every week through THRU, the number of games in `clean_drives` must equal the number of final games in `raw_schedules`. Side check: the Week 12 KC call (P0024, 55%) is not affected (55.1% either way).

### 2. Maye's injury and absence aren't mentioned. (blocker: substance)
- Text: "Maye's passing has taken off"; chart title "Since Week 4, Maye's passing took off"; hero note "Maye's passing has taken off since Week 4"; "Maye is now 9th of 28 quarterbacks".
- Evidence: Maye was hurt on his 5th dropback of Week 10 (Q1 9:43, sacked by Hutchinson, "NE-10-D.Maye was injured during the play"). Tommy DeVito took 31 dropbacks that game. `raw_rosters_weekly` lists Maye **INA in Week 12**, and DeVito started at LAC (25 dropbacks). The Week 13 roster lists Maye as ACT, but nothing we have confirms who starts Sunday. The chart's "Patriots pass offense" Weeks 5-12 line (+0.164) includes 59 DeVito dropbacks (-0.087); Maye alone is +0.246. So the chart title names Maye while the chart shows the whole team.
- Fix: say it plainly ("Maye was hurt early in Week 10 and missed Week 12; DeVito started that game; [status for Sunday, from a checked source]"). Retitle the chart around "the Patriots' passing game", or plot Maye only. Say that call 3 is about New England's passing game whoever plays QB. Optional sensitivity check: with Maye's dropbacks only (+0.130 for the season), the same model gives about 61% instead of 59% (my computation; the generator would need to produce it before it's published).

### 3. "Has taken off" overclaims, both in tense and in size.
- Evidence, timing: New England's surge was Weeks 5-8 (+0.65, +0.19, +0.36, +0.22 a dropback). Its last three games were -0.12 (GB), -0.27 (DET) and +0.23 (LAC, DeVito), which is **-0.09 over 107 dropbacks**. Present-tense "has taken off" doesn't fit the last month.
- Evidence, schedule: in Weeks 1-4 the Patriots faced defenses that allow -0.054 a dropback in their other games (SEA, PIT, JAX, BUF). In Weeks 5-12 they faced defenses that allow +0.056. Measured against what each opponent usually allows, NE went from +0.03 to +0.11, a change of +0.08 rather than the raw +0.19. About 60% of the "take-off" is an easier schedule. The Bills' defensive change holds up after adjusting (+0.09 to -0.19 against what those offenses usually gain; opponents' average was similar in both stretches, +0.059 and +0.054). The Bills' offense cooling also holds (+0.17 to +0.07).
- Fix: "New England's passing game surged in Weeks 5-8 against softer defenses, then cooled; Maye got hurt in Week 10." Show the schedule-adjusted check, as CLAUDE.md asks when a result is surprising (check it a second way).

### 4. "Enough to see a change" isn't supported.
- Text: "Each of those splits covers 136 to 277 dropbacks, enough to see a change but not to be sure it lasts."
- Evidence: the splits are 4 games against 7. I randomly re-split each team's 11 games into groups of 4 and 7, 20,000 times. Gaps as large as the real ones happen often by chance: NE offense p=0.37, BUF defense p=0.20, NE defense p=0.33, BUF offense p=0.40. Play-level z-scores: 1.3, -2.4, 1.3, -0.9.
- Fix: "That's only 4 games against 7, too few to be sure any of these changes is real, which is why our calls use full-season numbers." Also back the choice up: on 2025-26 (weeks 6+, 588 calls), full-season-to-date inputs predicted better than last-4-games inputs (Brier 0.2318 vs 0.2363). The generator should compute this before it goes in the story. Done that way, it's a real piece of reasoning the story can show.

### 5. Garbage time: half of the Bills' defensive swing is blowout snaps, and the hero number doesn't say so.
- Text: "-0.14 since (2nd)"; hero "-0.14".
- Evidence: Bills' pass defense with garbage time out (win probability 10-90%): Weeks 1-4 +0.067 (17th), Weeks 5-12 **-0.076 (3rd)**. Unfiltered it's +0.149 (26th) to -0.139 (2nd). The BAL (36-10), MIN (23-6) and MIA (26-9) games drive the difference. With garbage time out, NE's offense goes +0.015 to +0.194 (5th) and NE's defense to +0.211 (30th). The stat-heads section gives filtered numbers for the full season only, not for the splits.
- Fix: add the filtered splits to stat-heads. Say that the headline/hero numbers include all snaps (CLAUDE.md: "Say which one a headline number uses"), or use the filtered value in the hero.

### 6. "Games" should be calls (team-games).
- Text: "tested it on 710 games from 2025 and 2026"; "(242 games)".
- Evidence: 710 rows are team-games: 355 games with two calls each (448 in 2025, 262 in 2026). The bucket has 242 calls. The self-check note repeats the error.
- Fix: "tested it on 710 calls from 355 games..."; "(242 calls)".

### 7. The calibration line picks the flattering bucket.
- Text: "When it said 60-70%, the passing game helped more than it hurt 69% of the time".
- Evidence: the Bills' 66% call is in that bucket (mean 0.646, observed 0.686, n=242). The **Patriots' 59% call is in the 50-60% bucket: mean 0.555, observed 0.528 (n=267)**, slightly overconfident. Other buckets: 40-50 .455/.443 (122), 70-80 .723/.707 (58), 30-40 .375/.222 (18). AUC 0.633. Brier 0.2324 vs 0.2447 (and 0.2500 for always saying 50%).
- Fix: give both buckets the calls fall in ("When it said 50-60%, it happened 53% of the time; 60-70%, 69%"), or the whole calibration table in stat-heads.

### 8. Call 3's explanation is half right.
- Text: "It's lower than the Bills' call because Buffalo's pass defense is better than New England's."
- Evidence: fitted coefficients are offense 2.93, defense 1.25, intercept 0.11. The gap in log-odds between the two calls is 0.298. The offense difference (+0.147 vs +0.093) accounts for 0.158 of it and the defense difference for 0.140. The offense is the bigger half.
- Fix: "...because Buffalo's passing game has been better than New England's, and its pass defense is better too."

### 9. The hero's second item doesn't read on its own.
- Text: ["-0.14", "points the Bills' pass defense has allowed a dropback since that loss"].
- Evidence: a fan seeing a screenshot gets a negative "points allowed" with no rank, no league average and no garbage-time label. It breaks the "every label reads on its own" rule.
- Fix, e.g.: "2nd in the NFL: the Bills' pass defense since that loss, in points allowed per dropback (league average +0.03)". Weeks 5-12 league average is +0.025; the story's +0.04 is the full-season figure.

### 10. Ledger claim text should pin the exclusions, and there's no grader yet.
- Text: claim "(average EPA per dropback above zero; dropbacks include sacks and QB scrambles)".
- Evidence: the model target leaves out spikes, two-point tries and no-play penalties, and includes garbage time. P0028's claim states "two-point tries excluded". No grader exists for `BUF_pass_epa_pos` / `NE_pass_epa_pos`.
- Fix: append "; spikes, two-point tries and penalty no-plays excluded; all snaps count". Write the grader to reuse `pass_game_model.dropbacks()` so the grade uses the same filter as the model.

### 11. Call 3 is missing the context call 2 has.
- Call 2 gives "9 of the Bills' 11 games... allowed it in 9 of 11". Call 3 gives no counts. Verified: New England's passing game has been above zero in **7 of 11** games, and Buffalo's defense has allowed it in **6 of 11**. Add them so each call reads on its own. A short line explaining why 9 of 11 becomes only 66% would help too: the model pulls single-game outcomes back toward average.

### 12. The win-model test claims are accurate but incomplete. (minor)
- "Tested on seasons it never saw (2024, 2025 and 2026 so far)": the test covers weeks 2+ only, and 2 ties are excluded from the 673. The headline 64% also equals "favored won 64%", which invites confusion; that goes away once the call is 60%.
- Not reported: win Brier 0.2232 vs 0.2493 (50/50) and 0.2489 (training home rate 0.534). Calibration is weak in the 40-50% bucket (mean 0.449, observed 0.362, n=156), which is where a 60% road favorite's mirror sits for the home team. Consider one line in stat-heads.

### 13. Weather wording. (minor)
- Text: "Sunday's National Weather Service forecast for Foxborough during the game".
- Evidence: the forecast was captured Friday 09:13Z, about 2.5 days before kickoff. Gusts were captured only through 23Z (6-7 PM ET); the 7-8 PM ET hour is missing, and the game runs to about 7:45. The values match the saved JSON (42-43°F, wind ≤5 mph, gusts ≤9, rain ≤3%). I couldn't reach api.weather.gov from my shell, so **not verified live**.
- Fix: "Friday morning's NWS forecast for Sunday..."; capture the 00Z gust or say "through 7 p.m."

## What I verified (independently, from raw_pbp / raw_schedules, read-only)
- Records: BUF 10-1, NE 6-5 through Week 12. NE is the only team to beat BUF.
- Week 4: NE 29, BUF 26 in Orchard Park. Maye 23-yard TD to Chism at 1:55 of Q4 (then a 2-point try, 27 to 29). Allen intercepted at 1:14. NE +0.278 on 42 dropbacks.
- League: EPA/play +0.009 (+0.0095), per dropback +0.038, designed runs -0.034 (the story rounds to -0.03).
- Full-season table, all 8 values and ranks match: BUF +0.147 (7), -0.031 (9), +0.066 (2), -0.028 (18); NE +0.093 (10), +0.081 (23), -0.056 (19), -0.050 (9).
- Garbage-time-out full-season values and ranks: all 16 match.
- Splits and sample sizes: NE off -0.022 / +0.164 (7th), 148/241; BUF def +0.149 / -0.139 (2nd), 166/277; NE def -0.038 / +0.145 (29th), 139/254; BUF off +0.229 / +0.100 (11th), 136/234. Maye -0.019 / +0.246.
- QB ranks (200+ dropbacks, gsis id, scrambles credited via COALESCE): 28 QBs; Allen 8th (+0.139), Maye 9th (+0.130).
- Pass-game model, rebuilt with my own prior-weeks loop (no cumsum): no leakage. Features use strictly earlier weeks of the same season; trained 2018-24 weeks 4+ (3,038 rows); test 2025-26 weeks 4+ (710 rows) is out of sample. Coefficients reproduce. Calls are 65.6% (BUF: +0.147 vs +0.081) and 58.6% (NE: +0.093 vs -0.031). Brier 0.2324 vs 0.2447; base rate 0.569; 60-70% bucket .646/.686, n=242. Target and inputs use the same dropback definition (pass==1; scrambles all have pass==1; no kneels in pass==1). Story and claim wording follow the "helps more than it hurts" rule.
- "9 of 11" Bills games above zero and "9 of 11" allowed by NE: both correct.
- Win model: projections and 64% reproduce on the stored table (27.58 / 23.55, 0.640). MAE 7.48 vs 7.93 (pooled and season-mean agree). Favored team won 63.9% of 673. Test seasons are out of sample (training 2019-23). The stale input is described in issue 1.
- Ledger: logger probabilities, versions and kickoff 21:25Z (4:25 PM EST) are consistent with the story. I didn't run it.
- Chart: values match. The title and Maye problem are in issue 2. The footer has source and sample size. Bills blue and NE navy are used.
- No betting language. No jargon in the body (EPA, Brier and logistic appear only in stat-heads).
