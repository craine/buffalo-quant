# Editor review: 2026-11-29-allen-breakdown (commit 79af59eb)

**One-sentence version:** Josh Allen's slump isn't pressure or shorter throws: fewer of his passes are being caught (some his misses,
some his receivers' drops), more short throws are being picked off, and he's scrambling far less.

**Verdict: FAIL (needs edits).** The structure is good and none of the rejected phrases ("lopsided", "the home kind", "go the other way",
"in reverse", "good end/bad end") or betting language appear. But the placement chart title is clipped, the story never explains its key
unit, and several lines don't read on their own. The lede also needs the Quant's fix (drops), which changes its framing.

## Edits, most important first

1. **Placement chart title is cut off** (allen-breakdown-nov29-placement.png): "...turned from gains to losse" runs off the right edge.
   Shorten it. In the generator `finish(...)` and the md image alt text:
   Old: `Where Allen threw: short throws to the left and over the middle turned from gains to losses`
   New: `Allen's short throws to the left and over the middle went from helping to hurting`

2. **The key unit is never explained.** CLAUDE.md requires every story to show where its key number comes from, with a real example.
   "Points added per pass play" isn't defined anywhere in the body, and a fan reads "+0.27 points each" as scoreboard points. Add after the
   lede's chart (the writer must compute the example in this generator; Week 8 BAL interception, -4.4, matches the companion story):
   New paragraph: `Every pass play changes how many points Buffalo's drive is likely to produce. A completion on 3rd-and-8 raises it; a sack
   or interception lowers it (his first-quarter interception against Baltimore in Week 8 cost 4.4). Average that over all his pass plays
   (throws, sacks and scrambles) and you get points added per pass play. About +0.20 is excellent; zero means his passing broke even.`

3. **Lede wording.** Old: `Josh Allen's pass plays went from worth +0.27 points each in his first 6 games to -0.02 in games 7-11.`
   New: `Josh Allen's passing went from a big help to breaking even: +0.27 points added per pass play in his first 6 games, -0.02 in games 7-11.`
   (Then apply the Quant's lede fix on drops.)

4. **"pts" collides with "points".** In a story about points per play, `+5.1 pts` reads as points.
   Old row: `| Completion rate vs. expected | +5.1 pts | -5.0 pts | +4.6 pts | +3.0 pts |`
   New row: `| Completion rate vs. expected (per 100 throws) | +5.1 | -5.0 | +4.6 | +3.0 |`

5. **2020-25 columns are six-season totals next to single-season numbers** (Sacks 12 | 11 | 56 | 61). A fan reads 56 sacks in 6 games.
   Old headers: `| Allen 2020-25, first 6 | Allen 2020-25, games 7-11 |`
   New headers: `| Allen 2020-25, first 6 (all 6 seasons added up) | Allen 2020-25, games 7-11 (all 6 seasons added up) |`

6. **Chart 3 title** (also Quant issue 3). Old: `Allen isn't under more pressure. He has stopped scrambling.`
   New: `Allen isn't under more pressure. He's scrambling far less.`

7. **Color meaning conflicts across charts.** In the placement chart red = hurt Buffalo; in chart 3 red = games 7-11, so the Week 9 pressure
   bar and all midseason bars read as "bad". Use one neutral color for both stretches in chart 3's pressure panel (e.g. Bills blue for all,
   with the "First 6 games / Games 7-11" labels in INK), keeping red for "hurt" only.

8. **"Where the points went" bar label.** Old: `- **Scrambles: -0.06.** ... Those runs were worth points.`
   New: `- **Scrambles: -0.06.** ... Those runs were a big help: each was worth about a point to Buffalo's drive.`
   (Verified: +1.04 per scramble early; writer must compute in generator.)

9. **FTN is unexplained.** Old: `by FTN's charting.` New: `by FTN, a service that charts every play.`

10. **Dek** (build.py): replace "is missing throws he usually makes" and "nearly stopped scrambling" per the Quant's dek fix.

11. **Chart footers.** Points chart footer says "expected points added per dropback": fine for a footer but say "points added (expected
    points added) per pass play" for consistency. Chart 3 footer needs sample sizes (Quant issue 7).

## Charts checked (Read tool)
- Points chart: clean, no overlaps, labels readable, gray for the near-zero sack bar is right.
- Placement chart: title clipped (edit 1); cells legible; white text on dark cells fine; "no throws" cell clear; same scale both sides.
- Pressure/runs chart: "19%" label sits just under the league line but is legible; legend clears the Week 12 bar; "not yet charted" clear;
  color issue (edit 7); title (edit 6).

## Reads-alone check
- Hero big lines read alone. Hero note fine after Quant edits.
- Table row "Points added per pass play" reads alone once edit 2 defines it in the body.
- Game table header "Points per pass play" → `Points added per pass play` to match the box score.
