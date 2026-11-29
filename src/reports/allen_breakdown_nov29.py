"""Where Josh Allen's 2026 midseason dip comes from: game-by-game box score, what kind of play lost the points, and where on the
field (Nov. 29, 2026, after Week 12). Follow-up to src/reports/allen_midseason_nov29.py; same unit and windows.

Unit: Allen's pass plays (dropbacks: throws, sacks, scrambles; two-point tries and no-plays excluded), nflverse epa. A game counts at
15+ dropbacks. 2026: first 6 games = Weeks 1-6, games 7-11 = Weeks 8-12 (bye Week 7). Allen 2020-2025 for his usual pattern.
Charting: FTN (drops, interception-worthy throws) and PFR (pressure) are complete through Week 11, so their midseason figures cover
games 7-10 and say so.

Writes reports/2026-11-29-allen-breakdown.md, allen-breakdown-nov29-points.png, allen-breakdown-nov29-field.png and a hero JSON.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

from src.db import ROOT, query
from src.reports.defense_baseline import BLUE, INK, MUTED, RED
from src.reports.wk11_postgame import finish, ordn

OUT = ROOT / "reports"
SLUG = "2026-11-29-allen-breakdown"
PNG_PTS, PNG_FIELD, PNG_RUN = "allen-breakdown-nov29-points.png", "allen-breakdown-nov29-placement.png", "allen-breakdown-nov29-pressure-runs.png"
WK, CHART_WK = 12, 11
PBP26_FINGERPRINT = (28843, -180.1391)
ALLEN, ALLEN_PFR = "00-0034857", "AlleJo02"
FILT = ("p.season_type = 'REG' AND p.epa IS NOT NULL AND (p.pass = 1 OR p.qb_scramble = 1) "
        "AND COALESCE(p.two_point_attempt, 0) != 1 AND COALESCE(p.play_type, '') != 'no_play'")
TYPES = ["interception", "completion", "scramble", "incompletion", "sack"]
LABEL = {"interception": "Interceptions", "completion": "Completions", "scramble": "Scrambles",
         "incompletion": "Incompletions", "sack": "Sacks"}


def plays():
    d = query(f"""SELECT p.season, p.week, p.game_id, p.defteam, COALESCE(p.passer_player_id, p.rusher_player_id) qb, p.epa, p.success,
                  p.pass_attempt, p.sack, p.qb_scramble, p.complete_pass, p.interception, p.pass_touchdown, p.passing_yards, p.air_yards,
                  p.yards_after_catch, p.pass_location, p.cpoe, p.down, p.first_down, p.yardline_100, p.receiver_player_id, p.receiver_player_name,
                  f.is_interception_worthy, f.is_drop
                  FROM raw_pbp p LEFT JOIN raw_ftn f ON f.nflverse_game_id = p.game_id AND f.nflverse_play_id = p.play_id
                  WHERE {FILT} AND COALESCE(p.passer_player_id, p.rusher_player_id) IS NOT NULL AND p.season >= 2020
                  AND (p.season <= 2025 OR p.week <= {WK})""")
    d["att"] = ((d.pass_attempt == 1) & (d.sack == 0)).astype(int)
    d["type"] = np.select([d.sack == 1, d.qb_scramble == 1, d.interception == 1, (d.att == 1) & (d.complete_pass == 1), d.att == 1],
                          ["sack", "scramble", "interception", "completion", "incompletion"], "other")
    n = d.groupby(["season", "qb", "week"]).size().rename("n").reset_index()
    n = n[n.n >= 15].copy()
    n["gn"] = n.groupby(["season", "qb"]).cumcount() + 1
    d = d.merge(n[["season", "qb", "week", "gn"]], on=["season", "qb", "week"])
    d["win"] = np.select([d.gn <= 6, d.gn <= 11], ["first", "mid"], "rest")
    return d


def box(x):
    a = x[x.att == 1]
    return pd.Series({"db": len(x), "att": len(a), "comp": int(a.complete_pass.sum()), "pct": a.complete_pass.mean(),
                      "yds": int(a.passing_yards.fillna(0).sum()), "ypa": a.passing_yards.fillna(0).mean(), "td": int(a.pass_touchdown.sum()),
                      "ints": int(a.interception.sum()), "sacks": int(x.sack.sum()), "scr": int(x.qb_scramble.sum()), "adot": a.air_yards.mean(),
                      "cpoe": a.cpoe.mean(), "epa": x.epa.mean(), "third": x[x.down == 3].first_down.mean(), "third_n": int((x.down == 3).sum())})


def main():
    fp = query(f"SELECT COUNT(*) n, ROUND(SUM(epa), 4) s FROM raw_pbp WHERE season = 2026 AND season_type = 'REG' AND week <= {WK} AND epa IS NOT NULL").iloc[0]
    assert (int(fp.n), float(fp.s)) == PBP26_FINGERPRINT, f"2026 play-by-play changed: {tuple(fp)}"
    assert query(f"SELECT MAX(week) w FROM raw_ftn WHERE season = 2026").w.iloc[0] == CHART_WK
    d = plays()
    al = d[d.qb == ALLEN]
    s = al[(al.season == 2026) & (al.win != "rest")].copy()
    assert s.gn.max() == 11 and set(s[s.win == "mid"].week) == {8, 9, 10, 11, 12}

    # ---- box scores: each 2026 game, the two stretches, and Allen's usual 2020-2025
    games = s.groupby(["gn", "week", "defteam", "win"]).apply(box).reset_index()
    w26 = s.groupby("win").apply(box)
    usual = al[al.season.between(2020, 2025)].groupby("win").apply(box)
    F, M = w26.loc["first"], w26.loc["mid"]

    # ---- where the points went: points per pass play from each kind of play (they sum to the total)
    n = s.groupby("win").size()
    per = s.groupby(["win", "type"]).epa.sum().unstack(0).reindex(TYPES).fillna(0) / n
    cnt = s.groupby(["win", "type"]).size().unstack(0).reindex(TYPES).fillna(0).astype(int)
    chg = (per["mid"] - per["first"])
    total_chg = float(M.epa - F.epa)
    assert abs(chg.sum() - total_chg) < 1e-9

    # ---- where on the field: throws only, by depth and by side
    a = s[s.att == 1].copy()
    a["depth"] = pd.cut(a.air_yards, [-99, -0.5, 9.5, 19.5, 99], labels=["Behind the line", "0-9 yards", "10-19 yards", "20+ yards"])
    side = {"left": "Left side", "middle": "Middle of the field", "right": "Right side"}
    a["side"] = a.pass_location.map(side)
    zone = lambda col: a.groupby([col, "win"], observed=True).agg(att=("epa", "size"), epa=("epa", "mean"), pct=("complete_pass", "mean"),
                                                                 ints=("interception", "sum"), cpoe=("cpoe", "mean")).unstack("win")
    by_depth, by_side = zone("depth"), zone("side")
    assert a.depth.notna().all() and a.side.notna().all()

    # ---- red zone and third down
    rz = s[s.yardline_100 <= 20].groupby("win").agg(n=("epa", "size"), td=("pass_touchdown", "sum"), ints=("interception", "sum"), epa=("epa", "mean"))

    # ---- receivers: Keon Coleman, the biggest change in production
    r = a[a.receiver_player_id.notna()].groupby(["receiver_player_id", "win"]).agg(
        name=("receiver_player_name", "first"), tgt=("epa", "size"), rec=("complete_pass", "sum"), yds=("passing_yards", "sum")).unstack("win").fillna(0)
    r["dyds"] = r[("yds", "mid")] - r[("yds", "first")]
    kc = r.sort_values("dyds").iloc[0]
    kc_name = kc[("name", "first")]

    # ---- charting through Week 11: drops and interception-worthy throws (FTN), pressure (PFR); midseason = games 7-10
    c = s[s.week <= CHART_WK]
    ftn = c[c.att == 1].groupby("win").agg(att=("epa", "size"), iw=("is_interception_worthy", "sum"), drops=("is_drop", "sum"))
    assert c[c.att == 1].is_interception_worthy.notna().all()
    pf = query(f"SELECT week, times_pressured, times_pressured_pct FROM raw_pfr_pass WHERE season = 2026 AND pfr_player_id = '{ALLEN_PFR}' AND week <= {CHART_WK}")
    pf["db"] = pf.times_pressured / pf.times_pressured_pct
    pf["win"] = np.where(pf.week <= 6, "first", "mid")
    pr = pf.groupby("win")[["times_pressured", "db"]].sum()
    press = pr.times_pressured / pr.db

    # ---- runs: designed runs and scrambles per game (2026 and his usual 2020-2025); per-game pressure (PFR, through Week 11)
    runs = query(f"""SELECT season, week, SUM(CASE WHEN qb_scramble = 0 AND COALESCE(qb_kneel, 0) = 0 THEN 1 ELSE 0 END) designed,
                     SUM(qb_scramble) scr FROM raw_pbp WHERE season_type = 'REG' AND season >= 2020 AND (season <= 2025 OR week <= {WK})
                     AND rusher_player_id = '{ALLEN}' AND (rush = 1 OR qb_scramble = 1) AND COALESCE(two_point_attempt, 0) != 1
                     AND COALESCE(play_type, '') != 'no_play' GROUP BY season, week""")
    gw = al[["season", "week", "gn"]].drop_duplicates()
    runs = gw.merge(runs, on=["season", "week"], how="left").fillna({"designed": 0, "scr": 0})
    r26 = runs[runs.season == 2026].sort_values("week")
    r26["win"] = np.where(r26.gn <= 6, "first", "mid")
    rw = r26.groupby("win")[["designed", "scr"]].sum()
    usual_runs = runs[runs.season <= 2025][["designed", "scr"]].mean()
    pg = pf.set_index("week").times_pressured_pct
    lgp = query(f"SELECT SUM(times_pressured) pr, SUM(times_pressured / times_pressured_pct) db FROM raw_pfr_pass WHERE season = 2026 "
                f"AND week <= {CHART_WK} AND times_pressured_pct > 0").iloc[0]
    lg_press = float(lgp.pr / lgp.db)

    # ---- league context: completion vs. expected over Weeks 8-12 of 2026, every QB with 100+ throws
    lg = d[(d.season == 2026) & (d.week >= 8) & (d.att == 1)].groupby("qb").agg(att=("epa", "size"), cpoe=("cpoe", "mean"))
    lg = lg[lg.att >= 100].sort_values("cpoe", ascending=False)
    cp_rank, cp_n = int(lg.index.get_loc(ALLEN)) + 1, len(lg)

    # ---- drops (FTN, charted Weeks 8-11): league drop rate and completion vs. expected with dropped throws removed
    ch = d[(d.season == 2026) & d.week.between(8, CHART_WK) & (d.att == 1)]
    lq = ch.groupby("qb").agg(att=("epa", "size"), drop=("is_drop", "mean"), cp=("cpoe", "mean"))
    lq["cp_nodrop"] = ch[ch.is_drop != 1].groupby("qb").cpoe.mean()
    lq = lq[lq.att >= 80]
    drop_rank = int(lq["drop"].rank(ascending=False, method="min")[ALLEN]); dq_n = len(lq)
    nd_rank = int(lq.cp_nodrop.rank(ascending=False, method="min")[ALLEN])
    nd_med, drop_med = float(lq.cp_nodrop.median()), float(lq["drop"].median())
    cf = s[(s.att == 1) & (s.week <= CHART_WK)]
    nodrop = cf[cf.is_drop != 1].groupby("win").cpoe.mean()
    withdrop = cf.groupby("win").cpoe.mean()
    coleman_drops = int(cf[cf.receiver_player_id == kc.name].is_drop.sum())
    # a real play for the explainer: his costliest interception in games 7-11
    ex = s[(s.win == "mid") & (s.interception == 1)].sort_values("epa").iloc[0]
    dropped_int = s[(s.win == "mid") & (s.interception == 1) & (s.is_drop == 1)]
    assert len(dropped_int) == 1 and int(dropped_int.week.iloc[0]) == 8 and float(dropped_int.air_yards.iloc[0]) < 10
    assert ex.is_drop == 1 and dropped_int.index[0] == ex.name
    scr_each = float(s[(s.win == "first") & (s.type == "scramble")].epa.mean())

    # ---- pins: the published numbers; a change in the data stops the build
    pin = lambda x: tuple(round(float(v), 3) for v in x)
    assert pin(F[["att", "comp", "pct", "yds", "ypa", "td", "ints", "sacks", "scr", "adot", "cpoe", "epa", "third"]]) == \
        (171, 114, 0.667, 1504, 8.795, 9, 4, 12, 17, 8.883, 5.134, 0.275, 0.449)
    assert pin(M[["att", "comp", "pct", "yds", "ypa", "td", "ints", "sacks", "scr", "adot", "cpoe", "epa", "third"]]) == \
        (152, 90, 0.592, 1104, 7.263, 5, 7, 11, 6, 8.842, -5.032, -0.021, 0.392)
    U1, U2 = usual.loc["first"], usual.loc["mid"]
    NS = al[al.season.between(2020, 2025)].season.nunique()   # seasons in the 'usual' columns
    assert NS == 6
    assert pin(U1[["pct", "ypa", "td", "ints", "cpoe", "scr", "att"]]) == (0.672, 7.819, 82, 21, 4.615, 102, 1221)
    assert pin(U2[["pct", "ypa", "td", "ints", "cpoe", "scr", "att"]]) == (0.672, 7.626, 46, 34, 3.015, 74, 1031)
    assert pin(chg[TYPES]) == (-0.101, -0.071, -0.065, -0.057, -0.002) and round(total_chg, 3) == -0.296
    assert tuple(cnt["first"][TYPES]) == (4, 114, 17, 53, 12) and tuple(cnt["mid"][TYPES]) == (7, 90, 6, 55, 11)
    assert pin(by_depth[("epa", "first")]) == (0.07, 0.254, 0.347, 0.709) and pin(by_depth[("epa", "mid")]) == (0.177, -0.13, 0.175, 0.232)
    assert tuple(by_depth[("ints", "first")]) == (0, 0, 1, 3) and tuple(by_depth[("ints", "mid")]) == (0, 4, 1, 2)
    assert tuple(by_depth[("att", "first")]) == (34, 71, 40, 26) and tuple(by_depth[("att", "mid")]) == (29, 73, 24, 26)
    assert pin(by_side[("epa", "first")]) == (0.208, 0.495, 0.287) and pin(by_side[("epa", "mid")]) == (0.054, -0.219, 0.151)
    assert tuple(by_side[("ints", "first")]) == (2, 1, 1) and tuple(by_side[("ints", "mid")]) == (2, 4, 1)
    assert tuple(by_side[("att", "first")]) == (56, 39, 76) and tuple(by_side[("att", "mid")]) == (54, 32, 66)
    assert (tuple(rz.n), tuple(rz.td), tuple(rz.ints), pin(rz.epa)) == ((34, 22), (5, 2), (0, 2), (0.096, -0.442))
    assert (kc_name, pin(kc[[("tgt", "first"), ("rec", "first"), ("yds", "first"), ("tgt", "mid"), ("rec", "mid"), ("yds", "mid")]])) == \
        ("K.Coleman", (24, 19, 293, 17, 7, 54))
    assert (tuple(ftn.att), tuple(ftn.iw), tuple(ftn.drops)) == ((171, 131), (7, 7), (6, 10))
    assert (drop_rank, dq_n, nd_rank, round(lq["drop"][ALLEN], 3), round(drop_med, 3), round(nd_med, 2)) == (2, 23, 14, 0.076, 0.038, 3.86)
    assert (ftn.drops['mid'] / ftn.att['mid']) / (ftn.drops['first'] / ftn.att['first']) > 2 and rw.scr['mid'] / 5 < rw.scr['first'] / 6 / 2
    assert pin(nodrop) == (7.781, 3.595) and pin(withdrop) == (5.134, -2.728) and coleman_drops == 0
    assert (int(ex.week), ex.defteam, round(float(ex.epa), 1)) == (8, "BAL", -4.4) and round(scr_each, 2) == 1.04
    assert pin(press) == (0.19, 0.196) and (cp_rank, cp_n, round(float(lg.cpoe.median()), 2)) == (18, 19, 1.29)
    assert len(games) == 11 and int(games.att.sum()) == 323 and int(games.ints.sum()) == 11
    assert (tuple(rw.designed), tuple(rw.scr)) == ((23, 17), (17, 6)) and len(r26) == 11 and len(pg) == 10
    assert pin(usual_runs) == (3.286, 2.704) and round(lg_press, 3) == 0.225
    assert int(games.set_index("week").db[11]) == 48 and r26.set_index("week").loc[11, ["designed", "scr"]].sum() == 0

    # ---- chart 1: where the points went
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200)
    order = chg[TYPES].sort_values().index.tolist()[::-1]
    ys = np.arange(len(order))
    vals = [chg[t] for t in order]
    ax.barh(ys, vals, color=[RED if v < -0.01 else "#B8BEC8" for v in vals], height=0.55, zorder=2)
    for y, t, v in zip(ys, order, vals):
        ax.text(min(v, 0) - 0.004, y, f"{v:+.2f}" if round(v, 2) != 0 else "0.00", ha="right", va="center", fontsize=11, color=INK, fontweight="bold")
        ax.text(0.004, y, f"{cnt['first'][t]} in the first 6 games, {cnt['mid'][t]} in games 7-11", ha="left", va="center", fontsize=9.5, color=MUTED)
    ax.set_yticks(ys, [LABEL[t] for t in order], fontsize=11)
    ax.axvline(0, color=INK, lw=1)
    ax.set_xlim(-0.15, 0.1)
    ax.set_xlabel("Change in points added per pass play, first 6 games to games 7-11")
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0)
    finish(fig, f"Where Allen's {abs(total_chg):.2f} points per pass play went: interceptions first, then everything else",
           f"Josh Allen, 2026. His pass plays went from {F.epa:+.2f} to {M.epa:+.2f} points added each. Each bar is one kind of play's share of that drop.",
           "")
    fig.texts[-1].set_text(f"Source: nflverse play-by-play. Regular season 2026, first 6 games (Weeks 1-6, {int(F.db)} pass plays) vs. games 7-11 (Weeks 8-12, {int(M.db)}).\n"
                           "Points added (expected points added) per pass play, sacks and scrambles included, two-point tries excluded. The bars add up to the full drop.")
    fig.savefig(OUT / PNG_PTS)
    plt.close(fig)

    # ---- chart 2: pass placement, depth x side, first 6 games vs. games 7-11
    import matplotlib.colors as mcolors
    cmap = mcolors.LinearSegmentedColormap.from_list("bq", [RED, "#F4F5F7", BLUE])
    norm = mcolors.TwoSlopeNorm(vmin=-1.0, vcenter=0.0, vmax=1.0)
    sides, depths = ["left", "middle", "right"], ["20+ yards", "10-19 yards", "0-9 yards", "Behind the line"]
    grid = a.groupby(["win", "depth", "pass_location"], observed=True).agg(att=("epa", "size"), comp=("complete_pass", "sum"),
                                                                       ints=("interception", "sum"), epa=("epa", "mean"))
    assert int(grid.att.sum()) == int(F.att + M.att)
    fig, axs = plt.subplots(1, 2, figsize=(11, 6.2), dpi=200)
    for ax, w, title in zip(axs, ["first", "mid"], ["First 6 games (Weeks 1-6)", "Games 7-11 (Weeks 8-12)"]):
        for yi, dp in enumerate(depths):
            for xi, sd in enumerate(sides):
                k = (w, dp, sd)
                if k in grid.index:
                    c_ = grid.loc[k]
                    ax.add_patch(plt.Rectangle((xi, 3 - yi), 0.96, 0.94, color=cmap(norm(np.clip(c_.epa, -1, 1)))))
                    txt = f"{int(c_.comp)}/{int(c_.att)}\n{c_.epa:+.2f}" + (f"\n{int(c_.ints)} INT" if c_.ints else "")
                    ax.text(xi + 0.48, 3 - yi + 0.47, txt, ha="center", va="center", fontsize=9.5,
                            color="white" if abs(c_.epa) > 0.55 else INK, fontweight="bold")
                else:
                    ax.add_patch(plt.Rectangle((xi, 3 - yi), 0.96, 0.94, color="#FAFAFB"))
                    ax.text(xi + 0.48, 3 - yi + 0.47, "no throws", ha="center", va="center", fontsize=8.5, color=MUTED)
        ax.set_xlim(0, 2.96); ax.set_ylim(0, 3.94)
        ax.set_xticks([0.48, 1.48, 2.48], ["Left", "Middle", "Right"], fontsize=10)
        ax.set_yticks([3.47, 2.47, 1.47, 0.47], depths if w == "first" else [""] * 4, fontsize=10)
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(title, fontsize=11, color=INK, fontweight="bold")
    finish(fig, "Allen's short throws to the left and over the middle went from helping to hurting",
           "Each box: completions/throws, points added per throw, interceptions. Blue boxes helped Buffalo; red boxes hurt. Same color scale on both sides.", "")
    fig.texts[-1].set_text(f"Source: nflverse play-by-play (air yards past the line, pass location). Regular season 2026, Josh Allen's throws (sacks and scrambles left out):\n"
                           f"{int(F.att)} in the first 6 games, {int(M.att)} in games 7-11. Most boxes hold fewer than 30 throws: small samples.")
    fig.savefig(OUT / PNG_FIELD)
    plt.close(fig)

    # ---- chart 3: pressure and runs, game by game (two panels, one measure each)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 6.2), dpi=200, sharex=True)
    xs = np.arange(len(r26))
    lab = [f"Wk {int(w)}\n{o}" for w, o in zip(games.week, games.defteam)]
    pv = [pg.get(int(w), np.nan) for w in r26.week]
    a1.bar(xs, [0 if np.isnan(v) else v for v in pv], color=BLUE, width=0.6)
    for x_, v in zip(xs, pv):
        a1.text(x_, (0 if np.isnan(v) else v) + 0.01, "not yet\ncharted" if np.isnan(v) else f"{v:.0%}", ha="center", va="bottom", fontsize=8.5, color=MUTED)
    a1.axhline(lg_press, color=INK, ls="--", lw=1)
    a1.text(len(xs) - 0.5, lg_press + 0.01, f"League: {lg_press:.0%}", ha="right", va="bottom", fontsize=9, color=INK)
    a1.set_ylim(0, 0.42); a1.set_ylabel("Pressured on\n% of dropbacks")
    a1.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    a2.bar(xs, r26.designed, color="#5B6B85", width=0.6, label="Designed runs")
    a2.bar(xs, r26.scr, bottom=r26.designed, color="#B8BEC8", width=0.6, label="Scrambles")
    a2.axhline(usual_runs.sum(), color=INK, ls="--", lw=1, label=f"His usual, 2020-25: {usual_runs.sum():.1f} a game")
    for x_, t_ in zip(xs, r26.designed + r26.scr):
        if t_ == 0:
            a2.text(x_, 0.2, "0", ha="center", va="bottom", fontsize=9, color=MUTED)
    a2.set_ylabel("Runs per game"); a2.set_ylim(0, 15)
    a2.legend(loc="upper right", frameon=False, fontsize=9, ncol=3)
    a2.set_xticks(xs, lab, fontsize=8.5)
    for ax in (a1, a2):
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    a1.axvline(5.5, color="#D5D8DE", lw=1); a2.axvline(5.5, color="#D5D8DE", lw=1)
    a1.text(2.5, 0.40, "First 6 games", ha="center", fontsize=9.5, color=INK, fontweight="bold")
    a1.text(8, 0.40, "Games 7-11", ha="center", fontsize=9.5, color=INK, fontweight="bold")
    finish(fig, "Allen isn't under more pressure. He's scrambling far less.",
           "Josh Allen, 2026, game by game: how often he was pressured, and how often he ran.", "")
    fig.texts[-1].set_text(f"Source: Pro Football Reference pressure charting (through Week {CHART_WK}; league = all QB games with a pressure); nflverse play-by-play for runs\n"
                           f"(scrambles are called passes he ran with). Regular season 2026: {int(F.db)} dropbacks in the first 6 games, {int(M.db)} in games 7-11 ({int(round(pr.db['mid']))} charted for pressure).")
    fig.savefig(OUT / PNG_RUN)
    plt.close(fig)

    pc = lambda v: f"{v:+.2f}" if round(v, 2) != 0 else "0.00"
    pct = lambda v: f"{v:.0%}"
    wk = "\n".join(f"| {int(g.week)} | {g.defteam} | {int(g.comp)}/{int(g.att)} | {int(g.yds)} | {int(g.td)} | {int(g.ints)} | {int(g.sacks)} | {int(g.scr)} | {g.cpoe:+.1f} | {pc(g.epa)} |"
                   + ("" if g.gn != 6 else "\n| | *Bye (Week 7)* | | | | | | | | |") for g in games.itertuples())
    dsh = by_depth.loc["0-9 yards"]; mid = by_side.loc["Middle of the field"]
    md = f"""# Where Josh Allen's slump comes from: fewer catches, interceptions on short throws and far fewer scrambles

**Josh Allen's passing went from a big help to breaking even: {pc(F.epa)} points added per pass play in his first 6 games, {pc(M.epa)} in
games 7-11. It isn't pressure and it isn't a change in how deep he throws. Fewer of his passes are being caught: {F.pct:.1%} early, {M.pct:.1%} since,
{ordn(cp_rank)} of the {cp_n} quarterbacks with 100+ throws since Week 8 once you account for how hard the throws were. Through Week {CHART_WK}, a lot
of that is his receivers: they dropped {lq['drop'][ALLEN]:.1%} of his throws, the {ordn(drop_rank)}-highest rate in the league over those weeks.
He's also scrambling far less. Interceptions cost the most: {int(F.ints)} in the first 6 games, {int(M.ints)} since, {int(dsh[('ints', 'mid')])} of them on short throws, where he had none before.**

![Where Allen's {abs(total_chg):.2f} points per pass play went: interceptions first, then everything else]({PNG_PTS})

Every pass play changes how many points Buffalo's drive is likely to produce. A completion on 3rd-and-8 raises it; a sack or an
interception lowers it. His first-quarter interception against Baltimore in Week {int(ex.week)}, a short pass his receiver dropped into a
defender's hands, cost Buffalo {abs(ex.epa):.1f}. Average that over all his pass
plays (throws, sacks and scrambles) and you get **points added per pass play**. About +0.20 is excellent; zero means his passing broke even.

## The box score

| | 2026, first 6 games | 2026, games 7-11 | Allen 2020-25, first 6: average season (6-season total) | Allen 2020-25, games 7-11: average season (6-season total) |
|---|---|---|---|---|
| Completions / attempts | {int(F.comp)}/{int(F.att)} ({F.pct:.1%}) | {int(M.comp)}/{int(M.att)} ({M.pct:.1%}) | {U1.comp / NS:.1f}/{U1.att / NS:.1f} ({U1.pct:.1%}) | {U2.comp / NS:.1f}/{U2.att / NS:.1f} ({U2.pct:.1%}) |
| Completion rate vs. expected (per 100 throws) | {F.cpoe:+.1f} | {M.cpoe:+.1f} | {U1.cpoe:+.1f} | {U2.cpoe:+.1f} |
| Yards per attempt | {F.ypa:.1f} | {M.ypa:.1f} | {U1.ypa:.1f} | {U2.ypa:.1f} |
| Touchdowns / interceptions | {int(F.td)} / {int(F.ints)} | {int(M.td)} / {int(M.ints)} | {U1.td / NS:.1f} / {U1.ints / NS:.1f} ({int(U1.td)} / {int(U1.ints)}) | {U2.td / NS:.1f} / {U2.ints / NS:.1f} ({int(U2.td)} / {int(U2.ints)}) |
| Sacks | {int(F.sacks)} | {int(M.sacks)} | {U1.sacks / NS:.1f} ({int(U1.sacks)}) | {U2.sacks / NS:.1f} ({int(U2.sacks)}) |
| Scrambles | {int(F.scr)} | {int(M.scr)} | {U1.scr / NS:.1f} ({int(U1.scr)}) | {U2.scr / NS:.1f} ({int(U2.scr)}) |
| Average throw depth (yards past the line) | {F.adot:.1f} | {M.adot:.1f} | {U1.adot:.1f} | {U2.adot:.1f} |
| Third-down conversions | {pct(F.third)} of {int(F.third_n)} | {pct(M.third)} of {int(M.third_n)} | {pct(U1.third)} | {pct(U2.third)} |
| Points added per pass play | {pc(F.epa)} | {pc(M.epa)} | {pc(U1.epa)} | {pc(U2.epa)} |

Allen's 2020-25 counts are per average season: his games 7-11 in a typical year are the same five-game stretch as this year's, so they
compare directly. Rates (percentages, per-throw numbers) cover all six seasons together.

"Completion rate vs. expected" compares each throw with how often throws like it (how far it traveled, where it was thrown, the down and distance) are caught.
+5 means he hits 5 more of every 100 than an average passer would. The middle quarterback of those {cp_n} since Week 8 is at {lg.cpoe.median():+.1f}.

Allen's usual midseason dip (2020-25) is touchdowns turning into interceptions: in an average season, {U1.td / NS:.1f} touchdowns and {U1.ints / NS:.1f} interceptions
in his first 6 games, {U2.td / NS:.1f} and {U2.ints / NS:.1f} in games 7-11,
with his completion rate unchanged. This year has that, plus something new: far fewer of his throws are being caught, and through Week {CHART_WK} much of that is drops.

## Game by game

| Week | Opponent | Comp/Att | Yards | TD | INT | Sacks | Scrambles | Completion rate vs. expected (per 100 throws) | Points added per pass play |
|---|---|---|---|---|---|---|---|---|---|
{wk}

## Where the points went

Every pass play's value comes from what happened on it. Add up the value of each kind of play and divide by all pass plays, and the
pieces add up to his total. Between the two stretches:

- **Interceptions: {pc(chg['interception'])}.** {int(F.ints)} became {int(M.ints)}, on fewer pass plays. The biggest single piece.
- **Completions: {pc(chg['completion'])}.** {cnt['first']['completion']} completions became {cnt['mid']['completion']}, and they gained less ({F.yds / F.comp:.1f} yards per catch to {M.yds / M.comp:.1f}).
- **Scrambles: {pc(chg['scramble'])}.** He ran {int(F.scr)} times on called passes early and {int(M.scr)} times since. Those runs were a big help: each was worth about {scr_each:.1f} point to Buffalo's drive early in the season.
- **Incompletions: {pc(chg['incompletion'])}.** {cnt['first']['incompletion']} became {cnt['mid']['incompletion']}, on fewer throws, so more of his throws fell incomplete.
- **Sacks: {pc(chg['sack'])}.** No change: {int(F.sacks)} and {int(M.sacks)}.

## Where on the field

![Allen's short throws to the left and over the middle went from helping to hurting]({PNG_FIELD})

Each box is one part of the field: how deep past the line of scrimmage the ball was thrown, and to which side.

- **Short throws (0-9 yards past the line)** went from {pc(dsh[('epa', 'first')])} points per throw to {pc(dsh[('epa', 'mid')])}. He threw about as many
  ({int(dsh[('att', 'first')])} and {int(dsh[('att', 'mid')])}), but {int(dsh[('ints', 'mid')])} were intercepted, after none in the first 6 games. One of them is the Baltimore pick above.
- **The middle of the field** went from {pc(mid[('epa', 'first')])} per throw, his best area, to {pc(mid[('epa', 'mid')])}, with {int(mid[('ints', 'mid')])} interceptions on {int(mid[('att', 'mid')])} throws.
- **Deep balls (20+ yards)** fell from {pc(by_depth.loc['20+ yards', ('epa', 'first')])} to {pc(by_depth.loc['20+ yards', ('epa', 'mid')])} per throw but still help.
- **The red zone:** {int(rz.td['first'])} touchdowns and {int(rz.ints['first'])} interceptions on {int(rz.n['first'])} pass plays inside the 20 early; {int(rz.td['mid'])} and {int(rz.ints['mid'])} on {int(rz.n['mid'])} since.

These are small groups of throws (none above 80), so treat each row as a direction, not a precise number.

## Pressure and running

![Allen isn't under more pressure. He's scrambling far less.]({PNG_RUN})

- **Pressure.** Pro Football Reference charted him under pressure on {press['first']:.0%} of dropbacks in the first 6 games and {press['mid']:.0%} in
  games 7-10 (Week 12 isn't charted yet). The league rate this season is {lg_press:.0%}. He has been pressured less than an average quarterback in both stretches.
- **Running.** In the first 6 games he had {int(rw.designed['first'])} designed runs and {int(rw.scr['first'])} scrambles; in games 7-11, {int(rw.designed['mid'])} and {int(rw.scr['mid'])}.
  The designed runs barely changed. The scrambles fell by more than half: from about {rw.scr['first'] / 6:.1f} a game to {rw.scr['mid'] / 5:.1f}, against his usual {usual_runs.scr:.1f}
  (2020-25). Against Miami in Week 11 he dropped back {int(games.set_index('week').db[11])} times and didn't run once.

## What it isn't

- **Pressure.** See above: about the same, and below the league rate.
- **Throwing shorter or safer.** His average throw traveled {F.adot:.1f} yards past the line early and {M.adot:.1f} since, and he threw deep just as often.
- **Sacks.** {int(F.sacks)} and {int(M.sacks)}.

## A lot of it is on the receivers

- **Drops** went from {int(ftn.drops['first'])} on {int(ftn.att['first'])} throws to {int(ftn.drops['mid'])} on {int(ftn.att['mid'])} in games 7-10, by FTN, a service that charts every play:
  {lq['drop'][ALLEN]:.1%} of his throws, the {ordn(drop_rank)}-highest rate of {dq_n} quarterbacks over Weeks 8-{CHART_WK} (the middle one: {drop_med:.1%}).
- **Take the dropped balls out** and his completion rate vs. expected goes from {withdrop['mid']:+.1f} to {nodrop['mid']:+.1f} per 100 throws in games 7-10,
  {ordn(nd_rank)} of {dq_n} and about the league middle ({nd_med:+.1f}). Early in the season it was {nodrop['first']:+.1f}. So through Week {CHART_WK} he's still been less
  accurate than his hot start, but closer to average than the raw numbers say. Week 12 at Kansas City, his worst game ({games.set_index('week').cpoe[12]:+.1f}), isn't charted yet.
- **Keon Coleman** caught {int(kc[('rec', 'first')])} of {int(kc[('tgt', 'first')])} targets for {int(kc[('yds', 'first')])} yards in the first 6 games, and {int(kc[('rec', 'mid')])} of {int(kc[('tgt', 'mid')])} for {int(kc[('yds', 'mid')])} since,
  the biggest drop in yards of any of his targets. That isn't drops (FTN charts him with {coleman_drops}); the throws to him just stopped connecting. Small samples.
- **His risky throws ticked up only slightly:** FTN charted {int(ftn.iw['first'])} of his first {int(ftn.att['first'])} throws as ones that should have been intercepted
  ({ftn.iw['first'] / ftn.att['first']:.1%}), and {int(ftn.iw['mid'])} of {int(ftn.att['mid'])} in games 7-10 ({ftn.iw['mid'] / ftn.att['mid']:.1%}). A single throw moves that by almost a point.

## How we checked it

Every number comes from the play-by-play and is recomputed each time the story builds; if the data changes, the build stops. The
pieces in "Where the points went" are checked in code to add up exactly to his total drop ({total_chg:+.3f}). The box-score totals match the
game-by-game rows. Drops, risky throws and pressure come from charting services and cover Weeks 1-11 only.

## For the stat-heads

- EPA per dropback: nflverse `epa` on `pass` = 1 or `qb_scramble` = 1, two-point tries and no-plays excluded; QB = `COALESCE(passer_player_id,
  rusher_player_id)`; games with 15+ dropbacks numbered within each season. Attempts exclude sacks.
- Decomposition: sum of EPA by play outcome (sack, scramble, interception, completion, incompletion) / dropbacks, per window.
- Depth: `air_yards` (behind the line < 0, 0-9, 10-19, 20+); side: `pass_location`. Completion vs. expected: nflverse `cpoe` mean on attempts.
  League: QBs with 100+ attempts in 2026 Weeks 8-12 (n {cp_n}), median {lg.cpoe.median():+.2f}.
- Runs: `rusher_player_id` = Allen with `rush` = 1 (excluding `qb_kneel`) or `qb_scramble` = 1; usual = mean per qualifying game 2020-25.
  League pressure: sum of PFR `times_pressured` / dropbacks across 2026 QB games with at least one pressure, Weeks 1-{CHART_WK}.
- Drop-adjusted: nflverse `cpoe` mean on attempts with FTN `is_drop` != 1; league = QBs with 80+ attempts in 15+ dropback games, Weeks 8-{CHART_WK} (n {dq_n}).
- Interception-worthy and drops: FTN `is_interception_worthy`, `is_drop` (through Week {CHART_WK}). Pressure: PFR `times_pressured` / dropbacks (through Week {CHART_WK}).
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Where Allen's slump comes from",
        "big": [[f"{F.pct:.0%} to {M.pct:.0%}", "Josh Allen's completion rate, first 6 games to games 7-11, throwing just as deep; his receivers' drop rate more than doubled"],
                [f"{int(F.ints)} to {int(M.ints)}", f"his interceptions; {int(dsh[('ints', 'mid')])} of the {int(M.ints)} since came on short throws, where he had none early"]],
        "note": f"Not pressure ({press['first']:.0%} to {press['mid']:.0%}) or shorter throws: fewer passes are being caught, partly his misses and partly drops, and he's scrambling far less.",
    }, indent=1))
    print(md)
    return dict(F=F, M=M)


if __name__ == "__main__":
    main()
