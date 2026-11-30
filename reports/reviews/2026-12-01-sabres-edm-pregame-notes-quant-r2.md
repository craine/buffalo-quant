# Quant review, round 2: Sabres at Oilers preview (Dec. 1, 2026)

Reviewed: commit b0b85187: story, chart, hero JSON, share image, Game Notes, site dek, generator, notes generator and logger (logger read only,
not run). Independent queries in a scratch dir, run against the rebuilt shared DB. No files edited.

## Verdict: FAIL (two text fixes, no number changes)

All numbers are right now. Two sentences claim more than the data shows. One of them uses wording I suggested in round 1 for the notes, so that
error started with my review.

## 1. Data coverage: fixed

- `clean_nhl_shots_xg` now has 1312/1312/1312/427 games by season. No regular-season game through Nov. 28 is missing shots (query: 0).
- New guard `missing = set(gm.game_id) - set(u.game_id)` covers all seasons the generator reads. Good.

## 2. Numbers: all re-derived and matching

- Records 11-11-4 / 18-7-4, 26 / 40 points, BUF road 6-4-4, EDM home 7-5-2, EDM 4th by points percentage (3rd by raw points).
- EDM chances 2.711 a game (27th; 6th-fewest), goals 3.448 (4th-most), 78.6 chances' worth vs 100 goals, +21.4 (+0.737 a game, 1st);
  next best COL +0.641. BUF allows 3.178 a game (6th-most); goals vs. average goalie -4.4 (25th); EDM +0.8 (15th).
- Within 10 ft 13.4% (5,158 shots); 40+ ft 2.2%. 2026-27 rescale 1.000.
- Goals (cross-checked against `raw_nhl_plays`, not only the shot table): Draisaitl 25 (1st), McDavid 16, Thompson 17, 6th and not tied
  (25, 24, 22, 19, 18, 17, 16). Draisaitl's own shots: 22 goals on 13.7 worth, 157 shots; 3 empty-net goals.
- Levi: 15 games in the EDM net (plays table agrees); dressed for 43 + 20 = 63 BUF games.
- Split-half: 96 team-seasons; top quarter +13.8 → -0.5 (n 24); best five +18.3 to +25.8; only CBJ 2024-25 kept more than half.
  EDM full seasons -17.4, -20.7, +2.8.
- Rest 3 / 2 days, Friday / Saturday in Seattle; last season BUF won both games (5-1, 4-3 OT). Puck drop 01:00 UTC = 8 p.m. ET.
- Win chance: home and away are handled correctly in both the generator and the logger. EDM's expected goals use `home=1`, and
  `win_prob(home=EDM, away=BUF)`; BUF = 1 - EDM. 0.433 (my own Poisson calculation: 0.43), EDM 3.28 / BUF 2.89, tie 0.162.
  Logger asserts 0.43; claim text, version and puck drop match. Hero 43% / +21, dek 43%, share image 43%.
- Goalie table matches the corrected run (Luukkonen -2.7 55th, Ellis -0.3 37th, Lyon -1.4 50th, Levi 15 gp 89.1% -0.5 42nd, Jarry +1.4 27th).
- Chart: correct values, readable, footer has source + 32 teams, 427 games. Title fits.

## 3. Issues

**A. Overclaim (lede and notes point 2).** "Teams that finish as well as Edmonton has this season have mostly come back to average in the
second half." Edmonton is +0.74 goals a game. No first half in the three-year sample got that high: the best was +0.63 a game (VAN 2023-24,
+25.8 in 41). After the same 29 games, only one team was ahead of Edmonton's +21.4: TBL 2024-25, +23.9, which then went -6.7 the rest of
the season. That's one team, not "teams ... mostly". The evidence is about the best finishers: the top quarter and the five best first halves.
- Old (story lede, and the second sentence of "Edmonton history" in `notes_sabres_edm_dec1.py`):
  `Teams that finish as well as Edmonton has this season have mostly come back to average in the second half.`
- New: `The best-finishing teams in the first half of a season have mostly come back to average in the second half.`
- Same fix, looser wording, in hero `note` and site dek: `Teams that hot usually come back to average.` →
  `The NHL's best finishers usually come back to average.` (the share image is drawn from the hero note, so regenerate it).
- Optional, and it would need computing in the generator: a second way to show it. After 29 games, the top quarter of the last three seasons
  (24 teams, avg +11.8) finished the rest of the season at -0.5 as a group; Tampa Bay 2024-25 (+23.9 after 29) went -6.7 the rest of the way.

**B. Inaccurate method sentence (body).** "We tested the shot values on a full season the model never saw (2025-26)". The published shot values
come from the model refit on all three seasons, 2025-26 included (`nhl_xg.fit_and_score`, FULL). What was tested out of sample was the method,
and this season is never in training. This wording is also mine from round 1.
- Old: `We tested the shot values on a full season the model never saw (2025-26), and each season we`
  `scale them so the league's chances add up to the league's goals.`
- New: `We checked the method on a full season it wasn't built on (2025-26), this season's shots are never used to build it, and each season we`
  `scale the values so the league's chances add up to the league's goals.`

No other overclaims. "Mostly because Buffalo allows so many chances and the game is in Edmonton" is supported: on neutral ice with a
league-average Buffalo defense, the Sabres would be 51%. No betting content.
