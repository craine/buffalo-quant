# Quant review, round 2: 2026-11-30-nfl-super-bowl-paths (commit 121ca224)

**Verdict: publish.** Every round-1 blocker is fixed, and every new number matches my own independent queries from round 1 (see -quant-r1.md).

## New and changed numbers, checked against my round-1 queries
- **Wild cards.** 8 trips and 6 titles since 1990. The four 4-seed wild cards before 2002 are the 1992 Bills, 1997 Broncos, 1999 Titans and 2000 Ravens. The four 5/6 seeds since 2002 all won. Matches.
- **4 seed vs 3 seed.** Since 2002 the 4 seed has 5 trips in 48 and the 3 seed has 3. The 3 seed has 3 trips in 72 overall. Matches.
- **Bubble teams (6-5 or 7-4).** The groups now use the same rounded-down buckets as the table: n 87/83/84 (254 total).
  - Opponents' other games won: 43% (easiest third) vs 58% (hardest).
  - Made the playoffs: 62% vs 48%. Games won down the stretch: 3.13 vs 2.63.
  - By record: 7-4 teams 86% (37 teams) vs 51% (49). 6-5 teams 44% (50) vs 43% (35).
  - "35 to 50 teams each" is correct. Matches.
- **Contenders, since 2002.** Share that became the No. 1 seed: 27% (easiest third) vs 30% (hardest). Top-two seed: 67% vs 51%. Matches.
- **Lead.** Since 2002, 10-1 teams that became No. 1 seeds reached 7 Super Bowls out of 15; the other 10 reached 3. Matches.
- **Ties.** The table and the splits now use the same buckets. The text states the 8-2-1 rule.
- **Small samples.** The 11-0 group of 7 is labelled. The bubble groups (35-50 teams) and contenders (19 vs 9) are labelled.
- **Stat-heads.** The hindsight caveat is present.

## Code
- **`_divisional()`** checks two rules: the best seed left hosts the worst seed left, and the two home teams are the two best seeds left. That pins the order of the 1 and 2 seeds from 1999 on. It agrees with my round-1 checks.
- The other new checks are present: wild-card games within a conference, Super Bowl AFC vs NFC, and OAK/SD/STL mapped to current franchises.
- **1990-1998.** The 1-vs-2 order is still not checked in code, because we have no divisional games for those years. I confirmed it externally in round 1 (Hall of Fame bracket pairings, all seasons). The story doesn't claim more than the code checks.
- `tests/test_nfl_seeds.py`: 3 passed.

## Non-blocking
- **Opening line of the schedule section.** "A little, and mostly for getting in" sits slightly at odds with the contender result (33% vs 16% reached the Super Bowl). That result is labelled small, so it's acceptable.
- **The 15-vs-10 lead split is hindsight.** Finishing as the No. 1 seed partly reflects how the team played after game 11. The story's wording ("is what gets you there most often") is descriptive and fine.

Unchanged numbers were verified in round 1 and re-confirmed by the clean regeneration in the final check.
