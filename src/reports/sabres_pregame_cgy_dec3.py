"""Sabres pregame: Sabres at Flames, Thu Dec 3, 2026, 8:00 PM ET (01:00 UTC Dec 4).

The angle: Calgary scores the fewest goals in the NHL. Part of that is thin chances (30th), part is finishing below what its chances were worth.
Buffalo allows the 5th-most chances. Over the last three seasons, the worst-finishing teams in a season's first half mostly came back toward average.

Writes reports/2026-12-03-sabres-cgy-pregame.md, one PNG (sabres-cgy-dec3-chances.png) and a hero JSON.
Expected goals rescaled per season (league xG = goals); unblocked, non-empty-net shots. Win chance from nhl_game_model v0.1, the same model
and inputs src/ledger/log_sabres_cgy_dec3.py logs. Pinned to games through AS_OF (every Dec. 2 game final).
"""
import json
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.db import ROOT, query
from src.ledger import nhl_game_model as gmod
from src.metrics.nhl_team import shots
from src.reports.defense_baseline import BLUE, GRAY, INK, MUTED
from src.reports.sabres_postgame import finish, ordn
from src.reports.sabres_tbl_swing_nov22 import PAST, team_games

OUT = ROOT / "reports"
SLUG = "2026-12-03-sabres-cgy-pregame"
PNG = "sabres-cgy-dec3-chances.png"
SEASON, LY, US, THEM = 20262027, 20252026, "BUF", "CGY"
AS_OF = "2026-12-02"
RATINGS_BEFORE = "2026-12-03"
GAME_DATE = "2026-12-03"
GAME_ID = "NHL_20262027_2026-12-03_BUF_at_CGY"
CGY_RED = "#C8102E"
THOMPSON = 8479420
CHECK = True   # asserts pin every published number; set False only to explore


def main(as_of=AS_OF):
    s = shots()
    gm = query(f"SELECT g.* FROM raw_nhl_games g JOIN raw_nhl_schedule c ON c.game_id = g.game_id WHERE c.game_type = 2 AND g.game_date <= '{as_of}'")
    sched = query(f"SELECT game_id FROM raw_nhl_schedule WHERE game_type = 2 AND season = {SEASON} AND game_date <= '{as_of}'")
    assert set(sched.game_id) <= set(gm.game_id), "re-run the NHL ingest"
    assert (gm[gm.season == SEASON].game_state.isin(["OFF", "FINAL"])).all()
    s = s[s.game_id.isin(set(gm.game_id))].copy()
    unb = (s.unblocked == 1) & (s.empty_net_against == 0)
    cal = s[unb].groupby("season").goal.sum() / s[unb].groupby("season").xg.sum()
    s["xg"] = s.xg * s.season.map(cal)
    u = s[unb]
    cur = u[u.season == SEASON]
    missing = set(gm.game_id) - set(u.game_id)
    assert not missing, f"clean_nhl_shots_xg is stale: {len(missing)} played games have no shots (re-run src.clean.nhl and src.metrics.nhl_xg)"
    names = query("SELECT player_id, MAX(first)||' '||MAX(last) AS name FROM raw_nhl_rosters GROUP BY player_id").set_index("player_id").name
    g26 = gm[gm.season == SEASON]
    assert g26.game_date.max() == as_of and names[THOMPSON] == "Tage Thompson"

    # ---- records
    rows = []
    for side, opp in (("home", "away"), ("away", "home")):
        rows.append(g26.rename(columns={side: "team", opp: "opp", f"{side}_score": "gf", f"{opp}_score": "ga"})
                    [["game_id", "game_date", "team", "opp", "gf", "ga", "last_period_type"]].assign(home=side == "home"))
    rec = pd.concat(rows)
    ot = rec.last_period_type.isin(["OT", "SO"])
    rec["w"], rec["otl"] = rec.gf > rec.ga, (rec.gf < rec.ga) & ot

    def rstr(x):
        return f"{int(x.w.sum())}-{int((~x.w & ~x.otl).sum())}-{int(x.otl.sum())}"

    def pts(tm_):
        x = rec[rec.team == tm_]
        return int(2 * x.w.sum() + x.otl.sum())
    b_road = rec[(rec.team == US) & ~rec.home]
    c_home = rec[(rec.team == THEM) & rec.home]
    gf_all = rec.groupby("team").gf.sum() / rec.groupby("team").size()      # official goals per game, empty nets included
    c_gf_rk = int(gf_all.rank(ascending=False, method="min")[THEM])
    gf_n = rec.groupby("team").gf.sum()
    near = gf_all.sort_values().index[1]                                    # the next-lowest team
    assert near == "CBJ" and round(gf_all[near], 2) == round(gf_all[THEM], 2) and gf_all[THEM] < gf_all[near]
    near_line = (int(gf_n[THEM]), int((rec.team == THEM).sum()), int(gf_n[near]), int((rec.team == near).sum()))

    # ---- team season profile (per game)
    tg_ = team_games(g26[["game_id", "season", "game_date", "home", "away", "home_score", "away_score", "last_period_type"]], cur)
    tm = tg_.groupby("team").agg(gp=("game_id", "size"), xgf=("xgf", "sum"), xga=("xga", "sum"), ngf=("ngf", "sum"), nga=("nga", "sum"))
    tm["share"] = tm.xgf / (tm.xgf + tm.xga)
    tm["fin"] = (tm.ngf - tm.xgf) / tm.gp
    tm["sv"] = (tm.xga - tm.nga) / tm.gp
    tm["xgf_g"], tm["xga_g"], tm["gf_g"] = tm.xgf / tm.gp, tm.xga / tm.gp, tm.ngf / tm.gp
    tm["fin_tot"], tm["sv_tot"] = tm.ngf - tm.xgf, tm.xga - tm.nga
    for c_ in ("share", "fin", "sv", "xgf_g", "gf_g", "xga_g"):
        tm[f"{c_}_rk"] = tm[c_].rank(ascending=False, method="min").astype(int)      # 1 = most
    b, c = tm.loc[US], tm.loc[THEM]
    lg_xgf_g = float(tm.xgf.sum() / tm.gp.sum())
    avg_chances = lg_xgf_g * c.gp                                           # what an average team's chances would be worth in Calgary's games
    short_chances = avg_chances - c.xgf
    fin_tot_rk = int(tm.fin_tot.rank(ascending=False, method="min")[THEM])
    b_sv_tot_rk = int(tm.sv_tot.rank(ascending=False, method="min")[US])
    c_sv_tot_rk = int(tm.sv_tot.rank(ascending=False, method="min")[THEM])

    # ---- what carries over: first 41 vs last 41 games, 2023-24 to 2025-26 (same split as the Nov. 22 recap and Dec. 1 preview)
    keep_all = gm[["game_id", "season", "game_date", "home", "away", "home_score", "away_score", "last_period_type"]]
    ta = team_games(keep_all, u)
    ta["fin"] = ta.ngf - ta.xgf
    r = []
    for (se, tm_), d in ta[ta.season.isin(PAST)].sort_values(["game_date", "game_id"]).groupby(["season", "team"]):
        d = d.reset_index(drop=True)
        h = len(d) // 2
        r.append(dict(season=se, team=tm_, fin_o=d.iloc[:h].fin.sum(), fin_e=d.iloc[h:].fin.sum(), full=d.fin.sum(), n=len(d)))
    r = pd.DataFrame(r)
    assert len(r) == 96 and (r.n == 82).all()
    botf = r[r.fin_o <= r.fin_o.quantile(0.25)]
    # chances created carry over: bottom quarter for chances in the first half, gap to the league average in each half
    xh = []
    for (se, tm_), d in ta[ta.season.isin(PAST)].sort_values(["game_date", "game_id"]).groupby(["season", "team"]):
        d = d.reset_index(drop=True); h = len(d) // 2
        xh.append(dict(season=se, team=tm_, x_o=d.iloc[:h].xgf.sum(), x_e=d.iloc[h:].xgf.sum()))
    xh = pd.DataFrame(xh)
    xh["gap_o"] = xh.x_o - xh.groupby("season").x_o.transform("mean")
    xh["gap_e"] = xh.x_e - xh.groupby("season").x_e.transform("mean")
    botx = xh[xh.gap_o <= xh.gap_o.quantile(0.25)]
    x_gap_o, x_gap_e = float(botx.gap_o.mean()), float(botx.gap_e.mean())
    bot_fin_o, bot_fin_e = float(botf.fin_o.mean()), float(botf.fin_e.mean())
    cgy_hist = r[r.team == THEM].sort_values("season").set_index("season").full

    # ---- how a chance gets its value: this season's shots (same definition as the Nov. 30 and Dec. 1 stories)
    p10 = float(cur[cur.dist <= 10].goal.mean())
    p40 = float(cur[cur.dist >= 40].goal.mean())

    # ---- goalies
    gk = cur[cur.goalie_id.notna()].groupby(["opp", "goalie_id"]).agg(gp=("game_id", "nunique"), sog=("on_goal", "sum"), xga=("xg", "sum"), ga=("goal", "sum")).reset_index()
    gk["gsax"], gk["name"], gk["sv"] = gk.xga - gk.ga, gk.goalie_id.map(names), 1 - gk.ga / gk.sog
    tot = gk.groupby("goalie_id").gsax.sum()
    gk["rk"] = gk.goalie_id.map(tot.rank(ascending=False, method="min").astype(int))
    n_gk = len(tot)
    cg = gk[gk.opp == THEM].sort_values("gp", ascending=False)
    bg = gk[gk.opp == US].sort_values("gp", ascending=False)

    # ---- scorers (official goals, empty nets included)
    gl_ty = s[(s.goal == 1) & (s.season == SEASON)]
    league_g = gl_ty.groupby("shooter_id").size()
    c_ids = set(query(f"SELECT DISTINCT r.player_id FROM raw_nhl_rosters r JOIN raw_nhl_games g ON g.game_id = r.game_id "
                      f"WHERE g.season = {SEASON} AND r.team_id = CASE WHEN g.home = '{THEM}' THEN g.home_id ELSE g.away_id END AND (g.home = '{THEM}' OR g.away = '{THEM}')").player_id)
    c_goals = gl_ty[(gl_ty.team == THEM) & gl_ty.shooter_id.isin(c_ids)].groupby("shooter_id").size().sort_values(ascending=False)
    c_top, c_top_g = names[int(c_goals.index[0])], int(c_goals.iloc[0])
    t_g = int(league_g.get(THOMPSON, 0))
    t_rk = int(league_g.rank(ascending=False, method="min")[THOMPSON])
    t_tied = int((league_g == t_g).sum()) > 1

    # ---- rest and meetings
    last_b = rec[rec.team == US].game_date.max()
    last_c = rec[rec.team == THEM].game_date.max()
    rest_b = (pd.Timestamp(GAME_DATE) - pd.Timestamp(last_b)).days - 1
    rest_c = (pd.Timestamp(GAME_DATE) - pd.Timestamp(last_c)).days - 1
    ly = gm[(gm.season == LY) & (((gm.home == US) & (gm.away == THEM)) | ((gm.home == THEM) & (gm.away == US)))]
    ly_w = int(sum((x.home_score > x.away_score) == (x.home == US) for x in ly.itertuples()))
    c_last = rec[rec.team == THEM].sort_values("game_date").tail(6)
    trip = c_last.tail(5)
    assert c_last.home.iloc[0] and not trip.home.any() and set(trip.opp) == {"OTT", "PIT", "NJD", "NYR", "DET"}   # 5-game trip, all Eastern teams
    sch = query(f"SELECT game_date, start_utc, home, away FROM raw_nhl_schedule WHERE season = {SEASON} AND game_type = 2 AND game_date = '{GAME_DATE}' AND away = '{US}'").iloc[0]

    # ---- prediction
    tg, coef, p_ot, home_rate = gmod.train()
    off_r, def_r, lg_r, ratio = gmod.ratings(tg, SEASON, RATINGS_BEFORE)
    mu_b = gmod.mu(coef, gmod.raw(off_r, def_r, lg_r, ratio, US, THEM), 0)
    mu_c = gmod.mu(coef, gmod.raw(off_r, def_r, lg_r, ratio, THEM, US), 1)
    p_c_home, p_tie = gmod.win_prob(mu_c, mu_b, p_ot)       # win_prob takes the home team first
    p_b = 1 - p_c_home

    rnd = lambda v: round(float(v), 3)
    vals = dict(
        rec=(rstr(rec[rec.team == US]), rstr(rec[rec.team == THEM]), rstr(b_road), rstr(c_home), pts(US), pts(THEM)),
        c_gf=(rnd(gf_all[THEM]), c_gf_rk),
        c=[rnd(c[k]) for k in ("share", "fin", "sv", "xgf_g", "xga_g", "gf_g", "fin_tot", "sv_tot", "xgf", "ngf")] + [int(c[k]) for k in ("share_rk", "fin_rk", "sv_rk", "xgf_g_rk", "xga_g_rk", "gp")],
        b=[rnd(b[k]) for k in ("share", "fin", "sv", "xgf_g", "xga_g", "sv_tot")] + [int(b[k]) for k in ("share_rk", "sv_rk", "xga_g_rk", "xgf_g_rk")],
        split=(round(bot_fin_o, 1), round(bot_fin_e, 1), len(botf)),
        cgy_below_all=bool((cgy_hist < 0).all()), cgy_hist=[round(float(v), 1) for v in cgy_hist],
        p=(round(p10, 3), round(p40, 3)), scorers=(c_top, c_top_g, t_g, t_rk, t_tied), near=(near, near_line),
        avg=(round(avg_chances, 1), round(short_chances, 1), fin_tot_rk, b_sv_tot_rk, c_sv_tot_rk), xcarry=(round(x_gap_o, 1), round(x_gap_e, 1), len(botx)),
        rest=(rest_b, rest_c, ly_w, len(ly), sch.home, sch.start_utc),
        model=(round(p_b, 3), round(mu_b, 2), round(mu_c, 2), round(p_tie, 3)),
        goalies=[(x["name"], x.opp, int(x.gp), round(float(x.gsax), 1), int(x.rk)) for _, x in pd.concat([bg[bg.gp >= 3], cg[cg.gp >= 3]]).iterrows()], n_gk=n_gk,
    )
    print(json.dumps(vals, indent=1, default=str))
    if CHECK:
        assert json.loads(json.dumps(vals, default=str)) == PINS, "numbers moved; re-check before publishing"

    from src.ledger.ledger import PRED_COLS, PRED_CSV, _read
    lp = _read(PRED_CSV, PRED_COLS)
    lp = lp[lp.game_id == GAME_ID] if len(lp) else lp
    ledger_status = (f"**Logged on the [Ledger](../ledger.html) at {lp.created_at_utc.min().replace('T', ' ').rstrip('Z')} UTC, before puck drop.** It gets graded after the game, hit or miss."
                     if len(lp) else "**This is our model's number.** It counts once it's logged on the [Ledger](../ledger.html) before puck drop; "
                     "every logged call is graded after the game, hit or miss.")

    # ---- chart: chances created vs. chances allowed, per game, every team
    fig, ax = plt.subplots(figsize=(9.5, 6.4), dpi=200)
    oth = tm.drop([US, THEM])
    ax.scatter(oth.xgf_g, oth.xga_g, s=36, color=GRAY, alpha=0.7, lw=0, zorder=2)
    ax.axvline(tm.xgf.sum() / tm.gp.sum(), color="#D5D8DE", lw=1.1, ls="--", zorder=1)
    ax.axhline(tm.xga.sum() / tm.gp.sum(), color="#D5D8DE", lw=1.1, ls="--", zorder=1)
    for tm_, col_, lab, off, ha in ((US, BLUE, "Sabres", (8, 6), "left"), (THEM, CGY_RED, "Flames", (0, 12), "center")):
        x_, y_ = tm.loc[tm_, "xgf_g"], tm.loc[tm_, "xga_g"]
        ax.scatter([x_], [y_], s=110, color=col_, edgecolor="white", lw=1.5, zorder=4)
        ax.annotate(lab, (x_, y_), xytext=off, textcoords="offset points", ha=ha, fontsize=11, fontweight="bold", color=col_)
    ax.invert_yaxis()
    ax.set_xlabel("Chances created: what a team's chances were worth, goals per game")
    ax.set_ylabel("Chances allowed, goals per game (higher = fewer allowed)")
    xl, yl = ax.get_xlim(), ax.get_ylim()
    ax.set_xlim(xl[0] - 0.05, xl[1] + 0.05); ax.set_ylim(yl[0] + 0.08, yl[1] - 0.12)      # y is inverted: room above the best team
    ax.text(0.99, 0.985, "Better at both", transform=ax.transAxes, ha="right", va="top", fontsize=9, color=MUTED)
    ax.text(0.01, 0.015, "Worse at both", transform=ax.transAxes, ha="left", va="bottom", fontsize=9, color=MUTED)
    ax.grid(color="#EEF0F3"); ax.set_axisbelow(True)
    finish(fig, "Calgary makes few chances. Buffalo gives up a lot of them",
           f"Every NHL team, 2026-27 regular season through {pd.Timestamp(as_of):%b. %-d}. Dashed lines: league average.",
           f"{len(tm)} teams, {len(g26)} games. Unblocked shots, empty nets left out.")
    fig.texts[-1].set_text(f"Source: NHL play-by-play; Buffalo Quant Desk chance model.\n{len(tm)} teams, {len(g26)} games. Shots that weren't blocked, empty nets left out.")
    fig.savefig(OUT / PNG)
    plt.close(fig)

    have = {cc["name"] for cc in json.loads((ROOT / "reports" / "cards" / "goalies.json").read_text())["cards"]} | \
           {cc["name"] for cc in json.loads((ROOT / "reports" / "cards" / "goalies_league.json").read_text())["cards"]}
    link = lambda nm: f"[{nm}](../cards/{re.sub(r'[^a-z0-9]+', '-', nm.lower()).strip('-')}.html)" if nm in have else nm
    gk_rows = "\n".join(f"| {'Sabres' if x.opp == US else 'Flames'} | {link(x['name'])} | {int(x.gp)} | {x.sv:.1%} | {('0.0, about average,' if abs(x.gsax) < 0.05 else f'{x.gsax:+.1f}')} ({ordn(x.rk)} of {n_gk}) |"
                        for _, x in pd.concat([bg[bg.gp >= 3], cg[cg.gp >= 3]]).iterrows())

    md = f"""# Sabres at Flames: Buffalo {p_b:.0%} against the NHL's lowest-scoring team

**Calgary scores fewer goals a game than any team in the NHL: {near_line[0]} in {near_line[1]} games, a hair below Columbus ({near_line[2]} in {near_line[3]}). Two things are behind it. The Flames don't make many chances: theirs have been worth
{c.xgf_g:.2f} goals a game, {ordn(c.xgf_g_rk)} of 32. And they've scored about {abs(c.fin_tot):.0f} fewer goals than those chances were worth, {ordn(fin_tot_rk)} in the league.
The catch for Buffalo: the Sabres allow the {ordn(b.xga_g_rk)}-most chances in the NHL. Two nights after losing in a shootout in Edmonton,
the Sabres are {rstr(rec[rec.team == US])}. Our model, which counts chances, not finishing, gives Buffalo a {p_b:.0%} chance to win.**

*Sabres at Flames, Thursday, Dec. 3, 8 p.m. ET (6 p.m. in Calgary). Sabres {rstr(rec[rec.team == US])} ({pts(US)} points), Flames {rstr(rec[rec.team == THEM])} ({pts(THEM)} points), through Dec. {pd.Timestamp(as_of).day}.*

![Calgary makes few chances. Buffalo gives up a lot of them]({PNG})

## Our prediction: Sabres {p_b:.0%}, Flames {1 - p_b:.0%}

{ledger_status}

Our model expects about **{mu_b:.1f} goals for Buffalo and {mu_c:.1f} for Calgary**, with about a {p_tie:.0%} chance the game goes to overtime. It works from each team's
chances this season, blended with last season's, plus home ice. It doesn't count finishing or goaltending, so it treats Calgary as an average finisher. On neutral ice it would favor Buffalo, which makes more chances;
Calgary's home ice narrows that to close to even.

## The matchup

- **Chances:** Buffalo gets {b.share:.0%} of the chances in its games ({ordn(b.share_rk)} in the NHL); Calgary gets {c.share:.0%} ({ordn(c.share_rk)}).
- **Buffalo's defense** allows {b.xga_g:.2f} goals' worth of chances a game, {ordn(b.xga_g_rk)}-most. Calgary allows {c.xga_g:.2f} ({ordn(c.xga_g_rk)}-most).
- **Goaltending:** Buffalo's goalies have allowed about {abs(b.sv_tot):.0f} more goals than an average goalie would have ({ordn(b_sv_tot_rk)} of 32). Calgary's have saved about {abs(c.sv_tot):.0f} more ({ordn(c_sv_tot_rk)}).
- **Rest:** both teams played Tuesday, so both have one day off. Calgary comes home from a five-game road trip in the East.
- **Home and road:** the Sabres are {rstr(b_road)} away from Buffalo; the Flames are {rstr(c_home)} at home.
- **Last season** Calgary won both games against Buffalo.

## In goal

The last column is goals saved compared with an average goalie facing the same shots: above zero is better than average. Goalies with three or more games.

| Team | Goalie | Games | Save % | Goals saved vs. average |
|---|---|---|---|---|
{gk_rows}

Ranks are among all {n_gk} goalies this season. Starters weren't confirmed when we published.

## How Calgary got to the bottom

Every shot has a chance of going in, based on where it was taken, what kind of shot it was, and things like rebounds and power plays. This season, a shot
from within 10 feet has gone in about {p10:.1%} of the time; one from 40 feet or more, about {p40:.1%}. Add those up and you get what a team's chances were worth.
The shots come from the NHL's public play-by-play. We tested the method on a full season it wasn't built on (2025-26), and this season's shots are never used to build the model. Each
season we adjust the values so the whole league's chances add up to the league's actual goals.

Calgary's chances have been worth about {c.xgf:.0f} goals in {int(c.gp)} games. An average team's chances over that many games would be worth about {avg_chances:.0f}, so Calgary is
about {short_chances:.0f} goals short on chances. The Flames have scored {int(c.ngf)}, not counting empty nets, about {abs(c.fin_tot):.0f} short of their chances. So most of the problem is
the chances; the finishing makes it worse. Their leading goal scorer is {c_top} with {c_top_g}. Buffalo's Tage Thompson has {t_g}, {'tied for ' if t_tied else ''}{ordn(t_rk)} in the NHL.

## Will Calgary's poor finishing last?

We split every NHL team's season from the last three years ({len(r)} team-seasons) into its first 41 games and its last 41.

- **Teams in the bottom quarter for finishing** in the first half scored about {abs(bot_fin_o):.0f} goals fewer than their chances were worth. In the second half, about {abs(bot_fin_e):.0f} {'fewer' if bot_fin_e < 0 else 'more'}: most of the gap closed.
- **Chances last longer.** Teams in the bottom quarter for creating chances in the first half were about {abs(x_gap_o):.0f} goals' worth behind the league average. In the second half
  they were still about {abs(x_gap_e):.0f} behind.
- **Calgary's own history:** over full seasons, the Flames scored {abs(cgy_hist.iloc[0]):.0f} {'fewer' if cgy_hist.iloc[0] < 0 else 'more'} goals than their chances were worth in 2023-24,
  {abs(cgy_hist.iloc[1]):.0f} {'fewer' if cgy_hist.iloc[1] < 0 else 'more'} in 2024-25 and {abs(cgy_hist.iloc[2]):.0f} {'fewer' if cgy_hist.iloc[2] < 0 else 'more'} in 2025-26.

So across the league, bad finishing mostly hasn't lasted, but a shortage of chances has. Calgary has finished below its chances three seasons running, which could mean
something about its shooters, or could be luck; three seasons isn't enough to tell. Either way, the chances are the bigger part of Calgary's problem.

## For the stat-heads

- xG: our model on unblocked, non-empty-net shots, rescaled per season (2026-27 factor {cal.loc[SEASON]:.3f}). Data through {as_of} ({len(g26)} games).
- CGY: GF/gp (official) {gf_all[THEM]:.3f} ({c_gf_rk}); xGF/gp {c.xgf_g:.3f} ({int(c.xgf_g_rk)}), G - xG {c.fin_tot:+.1f} ({c.fin:+.3f}/gp, per-game rank {int(c.fin_rk)}), xGA - GA {c.sv_tot:+.1f} (per-game rank {int(c.sv_rk)}), xG share {c.share:.3f} ({int(c.share_rk)}).
  BUF: xGA/gp {b.xga_g:.3f} ({int(b.xga_g_rk)}-highest), xG share {b.share:.3f} ({int(b.share_rk)}), xGA - GA {b.sv_tot:+.1f} (per-game rank {int(b.sv_rk)}).
- Split-half (games 1-41 vs 42-82), 2023-24 to 2025-26, {len(r)} team-seasons: bottom-quartile first-half finishing {bot_fin_o:+.1f} -> {bot_fin_e:+.1f} (n {len(botf)}).
  CGY full-season G - xG: {cgy_hist.iloc[0]:+.1f}, {cgy_hist.iloc[1]:+.1f}, {cgy_hist.iloc[2]:+.1f}. Bottom-quartile first-half xGF (vs. season mean): {x_gap_o:+.1f} -> {x_gap_e:+.1f} (n {len(botx)}).
- Ranks on season totals: CGY G - xG {fin_tot_rk}, GSAx BUF {b_sv_tot_rk}, CGY {c_sv_tot_rk}. League xGF/gp {lg_xgf_g:.3f}.
- Win chance: NHL game model {gmod.VERSION}, ratings from games through {as_of}. Goals = {coef[0]:.3f} + {coef[1]:.3f} x expected + {coef[2]:.3f} x home; independent Poisson;
  regulation ties to home at {p_ot:.3f}. No goalie, finishing or rest term.
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Sabres at Flames, Thursday 8 p.m. ET",
        "big": [[f"{p_b:.0%}", "Buffalo's chance to win in Calgary tonight, per our model"],
                [f"{c.xgf_g:.2f}", f"goals Calgary's chances are worth a game, {ordn(c.xgf_g_rk)} of 32 in the NHL"]],
        "note": "Calgary scores the fewest goals a game in the NHL. Buffalo gives up the 5th-most chances in the league.",
    }, indent=1))
    return dict(p_b=p_b)


PINS = {"rec": ["11-11-5", "12-15-2", "6-4-5", "6-6-1", 27, 26], "c_gf": [2.517, 32], "c": [0.439, -0.194, 0.056, 2.47, 3.159, 2.276, -5.624, 1.624, 71.624, 66.0, 30, 25, 14, 30, 7, 29], "b": [0.483, -0.001, -0.118, 2.964, 3.178, -3.186, 21, 24, 5, 14], "split": [-11.9, -1.7, 24], "cgy_below_all": True, "cgy_hist": [-5.0, -7.0, -15.5], "p": [0.133, 0.021], "scorers": ["Joel Farabee", 9, 17, 6, True], "near": ["CBJ", [73, 29, 63, 25]], "avg": [85.4, 13.8, 24, 23, 14], "xcarry": [-11.8, -10.6, 24], "rest": [1, 1, 0, 2, "CGY", "2026-12-04T01:00:00Z"], "model": [0.521, 3.18, 3.0, 0.164], "goalies": [["Ukko-Pekka Luukkonen", "BUF", 16, -2.8, 56], ["Colten Ellis", "BUF", 9, 1.0, 31], ["Alex Lyon", "BUF", 5, -1.4, 48], ["Dustin Wolf", "CGY", 16, -3.7, 60], ["Devin Cooley", "CGY", 13, 6.3, 11]], "n_gk": 79}

if __name__ == "__main__":
    main()
