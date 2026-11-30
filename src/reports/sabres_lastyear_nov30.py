"""Same record as a year ago: the Sabres after 26 games in 2026-27 vs. 2025-26, what last year's run was made of, and what it takes
to make the playoffs from here (Nov. 30, 2026).

Every number is computed from raw_nhl_games, raw_nhl_schedule and clean_nhl_shots_xg, pinned to games through AS_OF. The playoff
projection reuses the model and simulation from src/reports/sabres_playoff_chances.py (nhl-game-v0.1, src/metrics/nhl_playoffs.py).
Writes reports/2026-11-30-sabres-same-record.md, two PNGs and a hero JSON.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

from src.db import ROOT, query
from src.ledger import nhl_game_model as M
from src.metrics import nhl_playoffs as P
from src.metrics.nhl_team import shots
from src.reports.defense_baseline import BLUE, INK, MUTED, RED
from src.reports.sabres_postgame import finish, ordn

OUT = ROOT / "reports"
SLUG = "2026-11-30-sabres-same-record"
PNG_RACE, PNG_IF = "sabres-same-record-nov30-race.png", "sabres-same-record-nov30-whatif.png"
AS_OF, NEXT = "2026-11-28", "2026-11-29"
SEASON, LAST, US = 20262027, 20252026, "BUF"
PAST = (20232024, 20242025, 20252026)
N_SIMS = 20000
PP = ("5v4", "5v3", "4v3", "6v4", "6v3")       # opponent on the power play, including with its goalie pulled
GOLD, LIGHT = "#FFB81C", "#C9CDD4"


def team_games(G, season):
    g = G[(G.season == season) & ((G.home == US) | (G.away == US))].sort_values(["game_date", "game_id"]).copy()
    us_home = g.home == US
    g["gf"] = np.where(us_home, g.home_score, g.away_score)
    g["ga"] = np.where(us_home, g.away_score, g.home_score)
    g["pts"] = np.where(g.gf > g.ga, 2, np.where(g.last_period_type != "REG", 1, 0))
    g["n"] = np.arange(1, len(g) + 1)
    return g


def stretch(u, games):
    """Per-game numbers for one run of Buffalo games. u: unblocked, non-empty-net shots with season-rescaled xg."""
    x = u[u.game_id.isin(set(games.game_id))]
    n = len(games)
    f, a = x[x.team == US], x[x.opp == US]
    ev = x[x.strength == "5v5"]
    sh = a[a.strength.isin(PP)]               # opponent on the power play: Buffalo shorthanded
    return pd.Series({
        "gp": n, "pts": int(games.pts.sum()), "gf": games.gf.sum() / n, "ga": games.ga.sum() / n,
        "xgf": f.xg.sum() / n, "xga": a.xg.sum() / n,
        "share": ev[ev.team == US].xg.sum() / ev.xg.sum(),
        "fin": (f.goal.sum() - f.xg.sum()) / n, "gk": (a.xg.sum() - a.goal.sum()) / n,
        "sh_xga": sh.xg.sum() / n, "sh_ga": sh.goal.sum() / n})


def main():
    G = query("SELECT * FROM raw_nhl_games")
    sched = query(f"SELECT * FROM raw_nhl_schedule WHERE season = {SEASON}")
    played = G[(G.season == SEASON) & (G.game_date <= AS_OF)]
    assert played.game_date.max() == AS_OF
    rem = sched[~sched.game_id.isin(played.game_id)]
    assert rem.game_date.min() > AS_OF
    div = P.divisions(sched)
    gpt = pd.concat([sched.home, sched.away]).value_counts()
    assert gpt.nunique() == 1
    n_season = int(gpt.iloc[0])
    east = sorted(t_ for t_, v in div.items() if v[0] == div[US][0])

    # ---- the two seasons, game by game
    ty = team_games(played, SEASON)
    ly = team_games(G, LAST)
    gp = len(ty)
    n_last = len(ly)
    st = P.standings(played)
    b = st.loc[US]
    assert int(b.gp) == gp and int(b.pts) == int(ty.pts.sum())
    RAW = ["home", "away", "home_score", "away_score", "last_period_type"]
    lb = P.standings(ly.head(gp)[RAW]).loc[US]
    lfin = P.standings(ly[RAW]).loc[US]
    lrest = P.standings(ly.iloc[gp:][RAW]).loc[US]
    assert int(lfin.pts) == int(ly.pts.sum()) and int(lb.pts) == int(ly.head(gp).pts.sum()) and int(lrest.pts) == int(ly.iloc[gp:].pts.sum())
    n_left = n_season - gp

    # ---- underneath: chances, finishing, goaltending, shorthanded (xG rescaled per season so league xG = league goals)
    keep = G[G.game_date <= AS_OF]
    s = shots()
    s = s[s.game_id.isin(set(keep.game_id))].copy()
    unb = (s.unblocked == 1) & (s.empty_net_against == 0)
    cal = s[unb].groupby("season").goal.sum() / s[unb].groupby("season").xg.sum()
    s["xg"] = s.xg * s.season.map(cal)
    u = s[unb]
    missing = set(keep.game_id) - set(u.game_id)
    assert not missing, f"clean_nhl_shots_xg is stale: {len(missing)} played games have no shots (re-run src.clean.nhl and src.metrics.nhl_xg)"
    A, L1, L2 = stretch(u, ty), stretch(u, ly.head(gp)), stretch(u, ly.iloc[gp:])
    x = u[u.season == SEASON]
    tgp = pd.concat([played.home, played.away]).value_counts()
    lgt = pd.DataFrame({"xgf": x.groupby("team").xg.sum() / tgp, "xga": x.groupby("opp").xg.sum() / tgp,
                        "gk": (x.groupby("opp").xg.sum() - x[x.goal == 1].groupby("opp").size()) / tgp,
                        "sh_ga": x[(x.goal == 1) & x.strength.isin(PP)].groupby("opp").size().reindex(tgp.index).fillna(0) / tgp})
    most = lambda c: int(lgt[c].rank(ascending=False, method="min")[US])      # 1 = most in the league
    least = lambda c: int(lgt[c].rank(ascending=True, method="min")[US])      # 1 = least in the league
    xga_rank, sh_rank, xgf_rank, gk_rank = most("xga"), most("sh_ga"), most("xgf"), least("gk")   # gk: 1 = worst goaltending
    close = x[x.dist <= 10]; far = x[x.dist >= 40]
    p_close, p_far = float(close.goal.mean()), float(far.goal.mean())
    lg_xga = float(lgt.xga.mean())

    # ---- the projection, and what it takes
    t, coef, p_ot, _ = M.train()
    teams, made, pts = P.simulate(t, coef, p_ot, SEASON, NEXT, played, rem, div, n_sims=N_SIMS)
    ix = teams.index(US)
    e_ix = [teams.index(x_) for x_ in east]
    p_buf = float(made[:, ix].mean())
    cut = np.array([pts[i, e_ix][made[i, e_ix]].min() for i in range(N_SIMS)])
    cut_med, cut_lo, cut_hi = float(np.median(cut)), *np.percentile(cut, [10, 90])
    buf_med = float(np.median(pts[:, ix]))
    need = cut_med - b.pts
    need_pg = need / n_left
    pace_now = b.pts / gp
    lrest_pg = lrest.pts / lrest.gp
    # one record that gets there: no more overtime losses than this season's rate, rest split into wins and regulation losses
    otl_rate = b.otl / gp
    r_otl = int(round(otl_rate * n_left))
    r_w = int(np.ceil((need - r_otl) / 2))
    r_l = n_left - r_w - r_otl
    fin_pts = int(b.pts) + 2 * r_w + r_otl
    at_fin = pts[:, ix] == fin_pts
    p_at_fin = float(made[at_fin, ix].mean())
    nov15 = pd.read_csv(ROOT / "ledger" / "predictions.csv").set_index("id").loc["P0017"]

    # ---- what-ifs (rest of the season only; same seed in every run)
    off, de, lg, ratio = M.ratings(t, SEASON, NEXT)
    gk_goals = float(L2.gk)                                        # last year's run: goals a game saved above expected
    gk_adj = -gk_goals / (coef[1] * ratio)                         # the same goals expressed in the model's chances-against rating
    gk_now_adj = -float(A.gk) / (coef[1] * ratio)               # this season's goaltending (below average) held for the rest
    cases = [("As things stand\n(average goaltending)", None),
             ("Goaltending stays at\nthis season's level", {US: (0, gk_now_adj)}),
             ("Goaltending like last year's\nrun (games 27-82)", {US: (0, gk_adj)}),
             ("Scoring chances allowed cut\nto league average", {US: (0, lg - de[US])}),
             ("Both: hot goaltending and\nleague-average chances allowed", {US: (0, gk_adj + lg - de[US])})]
    wi = []
    for lab, adj in cases:
        tm, mk, pt_ = P.simulate(t, coef, p_ot, SEASON, NEXT, played, rem, div, n_sims=N_SIMS, adjust=adj)
        wi.append((lab, float(mk[:, tm.index(US)].mean()), float(np.median(pt_[:, tm.index(US)]))))
    assert abs(wi[0][1] - p_buf) < 1e-9

    # ---- how often teams at this point and this pace made it (2023-24 to 2025-26)
    hist = []
    for season in PAST:
        g = G[G.season == season]
        dv = P.divisions(g)
        fin = P.standings(g)
        actual = P.qualify((fin.pts + fin.rw * 1e-3 + fin.row * 1e-6).to_numpy()[None, :], list(fin.index), dv)[0]
        for k, tm_ in enumerate(fin.index):
            gg = g[(g.home == tm_) | (g.away == tm_)].sort_values(["game_date", "game_id"]).head(gp)
            s_ = P.standings(gg).loc[tm_]
            hist.append(dict(season=season, team=tm_, pct=s_.pts / (2 * gp), made=int(actual[k])))
    hist = pd.DataFrame(hist)
    near = hist[(hist.pct - b.pts / (2 * gp)).abs() <= 0.04]
    near_n, near_made = len(near), int(near.made.sum())
    near_lo, near_hi = int(np.ceil((b.pts / (2 * gp) - 0.04) * 2 * gp)), int(np.floor((b.pts / (2 * gp) + 0.04) * 2 * gp))
    ly_in_near = bool(((near.season == LAST) & (near.team == US) & (near.made == 1)).any())
    sh_n = lambda games: int(u[u.game_id.isin(set(games.game_id)) & (u.opp == US) & u.strength.isin(PP)].goal.sum())
    sh_goals_now, sh_goals_ly = sh_n(ty), sh_n(ly.head(gp))

    # ---- pins
    pin = lambda v: tuple(round(float(z), 3) for z in v)
    assert (int(b.w), int(b.l), int(b.otl), int(b.pts), gp) == (11, 11, 4, 26, 26)
    assert (int(lb.w), int(lb.l), int(lb.otl), int(lb.pts)) == (11, 11, 4, 26)
    assert (int(lfin.w), int(lfin.l), int(lfin.otl), int(lfin.pts), n_last) == (50, 23, 9, 109, 82)
    assert (int(lrest.w), int(lrest.l), int(lrest.otl), int(lrest.pts), int(lrest.gp)) == (39, 12, 5, 83, 56)
    assert (n_season, n_left) == (84, 58)
    cols = ["gf", "ga", "xgf", "xga", "share", "fin", "gk", "sh_xga", "sh_ga"]
    assert pin(A[cols]) == (3.115, 3.462, 2.974, 3.178, 0.5, 0.026, -0.168, 0.764, 0.885)
    assert pin(L1[cols]) == (3.115, 3.346, 2.828, 2.763, 0.521, 0.095, -0.237, 0.627, 0.308)
    assert pin(L2[cols]) == (3.696, 2.75, 2.922, 2.974, 0.503, 0.292, 0.42, 0.585, 0.607)
    assert (xga_rank, sh_rank, xgf_rank, gk_rank, round(lg_xga, 3)) == (6, 6, 14, 8, 2.955)
    assert 2.6 < wi[2][1] / wi[0][1] < 3.0             # 'nearly triples'
    assert (round(p_buf, 3), cut_med, cut_lo, cut_hi, buf_med, need) == (0.187, 92.0, 89.0, 96.0, 85.0, 66.0)
    assert (round(need_pg, 3), round(pace_now, 3), round(lrest_pg, 3), (r_w, r_l, r_otl)) == (1.138, 1.0, 1.482, (29, 20, 9))
    assert r_w * 2 + r_otl >= need and float(nov15.probability) == 0.16
    assert [round(w[1], 3) for w in wi] == [0.187, 0.1, 0.543, 0.312, 0.711]
    assert [w[2] for w in wi] == [85.0, 82.0, 93.0, 88.0, 96.0]
    assert (near_n, near_made, round(gk_adj, 3)) == (35, 10, -0.384)
    assert (round(p_close, 3), round(p_far, 3)) == (0.134, 0.022)
    assert (fin_pts, round(p_at_fin, 3), near_lo, near_hi, ly_in_near, sh_goals_now, sh_goals_ly) == (93, 0.608, 24, 28, True, 23, 8)

    # ---- chart 1: the two seasons, point by point, and what it takes from here
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200)
    ax.plot(ly.n, ly.pts.cumsum(), color=LIGHT, lw=2.4, zorder=2)
    ax.plot(ty.n, ty.pts.cumsum(), color=BLUE, lw=2.8, zorder=3)
    ax.plot([gp, n_season], [b.pts, cut_med], color=GOLD, lw=2.2, ls="--", zorder=2)
    ax.errorbar([n_season], [cut_med], yerr=[[cut_med - cut_lo], [cut_hi - cut_med]], color=GOLD, capsize=5, lw=2, zorder=3)
    ax.scatter([gp], [b.pts], s=60, color=BLUE, zorder=4)
    ax.text(n_last - 1, lfin.pts + 3, f"2025-26: {int(lfin.pts)} points,\nmade the playoffs", ha="right", va="bottom", fontsize=9.5, color=MUTED)
    ax.text(gp + 1.2, b.pts - 4, f"2026-27 so far:\n{int(b.w)}-{int(b.l)}-{int(b.otl)}, {int(b.pts)} points", ha="left", va="top", fontsize=10, color=BLUE, fontweight="bold")
    ax.text(n_season - 1, cut_med - 30, f"What the last Eastern playoff spot\nusually takes: about {cut_med:.0f} points\n(usually {cut_lo:.0f}-{cut_hi:.0f})", ha="right", va="top", fontsize=9.5, color=INK)
    ax.text(47, b.pts + (cut_med - b.pts) * (47 - gp) / (n_season - gp) - 7, f"Needed from here:\n{need_pg:.2f} points a game", fontsize=9.5, color=INK, ha="left", va="top")
    ax.set_xlim(0, 88); ax.set_ylim(0, 120)
    ax.set_xlabel("Games played"); ax.set_ylabel("Points")
    ax.grid(axis="y", color="#EEF0F3"); ax.set_axisbelow(True)
    finish(fig, f"Same start as last year: {int(b.w)}-{int(b.l)}-{int(b.otl)} after {gp} games. Last year they took off from here",
           f"Sabres' points by game, 2025-26 (gray) and 2026-27 (blue). Dashed: the pace it usually takes to reach the last Eastern playoff spot.",
           f"Game results through {AS_OF}. Playoff line from {N_SIMS:,} simulated seasons (model nhl-game-v0.1). {n_season}-game season this year, 82 last year.")
    fig.savefig(OUT / PNG_RACE)
    plt.close(fig)

    # ---- chart 2: what would change it
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200)
    ys = np.arange(len(wi))[::-1]
    ax.barh(ys, [w[1] for w in wi], color=[LIGHT] + [BLUE] * (len(wi) - 1), height=0.55, zorder=2)
    for y_, (lab, pv, med) in zip(ys, wi):
        ax.text(pv + 0.01, y_, f"{pv:.0%}  (about {med:.0f} points)", va="center", fontsize=10.5, color=INK)
    ax.set_yticks(ys, [w[0] for w in wi], fontsize=10.5)
    ax.set_xlim(0, 1.0)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    ax.set_xlabel("Chance of making the playoffs")
    ax.tick_params(axis="y", length=0)
    for sp in ("left",):
        ax.spines[sp].set_visible(False)
    finish(fig, f"Last year's goaltending makes it a coin flip. Add fewer chances against: {wi[4][1]:.0%}",
           f"Sabres' playoff chance in {N_SIMS:,} simulated seasons (and their usual final points), as things stand and if each change held for the last {n_left} games.",
           f"Play-by-play and results through {AS_OF}; model nhl-game-v0.1. Last year's run: {L2.gk:+.2f} goals a game saved vs. an average goalie, games 27-82 of 2025-26.\nLeague-average scoring chances allowed: {lg_xga:.2f} goals' worth a game (Buffalo: {A.xga:.2f}).")
    fig.savefig(OUT / PNG_IF)
    plt.close(fig)

    pc = lambda v: f"{v:+.2f}"
    rec = lambda r: f"{int(r.w)}-{int(r.l)}-{int(r.otl)}"
    md = f"""# The Sabres are exactly where they were a year ago. Getting back to the playoffs likely takes hot goaltending and fewer chances against

**After {gp} games the Sabres are {rec(b)} with {int(b.pts)} points, the same record they had after {gp} games last season. Last year they went
{rec(lrest)} the rest of the way and finished with {int(lfin.pts)} points. That run came mostly from their goalies, not from creating more or
allowing less. This year's team is giving up more scoring chances (the {ordn(xga_rank)}-most in the league) and far more goals while shorthanded. Our model
gives them a {p_buf:.0%} chance at the playoffs, up from {nov15.probability:.0%} on Nov. 15. Getting in usually takes about {cut_med:.0f} points: {int(need)} more in the last
{n_left} games, a pace of {need_pg:.2f} points a game. They're at {pace_now:.2f}. Last year's run was {lrest_pg:.2f}.**

![Same start as last year: {rec(b)} after {gp} games. Last year they took off from here]({PNG_RACE})

## Same record, different team

| Per game | 2026-27, first {gp} | 2025-26, first {gp} | 2025-26, games {gp + 1}-{n_last} (the run) |
|---|---|---|---|
| Record | {rec(b)} | {rec(lb)} | {rec(lrest)} |
| Goals for | {A.gf:.2f} | {L1.gf:.2f} | {L2.gf:.2f} |
| Goals against | {A.ga:.2f} | {L1.ga:.2f} | {L2.ga:.2f} |
| Scoring chances created (goals' worth) | {A.xgf:.2f} | {L1.xgf:.2f} | {L2.xgf:.2f} |
| Scoring chances allowed (goals' worth) | {A.xga:.2f} | {L1.xga:.2f} | {L2.xga:.2f} |
| Share of 5-on-5 chances | {A.share:.0%} | {L1.share:.0%} | {L2.share:.0%} |
| Goals scored vs. what the chances were worth | {pc(A.fin)} | {pc(L1.fin)} | {pc(L2.fin)} |
| Goals saved vs. an average goalie | {pc(A.gk)} | {pc(L1.gk)} | {pc(L2.gk)} |
| Chances allowed while shorthanded | {A.sh_xga:.2f} | {L1.sh_xga:.2f} | {L2.sh_xga:.2f} |
| Goals allowed while shorthanded | {A.sh_ga:.2f} | {L1.sh_ga:.2f} | {L2.sh_ga:.2f} |

**Where "scoring chances" come from.** Every unblocked shot is worth a share of a goal, based on where it came from and how: this season, shots from
within 10 feet go in {p_close:.1%} of the time, shots from 40 feet or more {p_far:.1%}. Add those up and you get how many goals a team's chances were worth.
Buffalo's chances this season were worth {A.xgf:.2f} goals a game ({ordn(xgf_rank)}-most of 32); the chances it allowed were worth {A.xga:.2f}, against a league average of {lg_xga:.2f}.

**What last year's run was made of.** In games {gp + 1}-{n_last} last season the Sabres created about as many chances as they allowed ({L2.xgf:.2f} and {L2.xga:.2f} a game),
the same balance as their slow start. What changed was the finishing, in their own net and the other team's: their goalies saved {L2.gk:.2f} goals a game more than an average goalie would
have (after {pc(L1.gk)} in the first {gp}), and their shooters scored {L2.fin:.2f} a game more than their chances were worth. That's how a team with even chances went {rec(lrest)}.

**What's different now.** This team allows more: {A.xga:.2f} goals' worth of chances a game, against {L1.xga:.2f} at this point last year. The penalty kill is the
biggest change: {A.sh_ga:.2f} goals allowed a game while shorthanded ({ordn(sh_rank)}-most in the league), against {L1.sh_ga:.2f} a year ago. That's {sh_goals_now} goals against {sh_goals_ly}, a small sample, and the chances allowed shorthanded rose much less ({A.sh_xga:.2f} a game, from {L1.sh_xga:.2f}). The goaltending has been below average
({pc(A.gk)} a game, {ordn(gk_rank)}-worst), about where it was this time last year before it turned.

## What it takes

In our {N_SIMS:,} simulations of the rest of the season, the last Eastern playoff spot usually goes to a team with about {cut_med:.0f} points (in most simulated seasons, somewhere
from {cut_lo:.0f} to {cut_hi:.0f}). From {int(b.pts)}, that's {int(need)} more in {n_left} games, {need_pg:.2f} a game. A record like {r_w}-{r_l}-{r_otl} would get them to {fin_pts}, which was enough {p_at_fin:.0%} of the time in our simulations. At their current pace
of {pace_now:.2f} a game, they'd finish around {b.pts + pace_now * n_left:.0f}. Last year's run, at {lrest_pg:.2f} a game, would get them to about {b.pts + lrest_pg * n_left:.0f}.

Over the last three seasons, {near_made} of the {near_n} teams with {near_lo} to {near_hi} points after {gp} games made the playoffs (the Sabres have {int(b.pts)}; last year's Sabres are one of the {near_made}).

![Last year's goaltending makes it a coin flip. Add fewer chances against: {wi[4][1]:.0%}]({PNG_IF})

- **As things stand: {wi[0][1]:.0%}.** The model expects average goaltending from here and keeps Buffalo's chances for and against near what they've been.
- **If the goaltending stays at this season's level: {wi[1][1]:.0%}.** Their goalies have allowed {abs(A.gk):.2f} goals a game more than an average goalie would have so far; keep that up and the chance drops.
- **Goaltending like last year's run: {wi[2][1]:.0%}.** If their goalies save {L2.gk:.2f} goals a game more than average again, the chance nearly triples.
- **Chances allowed cut to league average: {wi[3][1]:.0%}.** If they allowed an average team's chances ({lg_xga:.2f} goals' worth a game instead of {A.xga:.2f}), their playoff chance rises to {wi[3][1]:.0%}.
- **Goaltending like last year's run and fewer chances allowed: {wi[4][1]:.0%}.**

Each of these holds the change for all {n_left} remaining games.

## The Ledger

Our logged call from Nov. 15 (P0017) gave the Sabres a {nov15.probability:.0%} chance to make the playoffs. It stands as logged and will be graded after the season.
Today's {p_buf:.0%} is an update, not a new call.

## How we checked it

- Both seasons' records are rebuilt from the NHL's game results and match the standings totals.
- The projection reuses the model and simulation from our Nov. 15 story, rerun with games through {AS_OF}, and every number is pinned in code.
- Every what-if replays the same {N_SIMS:,} simulated seasons, so the only difference between them is the change we made.
- To test "goaltending like last year's," we lowered the goals Buffalo's opponents are expected to score by {L2.gk:.2f} a game, the same number of goals last year's goalies saved.

## For the stat-heads

- xG: our model (`src/metrics/nhl_xg.py`), unblocked non-empty-net shots, rescaled per season so league xG = league goals ({SEASON} factor {cal.loc[SEASON]:.3f},
  {LAST} {cal.loc[LAST]:.3f}). Per game: xGF, xGA, 5v5 xGF%, finishing = GF - xGF, GSAx = xGA - GA (all situations), shorthanded = opponent at 5v4, 5v3, 4v3, 6v4 or 6v3.
- Ranks among 32 teams, {SEASON} through {AS_OF}: xGA {ordn(xga_rank)}-highest, shorthanded GA {ordn(sh_rank)}-highest, xGF {ordn(xgf_rank)}-highest, GSAx {ordn(gk_rank)}-lowest.
- Projection: nhl-game-v0.1 ratings through {AS_OF}, {N_SIMS:,} simulations, seed 7, top 3 per division plus 2 wild cards; cut = fewest points among the
  8 Eastern qualifiers per simulation (median {cut_med:.0f}, 10th-90th percentile {cut_lo:.0f}-{cut_hi:.0f}).
- What-ifs: this season's goaltending = {A.gk:+.3f} goals a game ({gk_now_adj:+.3f} in the rating); last year's run = {L2.gk:+.3f} goals a game, converted to the xGA rating as -GSAx / (model slope x goals-per-xG ratio) = {gk_adj:+.3f}; league-average
  defense = league minus BUF xGA rating ({lg - de[US]:+.3f}).
- Base rate: team-seasons 2023-24 to 2025-26 with points percentage within 0.04 of Buffalo's ({b.pts / (2 * gp):.3f}) after {gp} games: {near_made} of {near_n} qualified.
- Season lengths differ: {n_season} games in {SEASON}, 82 in {LAST}.
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Sabres: same record as a year ago",
        "big": [[rec(b), f"the Sabres' record after {gp} games, this year and last"],
                [f"{p_buf:.0%}", f"our chance they make the playoffs; {wi[2][1]:.0%} if their goalies get as hot as last year's"]],
        "note": f"Last year hot goaltending carried them from here. Getting in takes about {cut_med:.0f} points: {int(need)} more in {n_left} games.",
    }, indent=1))
    return dict(p_buf=p_buf)


if __name__ == "__main__":
    main()
