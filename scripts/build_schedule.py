"""Write reports/schedule/upcoming.json: every remaining regular-season Bills and Sabres game.

The site build reads only committed files, so the home page's "next game" comes from this file. Re-run it after a schedule
change (postponement, flex): `PYTHONPATH=. python3 scripts/build_schedule.py`. Each game carries the id the Ledger uses for it,
so the home page can show a call once one is logged.
"""
import json
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from src.db import ROOT, query
from src.site.build import TEAM_COLORS

OUT = ROOT / "reports" / "schedule" / "upcoming.json"
NHL_SEASON = 20262027
NFL_SEASON = 2026
NFL_NAMES = {"ARI": "Cardinals", "ATL": "Falcons", "BAL": "Ravens", "BUF": "Bills", "CAR": "Panthers", "CHI": "Bears", "CIN": "Bengals",
             "CLE": "Browns", "DAL": "Cowboys", "DEN": "Broncos", "DET": "Lions", "GB": "Packers", "HOU": "Texans", "IND": "Colts",
             "JAX": "Jaguars", "KC": "Chiefs", "LA": "Rams", "LAC": "Chargers", "LV": "Raiders", "MIA": "Dolphins", "MIN": "Vikings",
             "NE": "Patriots", "NO": "Saints", "NYG": "Giants", "NYJ": "Jets", "PHI": "Eagles", "PIT": "Steelers", "SEA": "Seahawks",
             "SF": "49ers", "TB": "Buccaneers", "TEN": "Titans", "WAS": "Commanders"}
ET = ZoneInfo("America/New_York")


def nfl_games():
    s = query(f"""SELECT game_id, gameday, gametime, home_team, away_team FROM raw_schedules
                  WHERE season = {NFL_SEASON} AND game_type = 'REG' AND home_score IS NULL
                  AND (home_team = 'BUF' OR away_team = 'BUF') ORDER BY gameday""")
    out = []
    for r in s.itertuples():
        start = datetime.strptime(f"{r.gameday} {r.gametime}", "%Y-%m-%d %H:%M").replace(tzinfo=ET).astimezone(timezone.utc)
        home = r.home_team == "BUF"
        opp = r.away_team if home else r.home_team
        out.append({"team": "Bills", "league": "NFL", "opp": NFL_NAMES[opp], "home": home,
                    "start_utc": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "ledger_game_id": r.game_id})
    return out


def nhl_games():
    s = query(f"""SELECT game_id, game_date, start_utc, home, away FROM raw_nhl_schedule
                  WHERE season = {NHL_SEASON} AND game_type = 2 AND game_state NOT IN ('OFF', 'FINAL')
                  AND (home = 'BUF' OR away = 'BUF') ORDER BY start_utc""")
    out = []
    for r in s.itertuples():
        home = r.home == "BUF"
        opp = r.away if home else r.home
        out.append({"team": "Sabres", "league": "NHL", "opp": TEAM_COLORS[opp][2].title(), "home": home, "start_utc": r.start_utc,
                    "ledger_game_id": f"NHL_{NHL_SEASON}_{r.game_date}_{r.away}_at_{r.home}"})
    return out


def main():
    games = sorted(nfl_games() + nhl_games(), key=lambda g: g["start_utc"])
    assert games and all(g["start_utc"].endswith("Z") for g in games)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"written_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "games": games}, indent=1) + "\n")
    print(f"{len(games)} games -> {OUT.relative_to(ROOT)}; next: {games[0]}")


if __name__ == "__main__":
    main()
