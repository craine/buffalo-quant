# Editor review: 2026-11-29-allen-exkc (commit a109e854)

**One sentence:** Throw out the Kansas City rain game and Allen's numbers look better, but throw out every quarterback's worst game to be fair and his midseason drop is still bigger than 9 in 10 seasons.

**Verdict: needs edits.** The lead, the "fair version" idea and the chart concept are good and short. No jargon in the body; none of the rejected phrases ("lopsided", "the home kind", "go the other way", "in reverse", "good end/bad end") appear. Internal link checked: the story renders to site/analysis/josh-allen-midseason-dip-without-kc.html and md_to_html keeps `href="josh-allen-midseason-dip.html"`, a sibling in /analysis/ that the published story's slug creates. Works.

## Edits (most important first)
1. **Headline/dek/hero "smaller/shrinks"** — see Quant Q1; a fan would repeat "his dip got smaller", which is not what the fair test says.
2. **Hero line 2 doesn't stand alone** (smaller dip than whom?). `of quarterback seasons had a smaller dip, even after dropping everyone's worst midseason game` -> `of quarterback seasons since 2018 had a smaller midseason dip than Allen's 2026, even with everyone's worst midseason game dropped`
3. **Chart y-axis reads as subtraction.** `Games 7-11 minus worst game:\npoints added per pass play` -> `Games 7-11, worst game left out:\npoints added per pass play`
4. **Chart point labels.** The hollow dot is all five games but sits on an axis that says the worst game is left out. `"2026 with KC"` -> `"2026, all 5 games"`; `"2026 without KC"` -> `"2026 without KC (his worst game)"`
5. **Table rows don't stand alone.**
   - `| All 5 games (the story) |` -> `| All 5 games, Kansas City included |`
   - `| Without KC, compared with everyone's full stretch |` -> `| Without KC, vs. other QBs' full 5 games (not fair) |`
   - `| Without KC, everyone's worst game also removed (fair) |` -> `| Without KC, vs. other QBs without their worst game (fair) |`
   - each `of seasons |` -> `of QB seasons |`
6. `refit the line for what usually happens` -> `redrew the line for what usually happens`
7. "our 86% call" -> "our 86% forecast" (Quant Q3).

## Chart (viewed)
Title is the takeaway; red/blue/gray readable in five seconds; footer has source and sample size. No label overlaps among Allen dots. Top of plot clips 5 gray seasons (Quant Q2); "Same as the first 6" sits on a gray dot at the top right, re-check once the y-limit is raised.
