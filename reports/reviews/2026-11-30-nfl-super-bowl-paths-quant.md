# Quant review, round 3: 2026-11-30-nfl-super-bowl-paths (commit f4792b67)

**Verdict: publish.**

The diff from 121ca224 is one line of the seed chart's footer text in the generator, plus the regenerated seed PNG. No query, number or story text changed. The md and hero.json are byte-identical in the clean regeneration.

The new footer claim, "Before 2002 the 4 seed was a wild card", is correct:
- Before 2002 each conference had three divisions, so seeds 4-6 were wild cards.
- The code backs it: `nfl_seeds.wild_card()` and the pinned 1992 BUF, 1997 DEN, 1999 TEN and 2000 BAL wild cards.

The round-2 findings (-quant-r2.md) stand.
