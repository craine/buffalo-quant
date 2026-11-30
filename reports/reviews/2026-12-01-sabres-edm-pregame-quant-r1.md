# Quant review: Sabres at Oilers preview (Dec. 1, 2026)

Reviewed: commit aa75c7cf, `reports/2026-12-01-sabres-edm-pregame.md`, chart, hero JSON, share image, Game Notes,
site card, `src/ledger/log_sabres_edm_dec1.py` (read only, not run). Independent queries in a scratch dir; nothing in the repo edited.

## Verdict: FAIL (don't publish until regenerated)

## 1. Blocking: the shot table is missing every Nov. 28 game

`clean_nhl_shots_xg` (shared DB) holds 414 of the 427 regular-season games through Nov. 28. `raw_nhl_games`, `raw_nhl_schedule`
and `raw_nhl_plays` hold all 427. The 13 missing games are 2026020415-2026020427, all on Nov. 28, including **Edmonton's 3-2 OT win
at Seattle** (2026020427). The raw ingest was refreshed but `src/clean/nhl.py` + `src/metrics/nhl_xg.py` were not re-run.

Effect: the generator counts those 13 games in games played (from `raw_nhl_games`) but gives them zero chances and zero goals. Every
per-game chance, goal and finishing number for the 26 teams that played Nov. 28 is wrong, every rank built on them is suspect, player
goal totals miss Nov. 28 goals, and the game model (`nhl_game_model.team_games` fills missing xG with 0) rates Edmonton off a 0-0 game.
The generator's guard only checks `raw_nhl_games` vs the schedule, so it didn't catch it; its pins were set on the stale table.

Evidence: goals in `raw_nhl_plays` (non-shootout) with no matching row in `clean_nhl_shots_xg`: 72, all in those 13 games.
Draisaitl's official count from the plays table is 25 (`details_scoringPlayerTotal` max = 25), McDavid 16; the story says 24 and 15.

I rebuilt `clean_nhl_shots` and `clean_nhl_shots_xg` in a **copy** of the DB (/tmp, not the shared one). xG for all 515,704
pre-existing shots came out identical (max diff 0.0), so the training-season fingerprint is unaffected. Re-running the generator
(pins removed) on that copy changes:

| Item | Published | Corrected |
|---|---|---|
| EDM chances a game (rank) | 2.59 (27th) | 2.71 (27th, 6th-fewest) |
| EDM goals a game, non-EN (rank) | 3.34 (4th-most) | 3.45 (4th-most) |
| EDM goals beyond chances | +22 (+0.76/gp, 1st) | +21 (+0.74/gp, 1st) |
| Next best | +0.56 a game | +0.64 a game (COL) |
| EDM chances worth / goals | about 75 / 97 | about 79 / 100 |
| BUF chances allowed a game | 3.19, **4th-most** | 3.18, **6th-most** |
| BUF goals vs. average goalie | about 4 worse (25th) | about 4 worse (-4.4, 25th) |
| Within 10 ft / 40+ ft | 13.5% / 2.2% | 13.4% / 2.2% |
| Draisaitl official goals | 24, 1st | 25, 1st |
| Draisaitl own shots | 21 on ~13, 150 shots | 22 on ~14, 157 shots |
| McDavid | 15 | 16 |
| Thompson | 17, **5th** | 17, **6th** |
| Levi games in EDM net | 14 | 15 (he played Nov. 28; also 15 from `details_goalieInNetId` in raw plays) |
| Goalie table | Luukkonen -2.5 (54th), Lyon -1.3 (49th), Levi 14 gp 89.0% -0.6 (44th), Jarry +1.5 (25th) | Luukkonen -2.7 (55th), Lyon -1.4 (50th), Levi 15 gp 89.1% -0.5 (42nd), Jarry +1.4 (27th) |
| Model: Sabres win chance | **44%** | **43%** (EDM 57%) |
| Model goals EDM / BUF | 3.2 / 2.9 | 3.3 / 2.9 |
| 2026-27 rescale factor | 1.003 | 1.000 |

The angle survives (Edmonton still 1st in finishing, 27th in chances, 4th in scoring), but the headline probability, the hero, the share
image, the site dek ("Our model: Sabres 44%"), the chart and the logger all change.

**Fix:** re-run `python3 -m src.clean.nhl` and `python3 -m src.metrics.nhl_xg` on the shared DB (confirm 427 games for 2026-27 in
`clean_nhl_shots_xg`), re-pin and regenerate the story, chart, hero, share image and notes. Add a guard to the generator, e.g.
`assert set(g26.game_id) <= set(cur.game_id), "clean_nhl_shots_xg is stale: re-run src.clean.nhl and src.metrics.nhl_xg"`.
Logger: `assert round(p_b, 2) == 0.44` becomes `0.43` (it will correctly fail as written once the table is rebuilt).
Other stories pinned to Nov. 28 data that read this table may be affected too; worth a check.

## 2. Verified correct (independent queries)

- Records through Nov. 28: BUF 11-11-4 (26 pts), EDM 18-7-4 (40 pts). BUF road 6-4-4; EDM home 7-5-2. EDM 4th by points percentage
  (.690; 3rd by raw points, so "by points per game" is the right qualifier). All 427 games final (`OFF`).
- Rest: BUF last played Fri. Nov. 27 (home vs PIT), 3 days off; EDM played Sat. Nov. 28 at SEA, 2 days off. Dec. 1 is a Tuesday.
  Schedule: EDM home, BUF away, 01:00 UTC Dec. 2 = 8 p.m. ET = 6 p.m. MT.
- Last season: BUF won both (5-1 home Nov. 17, 2025; 4-3 OT at EDM Dec. 9, 2025).
- Split-half, 2023-24 to 2025-26: 96 team-seasons, all 82 games (these seasons are complete in the shot table). Top quarter (n 24)
  +13.8 first half, -0.5 second. Five best first halves: VAN 23-24 +25.8, CBJ 24-25 +23.2, WPG 24-25 +22.5, TBL 24-25 +21.3,
  DAL 23-24 +18.3 ("+18 to +26" correct). Only CBJ kept more than half (+13.3 of +23.2).
- Edmonton full seasons: -17.4 (23-24), -20.7 (24-25), +2.8 (25-26). "About what its chances were worth or less" is fair.
- Levi: dressed for 43 (2023-24) + 20 (2024-25) = 63 BUF regular-season games, roster listings.
- Win probability, home/away: generator and logger both build Edmonton's mean with `home=1`, Buffalo's with `home=0`, and call
  `win_prob(mu_home=EDM, mu_away=BUF)`, then Buffalo = 1 - Edmonton. Correct in both. Independent Poisson with the story's means
  (3.23/2.89, OT split to home 0.545 from 543 OT/SO games in 2023-25) gives 0.439, tie 0.164: the math is right; the inputs are stale.
- "Mostly because Buffalo allows so many chances and the game is in Edmonton": on the corrected ratings, neutral ice gives BUF 48%,
  neutral ice plus a league-average Buffalo defense gives 51%. Supported.
- Logger: claim text, metric, model version, puck drop and home/away all match the story; only the 0.44 assert and the logged value change.
- Chart: readable; footer has source, 32 teams, 427 games. But it is drawn from the stale table (Oilers dot and "+0.76 a game" move).

## 3. Overclaims

None beyond the stale data. "No team has finished better" is per game and this season only, and holds after the fix. Note for the writer:
through 29 games, 2024-25 Tampa Bay was +23.9 and finished the second half at -4.2: a useful "this has happened before" example if wanted
(new number; would need to be computed in the generator).

## 4. Brand rules

No betting content. "Favorite"/"favored" refers to the model's number, same usage as earlier published previews (Nov. 8, Nov. 11); optional
to soften (see Editor).
