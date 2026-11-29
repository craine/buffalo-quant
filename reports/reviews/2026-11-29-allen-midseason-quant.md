# Quant review, round 3: 2026-11-29-allen-midseason (commit 56f286b1)

**Verdict: PASS.**

Change since round 2: the hero note now opens "On average," (round-2 required fix, applied word for word in the generator
and the committed hero.json). Nothing else changed: the md, PNG, logger and site dek are identical to 5e8d6fa1
(`git diff --quiet`).

All numbers were re-derived independently in round 2 (see -quant-r2.md) and still stand: 85% (48 hot starts),
86% (normal 0.862, empirical 0.856), 91% (0.913). The hero note now matches the evidence (Allen's mean gap -0.012;
seasons from -0.105 to +0.074).

Open item, not a blocker for the story: how the Ledger call resolves if Allen plays no 15+ dropback game after Week 12
(Charlie's call). Logger not run.
