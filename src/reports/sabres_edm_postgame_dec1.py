"""Oilers 3, Sabres 2 in a shootout (Dec. 1, 2026): Buffalo outshot Edmonton 7-0 in overtime and lost the shootout.

Chances = expected goals from our shot model (src/metrics/nhl_xg.py), unblocked non-empty-net shots, rescaled per season so league chances
equal league goals (each season through AS_OF). Writes reports/2026-12-01-sabres-edm-postgame.md, one PNG and a hero JSON.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.db import ROOT, query
from src.metrics.nhl_team import shots
from src.reports.defense_baseline import BLUE, INK, MUTED, RED
from src.reports.pins import drop_late
from src.reports.sabres_postgame import finish, ordn

OUT = ROOT / "reports"
SLUG = "2026-12-01-sabres-edm-postgame"
PNG = "sabres-edm-dec1-postgame.png"
AS_OF = "2026-12-01"
GAME = 2026020441
SEASON = 20262027
PRED = "P0027"
LEVI = 8482221
BUF_ID, EDM_ID = 7, 22
CHECK = True   # asserts pin every published number; set False only to explore


def main(as_of=AS_OF):
    keep = drop_late(query(f"SELECT g.game_id, g.season, g.game_date, g.home, g.away, g.home_score, g.away_score, g.last_period_type "
                           f"FROM raw_nhl_games g JOIN raw_nhl_schedule c ON c.game_id = g.game_id "
                           f"WHERE c.game_type = 2 AND g.game_date <= '{as_of}'"), as_of)
    s = shots()
    s = s[s.game_id.isin(set(keep.game_id))].merge(keep[["game_id", "game_date"]], on="game_id")
    missing = set(keep[keep.season == SEASON].game_id) - set(s.game_id)
    assert not missing, f"shot table is stale: {sorted(missing)[:5]}"
    u = s[(s.unblocked == 1) & (s.empty_net_against == 0)].copy()
    cal = u.groupby("season").goal.sum() / u.groupby("season").xg.sum()
    u["xg"] = u.xg * u.season.map(cal)
    names = query("SELECT DISTINCT player_id, first || ' ' || last AS name FROM raw_nhl_rosters WHERE season = 20262027").drop_duplicates("player_id").set_index("player_id").name

    # ---- the game
    g = keep[keep.game_id == GAME].iloc[0]
    assert (g.home, g.away, int(g.home_score), int(g.away_score), g.last_period_type) == ("EDM", "BUF", 3, 2, "SO")
    gs = s[s.game_id == GAME]
    gu = u[u.game_id == GAME]
    assert gs[(gs.goal == 1) & (gs.empty_net_against == 1)].empty
    per = gu.groupby(["period", "team"]).xg.sum().unstack().fillna(0)
    sog = gs.groupby(["period", "team"]).on_goal.sum().unstack().fillna(0).astype(int)
    reg = per.loc[[1, 2, 3]].sum()
    x_b, x_e = float(gu[gu.team == "BUF"].xg.sum()), float(gu[gu.team == "EDM"].xg.sum())
    ot_b, ot_e = float(per.loc[4, "BUF"]), float(per.loc[4, "EDM"])
    ot_sog_b, ot_sog_e = int(sog.loc[4, "BUF"]), int(sog.loc[4, "EDM"])
    sog_b, sog_e = int(gs[gs.team == "BUF"].on_goal.sum()), int(gs[gs.team == "EDM"].on_goal.sum())
    reg_share = float(reg.BUF / (reg.BUF + reg.EDM))
    goals = gu[gu.goal == 1].sort_values(["period", "t"])
    goals = goals.assign(name=goals.shooter_id.map(names))
    assert list(goals.team) == ["BUF", "BUF", "EDM", "EDM"]
    # words in the story: Draisaitl late in the 2nd, McDavid early in the 3rd (t = seconds from the start of the game)
    assert list(goals.period) == [1, 2, 2, 3] and goals.t.iloc[2] - 1200 >= 17 * 60 and goals.t.iloc[3] - 2400 <= 60
    # goalies
    gl = gu.groupby("opp").agg(gid=("goalie_id", lambda x: int(x.mode().iloc[0])), n=("goal", "size"), ga=("goal", "sum"), x=("xg", "sum"))
    assert gu.groupby("opp").goalie_id.nunique().max() == 1
    bg_name, eg_name = names[gl.loc["BUF", "gid"]], names[gl.loc["EDM", "gid"]]
    assert (bg_name, eg_name, int(gl.loc["EDM", "gid"])) == ("Colten Ellis", "Devon Levi", LEVI)
    levi = query(f"SELECT season, team_id, COUNT(DISTINCT game_id) AS gp FROM raw_nhl_rosters WHERE player_id = {LEVI} GROUP BY season, team_id")
    levi_buf = levi[levi.team_id == BUF_ID].season.tolist()
    assert levi_buf == [20232024, 20242025] and levi[levi.season == SEASON].team_id.tolist() == [EDM_ID]

    # overtime strength: who had the extra skater
    ot = gs[gs.game_id == GAME][lambda d: d.period == 4]
    ot_pp = int(((ot.team == "BUF") & (ot.on_goal == 1) & (ot.skaters_for > ot.skaters_against)).sum())

    # shootout, from the play-by-play
    so = query(f"SELECT typeDescKey AS k, details_eventOwnerTeamId AS tid, details_shootingPlayerId AS shooter, details_scoringPlayerId AS scorer, "
               f"details_goalieInNetId AS goalie FROM raw_nhl_plays WHERE game_id = {GAME} AND periodDescriptor_periodType = 'SO' "
               f"AND typeDescKey IN ('goal', 'shot-on-goal', 'missed-shot') ORDER BY sortOrder")
    so_b, so_e = so[so.tid == BUF_ID], so[so.tid == EDM_ID]
    so_b_g, so_e_g = int((so_b.k == "goal").sum()), int((so_e.k == "goal").sum())
    assert (len(so_b), so_b_g, len(so_e), so_e_g) == (2, 0, 3, 2) and set(so_b.goalie.astype(int)) == {LEVI}
    so_scorers = [names[int(p)] for p in so_e[so_e.k == "goal"].scorer]
    # second check on shots on goal: the NHL's own running counters on the last regulation/OT event that carries them
    ctr = query(f"SELECT details_awaySOG AS a, details_homeSOG AS h FROM raw_nhl_plays WHERE game_id = {GAME} AND periodDescriptor_periodType <> 'SO' "
                f"AND details_awaySOG IS NOT NULL ORDER BY sortOrder DESC LIMIT 1").iloc[0]
    nhl_sog = (int(ctr.a), int(ctr.h))   # this counter skips goals: it counts only the shots that were stopped
    assert (nhl_sog[0] + int(gs[gs.team == "BUF"].goal.sum()), nhl_sog[1] + int(gs[gs.team == "EDM"].goal.sum())) == \
        (int(gs[gs.team == "BUF"].on_goal.sum()), int(gs[gs.team == "EDM"].on_goal.sum()))

    # ---- how rare: shootout games since 2023-24, overtime shots on goal for each team
    sog_ot = s[s.period == 4].groupby(["game_id", "team"]).on_goal.sum()
    sg = keep[keep.last_period_type == "SO"]
    rows = []
    for r in sg.itertuples():
        h, a = int(sog_ot.get((r.game_id, r.home), 0)), int(sog_ot.get((r.game_id, r.away), 0))
        hw = r.home_score > r.away_score
        rows += [(r.game_id, r.home, h - a, hw), (r.game_id, r.away, a - h, not hw)]
    d = pd.DataFrame(rows, columns=["game_id", "team", "edge", "won"])
    big = d[d.edge >= ot_sog_b - ot_sog_e]
    n_so, n_big, big_won = len(sg), len(big), int(big.won.sum())
    edges = d[d.edge > 0]
    edge_won = float(edges.won.mean())
    n_edge, n_edge_won, n_tied = len(edges), int(edges.won.sum()), int((d.edge == 0).sum() // 2)
    others = big[big.game_id != GAME]
    big_winner = others[others.won].team.tolist()
    assert big_winner == ["TBL"] and GAME in set(big.game_id)
    # shots on goal each goalie faced (goals included)
    sog_vs = {t: int(gs[(gs.team == t)].on_goal.sum()) for t in ("BUF", "EDM")}
    ot_late_e = gs[(gs.period == 4) & (gs.team == "EDM") & (gs.skaters_for > gs.skaters_against)]
    ot_late_b_sh = int(((gs.period == 4) & (gs.team == "BUF") & (gs.on_goal == 1) & (gs.skaters_for < gs.skaters_against)).sum())
    assert int(ot_late_e.on_goal.sum()) == 0 and ot_late_b_sh == 1

    # ---- Edmonton's finishing, before and after
    c = u[u.season == SEASON]
    k26 = keep[keep.season == SEASON]
    gp = pd.concat([k26.home, k26.away]).value_counts()
    def fin(cc, team):
        x = cc[cc.team == team]
        return float((x.goal.sum() - x.xg.sum()) / x.game_id.nunique()), float(x.goal.sum() - x.xg.sum())
    pre = c[c.game_id != GAME]
    e_pre, e_pre_tot = fin(pre, "EDM")
    e_post, e_post_tot = fin(c, "EDM")
    fin_all = pd.Series({t: fin(c, t)[0] for t in gp.index})
    e_rank = int(fin_all.rank(ascending=False, method="min")["EDM"])
    eg = c[c.team == "EDM"].groupby("game_id").agg(gl=("goal", "sum"), x=("xg", "sum")).join(k26.set_index("game_id").game_date).sort_values("game_date")
    under = eg[eg.gl < eg.x]
    n_e = len(eg)
    e_under = len(under)

    # ---- the Sabres after the game
    bg = k26[(k26.home == "BUF") | (k26.away == "BUF")].copy()
    bg["gf"] = np.where(bg.home == "BUF", bg.home_score, bg.away_score)
    bg["ga"] = np.where(bg.home == "BUF", bg.away_score, bg.home_score)
    otl = (bg.gf < bg.ga) & bg.last_period_type.isin(["OT", "SO"])
    W, L, OTL = int((bg.gf > bg.ga).sum()), int(((bg.gf < bg.ga) & ~otl).sum()), int(otl.sum())
    pts = 2 * W + OTL
    bso = bg[bg.last_period_type == "SO"]
    bso_w = int((bso.gf > bso.ga).sum())

    # ---- the Ledger
    p = pd.read_csv(ROOT / "ledger" / "predictions.csv")
    gr = pd.read_csv(ROOT / "ledger" / "grades.csv")
    pr = p[p.id == PRED].iloc[0]
    mg = gr[gr.prediction_id == PRED].iloc[0]
    m = p.merge(gr, left_on="id", right_on="prediction_id")
    m = m[m.id <= PRED]
    right = int((((m.probability > 0.5) & (m.outcome == 1)) | ((m.probability < 0.5) & (m.outcome == 0))).sum())

    vals = dict(x_b=round(x_b, 2), x_e=round(x_e, 2), reg_b=round(float(reg.BUF), 2), reg_e=round(float(reg.EDM), 2), ot_b=round(ot_b, 2), ot_e=round(ot_e, 2),
                ot_sog=(ot_sog_b, ot_sog_e), sog=(sog_b, sog_e), ot_pp=ot_pp, so=(so_b_g, len(so_b), so_e_g, len(so_e)), so_scorers=so_scorers,
                goalies=(int(gl.loc["BUF", "n"]), int(gl.loc["BUF", "ga"]), round(float(gl.loc["BUF", "x"]), 2), int(gl.loc["EDM", "n"]), int(gl.loc["EDM", "ga"]), round(float(gl.loc["EDM", "x"]), 2)),
                rare=(n_so, n_big, big_won, round(edge_won, 3), n_edge, n_edge_won, n_tied, big_winner), sog_vs=sog_vs, e_fin=(round(e_pre, 2), round(e_post, 2), round(e_pre_tot, 1), round(e_post_tot, 1), e_rank, e_under, n_e),
                rec=(W, L, OTL, pts, len(bg), bso_w, len(bso)), nhl_sog=nhl_sog, ledger=(float(pr.probability), int(mg.outcome), round(float(mg.brier), 4), right, len(m)),
                goals=[(r.name, int(r.period), round(float(r.dist)), round(float(r.xg), 2)) for r in goals.itertuples()])
    print(json.dumps(vals, indent=1, default=str))
    if CHECK:
        assert json.loads(json.dumps(vals)) == PINS, "numbers moved; re-check before publishing"

    # ---- chart: chances by period
    labels = ["1st", "2nd", "3rd", "Overtime"]
    xb = [float(per.loc[i, "BUF"]) for i in (1, 2, 3, 4)]
    xe = [float(per.loc[i, "EDM"]) for i in (1, 2, 3, 4)]
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=200)
    xs = np.arange(4)
    w = 0.36
    ax.bar(xs - w / 2 - 0.01, xb, w, color=BLUE, label="Sabres")
    ax.bar(xs + w / 2 + 0.01, xe, w, color="#FF4C00", label="Oilers")
    for i in range(4):
        ax.text(xs[i] - w / 2 - 0.01, xb[i] + 0.04, f"{xb[i]:.1f}", ha="center", fontsize=10, color=INK)
        ax.text(xs[i] + w / 2 + 0.01, xe[i] + 0.04, f"{xe[i]:.2f}" if xe[i] < 0.1 else f"{xe[i]:.1f}", ha="center", fontsize=10, color=INK)
        ax.text(xs[i], -0.22, f"Shots on goal {sog.loc[i + 1, 'BUF']}-{sog.loc[i + 1, 'EDM']}", ha="center", fontsize=9, color=MUTED)
    ax.set_xticks(xs, labels)
    ax.tick_params(axis="x", length=0, pad=22)
    ax.set_ylim(-0.3, max(xb + xe) + 0.35)
    ax.set_ylabel("What each team's chances were worth (goals)")
    ax.axhline(0, color=INK, lw=0.8)
    ax.legend(loc="upper right", fontsize=10, frameon=False)
    ax.grid(axis="y", color="#EEF0F3")
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    finish(fig, f"Edmonton had the better chances in regulation. Buffalo had overtime, {ot_sog_b} shots on goal to {ot_sog_e}",
           "Sabres at Oilers, Dec. 1 (Oilers won 3-2 in a shootout): what each team's chances were worth, by period. Overtime is five minutes.", "x")
    fig.texts[-1].set_text(f"Source: NHL play-by-play; Buffalo Quant Desk chance model. One game, {len(gu)} shots that weren't blocked. Shootout not included.")
    fig.savefig(OUT / PNG)
    plt.close(fig)

    md = f"""# Oilers 3, Sabres 2: Buffalo outshot Edmonton {ot_sog_b}-{ot_sog_e} in overtime and lost the shootout

**Buffalo had all of overtime in Edmonton on Tuesday: {ot_sog_b} shots on goal to {ot_sog_e}. Former Sabre Devon Levi stopped every one, Buffalo went 0 for 2 in the shootout,
and the Oilers won 3-2. Don't read much into the shootout. Since 2023-24, the team with more overtime shots on goal has won it {edge_won:.0%} of the time, about a coin flip.
The Sabres still took a point after Edmonton had the better chances in regulation, worth about {reg.EDM:.1f} goals to Buffalo's {reg.BUF:.1f}.
We gave Buffalo a {pr.probability:.0%} chance to win, so Edmonton's win counts as a correct call.**

![Edmonton had the better chances in regulation. Buffalo had overtime, {ot_sog_b} shots on goal to {ot_sog_e}]({PNG})

## The game

Josh Doan and Josh Norris scored for Buffalo, and the Sabres led 2-0 late in the second period. Then Edmonton's stars tied it: Leon Draisaitl late in the second and
Connor McDavid early in the third, {int(goals.t.iloc[3] - goals.t.iloc[2])} seconds of game time apart. Through three periods Edmonton had {1 - reg_share:.0%} of the chances.

In overtime, {ot_pp} of Buffalo's {ot_sog_b} shots on goal came with an extra skater, on a power play or a delayed penalty. Edmonton didn't get a shot on goal, even when it had
the extra skater late in overtime. Buffalo's last shot on goal came while the Sabres were a man short.

**In goal:** Colten Ellis allowed {vals['goalies'][1]} goals on {sog_vs['EDM']} shots on goal. Edmonton's chances against him were worth about {vals['goalies'][2]:.1f} goals, so he gave up
about {vals['goalies'][2] - vals['goalies'][1]:.1f} fewer than an average goalie would have. Levi, who played for Buffalo in 2023-24 and 2024-25, allowed {vals['goalies'][4]} on {sog_vs['BUF']} shots on goal.
Buffalo's chances against him were worth about {vals['goalies'][5]:.1f} goals.

**The shootout:** {so_scorers[0]} and {so_scorers[1]} scored for Edmonton. Buffalo went 0 for 2. The Sabres are {bso_w}-{len(bso) - bso_w} in shootouts this season.

## How rare that overtime was

We counted shots on goal in overtime for both teams in every NHL game since 2023-24 that went to a shootout: {n_so:,} games. A team outshot its opponent by
{ot_sog_b - ot_sog_e} or more in only {n_big} of them, Buffalo's included, and only one, Tampa Bay, won the shootout. Four games is far too few to prove anything on its own.
The bigger sample says the same thing. In the {n_edge} games where one team had more overtime shots on goal, that team won the shootout {n_edge_won} times ({edge_won:.0%}), about a coin flip.
Outshooting the other team in overtime told you nothing about who would win the shootout.

## What it means

The point matters more than the shootout. It keeps Buffalo at {W}-{L}-{OTL}, with {pts} points in {len(bg)} games: a point a game.

Edmonton came into the game as the NHL's best finisher, scoring {e_pre:.2f} goals a game more than its chances were worth. On Tuesday it scored 2 on chances worth
{x_e:.1f}, including overtime. That drops the Oilers to {e_post:.2f} goals a game more than their chances were worth, still the best in the league. Edmonton has now scored fewer goals than its
chances were worth in {e_under} of its {n_e} games.

## How we measure "chances"

Every shot that isn't blocked gets a value: the share of similar shots that go in, based on distance, angle, shot type and whether it's a rebound or rush.
Whether a team is on a power play counts too. Add them up and you get what a team's chances were worth. Draisaitl's goal from {vals['goals'][2][2]} feet was the kind of shot that goes in about {vals['goals'][2][3]:.0%} of the time; Norris's from {vals['goals'][1][2]} feet,
about {vals['goals'][1][3]:.0%}. Add up all {vals['goalies'][0]} of Edmonton's unblocked shots that way and you get about {x_e:.1f} goals. They scored 2. The values are adjusted each season
so that, across the league, chances add up to the goals actually scored. Shootout attempts aren't counted.

**How we checked it.** We tested the method on a full season it wasn't built on (2025-26), and this season's shots are never used to build the model. The score and shootout come straight from the NHL's play-by-play. We counted shots on goal ourselves, shot by shot: {sog_b} for Buffalo and {sog_e}
for Edmonton. The NHL's play-by-play keeps its own running count of shots that were stopped: {nhl_sog[0]} and {nhl_sog[1]} by the end of overtime.
Add each team's two goals and you get the same totals.

## Receipts

- **Our preview** said Edmonton's finishing would probably come back toward average over the season, not necessarily in one game. On Tuesday Edmonton scored 2 on chances
  worth {x_e:.1f}, but one game can't confirm a season-long call. We'll keep tracking it.
- **The Ledger** gave the Sabres a {pr.probability:.0%} chance to win, so Edmonton's win counts as a correct call. On our scorecard, where 0 is perfect and a coin flip scores 0.25, it scored {mg.brier:.2f}.
  Our record is {right} right out of {len(m)}.

## For the stat-heads

- xG model: unblocked non-empty-net shots, rescaled per season so league xG equals league goals through {as_of} (2026-27 factor {cal.loc[SEASON]:.3f}).
- Game, all situations incl. OT: xGF {x_b:.2f}, xGA {x_e:.2f}. Regulation: {reg.BUF:.2f} to {reg.EDM:.2f} (BUF xGF% {reg_share:.3f}). OT: {ot_b:.2f} to {ot_e:.2f}; SOG {ot_sog_b}-{ot_sog_e}.
- GSAx: Ellis {vals['goalies'][2] - vals['goalies'][1]:+.2f}, Levi {vals['goalies'][5] - vals['goalies'][4]:+.2f}.
- Shootout games 2023-24 on: {n_so}; teams with an OT SOG edge of {ot_sog_b - ot_sog_e}+: {n_big} (incl. BUF), won SO {big_won} (TBL). Team with any OT SOG edge won the SO {n_edge_won} of {n_edge} ({edge_won:.3f}); {n_tied} games tied on OT SOG excluded.
- EDM finishing (G - xG per game): {e_pre:+.3f} before, {e_post:+.3f} after ({ordn(e_rank)}); games with G < xG: {e_under} of {n_e}.
- Ledger {PRED}: p = {pr.probability:.2f}, outcome {int(mg.outcome)}, Brier {mg.brier:.4f}. "Right" = the side above 50% won.
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Oilers 3, Sabres 2 (shootout)",
        "big": [[f"{ot_sog_b}-{ot_sog_e}", f"Buffalo's edge in overtime shots on goal, {ot_pp} with an extra skater. Former Sabre Devon Levi stopped them all"],
                [f"{edge_won:.0%}", "how often the team with more overtime shots on goal has won the shootout since 2023-24: about a coin flip"]],
        "note": f"A point in Edmonton. We gave the Sabres a {pr.probability:.0%} chance to win, so Edmonton's win counts as a correct call.",
    }, indent=1))
    print(md)


PINS = {"x_b": 2.85, "x_e": 3.36, "reg_b": 1.92, "reg_e": 3.32, "ot_b": 0.93, "ot_e": 0.04, "ot_sog": [7, 0], "sog": [31, 22], "ot_pp": 6, "so": [0, 2, 2, 3], "so_scorers": ["Connor McDavid", "Ryan Nugent-Hopkins"], "goalies": [40, 2, 3.36, 38, 2, 2.85], "rare": [314, 4, 1, 0.446, 260, 116, 54, ["TBL"]], "sog_vs": {"BUF": 31, "EDM": 22}, "e_fin": [0.74, 0.67, 21.5, 20.2, 1, 8, 30], "rec": [11, 11, 5, 27, 27, 0, 2], "nhl_sog": [29, 20], "ledger": [0.43, 0, 0.1849, 16, 26], "goals": [["Josh Doan", 1, 8, 0.05], ["Josh Norris", 2, 35, 0.04], ["Leon Draisaitl", 2, 11, 0.2], ["Connor McDavid", 3, 7, 0.31]]}

if __name__ == "__main__":
    main()
