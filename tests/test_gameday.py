"""Home page and Ledger page helpers (src/site/gameday.py)."""
from datetime import datetime, timezone

import pandas as pd

from src.site import gameday


def _m(rows):
    cols = ["id", "sport", "game_id", "metric", "claim_text", "probability", "outcome", "brier", "created_at_utc", "resolves_at_utc", "actual_value"]
    return pd.DataFrame(rows, columns=cols)


def test_record_counts_the_side_above_50():
    m = gameday.ledger_frame(_m([
        ["P1", "NHL", "g1", "BUF_win", "x", 0.51, "0", 0.2601, "", "2026-11-28T01:00:00Z", ""],   # leaned Buffalo, lost: wrong
        ["P2", "NHL", "g2", "BUF_win", "x", 0.35, "1", 0.4225, "", "2026-11-23T00:00:00Z", ""],   # leaned the other team, Buffalo won: wrong
        ["P3", "NFL", "g3", "BUF_win", "x", 0.55, "1", 0.2025, "", "2026-11-27T01:15:00Z", ""],   # right
        ["P4", "NHL", "g4", "BUF_playoffs", "x", 0.16, "", "", "", "2027-04-11T00:00:00Z", ""],   # open
    ]))
    r = gameday.record(m)
    assert (r["n"], r["right"], r["by"]["Bills"], r["by"]["Sabres"]) == (3, 1, (1, 1), (0, 2))
    assert abs(r["brier"] - (0.2601 + 0.4225 + 0.2025) / 3) < 1e-9


def test_when_is_eastern_time():
    assert gameday._when("2026-12-02T01:00:00Z") == "Tue. Dec. 1 · 8:00 p.m. ET"
    assert gameday._when("2026-12-06T21:25:00Z") == "Sun. Dec. 6 · 4:25 p.m. ET"


def test_schedule_file_drops_started_games():
    games = gameday.load_games(now=datetime(2026, 12, 2, 6, 0, tzinfo=timezone.utc))   # 5 hours after Sabres at Oilers starts
    assert games and all(g["start_utc"] > "2026-12-02T02:00:00Z" for g in games)
    assert all(g["team"] in ("Bills", "Sabres") and g["ledger_game_id"] for g in games)
