"""Sabres 4, Flames 0 (Dec. 3, 2026): Ukko-Pekka Luukkonen's shutout was the best single game by any NHL goalie this season.

Chances = expected goals from our shot model (src/metrics/nhl_xg.py), unblocked non-empty-net shots, rescaled per season so league chances
equal league goals (each season through AS_OF). Goals saved vs. average = chances faced minus goals allowed, for goalies who faced all of
their team's shots in a game. Writes reports/2026-12-03-sabres-cgy-postgame.md, one PNG and a hero JSON.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.db import ROOT, query
from src.metrics.nhl_team import shots
from src.reports.defense_baseline import BLUE, INK, MUTED
from src.reports.pins import drop_late
from src.reports.sabres_postgame import finish, ordn

OUT = ROOT / "reports"
SLUG = "2026-12-03-sabres-cgy-postgame"
PNG = "sabres-cgy-dec3-postgame.png"
AS_OF = "2026-12-03"
GAME = 2026020455
SEASON = 20262027
PRED = "P0029"
UPL = 8480045
CGY_RED = "#C8102E"
CHECK = True   # asserts pin every published number; set False only to explore


def main(as_of=AS_OF):
    keep = drop_late(query(f"SELECT g.game_id, g.season, g.game_date, g.home, g.away, g.home_score, g.away_score, g.last_period_type "
                           f"FROM raw_nhl_games g JOIN raw_nhl_schedule c ON c.game_id = g.game_id "
                           f"WHERE c.game_type = 2 AND g.game_date <= '{as_of}'"), as_of)
    s = shots()
    s = s[s.game_id.isin(set(keep.game_id))]
    missing = set(keep[keep.season == SEASON].game_id) - set(s.game_id)
    assert not missing, f"shot table is stale: {sorted(missing)[:5]}"
    u = s[(s.unblocked == 1) & (s.empty_net_against == 0)].copy()
    cal = u.groupby("season").goal.sum() / u.groupby("season").xg.sum()
    u["xg"] = u.xg * u.season.map(cal)
    names = query("SELECT player_id, MAX(first) || ' ' || MAX(last) AS name FROM raw_nhl_rosters GROUP BY player_id").set_index("player_id").name

    # ---- the game
    g = keep[keep.game_id == GAME].iloc[0]
    assert (g.home, g.away, int(g.home_score), int(g.away_score), g.last_period_type) == ("CGY", "BUF", 0, 4, "REG")
    gs, gu = s[s.game_id == GAME], u[u.game_id == GAME]
    assert gs[(gs.goal == 1) & (gs.empty_net_against == 1)].empty
    x_b, x_c = float(gu[gu.team == "BUF"].xg.sum()), float(gu[gu.team == "CGY"].xg.sum())
    sog_b, sog_c = int(gs[gs.team == "BUF"].on_goal.sum()), int(gs[gs.team == "CGY"].on_goal.sum())
    n_c = int((gu.team == "CGY").sum())
    share_c = x_c / (x_b + x_c)
    per = gu.groupby(["period", "team"]).xg.sum().unstack()
    c_more_every_period = bool((per.CGY > per.BUF).all())
    big = gu[gu.team == "CGY"].sort_values("xg", ascending=False).iloc[0]
    big_name, big_dist, big_x = names[int(big.shooter_id)], float(big.dist), float(big.xg)
    big_when = f"in the {ordn(int(big.period))} period"
    goals = gs[gs.goal == 1].sort_values("t")
    goals = goals.assign(name=goals.shooter_id.map(names))
    assert list(goals.team) == ["BUF"] * 4 and list(goals.period) == [2, 2, 3, 3]
    sam = int((goals.shooter_id == 8480807).sum())
    assert names[8480807] == "Mattias Samuelsson" and sam == 2
    # shots on goal, second source: the NHL's running count of stopped shots, plus goals
    ctr = query(f"SELECT details_awaySOG AS a, details_homeSOG AS h FROM raw_nhl_plays WHERE game_id = {GAME} AND details_awaySOG IS NOT NULL "
                f"ORDER BY sortOrder DESC LIMIT 1").iloc[0]
    assert (int(ctr.a) + 4, int(ctr.h)) == (sog_b, sog_c)

    # ---- goalie games: goals saved vs. average, only goalies who faced every shot their team allowed that game
    gg = u[u.goalie_id.notna()].groupby(["game_id", "season", "opp", "goalie_id"]).agg(x=("xg", "sum"), ga=("goal", "sum")).reset_index()
    one = u[u.goalie_id.notna()].groupby(["game_id", "opp"]).goalie_id.nunique().rename("ng").reset_index()
    gg = gg.merge(one, on=["game_id", "opp"])
    gg = gg[gg.ng == 1].copy()
    gg["saved"] = gg.x - gg.ga
    me = gg[(gg.game_id == GAME) & (gg.opp == "BUF")].iloc[0]
    assert int(me.goalie_id) == UPL and names[UPL] == "Ukko-Pekka Luukkonen" and int(me.ga) == 0
    ty = gg[gg.season == SEASON]
    rk_ty, n_ty = int((ty.saved > me.saved).sum()) + 1, len(ty)
    second_ty = ty.sort_values("saved", ascending=False).iloc[1]
    bufg = gg[gg.opp == "BUF"]
    rk_buf, n_buf = int((bufg.saved > me.saved).sum()) + 1, len(bufg)
    second_buf = bufg.sort_values("saved", ascending=False).iloc[1]
    rk_all, n_all = int((gg.saved > me.saved).sum()) + 1, len(gg)
    ap = u[u.goalie_id.notna()].groupby(["game_id", "season", "opp", "goalie_id"]).agg(x=("xg", "sum"), ga=("goal", "sum")).reset_index()
    ap["saved"] = ap.x - ap.ga
    assert int((ap[ap.season == SEASON].saved > me.saved).sum()) == 0 and int((ap[ap.opp == "BUF"].saved > me.saved).sum()) == 0 and int((ap.saved > me.saved).sum()) == 1
    allg = u[(u.goalie_id == UPL) & (u.season == SEASON)]       # every appearance, including games he was pulled from
    upl_after = float(allg.xg.sum() - allg.goal.sum())
    upl_before = float(allg[allg.game_id != GAME].xg.sum() - allg[allg.game_id != GAME].goal.sum())
    upl_apps = int(allg.game_id.nunique())
    top_all = gg.sort_values("saved", ascending=False).head(2)
    first_all = top_all.iloc[0]
    assert rk_all == 2 and names[int(first_all.goalie_id)] == "Ilya Sorokin" and first_all.saved - me.saved < 0.05
    # shutouts by the official score: the goalie's team allowed no goals and won (no 0-0 shootout losses)
    off = keep.set_index("game_id")
    def official_so(r):
        o = off.loc[r.game_id]
        ga = o.away_score if r.opp == o.home else o.home_score     # r.opp is the goalie's own team
        return ga == 0
    sos = gg[gg.ga == 0].copy()
    sos = sos[[official_so(r) for r in sos.itertuples()]]
    n_so = len(sos)
    n_so_big_other = int(((sos.x >= me.x) & (sos.game_id != GAME)).sum())
    assert n_so_big_other == 1 and int(sos[sos.x >= me.x].game_id.isin([first_all.game_id]).sum()) == 1

    k26 = keep[keep.season == SEASON]
    # ---- Calgary's scoring: official goals a game, empty nets included, every team, after the game
    gpg = pd.concat([k26.assign(t=k26.home, gf=k26.home_score), k26.assign(t=k26.away, gf=k26.away_score)]).groupby("t").gf.mean()
    assert gpg.idxmin() == "CGY"
    # ---- Calgary's finishing
    c26 = u[(u.season == SEASON) & (u.team == "CGY")]
    c_fin_after = float(c26.goal.sum() - c26.xg.sum())

    # ---- Sabres record after the game
    bg = k26[(k26.home == "BUF") | (k26.away == "BUF")].copy()
    bg["gf"] = np.where(bg.home == "BUF", bg.home_score, bg.away_score)
    bg["ga"] = np.where(bg.home == "BUF", bg.away_score, bg.home_score)
    otl = (bg.gf < bg.ga) & bg.last_period_type.isin(["OT", "SO"])
    W, L, OTL = int((bg.gf > bg.ga).sum()), int(((bg.gf < bg.ga) & ~otl).sum()), int(otl.sum())
    pts = 2 * W + OTL
    so_buf = int((bg.ga == 0).sum())
    last5 = bg.sort_values("game_date").tail(5)
    w5 = int((last5.gf > last5.ga).sum())

    # ---- the Ledger
    p = pd.read_csv(ROOT / "ledger" / "predictions.csv")
    gr = pd.read_csv(ROOT / "ledger" / "grades.csv")
    pr = p[p.id == PRED].iloc[0]
    mg = gr[gr.prediction_id == PRED].iloc[0]
    m = p.merge(gr, left_on="id", right_on="prediction_id")
    m = m[m.id <= PRED]
    right = int((((m.probability > 0.5) & (m.outcome == 1)) | ((m.probability < 0.5) & (m.outcome == 0))).sum())

    vals = dict(x=(round(x_b, 2), round(x_c, 2), round(share_c, 3), n_c, c_more_every_period), sog=(sog_b, sog_c),
                goals=[(r.name, int(r.period), round(float(r.dist))) for r in goals.itertuples()],
                upl=(round(float(me.x), 2), int(me.ga), round(upl_before, 1), round(upl_after, 1)),
                ranks=(rk_ty, n_ty, names[int(second_ty.goalie_id)], round(float(second_ty.saved), 2), rk_buf, n_buf, names[int(second_buf.goalie_id)], round(float(second_buf.saved), 2), rk_all, n_all),
                so=(n_so_big_other, n_so), big=(big_name, round(big_dist), round(big_x, 3), int(big.period)), top_all=(names[int(first_all.goalie_id)], round(float(first_all.saved), 3), round(float(me.saved), 3)), apps=upl_apps, c_fin=round(c_fin_after, 1), rec=(W, L, OTL, pts, len(bg), so_buf, w5),
                ledger=(float(pr.probability), int(mg.outcome), round(float(mg.brier), 4), right, len(m)))
    print(json.dumps(vals, indent=1, default=str))
    if CHECK:
        assert json.loads(json.dumps(vals)) == PINS, "numbers moved; re-check before publishing"

    # ---- chart: running total of each team's chances through the game, Buffalo's goals marked
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=200)
    for team, col, lab in (("CGY", CGY_RED, "Flames' chances"), ("BUF", BLUE, "Sabres' chances")):
        t = gu[gu.team == team].sort_values("t")
        xs = np.r_[0, t.t.values / 60, 60]
        ys = np.r_[0, t.xg.cumsum().values, t.xg.sum()]
        ax.step(xs, ys, where="post", color=col, lw=2.2, label=lab)
    cb = gu[gu.team == "BUF"].sort_values("t")
    for r in goals.itertuples():
        y = float(cb[cb.t <= r.t].xg.sum())
        ax.scatter([r.t / 60], [y], s=60, color=BLUE, edgecolor="white", lw=1.2, zorder=5)
    ax.text(goals.t.iloc[0] / 60 - 0.5, float(cb[cb.t <= goals.t.iloc[0]].xg.sum()) + 0.25, "Sabres goals", color=BLUE, fontsize=9.5, ha="right")
    ax.text(60.4, x_c, f"{x_c:.1f}, no goals", color=CGY_RED, fontsize=10, va="center", fontweight="bold")
    ax.text(60.4, x_b, f"{x_b:.1f}, 4 goals", color=BLUE, fontsize=10, va="center", fontweight="bold")
    for pline in (20, 40):
        ax.axvline(pline, color="#D5D8DE", lw=1, ls="--", zorder=0)
    ax.set_xlim(0, 60); ax.set_ylim(0, x_c + 0.6)
    ax.set_xticks([0, 10, 20, 30, 40, 50, 60])
    ax.set_xlabel("Minutes into the game")
    ax.set_ylabel("Running total of chances (goals' worth)")
    ax.legend(loc="upper left", fontsize=10, frameon=False)
    ax.grid(axis="y", color="#EEF0F3"); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.subplots_adjust(right=0.86)
    finish(fig, f"Calgary's chances added up to {x_c:.1f} goals. Luukkonen let none in",
           "Sabres at Flames, Dec. 3 (Sabres won 4-0): each team's chances, added up shot by shot.", "x")
    fig.texts[-1].set_text(f"Source: NHL play-by-play; Buffalo Quant Desk chance model. One game, {len(gu)} shots that weren't blocked.")
    fig.savefig(OUT / PNG)
    plt.close(fig)

    md = f"""# Sabres 4, Flames 0: Luukkonen saved more goals vs. an average goalie than any NHL goalie has in a game this season

**By our count, Ukko-Pekka Luukkonen saved more goals in Calgary on Thursday than any NHL goalie has in a game this season. The Flames' {n_c} shots that weren't blocked were
worth about {x_c:.1f} goals; an average goalie would have allowed about five. Luukkonen allowed none, on {sog_c} shots on goal. No goalie has done better in any of the {n_ty:,} times one
played a full game this season, and no Sabres goalie has done better since 2023-24, when our data starts. Mattias Samuelsson scored twice, and Buffalo won 4-0.
We gave the Sabres a {pr.probability:.0%} chance to win, so the call was right.**

![Calgary's chances added up to {x_c:.1f} goals. Luukkonen let none in]({PNG})

## The game

Calgary had {share_c:.0%} of the chances and more of them than Buffalo in every period. Buffalo's chances were worth about {x_b:.1f} goals, and it scored 4: Samuelsson in the
second, Zach Benson later in the second, then Samuelsson again from {vals['goals'][2][2]} feet and Ryan McLeod in the third. Shots on goal were {sog_c}-{sog_b} for Calgary.

## How good was it?

We looked at every time since 2023-24 that a goalie played a full game and faced all of his team's shots: {n_all:,} in all. For each one, we added up what the shots he faced were worth
and subtracted the goals he allowed. That's goals saved compared with an average goalie.

- **This season:** Luukkonen's {me.x:.1f} goals saved is first of {n_ty}. Next is {second_ty_name(vals)} at {vals['ranks'][3]:.1f}.
- **Sabres goalies since 2023-24:** first of {n_buf}. Next is {vals['ranks'][6]} at {vals['ranks'][7]:.1f}.
- **Every NHL goalie since 2023-24:** essentially tied for first of {n_all:,} with Ilya Sorokin's shutout for the Islanders in January 2026. Sorokin's game rates {first_all.saved:.2f}, Luukkonen's {me.saved:.2f}: too close to call.
- **Shutouts:** of {n_so} shutouts since 2023-24, only one other, Sorokin's, came against chances worth this much.

## What it means

One night changed Luukkonen's season. Before Thursday, he had allowed about {abs(upl_before):.1f} more goals this season than an average goalie would have. Now he's at about
{upl_after:.1f} fewer: better than average.

Buffalo is {W}-{L}-{OTL} with {pts} points in {len(bg)} games, a little better than a point a game, and has won {w5} of its last 5. It was the Sabres' {['first', 'second', 'third', 'fourth'][so_buf - 1]} shutout this season.

Don't count on a repeat: across the NHL since 2023-24, only one other game by a goalie comes close. The worry is the chances. Calgary scores fewer goals a game
than any other team in the NHL, and it still got {x_c:.1f} goals' worth against Buffalo.

## How we measure chances

Every shot that isn't blocked gets a value: the share of similar shots that go in, based on distance, angle, shot type, whether it's a rebound or rush, and whether a team is on a
power play. Calgary's best chance of the night, {big_name}'s shot from {big_dist:.0f} feet {big_when}, was the kind that goes in about {big_x:.0%} of the time.
Add them all up and you get what a team's chances were worth. Calgary's {n_c} shots that weren't blocked added up to about {x_c:.1f} goals. They scored none. The values are adjusted each season so that, across
the league, chances add up to the goals actually scored.

**How we checked it.** We tested the method on a full season it wasn't built on (2025-26), and this season's shots are never used to build the model. The score and shots on goal
({sog_b} for Buffalo, {sog_c} for Calgary) come straight from the NHL's play-by-play. We also ranked the game a second way, counting every goalie appearance, including games a goalie
was pulled from; the ranks didn't change.

## Receipts

- **The Ledger** gave the Sabres a {pr.probability:.0%} chance to win, so the call was right. On our scorecard, where 0 is perfect and a coin flip scores 0.25, it scored {mg.brier:.2f}.
  Our record is {right} right out of {len(m)}.

## For the stat-heads

- xG model: unblocked non-empty-net shots, rescaled per season so league xG equals league goals through {as_of} (2026-27 factor {cal.loc[SEASON]:.3f}).
- Game: xGF {x_b:.2f}, xGA {x_c:.2f} (BUF xGF% {1 - share_c:.3f}). SOG {sog_b}-{sog_c}.
- GSAx single games, goalies who faced every unblocked shot: Luukkonen {me.x:.2f} (xGA {me.x:.2f}, GA 0). 2026-27 rank {rk_ty}/{n_ty}; BUF since 2023-24 {rk_buf}/{n_buf}; all {rk_all}/{n_all}.
  Shutouts since 2023-24 (official scores) with xGA >= {me.x:.2f}, other than this one: {n_so_big_other} of {n_so}.
- Luukkonen 2026-27 GSAx, all {upl_apps} appearances: {upl_before:+.1f} before, {upl_after:+.1f} after. All-time #1 single game: Sorokin {first_all.saved:.3f} vs. {me.saved:.3f} (gap within daily rescale drift).
  Shutouts use official scores ({n_so}; 0-0 shootout losses excluded).
- Ledger {PRED}: p = {pr.probability:.2f}, outcome {int(mg.outcome)}, Brier {mg.brier:.4f}. "Right" = the side above 50% won.
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Sabres 4, Flames 0",
        "big": [[f"{me.x:.1f}", f"goals' worth of Calgary chances, and Luukkonen let none in: the most goals saved vs. an average goalie in an NHL game this season"],
                [f"1st of {n_ty}", f"Luukkonen's rank for goals saved vs. an average goalie, out of {n_ty} full games by NHL goalies this season"]],
        "note": f"We gave the Sabres a {pr.probability:.0%} chance to win; the call was right.",
    }, indent=1))
    print(md)


def second_ty_name(vals):
    return vals["ranks"][2]


PINS = {"x": [4.08, 5.17, 0.559, 55, True], "sog": [23, 35], "goals": [["Mattias Samuelsson", 2, 23], ["Zach Benson", 2, 12], ["Mattias Samuelsson", 3, 51], ["Ryan McLeod", 3, 29]], "upl": [5.17, 0, -2.8, 2.3], "ranks": [1, 870, "Nikita Tolopilo", 4.13, 1, 257, "Alex Lyon", 3.75, 2, 8292], "so": [1, 443], "big": ["Adam Klapka", 6, 0.511, 2], "top_all": ["Ilya Sorokin", 5.179, 5.165], "apps": 17, "c_fin": -10.7, "rec": [12, 11, 5, 29, 28, 2, 3], "ledger": [0.52, 1, 0.2304, 17, 27]}

if __name__ == "__main__":
    main()
