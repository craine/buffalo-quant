# Quant review, round 2: 2026-11-29-allen-exkc (commit 3ef2973b)

**Verdict: publish with one fix (R2-Q1).** All round-1 numeric/claim fixes verified; one sentence created by the Q3 fix now implies two separate forecasts.

## Re-verified independently (own script, same as round 1)
- Allen 2026: first 6 +0.275; games 7-11 -0.021 (169); KC -0.378 (26); without KC +0.044 (143); worst other -0.032.
- Rankings: 91.3% / 78.6% / 89.8%; expectations +0.155 / +0.239; residuals -0.176 (with KC) and -0.196 (fair), n 196.
- New: typical QB-season games 7-11 mean +0.0765 (all 5) and +0.1576 (worst dropped) -> "+0.08 to +0.16" correct.
- New: "0.20 below that ... (0.18 below)" = |-0.196| and |-0.176|, correct; "a touch further below normal" is accurate.
- Headline "numbers rise, but his dip is still bigger than 9 in 10 seasons", dek "games 7-11 look better", hero note and hero line 2: no longer claim the dip shrank. Correct.
- Chart: ylim now -0.4..0.9; max fair games 7-11 value is 0.851, so all 196 seasons are visible (checked in the image too).
- Pinned asserts added for 0.076, 0.158, -0.176.

## Issue
**R2-Q1. Redundant/misleading "forecast ... forecast".** "the original story's forecast and our 86% forecast compare" reads as two forecasts; they are one (the published 86%).
- Generator line: `What doesn't change: the original story's forecast and our {with_kc['p']:.0%} forecast compare the rest of his season with all five games,`
  -> `What doesn't change: the original story's {with_kc['p']:.0%} forecast compares the rest of his season with all five games,`
  (md: `...the original story's 86% forecast compares the rest of his season with all five games,`; next line "including Kansas City." unchanged.)
