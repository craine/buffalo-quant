# Editor review: 2026-11-29-allen-midseason (commit ea1c2cad)

**Verdict: FAIL (needs edits).** It's a good story with a strong turn ("it's not Allen, it's every hot start"), and a fan
can follow it. It isn't ready: one factual line ("zero is roughly average"), labels that don't read alone, a chart
label sitting on its own line, and no "how we checked it" line. Numbers below change once the Quant's fix 1 is applied;
use the corrected values (6 of 6, 85%, 86%, -0.02, and so on). Quant edits 2-10 apply as written; I don't repeat them here.

## One sentence for radio
"Josh Allen cools off every midseason, but so do most quarterbacks who start that hot. This year's dip is far bigger than
normal, and dips that big usually bounce back: we give him about an 86% chance the rest of his season beats his last five games."

## Edits, most important first

1. **Say "his last five games", not "games 7-11", wherever a fan meets 2026 alone.** "Games 7-11" makes a reader count.
   - Hero big 2 old: "our chance Allen's pass plays are better the rest of the way than in games 7-11"
     new: "our chance Allen's passing is better the rest of the way than in his last five games"
   - Lede old: "to be better over the rest of the year than he was in games 7-11."
     new: "to be better over the rest of the year than in his last five games."
   (Keep "games 7-11" in the history sections, where it means the same stretch every year.)

2. **Hero lines must stand alone.**
   - Hero big 1 old: "of hot-starting quarterbacks cool off in games 7-11, not just Allen"
     new: "of quarterbacks who start hot cool off by midseason, not just Allen"
   - Hero note old: "2026's is bigger than 91% of seasons, and drops like it usually reverse."
     new: "2026's dip is bigger than 91% of quarterback seasons since 2018, and dips like it usually bounce back."

3. **"Points added per pass play" is explained well**, with a real situation (3rd-and-8). One line is wrong and one is
   missing.
   - Old: "About +0.20 is excellent; zero is roughly average."
     new: "About +0.20 is excellent. Zero means his pass plays broke even; a typical starter is around +0.08." (writer
     computes the typical-starter number in code)
   - CLAUDE.md wants a real computed example. Add one line with a real Allen play from 2026 and its value (writer pulls it
     from the data), e.g. "His [play] against [team] was worth +X; [interception] cost -Y."

4. **Add how we checked the 86%.** Every story says how we checked its key number. The Quant found that using past
   seasons' actual misses instead of a bell curve gives the same answer. After "Our model puts it at 86%." add:
   "We checked it a second way, using how far real seasons actually missed their forecasts instead of a smooth curve,
   and got the same answer. It assumes he keeps playing: quarterbacks who were benched or hurt before game 15 aren't in
   the comparison." (writer computes the second-way number in code and quotes it)

5. **Chart title doesn't read alone.** "Allen's usually cool off on schedule" is vague.
   - Old: "Hot starts cool off. Allen's usually cool off on schedule. This year's went further."
     new: "Most hot starts cool off, and Allen's past dips were normal. 2026's is far bigger."
   - Use the same text for the image alt text in the md.

6. **Chart fixes (looked at the PNG).**
   - The "What usually happens, given the first 6" label sits on top of the black fit line at the right edge (the line
     runs through "happens,"). Move it below the line further left (around x = 0.40, 0.08 below the line) or above it.
   - The "2020" label touches the fit line; nudge it up or right.
   - Empty band at the top: y-axis runs to 0.55 but nothing sits above 0.47; the gap between subtitle and plot is large.
     Tighten to about 0.5.
   - Footer: "Points added = expected points added per dropback, scrambles included." Add sacks and, after the fix,
     "two-point tries excluded." Source and sample size are there. Good.
   - Bills blue and red, high contrast. Good.

7. **Small wording.**
   - "a midseason drop like his (or bigger, relative to the start)" -> "a midseason drop like his or bigger, given how
     they started".
   - "Our model puts it at 87%." -> "Our forecast puts it at 86%." (the lede calls it "our forecast"; use one word.)

## Checked, fine
- No stat terms in the body; EPA/OLS/residual live only in "For the stat-heads".
- None of Charlie's rejected phrases ("lopsided", "the home kind", "go the other way", "in reverse", "good end/bad end").
  No betting language.
- Headline reads alone. Site dek reads alone (with the Quant's "most quarterbacks" fix).
- Structure: finding first, chart, then what we measured, the turn, what it isn't, what changes, 2026, what's next.
  Short paragraphs, headers tell the story. The interceptions section is the best "so what" in the piece.
