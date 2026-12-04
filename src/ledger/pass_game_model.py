"""Pass-game call model (pass-game-v0.1): the chance a team's passing game helps more than it hurts in a game,
i.e. its average EPA per dropback in that game is above zero.

Dropbacks = nflverse `pass == 1` plays: pass attempts, sacks and QB scrambles. Spikes, two-point tries and no-plays are left out.
Inputs: the offense's EPA per dropback so far that season, and the opponent defense's EPA per dropback allowed so far (both through
the previous week). Logistic regression trained on 2018-2024 regular-season games from week 4 on; tested on 2025 and 2026.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from src.db import query

VERSION = "pass-game-v0.1"
TRAIN = (2018, 2024)


def dropbacks(seasons=(2018, 2026), thru=None):
    w = f" AND NOT (season = 2026 AND week > {thru})" if thru else ""
    p = query(f"""SELECT season, week, game_id, posteam, defteam, epa, qb_spike, two_point_attempt, play_type
                  FROM raw_pbp WHERE season BETWEEN {seasons[0]} AND {seasons[1]} AND season_type = 'REG' AND pass = 1
                  AND epa IS NOT NULL{w}""")
    return p[(p.qb_spike.fillna(0) == 0) & (p.two_point_attempt.fillna(0) == 0) & (p.play_type != "no_play")]


def games(p):
    g = p.groupby(["season", "week", "game_id", "posteam", "defteam"]).agg(n=("epa", "size"), s=("epa", "sum")).reset_index()
    g["epa"] = g.s / g.n
    g = g.sort_values(["season", "week"]).reset_index(drop=True)
    for key, col in (("posteam", "off_td"), ("defteam", "def_td")):
        cs = g.groupby(["season", key]).s.cumsum() - g.s
        cn = g.groupby(["season", key]).n.cumsum() - g.n
        g[col] = cs / cn.replace(0, np.nan)
    g["y"] = (g.epa > 0).astype(int)
    return g.dropna(subset=["off_td", "def_td"])


def fit(g):
    tr = g[g.season.between(*TRAIN) & (g.week >= 4)]
    return LogisticRegression().fit(tr[["off_td", "def_td"]].values, tr.y.values), float(tr.y.mean())


def backtest(g, m, base):
    te = g[(g.season >= 2025) & (g.week >= 4)]
    p = m.predict_proba(te[["off_td", "def_td"]].values)[:, 1]
    return dict(n=len(te), brier=float(((p - te.y) ** 2).mean()), brier_base=float(((base - te.y) ** 2).mean()),
                p=p, y=te.y.values)


def call(offense, defense, season=2026, thru=12):
    """Chance that `offense`'s passing game helps more than it hurts against `defense` in its next game."""
    p = dropbacks(thru=thru)
    g = games(p)
    m, base = fit(g)
    cur = p[p.season == season]
    o = float(cur[cur.posteam == offense].epa.mean())
    d = float(cur[cur.defteam == defense].epa.mean())
    return float(m.predict_proba([[o, d]])[0, 1]), o, d, m, base, g


def last4_test(thru=None):
    """Same model, but with each side's last four games as inputs instead of the season so far. Scored on 2025-26 games where both
    sides have a full four-game window (in practice, week 6 on)."""
    g = games(dropbacks(thru=thru)).sort_values(["season", "week"]).reset_index(drop=True)
    for key, col in (("posteam", "off4"), ("defteam", "def4")):
        out = pd.Series(index=g.index, dtype=float)
        for _, d in g.groupby(["season", key]):
            s = d.s.shift().rolling(4, min_periods=4).sum()
            n = d.n.shift().rolling(4, min_periods=4).sum()
            out[d.index] = s / n
        g[col] = out
    g = g.dropna(subset=["off4", "def4"])
    tr, te = g[g.season.between(*TRAIN) & (g.week >= 5)], g[(g.season >= 2025) & (g.week >= 5)]
    b, by = {}, {}
    for name, cols in (("last4", ["off4", "def4"]), ("season", ["off_td", "def_td"])):
        m = LogisticRegression().fit(tr[cols].values, tr.y.values)
        err = (m.predict_proba(te[cols].values)[:, 1] - te.y) ** 2
        b[name] = float(err.mean())
        by[name] = err.groupby(te.season).mean()
    both = bool((by["season"] < by["last4"]).all())
    return dict(n=len(te), games=int(te.game_id.nunique()), min_week=int(te.week.min()), both_seasons=both, **b)


def grade(game_id, offense):
    """Outcome for a pass-game call: 1 if `offense`'s average EPA per dropback in `game_id` is above zero, every snap counted,
    with the same dropback rules the model uses (spikes, two-point tries and no-plays out)."""
    season = int(game_id[:4])
    fin = query(f"SELECT home_score FROM raw_schedules WHERE game_id = '{game_id}'")
    assert len(fin) == 1 and fin.home_score.notna().all(), f"{game_id} isn't final yet"
    p = dropbacks(seasons=(season, season))
    d = p[(p.game_id == game_id) & (p.posteam == offense)]
    assert len(d) > 0, f"no dropbacks for {offense} in {game_id}"
    v = float(d.epa.mean())
    return int(v > 0), v, len(d)


def backup_term_test():
    """Does a 'backup QB starting' flag improve the model? Train 2019-2024 (week 4 on) with and without the flag; score 2025.
    Backup = the offense's starter isn't its main QB so far that season (src/metrics/nfl_playoffs._qb_games)."""
    from src.metrics.nfl_playoffs import _qb_games
    g = games(dropbacks())
    q = _qb_games()[["game_id", "team", "backup"]].rename(columns={"team": "posteam"})
    g = g.merge(q, on=["game_id", "posteam"], how="inner")
    g["b"] = g.backup.astype(int)
    tr, te = g[g.season.between(2019, 2024) & (g.week >= 4)], g[(g.season == 2025) & (g.week >= 4)]
    out = {}
    for name, cols in (("without", ["off_td", "def_td"]), ("with", ["off_td", "def_td", "b"])):
        m = LogisticRegression().fit(tr[cols].values, tr.y.values)
        err = (m.predict_proba(te[cols].values)[:, 1] - te.y.values) ** 2
        out[name] = float(err.mean())
        out[name + "_backup_games"] = float(err[te.b.values == 1].mean())
    out.update(n=len(te), n_backup=int(te.b.sum()))
    return out
