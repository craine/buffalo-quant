"""Log the Sabres-Oilers call (Dec 1, 2026) before puck drop. Run once, on Charlie's go-ahead.

Probability recomputed here from NHL game model v0.1 with ratings from games through Nov 28 (neither team played Nov 29-30), the same inputs
the pregame story uses. Puck drop 8:00 PM ET (01:00 UTC Dec 2), per the league schedule. Buffalo is the road team.
"""
from datetime import datetime, timezone

from src.ledger import nhl_game_model as m
from src.ledger.ledger import add_prediction, load_to_db

GAME = "NHL_20262027_2026-12-01_BUF_at_EDM"
PUCK_DROP = datetime(2026, 12, 2, 1, 0, tzinfo=timezone.utc)


def main():
    t, coef, p_ot, _ = m.train()
    off, de, lg, ratio = m.ratings(t, 20262027, "2026-11-29")
    mb, me = m.mu(coef, m.raw(off, de, lg, ratio, "BUF", "EDM"), 0), m.mu(coef, m.raw(off, de, lg, ratio, "EDM", "BUF"), 1)
    p_e, p_tie = m.win_prob(me, mb, p_ot)          # home team first
    p_b = 1 - p_e
    assert round(p_b, 2) == 0.44
    pid = add_prediction(game_id=GAME, subject="Sabres at Oilers", claim_text="Sabres beat the Oilers in Edmonton (any result: regulation, OT or shootout)",
                         metric="BUF_win", threshold="win", probability=round(p_b, 2), model_version=m.VERSION, sport="NHL",
                         kickoff=PUCK_DROP, season="20262027", week="",
                         notes=f"expected goals BUF {mb:.2f}, EDM {me:.2f}; tie after 60 {p_tie:.3f}; data through 2026-11-28; puck drop 8:00 PM ET; story: Sabres at Oilers")
    print(pid, f"{p_b:.0%}")
    load_to_db()


if __name__ == "__main__":
    main()
