# The Bills are 10-1. Here's how often teams like that reach the Super Bowl

**Since 1999, 26 NFL teams have won 10 of their first 11 games, as the Bills have this season. Every one made the playoffs. 10 reached the
Super Bowl (38%) and 4 won it (15%). Even the 11-0 teams reached it only 4 times in 7, and only one won. A great record
gets you in; the seed it earns matters more. Since 1990, No. 1 seeds have filled 37 of the 72 Super Bowl spots, and no other seed comes close.**

![Even a 10-1 start reaches the Super Bowl less than 2 times in 5](nfl-sb-paths-nov30-record.png)

## How we counted

We took every team's regular season since 1999 (861 team-seasons) and its record after its 11th game, then checked whether it played in that season's
Super Bowl and whether it won. For example, the 2009 Saints were 11-0 after 11 games and won it all. The 2011 Giants were 6-5 and won it too.
A tie counts as half a win.

| Record after 11 games | Teams | Made the playoffs | Reached the Super Bowl | Won it |
|---|---|---|---|---|
| 11-0 | 7 | 100% | 4 (57%) | 1 (14%) |
| 10-1 | 26 | 100% | 10 (38%) | 4 (15%) |
| 9-2 | 53 | 100% | 16 (30%) | 9 (17%) |
| 8-3 | 87 | 92% | 9 (10%) | 4 (5%) |
| 7-4 | 130 | 70% | 13 (10%) | 7 (5%) |
| 6-5 | 124 | 42% | 2 (2%) | 2 (2%) |
| 5-6 | 128 | 17% | 0 (0%) | 0 (0%) |
| 4-7 or worse | 306 | 2% | 0 | 0 |

- **No team has reached the Super Bowl from 4-7 or worse** since 1999. The lowest final records to get there were 9-7: the 2008 Cardinals and the 2011 Giants.
- **The best start isn't safe either.** Of the seven 11-0 teams, the 2009 Saints were the only champions. The 2007 Patriots went 16-0 and lost the Super Bowl.
- **Late runs happen.** The 2001 Patriots and 2011 Giants were 6-5 after 11 games and won it.

## Does the rest of the schedule matter?

Some, mostly for getting in. We rated every remaining opponent by its record in games against everyone else that season, then split teams with the same record
into thirds by how hard their last games were.

- **Teams on the bubble (6-5 or 7-4):** with the easiest remaining schedules (43% average opponent win share), 61% made the playoffs.
  With the hardest (58%), 48%. They won about half a game fewer down the stretch (3.1 against 2.6).
- **Contenders (8-3 or better):** 33% of those with the easiest finish reached the Super Bowl, against 16% with the hardest. That's 19 teams against 9,
  a small sample.

A soft finish helps you win a few more games, and that can mean a better seed. That's where the real edge is.

## The seed

![Half of all Super Bowl teams since 1990 were No. 1 seeds](nfl-sb-paths-nov30-seed.png)

| Seed | Teams | Reached the Super Bowl | Won it |
|---|---|---|---|
| 1 | 72 | 37 (51%) | 16 (22%) |
| 2 | 72 | 19 (26%) | 9 (12%) |
| 3 | 72 | 3 (4%) | 2 (3%) |
| 4 | 72 | 9 (12%) | 5 (7%) |
| 5 | 72 | 2 (3%) | 2 (3%) |
| 6 | 72 | 2 (3%) | 2 (3%) |
| 7 | 12 | 0 (0%) | 0 (0%) |

- **The No. 1 seed is half the battle.** It reached 37 of 72 Super Bowl spots since 1990: 12 of 24 in 1990-2001 and 25 of 48 since. Only the top seed gets a week off now (since 2020); before, the top two did.
- **Wild cards rarely get there, but they finish.** Four 5 or 6 seeds have reached the Super Bowl, and all four won it: the 2005 Steelers, 2007 Giants, 2010 Packers and 2020 Buccaneers.
- **The 3 seed has the worst record of any division winner:** 3 trips, fewer than the 4 seed (9).
- **No 7 seed has made it** in 12 tries since the format began in 2020.

## AFC vs. NFC

The pattern by seed is about the same in both conferences: the 1 or 2 seed represented the AFC 27 times in 36 and the NFC 29 times.
The NFC's No. 1 seeds have won more titles (10 to 6), and the NFC leads in titles overall, 19 to 17.

The big difference is who. Since 1990, New England reached 11 Super Bowls and Kansas City 5: 16 of the AFC's 36.
In the NFC no franchise has more than 4.

## The Bills' four trips

Buffalo is tied with Denver and Pittsburgh for third on the AFC list, with 4 trips, all in a row from 1990 to 1993, as the
1, 1, 4 and 1 seed. Three of the four came as the No. 1 seed, and Buffalo lost all four.

## How we checked it

- Records and results come from the nflverse schedules file, every game since 1999. Each season has exactly two Super Bowl teams and one winner.
- Seeds since 2002 come from the nfldata standings file. Seeds for 1990-2001 come from each season's Wikipedia playoff page, and every Super Bowl matchup was
  checked against a second page. Every season's seeds pass the bracket test: the higher seed hosted every wild-card game, the matchups paired the right seeds,
  and teams with a week off never played that weekend. For 1999-2001, the seeds' wild-card games match our own game results exactly.
- Every number in this story is computed in code and checked each time the story builds.

## For the stat-heads

- Team-seasons 1999-2025: 861 (703 of 16 games, 158 of 17). Wins after game 11, ties = 0.5, binned by floor.
- Remaining-schedule strength: mean over games 12+ of the opponent's final win share excluding its games against the team. Thirds within each
  record group (6-7 wins: n 249; 8+ wins: n 173). Correlation of remaining strength with rest-of-season win share, 4-9 wins after 11: r = -0.19.
- Seeds: `src/metrics/nfl_seeds.py`, 444 playoff teams, 1990-2025. 7 seed exists only from 2020.
