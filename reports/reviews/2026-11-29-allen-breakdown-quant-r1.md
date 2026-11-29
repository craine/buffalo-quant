# Quant review: 2026-11-29-allen-breakdown (commit 79af59eb)

**Verdict: FAIL (don't publish as written).** Every number in the story reproduces from my own queries. The problem is the central
claim. "He's missing throws he usually makes" / "his accuracy fell off" doesn't survive a second check: through Week 11 (the charted
weeks), much of the drop in completion rate vs. expected comes from receivers dropping his throws.

## Ranked issues

### 1. (Blocking) The lede, hero and dek put the completion drop on Allen, but drops explain much of it
Independent check (raw_pbp joined to raw_ftn, Allen attempts, sacks excluded):

| | First 6 games | Games 7-10 (Wk 8-11, charted) |
|---|---|---|
| Completion vs. expected (nflverse cpoe), all throws | +5.13 | -2.73 |
| Same, dropped throws removed | +7.78 | +3.59 |
| Drops / throws | 6 / 171 (3.5%) | 10 / 131 (7.6%) |

League, Weeks 8-11, QBs with 80+ attempts in 15+ dropback games (n 23): Allen's drop rate (7.6%) is the **2nd-highest**, against a
median of 3.8%. His completion vs. expected ranks 18th of 23 (-2.7) with drops in, but **14th of 23 (+3.6, median +3.9)** with
dropped throws removed. So through Week 11 he is about average on throws his receivers didn't drop. The -5.0 for games 7-11 leans
heavily on Week 12 at KC (-19.5), which FTN hasn't charted yet. Also, one of the 4 "short-throw" interceptions (Week 8 BAL, 1 air yard)
is charted by FTN as a drop, not an interception-worthy throw.

nflverse cpoe counts a dropped pass as an incompletion, so "completing passes compared with how hard they were" partly measures the
receivers. The story's own receivers section ("Drops went from 6 ... to 10") contradicts "he's missing throws".

Fix (the writer must compute and pin the new numbers in the generator: drop-removed cpoe per window, league drop-rate rank, Weeks 8-11):

- Lede. Old: `It isn't pressure
and it isn't a change in how deep he throws. He's missing throws he usually makes: he completed 66.7% of his passes
early and 59.2% since, and since Week 8 he ranks 18th of the 19 quarterbacks with 100+ throws in completing passes compared with how
hard they were.`
  New: `It isn't pressure
and it isn't a change in how deep he throws. Fewer of his passes are being caught: 66.7% early, 59.2% since, 18th of the 19
quarterbacks with 100+ throws since Week 8 once you account for how hard the throws were. Through Week 11, a lot of that is
his receivers: they dropped 7.6% of his throws, the 2nd-highest rate in the league over those weeks.`
- Box-score paragraph. Old: `This year has that, plus something new: his accuracy fell off.`
  New: `This year has that, plus something new: far fewer of his throws are being caught, and through Week 11 much of that is drops.`
- Hero `big[0]` text. Old: `Josh Allen's completion rate, first 6 games to games 7-11, throwing just as deep`
  New: `Josh Allen's completion rate, first 6 games to games 7-11, throwing just as deep; his receivers' drops more than doubled`
- Site dek (src/site/build.py). Old: `Not pressure, not shorter throws: Allen is missing throws he usually makes, mostly short and over the middle, and he has nearly stopped scrambling. Game by game, throw by throw.`
  New: `Not pressure, not shorter throws: fewer of Allen's passes are being caught, partly his misses and partly his receivers' drops, and he's scrambling far less. Game by game, throw by throw.`
- Receivers section. Old: `- **Drops** went from 6 on 171 throws to 10 on 131 in games 7-10, by FTN's charting.`
  New: `- **Drops** went from 6 on 171 throws to 10 on 131 in games 7-10, by FTN's charting: 7.6% of his throws, the 2nd-highest rate in the league over Weeks 8-11. Take the dropped balls out and his completion rate vs. expected in games 7-10 is +3.6, about the league middle (+3.9).`

### 2. "Riskier throws" rests on 7 vs. 7 (small sample, overclaim)
Verified: FTN interception-worthy 7/171 (4.1%) and 7/131 (5.3%). One extra throw per 100 on counts of 7 is noise.
Old: `- But the throws themselves got riskier too: FTN charted 7 of his first 171 throws as ones that should have been intercepted
  (4.1%), and 7 of 131 in games 7-10 (5.3%).`
New: `- His risky throws ticked up only slightly: FTN charted 7 of his first 171 throws as ones that should have been intercepted
  (4.1%), and 7 of 131 in games 7-10 (5.3%). Small numbers: a single throw moves that by almost a point.`

### 3. Chart and headline title "He has stopped scrambling" overclaims
6 scrambles in games 7-11 (1.2 a game), 3 of them in Week 12. Body correctly says "mostly stopped".
Old: `Allen isn't under more pressure. He has stopped scrambling.` (generator `finish(...)` title and md image alt text)
New: `Allen isn't under more pressure. He's scrambling far less.`

### 4. "Completions ... gained less (8.8 yards per attempt to 7.3)" uses the wrong measure
Yards per attempt includes incompletions. Per completion: 1504/114 = 13.2 to 1104/90 = 12.3 (points per completion +0.83 to +0.75).
Old: `and they gained less (8.8 yards per attempt to 7.3).`
New: `and they gained less (13.2 yards per catch to 12.3).` (compute in generator: `F.yds / F.comp`, `M.yds / M.comp`)

### 5. Hero note has a hard-coded number
`"Not pressure (19% to 20%) ..."` is a literal string in the generator; the values match (`press` = 0.190, 0.196) but must be built from
`press` like every other number. Also `{cp_rank}th` hard-codes the suffix; use `ordn` from wk11_postgame.

### 6. Placement chart title is clipped (see Editor report): "losses" runs off the right edge.

### 7. Chart 3 footer has no sample size (CLAUDE.md requires it): add dropbacks per window (200 / 169; PFR-charted 200 / 143).

## What I verified (independent queries, /tmp scripts, not the generator)
- Filters: 369 Allen dropbacks Weeks 1-12 (`pass`=1 or `qb_scramble`=1, epa not null, 4 two-point tries and no-plays out, 0 spikes);
  QB = COALESCE(passer, rusher) = 00-0034857; all 11 games have 15+ dropbacks (smallest Wk 10, 22). Attempts exclude sacks; no sack/INT or scramble/attempt overlap.
- Box score: 114/171 (66.7%), 90/152 (59.2%); YPA 8.795 / 7.263; TD/INT 9/4, 5/7; sacks 12/11; scrambles 17/6; aDOT 8.88/8.84;
  cpoe +5.13/-5.03; EPA +0.275/-0.021 (200 / 169 plays); 3rd down 44.9% of 49, 39.2% of 51 (TDs count as conversions). All 11 game rows match.
- Allen 2020-25 (98 games, all 15+): 67.2%/67.2%, YPA 7.82/7.63, TD/INT 82/21, 46/34, sacks 56/61, scrambles 102/74, aDOT 8.47/7.87,
  cpoe +4.62/+3.02, EPA +0.275/+0.143, 3rd down 47%/41%.
- Decomposition: no "other" plays; per-type sums/dropbacks: INT -0.1011, comp -0.0707, scr -0.0647, inc -0.0569, sack -0.0023; sum -0.29578 = total change exactly.
- Placement: depth and side tallies, ints and EPA all match; every grid cell matches the chart; largest cell 34 throws; deep share 15.2% → 17.1%.
  Red zone 34 plays 5 TD 0 INT; 22 plays 2 TD 2 INT. Short INTs: Wk 8 (1 yd), Wk 11 (8), Wk 12 (9, 1).
- Runs: designed (rusher = Allen, rush = 1, not scramble) 23/17, scrambles 17/6; same counts with or without epa/qualifying-game limits
  (no Allen game 2020-26 under 15 dropbacks, no runs-only games), so the rusher-based count is consistent with the dropback unit.
  In this DB kneels have rush = 0, so the kneel filter is a no-op. Usual 3.29 designed + 2.70 scrambles per game (98 games). Week 11: 48 dropbacks, 0 runs.
- PFR pressure: dropbacks derived as times_pressured / pct reproduce nflverse dropbacks within 0.3 per game (e.g. 32, 38, 31, 35, 28, 36);
  first 38/200.2 = 19.0%, games 7-10 28/142.8 = 19.6%. League 22.5%: excluding the 30 zero-pressure QB games (67 dropbacks total) changes it
  by <0.01 pt; nflverse dropbacks over all 382 games 22.53%; 15+ dropback games only 22.55%; median of 27 QBs with 200+ dropbacks 22.5%
  (Allen 5th-lowest). The definition is fine and unbiased in practice.
- cpoe rank: 18th of 19 (100+ attempts Wk 8-12), median +1.29; identical whether or not attempts in non-qualifying games are included.
  The description ("how far it traveled, where it was thrown, the down and distance") is a fair plain-English version of nflverse's cp model,
  but cpoe counts drops as misses (issue 1).
- FTN: weeks 1-11 present, every Allen attempt matched (0 nulls). Drops 6/10, interception-worthy 7/7, attempts 171/131.
- Coleman (gsis 00-0039901): 24 tgt/19 rec/293 yds, then 17/7/54; biggest yards drop of any target (next Kincaid -130). Samples of 24 and 17 targets.
  FTN charts 0 Coleman drops in either stretch, so his fall isn't drops; "on the receivers" fits him less well than the story implies.
- Brand: no betting language. Small samples labeled for placement; the Coleman and FTN counts need the same label (issue 2).
