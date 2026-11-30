# Editor review: 2026-11-30-sabres-same-record (stage 3)

**One sentence:** "The Sabres are 11-11-4 again, just like last year before their goalies caught fire, but this team gives
up more chances, so our model has them at 19% unless the goaltending gets hot again (54%)."

**Verdict: needs edits (recorded as fail).** The lead works and the table reads well. There are no rejected phrases
("lopsided", "the home kind", "go the other way", "in reverse", "good end/bad end") and no betting content. The fixes
below are about lines that don't stand on their own, a near-variant of a rejected phrase, and jargon in "How we checked it".

## Edits, most important first

1. **"Both ends" is a close variant of the rejected "good end/bad end".**
   `What changed was the finish at both ends: their goalies saved` → `What changed was the finishing, in their own net and the other team's: their goalies saved`
2. **"A hot goalie" (in the headline, hero note, share image and site dek) is also a Quant fix.** Last year it was two
   goalies. Use "hot goaltending" everywhere (exact text is in the Quant report, issue 1).
3. **The what-if chart title doesn't stand alone.** "Likely takes more": more what? It also undersells the main finding.
   `Hot goaltending got them in last year. This year it likely takes more` →
   `Last year's hot goaltending would make it a coin flip. Fewer chances against would push it to 77%`
   Use this in both the generator's chart title and the image alt text. The numbers are 54% and 77%, both already computed.
4. **What-if bullets and chart bars that don't stand alone.** A fan who sees only "Both: 77%." can't tell what it means.
   - `- **Chances allowed cut to league average: 38%.**` → `- **Chances allowed cut to league average: 38%.** If they allowed an average team's chances (2.87 goals' worth a game instead of 3.19), their playoff chance doubles.`
     ("Doubles" is 38/19 = 2.0x.)
   - `- **Both: 77%.**` → `- **Better goaltending and fewer chances allowed: 77%.**`
   - Chart bar label `Both` → `Both: hot goaltending\nand league-average chances allowed`
5. **"How we checked it" has jargon.**
   - `- The what-ifs use the same random seed, so the only thing that changes between runs is the adjustment itself.` → `- Every what-if replays the same 20,000 simulated seasons, so the only difference between them is the change we made.`
   - `- Last year's goaltending swing was converted into the model's units through its own goals-per-chance factor.` → `- To test "goaltending like last year's," we lowered the goals Buffalo's opponents are expected to score by 0.42 a game, the same number of goals last year's goalies saved.`
6. **Race chart label (minor).** `What the last playoff spot\nusually takes: about 92\n(range 89-96)` →
   `What the last Eastern playoff spot\nusually takes: about 92 points\n(usually 89-96)`. "Range" implies hard limits, and these are the 10th to 90th percentiles.
7. **Share image** has to be regenerated after the hero-note fix.

## Checked and fine

- Table rows each read on their own.
- The "Where scoring chances come from" box has a real example (13.5% / 2.2%) and the math in a plain paragraph.
- There is no stat jargon in the body; xG, GSAx and the rest appear only in "For the stat-heads".
- "Shorthanded" and "penalty kill" are hockey terms that won't confuse Bills readers.
- Race chart: readable in five seconds, and the title is the takeaway.
- Hero label and the big numbers stand alone.
