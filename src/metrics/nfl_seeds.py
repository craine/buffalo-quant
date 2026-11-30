"""NFL playoff seeds and how far each seed went, 1990-2025, checked against the playoff bracket every time they load.

- 2002-2025: seeds from raw_nfl_standings (nfldata); results from raw_schedules (nflverse).
- 1990-2001: seeds, wild-card games and champions from config/nfl_seeds_1990_2001.json (Wikipedia season pages), with the Super Bowl
  matchups confirmed against a second page (List of Super Bowl champions), and 1999-2001 confirmed against raw_schedules.
Checks (all seasons): every playoff team has exactly one seed; the higher seed hosts every wild-card game; wild-card pairings add to 9
(3v6, 4v5, and 2v7 from 2020); bye seeds never play a wild-card game; each season has two Super Bowl teams and one winner.
"""
import json

import numpy as np
import pandas as pd

from src.db import ROOT, query

OLD = ROOT / "config" / "nfl_seeds_1990_2001.json"
# nflverse abbreviations in raw_schedules for the 1999-2001 overlap check (Rams and Raiders used STL and OAK then)
ABBR = {"Jacksonville Jaguars": "JAX", "Indianapolis Colts": "IND", "Seattle Seahawks": "SEA", "Tennessee Titans": "TEN",
        "Buffalo Bills": "BUF", "Miami Dolphins": "MIA", "St. Louis Rams": "STL", "Tampa Bay Buccaneers": "TB",
        "Washington Redskins": "WAS", "Minnesota Vikings": "MIN", "Dallas Cowboys": "DAL", "Detroit Lions": "DET",
        "Oakland Raiders": "OAK", "Baltimore Ravens": "BAL", "Denver Broncos": "DEN", "New York Giants": "NYG",
        "New Orleans Saints": "NO", "Philadelphia Eagles": "PHI", "Pittsburgh Steelers": "PIT", "New England Patriots": "NE",
        "New York Jets": "NYJ", "Chicago Bears": "CHI", "Green Bay Packers": "GB", "San Francisco 49ers": "SF"}


# franchise codes (today's abbreviation) for the 1990-2001 names, so counts by team join up with 2002+ (Oilers -> TEN, Raiders -> LV,
# Chargers -> LAC, Rams -> LA, 1990s Browns -> CLE)
FRANCHISE = {"Buffalo Bills": "BUF", "Los Angeles Raiders": "LV", "Oakland Raiders": "LV", "Cincinnati Bengals": "CIN", "Miami Dolphins": "MIA",
             "Kansas City Chiefs": "KC", "Houston Oilers": "TEN", "Tennessee Titans": "TEN", "San Francisco 49ers": "SF", "New York Giants": "NYG",
             "Chicago Bears": "CHI", "Philadelphia Eagles": "PHI", "Washington Redskins": "WAS", "New Orleans Saints": "NO", "Denver Broncos": "DEN",
             "New York Jets": "NYJ", "Detroit Lions": "DET", "Dallas Cowboys": "DAL", "Atlanta Falcons": "ATL", "Pittsburgh Steelers": "PIT",
             "San Diego Chargers": "LAC", "Minnesota Vikings": "MIN", "Green Bay Packers": "GB", "Cleveland Browns": "CLE",
             "New England Patriots": "NE", "Indianapolis Colts": "IND", "Jacksonville Jaguars": "JAX", "Carolina Panthers": "CAR",
             "Tampa Bay Buccaneers": "TB", "Arizona Cardinals": "ARI", "Seattle Seahawks": "SEA", "St. Louis Rams": "LA",
             "Baltimore Ravens": "BAL"}


def _old():
    d = json.loads(OLD.read_text())
    rows = []
    for s in d["seasons"]:
        seed = {t: (c, int(k)) for c, m in s["seeds"].items() for k, t in m.items()}
        assert len(seed) == 12 and len(s["wild_card"]) == 4, s["season"]
        for g in s["wild_card"]:
            (ch, h), (ca, a) = seed[g["home"]], seed[g["away"]]
            assert ch == ca and h < a and h + a == 9 and h in (3, 4), (s["season"], g)
        assert seed[s["afc_champion"]][0] == "AFC" and seed[s["nfc_champion"]][0] == "NFC", s["season"]
        w, l = d["super_bowls"][str(s["season"])]
        assert s["super_bowl_winner"] == w and {s["afc_champion"], s["nfc_champion"]} == {w, l}, s["season"]
        for c, m in s["seeds"].items():
            for k, t in m.items():
                rows.append(dict(season=s["season"], conf=c, team=t, franchise=FRANCHISE[t], seed=int(k),
                                 sb=t in (s["afc_champion"], s["nfc_champion"]), won=t == s["super_bowl_winner"]))
    # overlap with our play-by-play: 1999-2001 wild-card games and Super Bowls must match exactly
    g = query("SELECT season, game_type, home_team, away_team, home_score, away_score FROM raw_schedules "
              "WHERE season BETWEEN 1999 AND 2001 AND game_type IN ('WC', 'SB')")
    for s in [x for x in d["seasons"] if x["season"] >= 1999]:
        ours = g[(g.season == s["season"]) & (g.game_type == "WC")]
        o = set(zip(ours.home_team, ours.away_team, ours.home_score.astype(int), ours.away_score.astype(int)))
        w = {(ABBR[x["home"]], ABBR[x["away"]], x["home_score"], x["away_score"]) for x in s["wild_card"]}
        assert o == w, (s["season"], o ^ w)
        sb = g[(g.season == s["season"]) & (g.game_type == "SB")].iloc[0]
        assert {sb.home_team, sb.away_team} == {ABBR[s["afc_champion"]], ABBR[s["nfc_champion"]]}
        assert (sb.home_team if sb.home_score > sb.away_score else sb.away_team) == ABBR[s["super_bowl_winner"]]
    return pd.DataFrame(rows)


def _new(last=2025):
    st = query(f"SELECT season, conf, team, seed FROM raw_nfl_standings WHERE season BETWEEN 2002 AND {last} AND seed IS NOT NULL")
    st["seed"] = st.seed.astype(int)
    st["franchise"] = st.team
    g = query(f"SELECT season, game_type, home_team, away_team, home_score, away_score FROM raw_schedules "
              f"WHERE season BETWEEN 2002 AND {last} AND game_type IN ('WC', 'DIV', 'CON', 'SB')")
    seed = st.set_index(["season", "team"]).seed
    playoff = set(zip(g.season, g.home_team)) | set(zip(g.season, g.away_team))
    assert playoff == set(seed.index), "seeded teams differ from teams that played a playoff game"
    wc = g[g.game_type == "WC"]
    for r in wc.itertuples():
        h, a = seed[(r.season, r.home_team)], seed[(r.season, r.away_team)]
        assert h < a and h + a == 9, (r.season, r.home_team, r.away_team)
        bye = (1,) if r.season >= 2020 else (1, 2)
        assert h not in bye and a not in bye
    sb = g[g.game_type == "SB"]
    teams = set(zip(sb.season, sb.home_team)) | set(zip(sb.season, sb.away_team))
    won = set(zip(sb.season, np.where(sb.home_score > sb.away_score, sb.home_team, sb.away_team)))
    st["sb"] = [(a, b) in teams for a, b in zip(st.season, st.team)]
    st["won"] = [(a, b) in won for a, b in zip(st.season, st.team)]
    return st


def seeds(last=2025):
    """One row per playoff team, 1990-last: season, conf, team, franchise (today's code), seed, sb (reached the Super Bowl), won."""
    a = pd.concat([_old(), _new(last)], ignore_index=True)
    assert a.groupby("season").sb.sum().eq(2).all() and a.groupby("season").won.sum().eq(1).all()
    assert a.season.nunique() == last - 1990 + 1
    return a
