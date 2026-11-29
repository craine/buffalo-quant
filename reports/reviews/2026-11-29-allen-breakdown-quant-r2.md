# Quant review, round 2: 2026-11-29-allen-breakdown (commit 78a5785e)

**Verdict: FAIL. Two short wording fixes are needed, then it's ready for Final.** All round-1 issues are fixed. Every new number matches
my independent round-1 queries (Weeks 8-11, 80+ attempts, n 23):
- Allen's drop rate is 7.6%, 2nd of 23 (median 3.8%).
- His completion vs. expected with dropped throws removed is +7.78 in the first 6 games and +3.59 in games 7-10. That ranks 14th of 23 (median +3.86).
- With drops in, games 7-10 are at -2.73.
- Yards per catch: 1504/114 = 13.2 and 1104/90 = 12.3.
- Points per scramble in the first 6 games: +1.04.
- The Week 8 BAL interception is in the 1st quarter, 1 air yard, -4.4. It is the only interception in games 7-11 that FTN charts as a drop.
- Coleman has 0 FTN drops.
- The hero's pressure numbers are now computed.
- Week 12 (-19.5) is his worst game by completion vs. expected (and by points per pass play).

## Fixes

1. **Headline overclaims "almost no scrambling."** He had 6 scrambles in games 7-11, or 1.2 a game against his usual 2.7, and 3 of them came in Week 12. Everywhere else the story says "scrambling far less."
   Old: `# Where Josh Allen's slump comes from: fewer catches, interceptions on short throws and almost no scrambling`
   New: `# Where Josh Allen's slump comes from: fewer catches, interceptions on short throws and far fewer scrambles`

2. **Hero line misstates the drop count, and the claim isn't code-backed.** Drops went from 6 to 10, which is not double. The *rate* more than doubled: 3.5% to 7.6%, 2.17 times. Add an assert (`ftn.drops/ftn.att` ratio > 2) and reword.
   Old: `throwing just as deep; his receivers' drops more than doubled`
   New: `throwing just as deep; his receivers' drop rate more than doubled`

Optional, for consistency with the new "far less" wording:
   Old: `The scrambles mostly stopped: from about 2.8 a game to 1.2`
   New: `The scrambles fell by more than half: from about 2.8 a game to 1.2`

## Checked this round
- The md, all three PNGs, the hero and the build.py dek.
- All three charts are clean:
  - The placement title is no longer clipped.
  - The pressure bars are now one neutral color.
  - The chart 3 footer shows sample sizes (200 / 169, with 143 charted for pressure). 143 matches the PFR-derived 142.8.
- The dek matches the reframed story.
- No betting language. Small samples are labeled (placement, Coleman, risky throws).
