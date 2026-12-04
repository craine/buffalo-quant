"""Log the Sabres-Canucks call (Dec 4, 2026) before puck drop. Run once, on Charlie's go-ahead.

Probability recomputed here from NHL game model v0.1 with ratings from games through Dec 3 (every Dec. 3 game final), the same inputs
the pregame story uses. Puck drop 9:00 PM ET (02:00 UTC Dec 5), per the league schedule. Buffalo is the road team.
"""
from datetime import datetime, timezone

from src.ledger import nhl_game_model as m
from src.ledger.ledger import add_prediction, load_to_db

GAME = "NHL_20262027_2026-12-04_BUF_at_VAN"
PUCK_DROP = datetime(2026, 12, 5, 2, 0, tzinfo=timezone.utc)


def main():
    t, coef, p_ot, _ = m.train()
    off, de, lg, ratio = m.ratings(t, 20262027, "2026-12-04")
    mb, mv = m.mu(coef, m.raw(off, de, lg, ratio, "BUF", "VAN"), 0), m.mu(coef, m.raw(off, de, lg, ratio, "VAN", "BUF"), 1)
    p_v, p_tie = m.win_prob(mv, mb, p_ot)          # home team first
    p_b = 1 - p_v
    assert round(p_b, 2) == 0.56
    pid = add_prediction(game_id=GAME, subject="Sabres at Canucks", claim_text="Sabres beat the Canucks in Vancouver (any result: regulation, OT or shootout)",
                         metric="BUF_win", threshold="win", probability=round(p_b, 2), model_version=m.VERSION, sport="NHL",
                         kickoff=PUCK_DROP, season="20262027", week="",
                         notes=f"expected goals BUF {mb:.2f}, VAN {mv:.2f}; tie after 60 {p_tie:.3f}; data through 2026-12-03; puck drop 9:00 PM ET; story: Sabres at Canucks")
    print(pid, f"{p_b:.0%}")
    load_to_db()


if __name__ == "__main__":
    main()
