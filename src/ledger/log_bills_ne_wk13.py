"""Log the Bills-at-Patriots calls (Sunday, Dec. 6, 2026, 4:25 p.m. ET) before kickoff. Run once, on Charlie's go-ahead.

- Bills win: points model (points-win-v0.1), ratings from games through 2026 week 12, New England at home, adjusted for New England
  starting a backup QB (Drake Maye, fibula) with the measured 2019-2025 backup-QB effect.
- The Bills' passing game helps more than it hurts: pass-game-v0.1
  (src/ledger/pass_game_model.py), season-to-date dropback EPA for the offense and the defense through week 12.
"""
from datetime import datetime, timezone

from src.ledger import pass_game_model as pg
from src.ledger import points_model as pm
from src.ledger.ledger import add_prediction, load_to_db

GAME = "2026_13_BUF_NE"
THRU = 12
KICKOFF = datetime(2026, 12, 6, 21, 25, tzinfo=timezone.utc)


def drives_complete():
    from src.db import query
    dw = query("SELECT week, COUNT(DISTINCT game_id) g FROM clean_drives WHERE season = 2026 GROUP BY week").set_index("week").g
    sw = query(f"SELECT week, COUNT(*) g FROM raw_schedules WHERE season = 2026 AND game_type = 'REG' AND week <= {THRU} AND home_score IS NOT NULL GROUP BY week").set_index("week").g
    assert all(int(dw.get(w, 0)) == int(n) for w, n in sw.items()), "clean_drives is stale: run make clean"


def win_call(ne_backup_qb=True, opp_term=True, drop_ne_off_weeks=()):
    """Bills' win chance. With `ne_backup_qb`, New England starts someone other than its main QB (Maye): its projection drops by
    qb_effect()['team'] points and Buffalo's rises by qb_effect()['opp'] (2019-2025 games, src/metrics/nfl_playoffs.py).
    `opp_term=False` skips Buffalo's bump; `drop_ne_off_weeks` leaves those 2026 New England offensive games out of the ratings
    (sensitivity checks for the story's stat-heads section)."""
    drives_complete()
    coef, res, te, summ = pm.backtest(test={2024: 99, 2025: 99, 2026: THRU})
    g = pm._drives()
    if drop_ne_off_weeks:
        g = g[~((g.season == 2026) & (g.posteam == "NE") & g.week.isin(drop_ne_off_weeks))]
    o, d, lg, pace, lp = pm.ratings(g, 2026, THRU + 1)
    rb, _, _ = pm.raw_prediction(o, d, lg, pace, lp, "BUF", "NE")
    rn, _, _ = pm.raw_prediction(o, d, lg, pace, lp, "NE", "BUF")
    pb, pn = pm.predict(coef, rb, 0), pm.predict(coef, rn, 1)       # New England at home
    if ne_backup_qb:
        from src.metrics.nfl_playoffs import qb_effect
        e = qb_effect()
        pn, pb = pn + e["team"], pb + (e["opp"] if opp_term else 0)
    _, pairs = pm.paired_misses()
    return 1 - pm.win_chance(pn, pb, pairs), pb, pn


def maye_out(argv):
    """True if run with --maye-out, False with --maye-plays; refuses anything else (no flag, or both)."""
    a, b = "--maye-out" in argv, "--maye-plays" in argv
    if a == b:
        raise SystemExit("Confirm Drake Maye's status first (Friday's report or Charlie's go): run with exactly one of --maye-out or --maye-plays")
    return a


def main():
    import sys
    out = maye_out(sys.argv)
    p_win, pb, pn = win_call(ne_backup_qb=out)
    p_bp, bo, nd = pg.call("BUF", "NE", thru=THRU)[:3]
    assert (round(p_win, 2), round(p_bp, 2)) == ((0.70, 0.66) if out else (0.60, 0.66)), "inputs changed: re-pin and re-review before logging"
    data = f"data through 2026 week {THRU}; story: Bills at Patriots preview"
    for subject, claim, metric, t, p, ver, note in [
        ("BUF win", "Bills beat the Patriots in Foxborough (any result; a tie counts as a miss)", "BUF_win", "win", p_win, "points-win-v0.1+qb" if out else "points-win-v0.1",
         f"projections BUF {pb:.1f}, NE {pn:.1f}" + (" with a backup QB starting for NE (qb_effect)" if out else "") + "; paired training misses"),
        ("Bills passing game", "The Bills' passing game helps more than it hurts (average EPA per dropback above zero, every snap counted; dropbacks include sacks and QB scrambles; spikes, two-point tries and penalty no-plays don't count)",
         "BUF_pass_epa_pos", "0", p_bp, pg.VERSION, f"BUF offense {bo:+.3f}/dropback, NE defense allows {nd:+.3f}"),
    ]:
        pid = add_prediction(game_id=GAME, subject=subject, claim_text=claim, metric=metric, threshold=t,
                             probability=round(float(p), 2), model_version=ver, sport="NFL", kickoff=KICKOFF, season="2026", week="13",
                             notes=f"{note}; {data}")
        print(pid, f"{p:.0%}", claim)
    load_to_db()


if __name__ == "__main__":
    main()
