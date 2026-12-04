# Quant final check (stage 4): 2026-12-04 Sabres at Canucks pregame

## Verdict: PASS (publish)

Every new or reworded number and claim checks out against the raw tables. The generator reproduces the committed .md, .hero.json and PNG byte for byte. The logger hasn't changed and still gives 0.56. No new issues. The only thing still waiting is the process step: once the logger runs, the Ledger line updates to the logged timestamp (left out of this check, as instructed).

## Changed items checked

| Claim (new or reworded) | Independent check | Result |
|---|---|---|
| Lead: "the most chances a game in the NHL, a hair more than San Jose" | Rescaled xGA/gp (factor 0.9963, 459 games): VAN 3.497, SJS 3.484, CHI 3.275 | PASS (per-game framing, correct order) |
| "Over 30 games, that's about 17 goals' worth more than an average team would allow" | VAN xGA 104.9 minus 2.944 x 30 = +16.6 | PASS. It describes Vancouver's own excess and makes no rank claim. SJS is +16.7, but over 31 games, so the sentence doesn't conflict. |
| Matchup: "San Jose is next at 3.48" | SJS 3.484, 2nd | PASS |
| "123 of the 131 goals ... (the other 8 went into empty nets)" | raw_nhl_plays goals against VAN: 131 (129 REG, 2 OT, 0 SO). 8 have goalieInNetId null, and VAN's goalie digit in situationCode is 0 on all 8. The other 123 have a goalie in net. Scores in raw_nhl_games give 131 in 30 games = 4.367. The only VAN shootout game (Nov 21 vs MIN) was a VAN win, so no shootout goal counts against them. | PASS (checked two ways) |
| "one of the Canucks' two biggest weaknesses ... the one least likely to last" | VAN goaltending -18.1, chances allowed +16.6, chances created 14.7 below average pace. So goaltending is one of the top two (the largest). Persistence from first half to second half, 2023-24 to 2025-26 (96 team-seasons): goaltending r = 0.22, chances allowed 0.68, chances created 0.77. | PASS. Goaltending is the least lasting even counting all three weaknesses. |
| Bullets: "about 14 more ... than the chances they faced were worth; about 2 more: most of the gap closed" | Bottom quarter: -14.0 -> -1.8 (n 24), so 87% of the gap closed | PASS |
| Bullets: "gave up about 13 goals' worth more than the league average ... still gave up about 9 more" | Top quarter, chances allowed vs. season mean: +12.9 -> +8.9 (n 24). 18 of 24 teams were still above average. | PASS. The new wording now reads correctly as allowed, not earned. |
| Closer: "Giving up lots of chances is the part most likely to stay" | Same data | PASS |
| "The model also doesn't account for Buffalo playing its second game in two nights" | nhl_game_model features are intercept, raw rating and home only (no rest term). BUF played at CGY on Thu Dec 3 (01:00Z Dec 4), and Dec 4 is a Friday. VAN last played Dec 1 at WSH, so 2 days off. | PASS |
| Header "Where the 18 extra goals come from" | VAN xGA - GA = -18.1 | PASS |
| Hero note: "the most chances a game in the league" | Same as lead | PASS |
| Chart title and San Jose label | Viewed the image. The title says "a game". The "San Jose" label sits on the SJS dot (3.48, 3.58), next to the Canucks (3.50, 4.10) and Sabres (3.24, 3.18). The footer shows source, 32 teams and 459 games. | PASS |
| Stat-heads: "SJS 2nd at 3.484/gp, +16.7. VAN xGF below average pace 14.7" | 3.484, +16.725, 14.658 | PASS |

## Logger (not run)
- `git diff HEAD~2 -- src/ledger/` is empty: the logger and model are unchanged since stage 2.
- claim_text: "Sabres beat the Canucks in Vancouver (any result: regulation, OT or shootout)". It matches the story's 56% call.
- I recomputed the model with the logger's own calls on a scratch copy of the DB:
  - P(BUF) 0.5631, rounds to 0.56; the logger's assert holds
  - mu BUF 3.52, VAN 3.06; regulation-tie chance 0.156; model nhl-game-v0.1
  - ratings use games before 2026-12-04 only
- Puck drop is 02:00 UTC Dec 5, which matches raw_nhl_schedule (game 2026020462, VAN home, BUF away).
- BUF_at_VAN isn't in ledger/predictions.csv yet.

## Reproducibility
- I ran the generator on a scratch copy (/tmp/qa-van/final/repo, DB copied). Its output matches the committed .md, .hero.json and sabres-van-dec4-allowed.png exactly.
- Its new asserts pass: 8 empty-net goals, SJS second, VAN first.
- PINS match my figures: extra [16.6, 18.1, 3.484, 16.7, 14.7].

## Not checked here (outside the scope of this change)
- The review-gate JSON (reports/reviews/2026-12-04-sabres-van-pregame.json has uncommitted edits)
- Freezing the published images (freeze_images.py)

Both are publish-step chores.

Scripts: /tmp/qa-van/final/e.py (goals against and empty nets, records and rest), f.py (xGA ranks and weakness sizes), g.py (split-half persistence including chances created).
