# Editor review (stage 3): Oilers 3, Sabres 2 (SO), Dec. 1, 2026

Files: reports/2026-12-01-sabres-edm-postgame.md, reports/sabres-edm-dec1-postgame.png, reports/2026-12-01-sabres-edm-postgame.hero.json

## One-sentence version
"The Sabres outshot Edmonton 7-0 in overtime and still lost the shootout, and that's no fluke: since 2023-24 the team with more overtime shots on goal has won the shootout only 45% of the time, about a coin flip."

That's the story, and the headline nearly says it. But the dek opens with regulation chances and only gets to the coin flip in its fifth sentence, so the hook is buried.

## Verdict
**Publish with fixes** (editor scale: needs edits). The numbers and structure are sound and no banned phrases appear ("lopsided", "the home kind", "go the other way", "in reverse", "good end/bad end": none found). The fixes are about clarity: a dek that's too dense, a goalie paragraph that makes fans do the math, a "+0.67" that looks like a stat line, and a few lines that don't make sense alone. Every replacement below uses only numbers that are already in the story.

## Ranked issues

### 1. The dek is a six-sentence wall, and the main point comes late (lines 3-6)
It packs in nine numbers (3.3, 1.9, 7, 0, 0.9, 0.04, 0 for 2, 2-0, 4/7/3 of 4, 43%). The coin-flip finding, which is the reason a fan would share this, sits near the end. The overtime chance values (0.9 vs 0.04) are already on the chart, and the 4-team stat is better in the body.

Current:
> **The Sabres took a point in Edmonton on Tuesday, and nearly two. Edmonton had the better chances in regulation, worth about 3.3 goals to Buffalo's 1.9.
> Then Buffalo had all of overtime: 7 shots on goal to 0, chances worth 0.9 goals to Edmonton's 0.04. Former Sabre Devon Levi stopped every one,
> Buffalo went 0 for 2 in the shootout, and Edmonton won it 2-0. Counting Buffalo, 4 teams since 2023-24 have outshot their opponent by 7 or more
> in an overtime that went to a shootout, and 3 of the 4 lost. It's a tiny sample, but it fits a bigger pattern: how a team plays in overtime says nothing about the shootout. Our call gave Buffalo 43%, so Edmonton's win counts as a hit.**

Replace with:
> **Buffalo had all of overtime in Edmonton on Tuesday: 7 shots on goal to 0. Former Sabre Devon Levi stopped every one, Buffalo went 0 for 2 in the shootout, and the Oilers won 3-2. Don't read much into the shootout. Since 2023-24, the team with more overtime shots on goal has won it only 45% of the time, about a coin flip. The Sabres still took a point after Edmonton had the better chances in regulation, worth about 3.3 goals to Buffalo's 1.9. We gave Buffalo a 43% chance to win, so Edmonton's win counts as a correct call.**

### 2. The goalie lines make the fan do subtraction, and Levi's line has no conclusion (lines 18-19)
"chances worth about 3.4: about 1.4 fewer goals" packs two ideas behind one colon. Levi's sentence stops at "worth about 2.9", which means nothing on its own. The "(40 counting misses)" asides don't earn their place in the body.

Current:
> **In goal:** Colten Ellis allowed 2 goals on 22 shots on goal (40 counting misses), chances worth about 3.4: about 1.4
> fewer goals than an average goalie would have allowed. Levi, who played for Buffalo in 2023-24 and 2024-25, allowed 2 on 31 shots on goal (38 counting misses), worth about 2.9.

Replace with:
> **In goal:** Colten Ellis allowed 2 goals on 22 shots on goal. Edmonton's chances against him were worth about 3.4 goals, so he gave up about 1.4 fewer than an average goalie would have. Levi, who played for Buffalo in 2023-24 and 2024-25, allowed 2 on 31 shots on goal. Buffalo's chances against him were worth about 2.9 goals.

(Optional: if Charlie wants Levi's "goals saved" figure in the body, the writer can round the stat-heads +0.85. That would be a new body number, so the Quant should sign off on it.)

### 3. "+0.67 a game" looks like a stat line, and the paragraph repeats the Receipts section (lines 34-36)
Current:
> That puts the Oilers at +0.67 a game, still 1st in the league. Edmonton has now scored fewer goals than its chances were worth
> in 8 of its 30 games. One game doesn't settle it either way.

Replace with:
> That drops the Oilers to 0.67 goals a game more than their chances were worth, still the best in the league. Edmonton has now scored fewer goals than its chances were worth in 8 of its 30 games.

(The cut sentence says the same thing as the Receipts line "one game can't confirm a season-long call.")

### 4. "What it means" opens with a record and no so-what (line 32)
Current:
> The point matters more than the shootout. Buffalo is 11-11-5 with 27 points in 27 games.

Replace with:
> The point matters more than the shootout. It keeps Buffalo at 11-11-5, with 27 points in 27 games: a point a game.

### 5. The chance explanation never ties back to this game's total (lines 40-42)
The rules say to tie the explanation to the headline number. The paragraph gives single-shot examples but never shows the sum. Also, "a chance worth about 20%" mixes up percent and goals.

Current:
> Draisaitl's goal from 11 feet was a chance worth about 20%; Norris's from
> 35 feet, about 4%. The values are scaled each season so that, across the league, chances add up to goals. Shootout attempts aren't counted.

Replace with:
> Draisaitl's goal from 11 feet was the kind of shot that goes in about 20% of the time; Norris's from 35 feet, about 4%. Add up all 40 of Edmonton's unblocked shots that way and you get about 3.4 goals. They scored 2. The values are adjusted each season so that, across the league, chances add up to the goals actually scored. Shootout attempts aren't counted.

### 6. Some lines don't make sense alone: "Our call gave Buffalo 43%" / "counts as a hit" (line 52, hero note)
Out of context, a fan doesn't know what "43%" is a chance of, and "a hit" is unclear.

Current (line 52):
> - **The Ledger** gave the Sabres 43%, so Edmonton's win counts as a hit.

Replace with:
> - **The Ledger** gave the Sabres a 43% chance to win, so Edmonton's win counts as a correct call.

Current (hero JSON "note"):
> "A point in Edmonton. Our 43% Sabres call counts as a hit."

Replace with:
> "A point in Edmonton. We gave the Sabres a 43% chance to win, so Edmonton's win counts as a correct call."

### 7. "came a man short" is unclear about who was short (lines 15-16)
Current:
> Edmonton didn't get a shot on goal, even when it had
> the extra skater late in overtime; Buffalo's last shot on goal came a man short.

Replace with:
> Edmonton didn't get a shot on goal, even when it had the extra skater late in overtime. Buffalo's last shot on goal came while the Sabres were a man short.

### 8. Overtime wording overstates the finding (dek, line 28)
What we measured is overtime shots on goal, not "how a team played". (If you take fix #1, the dek version goes away. This fixes the body.)

Current (line 28):
> How a team played in overtime told you nothing about who would win the shootout.

Replace with:
> Outshooting the other team in overtime told you nothing about who would win the shootout.

### 9. "How we checked it" checks shot counts, not chance values (lines 44-46). Writer/Quant, not a wording fix
The check confirms the score and shot counts, but nothing in the body says how we know the chance values are right. One plain sentence would cover it, e.g. that the model was tested on a past season it never saw. That's a factual claim the Quant has to confirm and word, so I'm not supplying text.

### 10. Hero line 2 says "a coin flip" without "about" (hero JSON)
45% isn't exactly a coin flip. The story body says "about a coin flip", so match it.

Current:
> "how often the team with more overtime shots on goal wins the shootout, since 2023-24: a coin flip"

Replace with:
> "how often the team with more overtime shots on goal has won the shootout since 2023-24: about a coin flip"

### 11. Chart (minor, optional: needs a regenerate and re-freeze before publish)
A fan can read it in five seconds: the title is the takeaway, the bars are labeled, and overtime length is noted. Two small things for a screenshot that travels without the story:
- The title's "the better of regulation" leaves out what Edmonton was better at. Suggested title: "Edmonton had the better chances in regulation. Buffalo had the overtime, 7 shots on goal to 0". Update the alt text on line 8 to match.
- The subtitle doesn't give the result. Suggested: "Sabres at Oilers, Dec. 1 (Oilers won 3-2 in a shootout): what each team's chances were worth, by period. Overtime is five minutes."
- The footer's "78 unblocked shots" is mild jargon. "78 shots that weren't blocked" is optional.

## What works
- The headline carries the score and the hook.
- "How rare that overtime was" is well done: small sample first, labeled as small, then the bigger sample that makes the point.
- The scorecard line ("0 is perfect and a coin flip scores 0.25") explains the grade clearly.
- The story body has no stat-head terms (xG, GSAx, Brier); they appear only in the stat-heads section.
