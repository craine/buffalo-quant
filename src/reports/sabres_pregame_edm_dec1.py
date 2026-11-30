"""Sabres pregame: Sabres at Oilers, Tue Dec 1, 2026, 8:00 PM ET (01:00 UTC Dec 2).

The angle: Edmonton creates fewer scoring chances than almost anyone but finishes them better than any team in the NHL. Over the last
three seasons, the best-finishing teams in a season's first half have mostly come back toward average in the second.

Writes reports/2026-12-01-sabres-edm-pregame.md, one PNG (sabres-edm-dec1-finishing.png) and a hero JSON.
Expected goals rescaled per season (league xG = goals); unblocked, non-empty-net shots. Win chance from nhl_game_model v0.1, the same model
and inputs src/ledger/log_sabres_edm_dec1.py logs. Pinned to games through AS_OF (every Nov. 28 game final; no Sabres or Oilers games Nov. 29-30).
"""
import json
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.db import ROOT, query
from src.ledger import nhl_game_model as gmod
from src.metrics.nhl_team import shots
from src.reports.defense_baseline import BLUE, GRAY, INK, MUTED
from src.reports.sabres_postgame import finish, ordn
from src.reports.sabres_tbl_swing_nov22 import PAST, team_games

OUT = ROOT / "reports"
SLUG = "2026-12-01-sabres-edm-pregame"
PNG = "sabres-edm-dec1-finishing.png"
SEASON, LY, US, THEM = 20262027, 20252026, "BUF", "EDM"
AS_OF = "2026-11-28"
RATINGS_BEFORE = "2026-11-29"
GAME_DATE = "2026-12-01"
GAME_ID = "NHL_20262027_2026-12-01_BUF_at_EDM"
EDM_ORANGE = "#FF4C00"
THOMPSON, DRAISAITL, MCDAVID, LEVI = 8479420, 8477934, 8478402, 8482221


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
    assert (names[THOMPSON], names[DRAISAITL], names[MCDAVID], names[LEVI]) == ("Tage Thompson", "Leon Draisaitl", "Connor McDavid", "Devon Levi")
    assert g26.game_date.max() == as_of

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

    def pts(tm):
        x = rec[rec.team == tm]
        return int(2 * x.w.sum() + x.otl.sum())
    b_road = rec[(rec.team == US) & ~rec.home]
    e_home = rec[(rec.team == THEM) & rec.home]
    allpts = pd.Series({x: pts(x) for x in rec.team.unique()})
    gpn = rec.groupby("team").size()
    pct = allpts / (2 * gpn)
    e_pct_rk = int(pct.rank(ascending=False, method="min")[THEM])

    # ---- team season profile (per game): chances, finishing, saves
    tg_ = team_games(g26[["game_id", "season", "game_date", "home", "away", "home_score", "away_score", "last_period_type"]], cur)
    tm = tg_.groupby("team").agg(gp=("game_id", "size"), xgf=("xgf", "sum"), xga=("xga", "sum"), ngf=("ngf", "sum"), nga=("nga", "sum"))
    tm["share"] = tm.xgf / (tm.xgf + tm.xga)
    tm["fin"] = (tm.ngf - tm.xgf) / tm.gp
    tm["sv"] = (tm.xga - tm.nga) / tm.gp
    tm["xgf_g"], tm["xga_g"], tm["gf_g"] = tm.xgf / tm.gp, tm.xga / tm.gp, tm.ngf / tm.gp
    tm["fin_tot"], tm["sv_tot"] = tm.ngf - tm.xgf, tm.xga - tm.nga
    for c_ in ("share", "fin", "sv", "xgf_g", "gf_g", "xga_g"):
        tm[f"{c_}_rk"] = tm[c_].rank(ascending=False, method="min").astype(int)      # 1 = most
    b, e = tm.loc[US], tm.loc[THEM]
    second_fin = float(tm.fin.sort_values(ascending=False).iloc[1])

    # ---- what carries over: first 41 vs last 41 games, 2023-24 to 2025-26 (same method as the Nov. 22 recap and Nov. 27 preview)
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
    topf = r[r.fin_o >= r.fin_o.quantile(0.75)]
    top_fin_o, top_fin_e = float(topf.fin_o.mean()), float(topf.fin_e.mean())
    best = r.sort_values("fin_o", ascending=False).head(5)

    # ---- how a chance gets its value: this season's shots
    sh10, sh40 = cur[cur.dist <= 10], cur[cur.dist >= 40]      # same definition as the Nov. 30 Sabres story
    p10, p40 = float(sh10.goal.mean()), float(sh40.goal.mean())

    # ---- goalies
    gk = cur[cur.goalie_id.notna()].groupby(["opp", "goalie_id"]).agg(gp=("game_id", "nunique"), sog=("on_goal", "sum"), xga=("xg", "sum"), ga=("goal", "sum")).reset_index()
    gk["gsax"], gk["name"], gk["sv"] = gk.xga - gk.ga, gk.goalie_id.map(names), 1 - gk.ga / gk.sog
    tot = gk.groupby("goalie_id").gsax.sum()
    gk["rk"] = gk.goalie_id.map(tot.rank(ascending=False, method="min").astype(int))
    n_gk = len(tot)
    eg = gk[gk.opp == THEM].sort_values("gp", ascending=False)
    bg = gk[gk.opp == US].sort_values("gp", ascending=False)
    levi_ros = query(f"""SELECT r.season, CASE WHEN r.team_id = g.home_id THEN g.home ELSE g.away END team, COUNT(DISTINCT r.game_id) n
                         FROM raw_nhl_rosters r JOIN raw_nhl_games g ON g.game_id = r.game_id WHERE r.player_id = {LEVI} GROUP BY 1, 2""")
    levi_buf = int(levi_ros[levi_ros.team == US].n.sum())
    levi_seasons = sorted(levi_ros[levi_ros.team == US].season)

    # ---- scorers (official goals, empty nets included)
    gl_ty = s[(s.goal == 1) & (s.season == SEASON)]
    league_g = gl_ty.groupby("shooter_id").size()
    g_of = lambda pid: int(league_g.get(pid, 0))
    rk_of = lambda pid: int(league_g.rank(ascending=False, method="min")[pid])
    en = gl_ty[gl_ty.empty_net_against == 1].groupby("shooter_id").size()
    ind = cur.groupby("shooter_id").agg(g=("goal", "sum"), x=("xg", "sum"), n=("goal", "size"))
    dr = ind.loc[DRAISAITL]

    # ---- rest and meetings
    last_b = rec[rec.team == US].game_date.max()
    last_e = rec[rec.team == THEM].game_date.max()
    rest_b = (pd.Timestamp(GAME_DATE) - pd.Timestamp(last_b)).days - 1
    rest_e = (pd.Timestamp(GAME_DATE) - pd.Timestamp(last_e)).days - 1
    ly = gm[(gm.season == LY) & (((gm.home == US) & (gm.away == THEM)) | ((gm.home == THEM) & (gm.away == US)))]
    ly_w = int(sum((x.home_score > x.away_score) == (x.home == US) for x in ly.itertuples()))
    sch = query(f"SELECT game_date, start_utc, home, away FROM raw_nhl_schedule WHERE season = {SEASON} AND game_type = 2 AND game_date = '{GAME_DATE}' AND away = '{US}'").iloc[0]

    # ---- prediction
    tg, coef, p_ot, home_rate = gmod.train()
    off_r, def_r, lg_r, ratio = gmod.ratings(tg, SEASON, RATINGS_BEFORE)
    mu_b = gmod.mu(coef, gmod.raw(off_r, def_r, lg_r, ratio, US, THEM), 0)
    mu_e = gmod.mu(coef, gmod.raw(off_r, def_r, lg_r, ratio, THEM, US), 1)
    p_e_home, p_tie = gmod.win_prob(mu_e, mu_b, p_ot)       # win_prob takes the home team first
    p_b = 1 - p_e_home
    edm_hist = r[r.team == THEM].sort_values("season")
    best5 = r.sort_values("fin_o", ascending=False).head(5)
    best5_kept = best5[best5.fin_e > 0.5 * best5.fin_o]

    # ---- pins
    pin = lambda v: tuple(round(float(z), 3) for z in v)
    assert (rstr(rec[rec.team == US]), rstr(rec[rec.team == THEM]), rstr(b_road), rstr(e_home)) == ("11-11-4", "18-7-4", "6-4-4", "7-5-2")
    assert (pts(US), pts(THEM), e_pct_rk) == (26, 40, 4)
    assert pin(e[["share", "fin", "sv", "xgf_g", "xga_g", "gf_g", "fin_tot"]]) == (0.49, 0.737, 0.026, 2.711, 2.819, 3.448, 21.369)
    assert tuple(int(e[c]) for c in ("fin_rk", "xgf_g_rk", "gf_g_rk", "sv_rk", "share_rk")) == (1, 27, 4, 15, 19)
    assert pin(b[["share", "fin", "sv", "xgf_g", "xga_g"]]) == (0.483, 0.026, -0.168, 2.974, 3.178)
    assert tuple(int(b[c]) for c in ("xga_g_rk", "share_rk", "sv_rk", "fin_rk")) == (6, 21, 25, 14) and round(second_fin, 3) == 0.641
    assert (round(top_fin_o, 1), round(top_fin_e, 1), len(topf)) == (13.8, -0.5, 24)
    assert pin(edm_hist.full) == (-17.361, -20.726, 2.804) and len(best5_kept) == 1 and best5_kept.team.iloc[0] == "CBJ"  # named Columbus in the text
    assert (round(p10, 3), round(p40, 3)) == (0.134, 0.022)
    assert (g_of(DRAISAITL), rk_of(DRAISAITL), g_of(MCDAVID), g_of(THOMPSON), rk_of(THOMPSON)) == (25, 1, 16, 17, 6)
    assert (int(dr.g), round(float(dr.x), 1), int(dr.n), int(en.get(DRAISAITL, 0))) == (22, 13.7, 157, 3)
    assert (levi_buf, levi_seasons) == (63, [20232024, 20242025])
    assert (rest_b, rest_e, ly_w, len(ly), sch.home, sch.start_utc) == (3, 2, 2, 2, THEM, "2026-12-02T01:00:00Z")
    assert (round(p_b, 3), round(mu_b, 2), round(mu_e, 2), round(p_tie, 3)) == (0.433, 2.89, 3.28, 0.162)

    from src.ledger.ledger import PRED_COLS, PRED_CSV, _read
    lp = _read(PRED_CSV, PRED_COLS)
    lp = lp[lp.game_id == GAME_ID] if len(lp) else lp
    ledger_status = (f"**Logged on the [Ledger](../ledger.html) at {lp.created_at_utc.min().replace('T', ' ').rstrip('Z')} UTC, before puck drop.** It gets graded after the game, hit or miss."
                     if len(lp) else "**This is our model's number.** It counts once it's logged on the [Ledger](../ledger.html) before puck drop; "
                     "every logged call is graded after the game, hit or miss.")

    # ---- chart: what every team's chances were worth vs. what it scored, per game
    fig, ax = plt.subplots(figsize=(9.5, 6.2), dpi=200)
    oth = tm.drop([US, THEM])
    ax.scatter(oth.xgf_g, oth.gf_g, s=36, color=GRAY, alpha=0.7, lw=0, zorder=2)
    lo_, hi_ = min(tm.xgf_g.min(), tm.gf_g.min()) - 0.15, max(tm.xgf_g.max(), tm.gf_g.max()) + 0.15
    ax.plot([lo_, hi_], [lo_, hi_], color="#D5D8DE", lw=1.2, ls="--", zorder=1)
    ax.text(lo_ + 0.12, lo_ + 0.02, "On the line: scored exactly what their chances were worth", ha="left", va="bottom", fontsize=8.5, color=MUTED)
    for tm_, col_, lab in ((US, BLUE, "Sabres"), (THEM, EDM_ORANGE, "Oilers")):
        x_, y_ = tm.loc[tm_, "xgf_g"], tm.loc[tm_, "gf_g"]
        ax.scatter([x_], [y_], s=110, color=col_, edgecolor="white", lw=1.5, zorder=4)
        ax.annotate(lab, (x_, y_), xytext=(8, 6), textcoords="offset points", fontsize=11, fontweight="bold", color=col_)
    ax.annotate("", (e.xgf_g, e.gf_g), xytext=(e.xgf_g, e.xgf_g), arrowprops=dict(arrowstyle="->", color=EDM_ORANGE, lw=1.4), zorder=3)
    ax.text(e.xgf_g - 0.03, (e.gf_g + e.xgf_g) / 2, f"+{e.fin:.2f} goals a game\nbeyond its chances", ha="right", va="center", fontsize=9.5, color=EDM_ORANGE)
    ax.set_xlim(lo_, hi_); ax.set_ylim(lo_, hi_)
    ax.set_xlabel("What a team's scoring chances were worth, goals per game")
    ax.set_ylabel("Goals scored per game (empty nets left out)")
    ax.grid(color="#EEF0F3"); ax.set_axisbelow(True)
    finish(fig, "No NHL team outscores its scoring chances like Edmonton",
           f"Every NHL team, 2026-27 regular season through {pd.Timestamp(as_of):%b. %-d}. Above the dashed line: scoring more than the chances were worth.",
           f"{len(tm)} teams, {len(g26)} games. Empty-net goals left out.")
    fig.savefig(OUT / PNG)
    plt.close(fig)

    have = {c["name"] for c in json.loads((ROOT / "reports" / "cards" / "goalies.json").read_text())["cards"]} | \
           {c["name"] for c in json.loads((ROOT / "reports" / "cards" / "goalies_league.json").read_text())["cards"]}
    link = lambda nm: f"[{nm}](../cards/{re.sub(r'[^a-z0-9]+', '-', nm.lower()).strip('-')}.html)" if nm in have else nm
    gk_rows = "\n".join(f"| {'Sabres' if x.opp == US else 'Oilers'} | {link(x['name'])} | {int(x.gp)} | {x.sv:.1%} | {('0.0, about average,' if abs(x.gsax) < 0.05 else f'{x.gsax:+.1f}')} ({ordn(x.rk)} of {n_gk}) |"
                        for _, x in pd.concat([bg[bg.gp >= 3], eg[eg.gp >= 3]]).iterrows())
    eh = edm_hist.set_index("season").full

    md = f"""# Sabres at Oilers: Edmonton is scoring on chances it usually doesn't

**The Oilers are {rstr(rec[rec.team == THEM])} with {pts(THEM)} points, {ordn(e_pct_rk)} in the NHL by points per game. They don't get many scoring chances: theirs have been worth
{e.xgf_g:.2f} goals a game, {ordn(e.xgf_g_rk)} of 32. But they've scored {e.gf_g:.2f} a game, {ordn(e.gf_g_rk)}-most, about {e.fin_tot:.0f} more goals than their chances were worth. No team has
finished better: Edmonton is {e.fin:.2f} goals a game beyond its chances, and the next-best team is {second_fin:.2f}. It isn't who they've been: in each of the last three seasons, Edmonton scored about what
its chances were worth or less. The best-finishing teams in the first half of a season have mostly come back to average in the second half.
Our model, which counts chances, not finishing, still gives Edmonton the edge at home: Sabres {p_b:.0%}.**

*Sabres at Oilers, Tuesday, Dec. 1, 8 p.m. ET (6 p.m. in Edmonton). Sabres {rstr(rec[rec.team == US])} ({pts(US)} points), Oilers {rstr(rec[rec.team == THEM])} ({pts(THEM)} points), through Nov. {pd.Timestamp(as_of).day}.*

![No NHL team outscores its scoring chances like Edmonton]({PNG})

## How Edmonton's scoring got so far ahead of its chances

Every shot has a chance of going in, based on where it was taken, what kind of shot it was, and things like rebounds and power plays. This season, a shot
from within 10 feet has gone in about {p10:.1%} of the time; one from 40 feet or more, about {p40:.1%}. Add those up and you get what a team's chances were worth.
The shots come from the NHL's public play-by-play. We checked the method on a full season it wasn't built on (2025-26), this season's shots are never used to build it, and each
season we scale the values so the league's chances add up to the league's goals. Edmonton's chances have been worth about {e.xgf:.0f} goals in {int(e.gp)} games. The Oilers have scored {int(e.ngf)}, not counting empty nets.

**Leon Draisaitl** leads the NHL with {g_of(DRAISAITL)} goals. On his own shots, {int(dr.g)} goals (empty nets left out) on chances worth about {dr.x:.0f}, from {int(dr.n)} shots.
**Connor McDavid** has {g_of(MCDAVID)}.

## Will it last?

In the [Tampa Bay recap](sabres-lightning-postgame-nov-22.html), we split every NHL team's season from the last three years ({len(r)} team-seasons) into its first 41 games and its last 41.

- **Teams in the top quarter for finishing** in the first half scored about {top_fin_o:.0f} goals more than their chances were worth. In the second half, about {abs(top_fin_e):.0f} {'fewer' if top_fin_e < 0 else 'more'}: right back to average.
- **The five best first halves** were all about +18 to +26 goals. Only one (Columbus, {str(best5_kept.season.iloc[0])[:4]}-{str(best5_kept.season.iloc[0])[6:]}) kept more than half of it going in the second half.
- **Edmonton's own history:** over full seasons, the Oilers scored {abs(eh.loc[20232024]):.0f} fewer goals than their chances were worth in 2023-24, {abs(eh.loc[20242025]):.0f} fewer in 2024-25, and about {eh.loc[20252026]:.0f} more in 2025-26.

None of that says it stops Tuesday. It says Edmonton's record is ahead of how it has played, and the gap tends to close.

## The matchup

- **Buffalo gives up chances; Edmonton doesn't usually make many.** The Sabres allow the {ordn(b.xga_g_rk)}-most in the NHL ({b.xga_g:.2f} goals' worth a game). Edmonton creates the {ordn(33 - e.xgf_g_rk)}-fewest ({e.xgf_g:.2f}).
- **Goaltending:** Buffalo's goalies have allowed about {abs(b.sv_tot):.0f} more goals than an average goalie would have ({ordn(b.sv_rk)} of 32). Edmonton's are about average ({ordn(e.sv_rk)}).
- **The Sabres' Tage Thompson** has {g_of(THOMPSON)} goals, {ordn(rk_of(THOMPSON))} in the NHL.
- **Devon Levi**, in Edmonton's net for {int(eg[eg.goalie_id == LEVI].gp.iloc[0])} games this season, dressed for {levi_buf} Sabres games over 2023-24 and 2024-25.
- **Rest:** the Sabres last played Friday, three days off. The Oilers played Saturday in Seattle, two days off.
- **Home and road:** the Sabres are {rstr(b_road)} away from Buffalo; the Oilers are {rstr(e_home)} at home.
- **Last season** the Sabres won both games against Edmonton.

## In goal

Goals saved compared with an average goalie facing the same shots. Positive is good. Goalies with three or more games.

| Team | Goalie | Games | Save % | Goals saved vs. average |
|---|---|---|---|---|
{gk_rows}

Ranks are among all {n_gk} goalies this season. Starters weren't confirmed when we published.

## Our prediction: Sabres {p_b:.0%}, Oilers {1 - p_b:.0%}

{ledger_status}

Our model expects about **{mu_e:.1f} goals for Edmonton and {mu_b:.1f} for Buffalo**, with about a {p_tie:.0%} chance the game is tied after 60 minutes. It works from each team's
chances this season, blended with last season's, plus home ice. It doesn't count finishing or goaltending, so it already treats the Oilers as average finishers: the
come-back-to-average the history above points to. Even then, Edmonton has the edge, mostly because Buffalo allows so many chances and the game is in Edmonton.

## For the stat-heads

- xG: our model on unblocked, non-empty-net shots, rescaled per season (2026-27 factor {cal.loc[SEASON]:.3f}). Data through {as_of} ({len(g26)} games).
- EDM: xGF/gp {e.xgf_g:.3f} ({int(e.xgf_g_rk)}), GF/gp (non-EN) {e.gf_g:.3f} ({int(e.gf_g_rk)}), G - xG {e.fin_tot:+.1f} ({e.fin:+.3f}/gp, 1st; 2nd {second_fin:+.3f}), xGA - GA {e.sv_tot:+.1f} ({int(e.sv_rk)}), xG share {e.share:.3f} ({int(e.share_rk)}).
  BUF: xGA/gp {b.xga_g:.3f} ({int(b.xga_g_rk)}-highest), G - xG {b.fin_tot:+.1f} ({int(b.fin_rk)}), xGA - GA {b.sv_tot:+.1f} ({int(b.sv_rk)}).
- Split-half (games 1-41 vs 42-82), 2023-24 to 2025-26, {len(r)} team-seasons: top-quartile first-half finishing {top_fin_o:+.1f} -> {top_fin_e:+.1f} (n {len(topf)}).
  EDM full-season G - xG: {eh.loc[20232024]:+.1f}, {eh.loc[20242025]:+.1f}, {eh.loc[20252026]:+.1f}.
- Draisaitl: individual unblocked non-EN goals {int(dr.g)} vs xG {dr.x:.1f} on {int(dr.n)} unblocked shots. Official goals include empty nets ({int(en.get(DRAISAITL, 0))}).
- Levi: games dressed (roster listings) for BUF, 2023-24 and 2024-25. Goalie games are appearances, including relief.
- Win chance: NHL game model {gmod.VERSION}, ratings from games through {as_of}. Goals = {coef[0]:.3f} + {coef[1]:.3f} x expected + {coef[2]:.3f} x home; independent Poisson;
  regulation ties to home at {p_ot:.3f}. No goalie, finishing or rest term.
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Sabres at Oilers, Tuesday 8 p.m.",
        "big": [[f"{p_b:.0%}", f"Buffalo's chance to win in Edmonton, our model"],
                [f"+{e.fin_tot:.0f}", "goals Edmonton has scored beyond what its chances were worth, the most in the NHL"]],
        "note": "The Oilers make few chances but finish them like no one else. The NHL's best finishers usually come back to average.",
    }, indent=1))
    return dict(p_b=p_b)


if __name__ == "__main__":
    main()
