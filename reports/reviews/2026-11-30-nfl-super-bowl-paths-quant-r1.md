# Quant review: 2026-11-30-nfl-super-bowl-paths (stage 2)

Commit 204d914a, branch nfl-super-bowl-paths. Independent queries in a private scratch folder against raw_schedules / raw_nfl_standings and the seed JSON. I did not re-run the generator to read its output.

**Verdict: don't publish as is. Publish with the fixes below.** Most numbers re-derive exactly. Two factual errors come from the seed section treating "4 seed" as if it meant the same thing before and after 2002. Two more sentences claim things no code computes.

## Ranked issues

### 1. (Blocker) "Wild cards ... all four won it" is false. One of the omitted wild cards is the 1992 Bills.
From 1990 to 2001 each conference had three divisions, so seeds 1-3 were division winners and seeds **4-6 were wild cards**. Four 4-seed Super Bowl teams in that era were wild cards: 1992 Bills (lost), 1997 Broncos (won), 1999 Titans (lost) and 2000 Ravens (won). Wild cards since 1990: **8 trips, 6 titles**, not 4 and 4. The Bills section repeats the problem by listing 1992 as "4 seed" without saying it was a wild card.
- Old: `- **Wild cards rarely get there, but they finish.** Four 5 or 6 seeds have reached the Super Bowl, and all four won it: the 2005 Steelers, 2007 Giants, 2010 Packers and 2020 Buccaneers.`
- New (needs the generator to compute 8 / 6 and the 4-seed split): `- **Wild cards rarely get there, but they often finish.** Wild-card teams have reached 8 Super Bowls since 1990 and won 6. Four of those trips came as 5 or 6 seeds, and all four won: the 2005 Steelers, 2007 Giants, 2010 Packers and 2020 Buccaneers. Before 2002 the 4 seed was a wild card too: the 1992 Bills, 1997 Broncos, 1999 Titans and 2000 Ravens.`

### 2. (Blocker) "fewer than the 4 seed (9)" compares a division winner with a seed that was partly wild cards
The 4 seed's 9 trips = 4 as wild cards (1990-2001) + 5 as division winners (2002-2025). The 3 seed: 0 trips in 1990-2001 and 3 in 2002-2025. The claim that the 3 seed has the worst record of any division-winner seed still holds, but the comparison number is wrong.
- Old: `- **The 3 seed has the worst record of any division winner:** 3 trips, fewer than the 4 seed (9).`
- New: `- **The 3 seed has the worst record of any division winner:** 3 trips in 72 tries. Since 2002, when the 4 seed became a division winner, the 4 seed has made 5 trips in 48.`
- The seed table and seed chart also need a line saying what seeds 4-6 meant before 2002, for example: `Before 2002, seeds 1-3 were division winners and 4-6 were wild cards; since 2002, 1-4 are division winners.`
- Bills section. Old: `as the\n1, 1, 4 and 1 seed.` New: `as the\n1, 1, 4 (a wild card) and 1 seed.`

### 3. "A soft finish helps you win a few more games" is an overclaim, and "That's where the real edge is" has no number behind it
- Re-derived: bubble teams won 3.14 vs 2.65 more games (easiest vs hardest third), about half a game, with the same number of games left (5.14 vs 5.17). For contenders it was 3.60 vs 3.03.
- I checked the seed claim (2002-2025 contenders, 8+ wins after 11). Easiest third: 27% No. 1 seeds and 67% top-two seeds. Hardest third: 30% No. 1 seeds and 51% top-two seeds. **A soft finish did not produce more No. 1 seeds.** It only shows up in top-two seeds. The "real edge" sentence contradicts the story's own seed message.
- Old: `A soft finish helps you win a few more games, and that can mean a better seed. That's where the real edge is.`
- New: `A soft finish is worth about half a win down the stretch. That can move a team up the seeding, but it didn't make teams more likely to land the No. 1 seed.` (If kept, the generator must compute the No. 1 seed shares, 27% and 30%.)

### 4. Method description: "split teams with the same record into thirds" is not what the code does
The code pools records (6-7 wins; 8-11 wins) and splits the pooled group. Records are spread unevenly across the thirds. The hardest bubble third has 47 7-4 teams vs 35 in the easiest (a 7-4 team is far likelier to make it), so the pooled gap understates rather than inflates. Within 6-5 there is **no gap** (44% easiest vs 43% hardest). The whole bubble effect comes from 7-4 teams (86% vs 51%). The pooled difference (61% vs 48%) is only marginal (Fisher p ~ 0.07). The contender gap (19 of 58 vs 9 of 58) is borderline (p ~ 0.05) and is already labelled small.
- Old: `then split teams with the same record\ninto thirds by how hard their last games were.`
- New: `then split teams with similar records\ninto thirds by how hard their last games were.`
- Suggested addition after the bubble bullet (generator must compute it): `Nearly all of that gap came from 7-4 teams; for 6-5 teams the schedule made almost no difference.`
- Note for stat-heads: opponent strength uses opponents' **final** records, including games played after game 11. It is a hindsight measure, not something a fan could compute about the Bills' schedule today. Say so.

### 5. Lead: "the seed it earns matters more" is not computed
Nothing compares record with seed head to head. I checked within record (2002+): 10-1 teams that became No. 1 seeds reached 7 of 15 Super Bowls vs 3 of 10 that didn't; 9-2 teams 9 of 15 vs 4 of 28. That supports the idea, but the story doesn't compute it.
- Old: `A great record\ngets you in; the seed it earns matters more.`
- New: `A great record\ngets you in; the seed it earns is what gets you there most often.` (This matches the hero note.) Or have the generator compute and cite the within-record split above.

### 6. Ties and floor binning: table rows hide tied teams
Floor binning puts 8-2-1 (2012 49ers, a Super Bowl team) in the "8-3" row, 7-3-1 in "7-4", 5-5-1 in "5-6", and so on. Strict 8-3 is 86 teams and 8 trips; the row says 87 and 9. The schedule section uses `cw <= 7`, so it **drops** 7-3-1 teams (5) that the table counts in 7-4. This is inconsistent but small. Fixes:
- Under the table, old: `A tie counts as half a win.` New: `A tie counts as half a win, rounded down: an 8-2-1 team is counted with the 8-3 teams.`
- Make split(6, 7) use `wb` (6 or 7 after flooring) so it matches the table rows. Numbers would change slightly and must be re-pinned.

### 7. Small samples not labelled
"Even the 11-0 teams reached it only 4 times in 7" is 7 teams. The 10-1 row is 26 teams. The "No 7 seed in 12 tries" line is 12. Add "(a small group)" after "4 times in 7". On the chart, the 11-0 bar should carry "small sample" in its label or in the footer.

### 8. Seeds module checks are not sufficient on their own (data is right; the code wouldn't catch some errors)
- 1990-2001: the checks cannot tell seed 1 from seed 2. Swapping the two bye teams passes every assertion, and that swap is exactly the No. 1-seed headline number. There is no divisional-round check, and the "second source" covers only Super Bowl matchups. Seeds 3/4 vs 5/6 are pinned only through wild-card home team and pairing.
- 2002-2025: same gap (no 1-vs-2 check). Wild-card pairings are not checked to be within a conference. Super Bowl teams are not checked to be one AFC and one NFC.
- Suggested additions: (a) in the divisional round the 1 seed hosts the lowest remaining seed (rule since 1990; raw_schedules has the games from 1999); (b) higher seed hosts every non-Super Bowl playoff game; (c) both wild-card teams are in the same conference; (d) seeds 1-3 (1990-2001) or 1-4 (2002+) are division winners (standings `div_rank == 1`).
- I ran (a)-(d) on 2002-2025: all pass. Seeds within division winners and within wild cards are also ordered by win percentage. I ran (a) on 1999-2001 using raw_schedules: all pass.
- Franchise codes: `_new()` sets `franchise = team`, so 2002+ rows keep OAK, SD and STL rather than LV, LAC and LA. No count in this story changes (Raiders 1, Chargers 1, Rams 4 either way), but this is a latent join bug.

### 9. 1990-2001 seed spot-check against other sources
- Pro Football Reference 1992 standings: Bills, Oilers and Chiefs are wild cards, and Miami, Pittsburgh and San Diego are division winners. This matches the file and confirms 1992 Bills = wild card.
- Pro Football Hall of Fame "playoff results 1990s" page (all games 1990-1999): for **every season 1990-1998** (and 1999 via raw_schedules, 2000-2001 via raw_schedules), the wild-card pairings and the divisional pairings fit the file's seeds under the rule that the 1 seed hosts the lowest remaining seed. That independently confirms the 1-vs-2 order in all 12 seasons. Examples:
  - 1992: AFC winners were the 3 and 4 seeds; Pittsburgh (1) played Buffalo (4) and Miami (2) played San Diego (3).
  - 1993: NFC winners were the 4 and 6 seeds; Dallas (1) played Green Bay (6).
  - 1995: AFC winners were the 3 and 5 seeds; Kansas City (1) played Indianapolis (5).
  - 1998: NFC winners were the 4 and 6 seeds; Minnesota (1) played Arizona (6).
- **No discrepancy found in the seed file.** Caveat: the HOF page reached me through a summarizer that mislabeled at least one score (1992 AFC title game). I relied only on its pairings, not its scores or home teams.
- I wanted to fetch PFR year pages for 1990, 1995, 1997 and 2000 directly, but those fetches needed approval and nobody answered.

### 10. Minor
- CLAUDE.md source row says "(Wikipedia, two pages per season checked)". Only the Super Bowl matchups were checked against a second page. Old: `(Wikipedia, two pages per season checked)`. New: `(each season's Wikipedia playoff page; Super Bowl matchups checked against a second page; bracket-checked in code)`.
- `src/ingest/nfldata.py` writes with `df.to_sql` directly instead of `db.write`. This breaks the pandas 3 string-dtype rule in CLAUDE.md. It works today; flagging for consistency.
- Site card: the story is inserted above the 2026-12-01 Sabres preview in a list commented "newest first". Check the intended order.
- 2026 rows in raw_nfl_standings already carry 14 current seeds. They are harmless here (`last=2025`), but anyone calling `seeds(2026)` would get in-progress seeds.

## Verified (all match)
- 861 team-seasons 1999-2025 (703 of 16 games, 158 of 17); 27 Super Bowls, one per season.
- Record table: 11-0: 7 / 100% / 4 / 1; 10-1: 26 / 100% / 10 / 4; 9-2: 53 / 100% / 16 / 9; 8-3 bin: 87 / 92% / 9 / 4; 7-4 bin: 130 / 70% / 13 / 7; 6-5 bin: 124 / 42% / 2 / 2; 5-6 bin: 128 / 17% / 0; 4-7 or worse: 306 / 2% / 0.
- Bills 2026: 11 regular-season games through 2026-11-26, 10-1, no ties; next game 2026-12-06.
- Named teams: the 11-0 teams (2005 IND, 2007 NE, 2009 IND, 2009 NO, 2011 GB, 2015 CAR, 2020 PIT), with only NO winning; 2007 NE finished 16-0 and lost; 2001 NE and 2011 NYG were 6-5 after 11 and won; the lowest final records of a Super Bowl team were 9-7 (2008 ARI, 2011 NYG).
- Schedule terciles: bubble n 85/82/82, strength 43%/51%/58%, playoffs 61%/59%/48%, games won after game 11 3.14/2.98/2.65. Contenders n 58/57/58, Super Bowl 33%/19%/16% (19 vs 9 teams). r = -0.195 (n 655).
- Seeds: 444 teams over 36 seasons. Super Bowl trips by seed 37/19/3/9/2/2/0, titles 16/9/2/5/2/2/0. No. 1 seed trips 12 of 24 (1990-2001) and 25 of 48 (2002+). 7 seeds 12 teams, 0 trips. Seeds 1 or 2 reached 27 times for the AFC and 29 for the NFC; No. 1 seed titles NFC 10, AFC 6; titles NFC 19, AFC 17.
- AFC franchises: NE 11, KC 5, then BUF, DEN and PIT 4 each, so "tied for third" is correct. In the NFC, five franchises have 4 (SEA, SF, NYG, PHI, LA) and none has more. Bills 1990-93 seeds 1, 1, 4, 1; lost all four.
- Hero JSON, share image and site dek numbers match.
- No betting language.
- Charts opened. Record chart: correct. Seed chart: numbers correct, but the 4-6 seed caveat is missing (issue 2).
