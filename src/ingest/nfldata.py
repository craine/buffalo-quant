"""nfldata standings (Lee Sharpe / nflverse) -> raw_nfl_standings. Seasons 2002 onward, one row per team-season, with playoff seed.

Source: https://raw.githubusercontent.com/nflverse/nfldata/master/data/standings.csv (verified 200 on 2026-11-30).
Only the `seed` column is used downstream; its `playoff` outcome column is incomplete (blank for the 2025 Patriots, a Super Bowl team),
so playoff results always come from raw_schedules. src/metrics/nfl_seeds.py checks every seed against the actual playoff bracket.
Replaces the whole table on each run (idempotent). Fails loudly if the source is unreachable; never substitutes data.
"""
import io
import urllib.request

import pandas as pd

from src.db import connect

URL = "https://raw.githubusercontent.com/nflverse/nfldata/master/data/standings.csv"


def main():
    with urllib.request.urlopen(URL, timeout=120) as r:
        df = pd.read_csv(io.BytesIO(r.read()))
    need = {"season", "conf", "division", "team", "wins", "losses", "ties", "seed"}
    assert need <= set(df.columns), f"standings.csv schema changed: {sorted(df.columns)}"
    df = df.astype({"season": "int64", "team": "string", "conf": "string", "division": "string"})
    con = connect()
    con.execute("DROP TABLE IF EXISTS raw_nfl_standings")
    df.to_sql("raw_nfl_standings", con, index=False)
    con.commit()
    print("raw_nfl_standings", len(df), int(df.season.min()), int(df.season.max()))


if __name__ == "__main__":
    main()
