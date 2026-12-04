"""Sabres pregame: Sabres at Canucks, Fri Dec 4, 2026, 9:00 PM ET (02:00 UTC Dec 5).

The angle: Vancouver allows the most chances in the NHL, and its goalies have allowed far more goals than those chances were worth.
Over the last three seasons, bad goaltending in a season's first half mostly didn't last; allowing lots of chances mostly did.

Writes reports/2026-12-04-sabres-van-pregame.md, one PNG (sabres-van-dec4-allowed.png) and a hero JSON.
Expected goals rescaled per season (league xG = goals); unblocked, non-empty-net shots. Win chance from nhl_game_model v0.1, the same model
and inputs src/ledger/log_sabres_van_dec4.py logs. Pinned to games through AS_OF (every Dec. 3 game final).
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
SLUG = "2026-12-04-sabres-van-pregame"
PNG = "sabres-van-dec4-allowed.png"
SEASON, LY, US, THEM = 20262027, 20252026, "BUF", "VAN"
AS_OF = "2026-12-03"
RATINGS_BEFORE = "2026-12-04"
GAME_DATE = "2026-12-04"
GAME_ID = "NHL_20262027_2026-12-04_BUF_at_VAN"
VAN_GREEN = "#00843D"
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

    def pts(tm_):
        x = rec[rec.team == tm_]
        return int(2 * x.w.sum() + x.otl.sum())
    b_road = rec[(rec.team == US) & ~rec.home]
    v_home = rec[(rec.team == THEM) & rec.home]
    ga_all = rec.groupby("team").ga.sum() / rec.groupby("team").size()      # official goals against per game, empty nets included
    v_ga_rk = int(ga_all.rank(ascending=False, method="min")[THEM])
    v_ga_n = int(rec[rec.team == THEM].ga.sum())
    v_en = int(s[(s.season == SEASON) & (s.opp == THEM) & (s.goal == 1) & (s.empty_net_against == 1)].shape[0])

    # ---- team season profile
    tg_ = team_games(g26[["game_id", "season", "game_date", "home", "away", "home_score", "away_score", "last_period_type"]], cur)
    tm = tg_.groupby("team").agg(gp=("game_id", "size"), xgf=("xgf", "sum"), xga=("xga", "sum"), ngf=("ngf", "sum"), nga=("nga", "sum"))
    tm["share"] = tm.xgf / (tm.xgf + tm.xga)
    tm["xgf_g"], tm["xga_g"] = tm.xgf / tm.gp, tm.xga / tm.gp
    tm["fin_tot"], tm["sv_tot"] = tm.ngf - tm.xgf, tm.xga - tm.nga
    for c_ in ("share", "xgf_g", "xga_g", "fin_tot", "sv_tot"):
        tm[f"{c_}_rk"] = tm[c_].rank(ascending=False, method="min").astype(int)      # 1 = most
    b, v = tm.loc[US], tm.loc[THEM]
    lg_xga_g = float(tm.xga.sum() / tm.gp.sum())
    v_extra_chances = float(v.xga - lg_xga_g * v.gp)           # chances allowed beyond an average team in as many games
    assert v_ga_n - int(v.nga) == v_en == 8                      # every other goal allowed went into an empty net
    v_extra_goalies = float(-v.sv_tot)                          # goals allowed beyond what those chances were worth
    second = tm.sort_values("xga_g", ascending=False).iloc[1]
    assert second.name == "SJS" and tm.xga_g.idxmax() == THEM
    sj_xga_g = float(second.xga_g)
    sj_extra = float(second.xga - lg_xga_g * second.gp)
    v_short_created = float(tm.xgf.sum() / tm.gp.sum() * v.gp - v.xgf)   # chances created below an average team's pace

    # ---- what carries over: first 41 vs last 41 games, 2023-24 to 2025-26 (same split as earlier previews)
    keep_all = gm[["game_id", "season", "game_date", "home", "away", "home_score", "away_score", "last_period_type"]]
    ta = team_games(keep_all, u)
    ta["sv"] = ta.xga - ta.nga
    r = []
    for (se, tm_), d in ta[ta.season.isin(PAST)].sort_values(["game_date", "game_id"]).groupby(["season", "team"]):
        d = d.reset_index(drop=True)
        h = len(d) // 2
        r.append(dict(season=se, team=tm_, sv_o=d.iloc[:h].sv.sum(), sv_e=d.iloc[h:].sv.sum(), xa_o=d.iloc[:h].xga.sum(), xa_e=d.iloc[h:].xga.sum(), n=len(d)))
    r = pd.DataFrame(r)
    assert len(r) == 96 and (r.n == 82).all()
    bots = r[r.sv_o <= r.sv_o.quantile(0.25)]                   # worst quarter of goaltending in the first half
    sv_o, sv_e = float(bots.sv_o.mean()), float(bots.sv_e.mean())
    r["gap_o"] = r.xa_o - r.groupby("season").xa_o.transform("mean")
    r["gap_e"] = r.xa_e - r.groupby("season").xa_e.transform("mean")
    topa = r[r.gap_o >= r.gap_o.quantile(0.75)]                 # most chances allowed in the first half
    xa_o, xa_e = float(topa.gap_o.mean()), float(topa.gap_e.mean())

    # ---- how a chance gets its value: this season's shots (same definition as earlier stories)
    p10 = float(cur[cur.dist <= 10].goal.mean())
    p40 = float(cur[cur.dist >= 40].goal.mean())

    # ---- goalies
    gk = cur[cur.goalie_id.notna()].groupby(["opp", "goalie_id"]).agg(gp=("game_id", "nunique"), sog=("on_goal", "sum"), xga=("xg", "sum"), ga=("goal", "sum")).reset_index()
    gk["gsax"], gk["name"], gk["sv"] = gk.xga - gk.ga, gk.goalie_id.map(names), 1 - gk.ga / gk.sog
    tot = gk.groupby("goalie_id").gsax.sum()
    gk["rk"] = gk.goalie_id.map(tot.rank(ascending=False, method="min").astype(int))
    n_gk = len(tot)
    vg = gk[gk.opp == THEM].sort_values("gp", ascending=False)
    bg = gk[gk.opp == US].sort_values("gp", ascending=False)

    # ---- form, rest and meetings
    v_last = rec[rec.team == THEM].sort_values("game_date").tail(5)
    v_trip = v_last.tail(4)
    assert v_last.home.iloc[0] and not v_trip.home.any() and not v_trip.w.any()      # home, then a 4-game road trip with no wins
    v_trip_rec = rstr(v_trip)
    b_last = rec[rec.team == US].sort_values("game_date").tail(1).iloc[0]
    assert (b_last.opp, int(b_last.gf), int(b_last.ga), str(b_last.game_date)) == ("CGY", 4, 0, "2026-12-03")
    rest_b = (pd.Timestamp(GAME_DATE) - pd.Timestamp(rec[rec.team == US].game_date.max())).days - 1
    rest_v = (pd.Timestamp(GAME_DATE) - pd.Timestamp(rec[rec.team == THEM].game_date.max())).days - 1
    ly = gm[(gm.season == LY) & (((gm.home == US) & (gm.away == THEM)) | ((gm.home == THEM) & (gm.away == US)))]
    ly_w = int(sum((x.home_score > x.away_score) == (x.home == US) for x in ly.itertuples()))
    sch = query(f"SELECT start_utc FROM raw_nhl_schedule WHERE season = {SEASON} AND game_type = 2 AND game_date = '{GAME_DATE}' AND away = '{US}' AND home = '{THEM}'").iloc[0]
    assert sch.start_utc == "2026-12-05T02:00:00Z"

    # ---- prediction
    tg, coef, p_ot, home_rate = gmod.train()
    off_r, def_r, lg_r, ratio = gmod.ratings(tg, SEASON, RATINGS_BEFORE)
    mu_b = gmod.mu(coef, gmod.raw(off_r, def_r, lg_r, ratio, US, THEM), 0)
    mu_v = gmod.mu(coef, gmod.raw(off_r, def_r, lg_r, ratio, THEM, US), 1)
    p_v_home, p_tie = gmod.win_prob(mu_v, mu_b, p_ot)       # win_prob takes the home team first
    p_b = 1 - p_v_home

    rnd = lambda x: round(float(x), 3)
    vals = dict(
        rec=(rstr(rec[rec.team == US]), rstr(rec[rec.team == THEM]), rstr(b_road), rstr(v_home), pts(US), pts(THEM), v_trip_rec),
        v_ga=(rnd(ga_all[THEM]), v_ga_rk, v_ga_n),
        v=[rnd(v[k]) for k in ("share", "xgf_g", "xga_g", "fin_tot", "sv_tot", "xga", "nga")] + [int(v[k]) for k in ("share_rk", "xgf_g_rk", "xga_g_rk", "sv_tot_rk", "gp")],
        b=[rnd(b[k]) for k in ("share", "xgf_g", "xga_g", "sv_tot")] + [int(b[k]) for k in ("share_rk", "xgf_g_rk", "xga_g_rk", "sv_tot_rk")],
        extra=(round(v_extra_chances, 1), round(v_extra_goalies, 1), round(sj_xga_g, 3), round(sj_extra, 1), round(v_short_created, 1)),
        split=(round(sv_o, 1), round(sv_e, 1), len(bots), round(xa_o, 1), round(xa_e, 1), len(topa), len(r)),
        p=(round(p10, 3), round(p40, 3)),
        rest=(rest_b, rest_v, ly_w, len(ly)),
        model=(round(p_b, 3), round(mu_b, 2), round(mu_v, 2), round(p_tie, 3)),
        goalies=[(x["name"], x.opp, int(x.gp), round(float(x.gsax), 1), int(x.rk)) for _, x in pd.concat([bg[bg.gp >= 3], vg[vg.gp >= 3]]).iterrows()], n_gk=n_gk,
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

    # ---- chart: chances allowed vs. goals allowed, per game, every team
    tm["nga_g"] = tm.nga / tm.gp
    fig, ax = plt.subplots(figsize=(9.5, 6.4), dpi=200)
    oth = tm.drop([US, THEM])
    ax.scatter(oth.xga_g, oth.nga_g, s=36, color=GRAY, alpha=0.7, lw=0, zorder=2)
    lo, hi = min(tm.xga_g.min(), tm.nga_g.min()) - 0.1, max(tm.xga_g.max(), tm.nga_g.max()) + 0.1
    ax.plot([lo, hi], [lo, hi], color="#D5D8DE", lw=1.1, ls="--", zorder=1)
    for tm_, col_, lab, off, ha in ((US, BLUE, "Sabres", (8, -14), "left"), (THEM, VAN_GREEN, "Canucks", (-10, 0), "right")):
        x_, y_ = tm.loc[tm_, "xga_g"], tm.loc[tm_, "nga_g"]
        ax.scatter([x_], [y_], s=110, color=col_, edgecolor="white", lw=1.5, zorder=4)
        ax.annotate(lab, (x_, y_), xytext=off, textcoords="offset points", ha=ha, va="center", fontsize=11, fontweight="bold", color=col_)
    ax.annotate("San Jose", (second.xga_g, tm.loc["SJS", "nga_g"]), xytext=(-8, 0), textcoords="offset points", ha="right", va="center", fontsize=9, color=MUTED)
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    ax.text(0.02, 0.97, "Above the line: goalies allowed more\ngoals than the chances were worth", transform=ax.transAxes, ha="left", va="top", fontsize=9, color=MUTED)
    ax.set_xlabel("Chances allowed: what opponents' chances were worth, goals per game")
    ax.set_ylabel("Goals allowed per game (empty nets left out)")
    ax.grid(color="#EEF0F3"); ax.set_axisbelow(True)
    finish(fig, "Vancouver allows the most chances a game, and its goalies add to it",
           f"Every NHL team, 2026-27 regular season through {pd.Timestamp(as_of):%b. %-d}. Dashed line: goals allowed equal to chances allowed.",
           f"{len(tm)} teams, {len(g26)} games.")
    fig.texts[-1].set_text(f"Source: NHL play-by-play; Buffalo Quant Desk chance model.\n{len(tm)} teams, {len(g26)} games. Shots that weren't blocked, empty nets left out.")
    fig.savefig(OUT / PNG)
    plt.close(fig)

    have = {cc["name"] for cc in json.loads((ROOT / "reports" / "cards" / "goalies.json").read_text())["cards"]} | \
           {cc["name"] for cc in json.loads((ROOT / "reports" / "cards" / "goalies_league.json").read_text())["cards"]}
    link = lambda nm: f"[{nm}](../cards/{re.sub(r'[^a-z0-9]+', '-', nm.lower()).strip('-')}.html)" if nm in have else nm
    gk_rows = "\n".join(f"| {'Sabres' if x.opp == US else 'Canucks'} | {link(x['name'])} | {int(x.gp)} | {x.sv:.1%} | {('0.0, about average,' if abs(x.gsax) < 0.05 else f'{x.gsax:+.1f}')} ({ordn(x.rk)} of {n_gk}) |"
                        for _, x in pd.concat([bg[bg.gp >= 3], vg[vg.gp >= 3]]).iterrows())

    md = f"""# Sabres at Canucks: Buffalo {p_b:.0%} against the team that allows the most goals in the NHL

**Vancouver is {rstr(rec[rec.team == THEM])}, and {rstr(v_home)} at home. It has allowed {v_ga_n} goals in {int(v.gp)} games, {ga_all[THEM]:.2f} a game, the most in the NHL. Two things are behind that. The Canucks allow the most chances a game in the NHL, a hair
more than San Jose. Over {int(v.gp)} games, that's about {v_extra_chances:.0f} goals' worth more than an average team would allow. And their goalies have allowed about {v_extra_goalies:.0f} more goals than those
chances were worth, {ordn(v.sv_tot_rk)} of 32. The Sabres come in off a 4-0 win in Calgary, and Vancouver comes home winless from a four-game road trip.
Our model, which counts chances, not goaltending, gives Buffalo a {p_b:.0%} chance to win.**

*Sabres at Canucks, Friday, Dec. 4, 9 p.m. ET (6 p.m. in Vancouver). Sabres {rstr(rec[rec.team == US])} ({pts(US)} points), Canucks {rstr(rec[rec.team == THEM])} ({pts(THEM)} points), through Dec. {pd.Timestamp(as_of).day}.*

![Vancouver allows the most chances a game, and its goalies add to it]({PNG})

## Our prediction: Sabres {p_b:.0%}, Canucks {1 - p_b:.0%}

{ledger_status}

Our model expects about **{mu_b:.1f} goals for Buffalo and {mu_v:.1f} for Vancouver**, with about a {p_tie:.0%} chance the game goes to overtime. It works from each team's
chances this season, blended with last season's, plus home ice. It doesn't count finishing or goaltending, so it treats Vancouver's goalies as average.
That leaves out one of the Canucks' two biggest weaknesses this season, though as the history below shows, it's also the one least likely to last.
The model also doesn't account for Buffalo playing its second game in two nights.

## The matchup

- **Chances:** Buffalo gets {b.share:.0%} of the chances in its games ({ordn(b.share_rk)} in the NHL); Vancouver gets {v.share:.0%} ({ordn(v.share_rk)}, last).
- **Vancouver's defense** allows {v.xga_g:.2f} goals' worth of chances a game, the most in the NHL; San Jose is next at {sj_xga_g:.2f}. Buffalo allows {b.xga_g:.2f} ({ordn(b.xga_g_rk)}-most).
- **Vancouver's offense** makes chances worth {v.xgf_g:.2f} goals a game ({ordn(v.xgf_g_rk)} of 32). Buffalo's are worth {b.xgf_g:.2f} ({ordn(b.xgf_g_rk)}).
- **Goaltending:** Buffalo's goalies have saved about {abs(b.sv_tot):.0f} more goals than an average goalie would have ({ordn(b.sv_tot_rk)} of 32). Vancouver's have allowed about {abs(v.sv_tot):.0f} more ({ordn(v.sv_tot_rk)}).
- **Rest:** Buffalo played Thursday in Calgary, so this is the second night of back-to-back games. Vancouver has had {rest_v} days off.
- **Home and road:** the Sabres are {rstr(b_road)} away from Buffalo; the Canucks are {rstr(v_home)} at home.
- **Last season** Buffalo won both games against Vancouver.

## In goal

The last column is goals saved compared with an average goalie facing the same shots: above zero is better than average. Goalies who have played in three or more games.

| Team | Goalie | Games | Save % | Goals saved vs. average |
|---|---|---|---|---|
{gk_rows}

Ranks are among all {n_gk} goalies this season. Starters weren't confirmed when we published.

## Where the {v_extra_goalies:.0f} extra goals come from

Every shot has a chance of going in, based on where it was taken, what kind of shot it was, and things like rebounds and power plays. This season, a shot
from within 10 feet has gone in about {p10:.1%} of the time; one from 40 feet or more, about {p40:.1%}. Add those up and you get what a team's chances were worth.
The shots come from the NHL's public play-by-play. We tested the method on a full season it wasn't built on (2025-26), and this season's shots are never used to build the model. Each
season we adjust the values so the whole league's chances add up to the league's actual goals.

Vancouver's opponents have had chances worth about {v.xga:.0f} goals. They've scored {int(v.nga)} of the {v_ga_n} goals Vancouver has allowed (the other {v_ga_n - int(v.nga)} went into empty nets):
about {v_extra_goalies:.0f} more than the chances were worth.

## Will Vancouver's problems last?

We split every NHL team's season from the last three years ({len(r)} team-seasons) into its first 41 games and its last 41.

- **Bad goaltending mostly didn't last.** The quarter of teams whose goalies were worst in the first half allowed about {abs(sv_o):.0f} more goals than the chances they faced were worth.
  In the second half, about {abs(sv_e):.0f} more: most of the gap closed.
- **Allowing lots of chances mostly did.** The quarter of teams that allowed the most chances in the first half gave up about {xa_o:.0f} goals' worth more than the league average.
  In the second half they still gave up about {xa_e:.0f} more.

So Vancouver's goaltending is the part most likely to improve. Giving up lots of chances is the part most likely to stay.

## For the stat-heads

- xG: our model on unblocked, non-empty-net shots, rescaled per season (2026-27 factor {cal.loc[SEASON]:.3f}). Data through {as_of} ({len(g26)} games).
- VAN: GA/gp (official, incl. EN) {ga_all[THEM]:.3f} ({v_ga_rk}); xGA/gp {v.xga_g:.3f} ({int(v.xga_g_rk)}-highest); xGA - GA {v.sv_tot:+.1f} ({int(v.sv_tot_rk)}); xG share {v.share:.3f} ({int(v.share_rk)});
  xGA above league-average pace {v_extra_chances:+.1f} (league xGA/gp {lg_xga_g:.3f}); SJS 2nd at {sj_xga_g:.3f}/gp, {sj_extra:+.1f}. VAN xGF below average pace {v_short_created:.1f}.
  BUF: xG share {b.share:.3f} ({int(b.share_rk)}), xGF/gp {b.xgf_g:.3f} ({int(b.xgf_g_rk)}), xGA/gp {b.xga_g:.3f} ({int(b.xga_g_rk)}-highest), xGA - GA {b.sv_tot:+.1f} ({int(b.sv_tot_rk)}).
- Split-half (games 1-41 vs 42-82), 2023-24 to 2025-26, {len(r)} team-seasons: bottom-quartile first-half GSAx {sv_o:+.1f} -> {sv_e:+.1f} (n {len(bots)});
  top-quartile first-half xGA vs. season mean {xa_o:+.1f} -> {xa_e:+.1f} (n {len(topa)}).
- Win chance: NHL game model {gmod.VERSION}, ratings from games through {as_of}. Goals = {coef[0]:.3f} + {coef[1]:.3f} x expected + {coef[2]:.3f} x home; independent Poisson;
  regulation ties to home at {p_ot:.3f}. No goalie, finishing or rest term (Buffalo is on the second night of a back-to-back).
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Sabres at Canucks, Friday 9 p.m. ET",
        "big": [[f"{p_b:.0%}", "Buffalo's chance to win in Vancouver tonight, per our model"],
                [f"{ga_all[THEM]:.2f}", "goals Vancouver allows a game, the most in the NHL"]],
        "note": f"The Canucks are {rstr(rec[rec.team == THEM])}. They allow the most chances a game in the league, and their goalies make it worse.",
    }, indent=1))
    return dict(p_b=p_b)


PINS = {"rec": ["12-11-5", "6-22-2", "7-4-5", "2-10-0", 29, 14, "0-3-1"], "v_ga": [4.367, 1, 131], "v": [0.413, 2.456, 3.497, 3.324, -18.101, 104.899, 123.0, 32, 31, 1, 31, 30], "b": [0.48, 2.999, 3.244, 1.841, 23, 12, 4, 13], "extra": [16.6, 18.1, 3.484, 16.7, 14.7], "split": [-14.0, -1.8, 24, 12.9, 8.9, 24, 96], "p": [0.133, 0.022], "rest": [0, 2, 2, 2], "model": [0.563, 3.52, 3.06, 0.156], "goalies": [["Ukko-Pekka Luukkonen", "BUF", 17, 2.3, 21], ["Colten Ellis", "BUF", 9, 0.9, 31], ["Alex Lyon", "BUF", 5, -1.4, 49], ["Leevi Meril\u00e4inen", "VAN", 21, -5.3, 70], ["Kevin Lankinen", "VAN", 11, -13.9, 80]], "n_gk": 80}

if __name__ == "__main__":
    main()
