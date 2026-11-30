"""Log the Josh Allen rest-of-season call (story: Allen's midseason dip, Nov. 29, 2026). Run once, on Charlie's go-ahead,
before kickoff of Bills at Patriots (Dec. 6, 2026, 4:25 p.m. ET).

Claim: Allen's passing game is better for Buffalo over the rest of the 2026 regular season (his games 12 on) than in his games 7-11.
Measured exactly as in the story: EPA per dropback (passes, sacks, scrambles; two-point tries excluded), games with 15+ dropbacks. Games 7-11: -0.021.
Probability: the story's rest-of-season model (src/reports/allen_midseason_nov29.py).
Resolves after the Bills' regular-season finale (vs. Jets, Jan. 10, 2027); the kickoff checked here is the next game's.
Void if Allen plays no further regular-season game with 15+ dropbacks (Charlie's rule, Nov. 30, 2026).
"""
from src.ledger.ledger import add_prediction, load_to_db
from src.reports.allen_midseason_nov29 import main as story

NEXT_GAME = "2026_13_BUF_NE"


def main():
    s = story()
    assert round(s["mid"], 3) == -0.021 and round(s["p_up"], 2) == 0.86
    pid = add_prediction(
        game_id=NEXT_GAME, subject="Josh Allen, rest of 2026",
        claim_text=("Josh Allen's passing game is better for Buffalo over the rest of the 2026 regular season (his games 12 on) than in his "
                    "games 7-11, when it hurt more than it helped (expected points added per dropback, sacks and scrambles included, "
                    "two-point tries excluded, games with 15+ dropbacks; games 7-11: -0.02)"),
        metric="ALLEN_epa_db_rest_gt_g7_11", threshold=f"{s['mid']:.3f}", probability=round(s["p_up"], 2),
        model_version="qb-window-ols-v0",
        notes=(f"forecast rest {s['fc']:+.3f} per dropback; OLS on {s['n15']} QB-seasons 2018-2025; similar seasons {s['sim']} "
               f"({s['sim_up']:.0%} rose); data through 2026 week 12; logged before {NEXT_GAME} kickoff; "
               "resolves after the 2026 regular-season finale (2026_18_NYJ_BUF, 2027-01-10); "
               "void if Allen plays no further 2026 regular-season game with 15+ dropbacks (Charlie, 2026-11-30)"))
    print(pid, f"{s['p_up']:.0%}")
    load_to_db()


if __name__ == "__main__":
    main()
