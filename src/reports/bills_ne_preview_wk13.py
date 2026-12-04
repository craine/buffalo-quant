"""Bills at Patriots preview (Sunday, Dec. 6, 2026, 4:25 p.m. ET): a rematch of the only game Buffalo has lost, and how both pass games
have changed since.

- Win chance: points model (points-win-v0.1), same functions as src/ledger/log_bills_ne_wk13.py.
- Pass-game calls: pass-game-v0.1 (src/ledger/pass_game_model.py), tested on 2025-26 games it never saw.
- Unit numbers: EPA per play on dropbacks (pass attempts, sacks, scrambles) and designed runs, 2026 weeks 1-12; spikes, kneels,
  two-point tries and no-plays out. Headline numbers unfiltered; the stat-heads section repeats them with win probability 10-90%.
- Weather: NWS forecast captured Dec. 4 (reports/weather/2026-12-06-foxborough-nws-2026-12-04T0913Z.json).

Writes reports/2026-wk13-ne-preview.md, one PNG (bills-ne-wk13-preview.png) and a hero JSON.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.db import ROOT, query
from src.ledger import pass_game_model as pg
from src.ledger import points_model as pm
from src.ledger.log_bills_ne_wk13 import GAME, THRU, win_call
from src.reports.defense_baseline import BLUE, GRAY, INK, MUTED, RED
from src.reports.wk11_postgame import finish, ordn

OUT = ROOT / "reports"
SLUG = "2026-wk13-ne-preview"
PNG = "bills-ne-wk13-preview.png"
FORECAST = OUT / "weather" / "2026-12-06-foxborough-nws-2026-12-04T0913Z.json"
NE_NAVY = "#002244"
MAYE, ALLEN = "00-0039851", "00-0034857"
CHECK = True   # asserts pin every published number; set False only to explore


def plays(thru=THRU):
    p = query(f"""SELECT week, game_id, posteam, defteam, epa, success, wp, pass, rush, qb_scramble, qb_kneel, qb_spike, two_point_attempt,
                  play_type, passer_player_id, rusher_player_id, wpa, qtr, time, "desc" AS d
                  FROM raw_pbp WHERE season = 2026 AND season_type = 'REG' AND week <= {thru} AND (pass = 1 OR rush = 1) AND epa IS NOT NULL""")
    p = p[(p.qb_kneel.fillna(0) == 0) & (p.qb_spike.fillna(0) == 0) & (p.two_point_attempt.fillna(0) == 0) & (p.play_type != "no_play")]
    p["dropback"] = p["pass"] == 1
    p["designed_run"] = (p.rush == 1) & (p.qb_scramble.fillna(0) == 0) & ~p.dropback
    return p


def units(p):
    """EPA per play for each team's four units, with ranks (1 = best: highest for offense, lowest allowed for defense)."""
    d = p[p.dropback]
    r = p[p.designed_run]
    t = pd.DataFrame({"pass_off": d.groupby("posteam").epa.mean(), "pass_def": d.groupby("defteam").epa.mean(),
                      "run_off": r.groupby("posteam").epa.mean(), "run_def": r.groupby("defteam").epa.mean(),
                      "n_pass_off": d.groupby("posteam").size(), "n_pass_def": d.groupby("defteam").size()})
    for c in ("pass_off", "run_off"):
        t[c + "_rk"] = t[c].rank(ascending=False, method="min").astype(int)
    for c in ("pass_def", "run_def"):
        t[c + "_rk"] = t[c].rank(ascending=True, method="min").astype(int)
    return t


def main():
    fp = query(f"SELECT COUNT(*) n, ROUND(SUM(epa), 4) s FROM raw_pbp WHERE season = 2026 AND season_type = 'REG' AND week <= {THRU} AND epa IS NOT NULL").iloc[0]
    print("fingerprint", tuple(fp))
    if CHECK:
        assert (int(fp.n), float(fp.s)) == PBP26_FINGERPRINT, f"2026 play-by-play changed: {tuple(fp)}"

    # ---- records and the Week 4 game
    s = query(f"SELECT week, home_team, away_team, home_score, away_score FROM raw_schedules WHERE season = 2026 AND game_type = 'REG' AND week <= {THRU}")
    def rec(t):
        x = s[(s.home_team == t) | (s.away_team == t)]
        pf = x.home_score.where(x.home_team == t, x.away_score)
        pa = x.away_score.where(x.home_team == t, x.home_score)
        return int((pf > pa).sum()), int((pf < pa).sum()), int((pf == pa).sum())
    b_rec, n_rec = rec("BUF"), rec("NE")
    assert b_rec == (10, 1, 0)
    w4 = s[(s.week == 4) & (s.home_team == "BUF")].iloc[0]
    assert (w4.away_team, int(w4.away_score), int(w4.home_score)) == ("NE", 29, 26)
    p = plays()
    g4 = p[p.game_id == "2026_04_NE_BUF"]
    w4_ne_pass = float(g4[g4.dropback & (g4.posteam == "NE")].epa.mean())
    w4_ne_db = int((g4.dropback & (g4.posteam == "NE")).sum())
    td = g4[g4.d.str.contains("D.Maye pass deep right to 86-E.Chism for 23 yards, TOUCHDOWN", regex=False)]
    assert len(td) == 1 and td.time.iloc[0] == "01:55" and int(td.qtr.iloc[0]) == 4
    pick = g4[g4.d.str.contains("J.Allen pass deep left intended for 5-J.Palmer INTERCEPTED", regex=False)]
    assert len(pick) == 1 and pick.time.iloc[0] == "01:14"

    # ---- the win model's drive table must include every final game (it went stale once; see the Quant review of this story)
    dw = query("SELECT week, COUNT(DISTINCT game_id) g FROM clean_drives WHERE season = 2026 GROUP BY week").set_index("week").g
    sw_ = query(f"SELECT week, COUNT(*) g FROM raw_schedules WHERE season = 2026 AND game_type = 'REG' AND week <= {THRU} AND home_score IS NOT NULL GROUP BY week").set_index("week").g
    assert all(int(dw.get(w, 0)) == int(n) for w, n in sw_.items()), "clean_drives is stale: run make clean"

    # ---- the four units: season, and before/after the first meeting
    lg = float(p.epa.mean())
    lg_pass = float(p[p.dropback].epa.mean())
    u = units(p)
    early, late = units(p[p.week <= 4]), units(p[p.week >= 5])
    b, n = u.loc["BUF"], u.loc["NE"]
    keyc = [("BUF", "pass_off"), ("NE", "pass_def"), ("NE", "pass_off"), ("BUF", "pass_def")]
    pf = p[(p.wp >= 0.1) & (p.wp <= 0.9)]                       # competitive snaps: win probability 10-90%
    early_f, late_f = units(pf[pf.week <= 4]), units(pf[pf.week >= 5])
    lg_late_f = float(pf[pf.dropback & (pf.week >= 5)].epa.mean())
    swing_f = {f"{t}_{c}": (float(early_f.loc[t, c]), float(late_f.loc[t, c]), int(late_f.loc[t, c + "_rk"]),
                            int(early_f.loc[t, "n_" + c]), int(late_f.loc[t, "n_" + c])) for t, c in keyc}
    # Patriots' passing by quarterback (all snaps), and their last three games
    nd_ = p[p.dropback & (p.posteam == "NE")].copy()
    nd_["qb"] = nd_.passer_player_id.fillna(nd_.rusher_player_id)
    ne_maye = (int((nd_.qb == MAYE).sum()), float(nd_[nd_.qb == MAYE].epa.mean()))
    ne_other = (int((nd_.qb != MAYE).sum()), float(nd_[nd_.qb != MAYE].epa.mean()))
    maye_w10 = int(((nd_.qb == MAYE) & (nd_.week == 10)).sum())
    w12_qbs = set(nd_[nd_.week == 12].qb)
    assert maye_w10 == 5 and MAYE not in w12_qbs and 11 not in set(nd_.week)
    st = query("SELECT week, status FROM raw_rosters_weekly WHERE season = 2026 AND gsis_id = '00-0039851'").set_index("week").status
    assert st.get(12) == "INA" and st.get(13) == "ACT"
    swing = {f"{t}_{c}": (float(early.loc[t, c]), float(late.loc[t, c]), int(late.loc[t, c + "_rk"]),
                          int(early.loc[t, "n_" + c]), int(late.loc[t, "n_" + c])) for t, c in keyc}
    uf = units(pf)

    # QB ranks (200+ dropbacks), with scrambles credited to the QB
    d = p[p.dropback].copy()
    d["qb"] = d.passer_player_id.fillna(d.rusher_player_id)
    q = d.groupby("qb").agg(n=("epa", "size"), epa=("epa", "mean"))
    q = q[q.n >= 200]
    q["rk"] = q.epa.rank(ascending=False, method="min").astype(int)
    maye_rk, allen_rk, n_qb = int(q.loc[MAYE, "rk"]), int(q.loc[ALLEN, "rk"]), len(q)
    dm = d[d.qb == MAYE]
    maye_e, maye_l = float(dm[dm.week <= 4].epa.mean()), float(dm[dm.week >= 5].epa.mean())

    # ---- the calls
    p_win, pb, pn = win_call()
    p_bp, bo, nd, m, base, g = pg.call("BUF", "NE", thru=THRU)
    p_np, no, bd = pg.call("NE", "BUF", thru=THRU)[:3]
    bt = pg.backtest(g, m, base)
    l4 = pg.last4_test()
    lo_b = cal_bucket = None
    cal = pd.DataFrame({"p": bt["p"], "y": bt["y"]})
    band = cal[(cal.p >= 0.6) & (cal.p < 0.7)]
    band5 = cal[(cal.p >= 0.5) & (cal.p < 0.6)]
    _, _, te, summ = pm.backtest(test={2024: 99, 2025: 99, 2026: THRU})
    miss_model, miss_lg = float(summ.model.mean()), float(summ.league.mean())
    gw, _ = pm.backtest_win(test={2024: 99, 2025: 99, 2026: THRU})
    fav_right = float(((gw.p > 0.5) == (gw.won == 1)).loc[gw.won != 0.5].mean())
    n_games = int((gw.won != 0.5).sum())
    brier_win = float(((gw.p - gw.won) ** 2).mean())
    bpg = g[(g.season == 2026) & (g.posteam == "BUF")]
    dg = p[p.dropback].groupby(["game_id", "posteam", "defteam"]).epa.mean().reset_index()      # every game, weeks 1-12
    dg["y"] = (dg.epa > 0).astype(int)
    bpos, nneg = dg[dg.posteam == "BUF"], dg[dg.defteam == "NE"]
    ne_pos = (int(dg[dg.posteam == "NE"].y.sum()), int((dg.posteam == "NE").sum()))
    buf_allowed = (int(dg[dg.defteam == "BUF"].y.sum()), int((dg.defteam == "BUF").sum()))
    assert (len(bpos), len(nneg)) == (11, 11)

    led = pd.read_csv(ROOT / "ledger" / "predictions.csv")
    lp = led[(led.game_id == GAME) & led.metric.isin(["BUF_win", "BUF_pass_epa_pos", "NE_pass_epa_pos"])]     # P0028 shares this game id
    if len(lp):
        lt = pd.Timestamp(lp.created_at_utc.min()).tz_convert("America/New_York")
        ledger_status = (f"All three were logged on the [Ledger](../ledger.html) {lt.strftime('%A')} at {lt.strftime('%-I:%M %p').replace('AM', 'a.m.').replace('PM', 'p.m.')} Eastern,"
                         " before kickoff. We'll grade them Monday, hit or miss.")
    else:
        ledger_status = ("These are our models' numbers. They count once they're logged on the [Ledger](../ledger.html) before kickoff; "
                         "every logged call is graded after the game, hit or miss.")

    # ---- weather
    fc = json.loads(FORECAST.read_text())
    temps = [h[1] for h in fc["hourly_et"]]
    winds = [int(h[2].split()[0]) for h in fc["hourly_et"]]
    pops = [h[4] for h in fc["hourly_et"]]
    gmax = max(x[1] for x in fc["gust_mph_utc"] if x[0] >= "2026-12-06T21")
    assert (min(temps), max(temps), max(winds), max(pops), gmax) == (42, 43, 5, 3, 9)

    rnd = lambda x: round(float(x), 3)
    vals = dict(rec=(b_rec, n_rec), w4=(rnd(w4_ne_pass), w4_ne_db), lg=(rnd(lg), rnd(lg_pass)),
                b=[rnd(b[c]) for c in ("pass_off", "pass_def", "run_off", "run_def")] + [int(b[c + "_rk"]) for c in ("pass_off", "pass_def", "run_off", "run_def")],
                n=[rnd(n[c]) for c in ("pass_off", "pass_def", "run_off", "run_def")] + [int(n[c + "_rk"]) for c in ("pass_off", "pass_def", "run_off", "run_def")],
                filt=[rnd(uf.loc[t, c]) for t in ("BUF", "NE") for c in ("pass_off", "pass_def", "run_off", "run_def")]
                     + [int(uf.loc[t, c + "_rk"]) for t in ("BUF", "NE") for c in ("pass_off", "pass_def", "run_off", "run_def")],
                swing={k: [round(v[0], 3), round(v[1], 3), *v[2:]] for k, v in swing.items()},
                swing_f={k: [round(v[0], 3), round(v[1], 3), *v[2:]] for k, v in swing_f.items()}, lg_late_f=rnd(lg_late_f), buf_pd_early_rk=int(early_f.loc['BUF', 'pass_def_rk']),
                ne_qb=(ne_maye[0], rnd(ne_maye[1]), ne_other[0], rnd(ne_other[1])), l4=(l4["n"], l4["games"], round(l4["last4"], 4), round(l4["season"], 4)),
                band5=(len(band5), round(float(band5.p.mean()), 3), round(float(band5.y.mean()), 3)), brier_win=round(brier_win, 4), qb=(maye_rk, allen_rk, n_qb, rnd(maye_e), rnd(maye_l)),
                win=(round(p_win, 3), round(float(pb), 1), round(float(pn), 1), round(miss_model, 2), round(miss_lg, 2), round(fav_right, 3), n_games),
                pass_calls=(round(p_bp, 3), round(p_np, 3), rnd(bo), rnd(nd), rnd(no), rnd(bd)),
                pg_bt=(bt["n"], round(bt["brier"], 4), round(bt["brier_base"], 4), len(band), round(float(band.p.mean()), 3), round(float(band.y.mean()), 3), round(base, 3)),
                bills_pos=(int(bpos.y.sum()), len(bpos)), ne_pos=ne_pos, buf_allowed=buf_allowed, ne_allowed_pos=(int(nneg.y.sum()), len(nneg)), wx=(min(temps), max(temps), max(winds), max(pops), gmax))
    print(json.dumps(vals, indent=1, default=str))
    if CHECK:
        assert json.loads(json.dumps(vals)) == PINS, "numbers moved; re-check before publishing"

    # ---- chart: the four pass units, Weeks 1-4 vs. Weeks 5-12
    rows = [("Bills pass offense", "BUF", "pass_off", BLUE, False), ("Patriots pass defense", "NE", "pass_def", NE_NAVY, True),
            ("Patriots pass offense", "NE", "pass_off", NE_NAVY, False), ("Bills pass defense", "BUF", "pass_def", BLUE, True)]
    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=200)
    for i, (lab, t, c, col, is_def) in enumerate(rows):
        y = len(rows) - 1 - i
        e, l = float(early_f.loc[t, c]), float(late_f.loc[t, c])
        ax.annotate("", xy=(l, y), xytext=(e, y), arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2, mutation_scale=16))
        ax.scatter([e], [y], s=70, color="white", edgecolor=col, lw=2, zorder=4)
        ax.scatter([l], [y], s=90, color=col, zorder=5)
        ax.text(e, y + 0.22, f"{e:+.2f}", ha="center", fontsize=9, color=MUTED)
        ax.text(l, y + 0.22, f"{l:+.2f}", ha="center", fontsize=9.5, color=col, fontweight="bold")
    ax.axvline(0, color=GRAY, lw=1, zorder=0)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows][::-1], fontsize=10.5)
    ax.set_ylim(-0.6, len(rows) - 0.3)
    ax.set_xlabel("Points gained per dropback (offense) or allowed per dropback (defense)")
    ax.grid(axis="x", color="#EEF0F3"); ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.subplots_adjust(left=0.22, right=0.97, bottom=0.14, top=0.8)
    nmin = min(min(v[3], v[4]) for v in swing_f.values()); nmax = max(max(v[3], v[4]) for v in swing_f.values())
    finish(fig, "Since the Patriots beat Buffalo, the Bills' pass defense has turned around",
           "Each arrow runs from Weeks 1-4 (open dot) to Weeks 5-12 (solid dot). Competitive snaps only. For defenses, lower is better.", "x")
    fig.texts[-1].set_text(f"Source: nflverse play-by-play, 2026 weeks 1-{THRU}. Snaps with win probability 10-90%. Dropbacks include sacks and scrambles; {nmin}-{nmax} per dot.")
    fig.savefig(OUT / PNG)
    plt.close(fig)

    sw, sf = swing, swing_f
    md = f"""# Bills at Patriots: Buffalo {p_win:.0%} in a rematch of its only loss

**New England is the only team to beat the Bills this season: 29-26 in Orchard Park in Week 4, on a 23-yard Drake Maye touchdown pass with 1:55 left.
Since then, Buffalo's pass defense has turned around, from {ordn(int(early_f.loc['BUF', 'pass_def_rk']))} in the NFL to {ordn(sf['BUF_pass_def'][2])} on competitive snaps. The big unknown is Maye: he was hurt
early in Week 10 and didn't play in Week 12, and while the Patriots' Week 13 roster lists him as active, we can't confirm he'll start. Our model gives the Bills
a {p_win:.0%} chance to win, and makes two more calls: the Bills' passing game helps more than it hurts ({p_bp:.0%}), and so does the Patriots' ({p_np:.0%}).**

*Bills ({b_rec[0]}-{b_rec[1]}) at Patriots ({n_rec[0]}-{n_rec[1]}), Sunday, Dec. 6, 4:25 p.m. ET. Numbers through Week {THRU}.*

![Since the Patriots beat Buffalo, the Bills' pass defense has turned around]({PNG})

## What changed since Week 4

We measure each play by how much it changed a team's expected points, based on down, distance and field position. Average it over a team's dropbacks (passes,
sacks and scrambles) and you get points gained per dropback. Above zero means the passing game added points. Here we count only competitive snaps, when
neither team's chance of winning was below 10%, so blowouts don't skew it. The league average on those snaps since Week 4 is {lg_late_f:+.2f}.

- **The Bills' pass defense:** {sf['BUF_pass_def'][0]:+.2f} allowed a dropback in Weeks 1-4 ({ordn(int(early_f.loc['BUF', 'pass_def_rk']))}), {sf['BUF_pass_def'][1]:+.2f} since ({ordn(sf['BUF_pass_def'][2])} in the NFL over Weeks 5-{THRU}).
  In the Week 4 loss, New England gained {w4_ne_pass:+.2f} a dropback on all {w4_ne_db} of its dropbacks.
- **The Patriots' passing game:** {sf['NE_pass_off'][0]:+.2f} in Weeks 1-4, {sf['NE_pass_off'][1]:+.2f} since ({ordn(sf['NE_pass_off'][2])}). With Maye at quarterback this season it has gained
  {ne_maye[1]:+.2f} a dropback ({ne_maye[0]} dropbacks); with anyone else, {ne_other[1]:+.2f} ({ne_other[0]}). Maye ranks {ordn(maye_rk)} of {n_qb} quarterbacks with 200+ dropbacks, one spot behind Josh Allen.
- **The Patriots' pass defense** went the other way: {sf['NE_pass_def'][0]:+.2f} allowed in Weeks 1-4, {sf['NE_pass_def'][1]:+.2f} since ({ordn(sf['NE_pass_def'][2])}).
- **The Bills' passing game** cooled: {sf['BUF_pass_off'][0]:+.2f} in Weeks 1-4, {sf['BUF_pass_off'][1]:+.2f} since ({ordn(sf['BUF_pass_off'][2])}), still above average.

Four games against seven is a small split, and gaps like these can show up by chance. So the calls below use full-season numbers, not recent form. We checked
that choice: on {l4['n']} calls from {l4['games']} games in 2025 and 2026, season-long numbers predicted better than each team's last four games did.

## Our calls

{ledger_status}

**1. Bills win, {p_win:.0%}.** Our scoring model projects points from each offense's points per drive and each defense's points allowed per drive,
blended with last season's, plus home field. It has Buffalo {pb:.1f}, New England {pn:.1f}. To turn that into a win chance, we replay how far real games have
landed from its projections. Tested on seasons it never saw (2024, 2025 and 2026 so far, from Week 2 on), it missed a team's score by {miss_model:.1f} points on average,
against {miss_lg:.1f} for guessing the league average, and the team it favored won {fav_right:.0%} of {n_games} games. It doesn't know who plays quarterback.

**2. The Bills' passing game helps more than it hurts, {p_bp:.0%}.** That means Buffalo's average points per dropback on Sunday, every snap counted, is above zero.
It has been in {vals['bills_pos'][0]} of the Bills' {vals['bills_pos'][1]} games, and New England's defense has allowed it in {vals['ne_allowed_pos'][0]} of {vals['ne_allowed_pos'][1]}.
The call weighs Buffalo's passing this season ({bo:+.2f} a dropback) against New England's pass defense ({nd:+.2f} allowed).

**3. The Patriots' passing game helps more than it hurts, {p_np:.0%}, whoever plays quarterback.** The same model, with New England's passing ({no:+.2f}) against
Buffalo's pass defense ({bd:+.2f} allowed). New England's passing has been above zero in {ne_pos[0]} of {ne_pos[1]} games, and Buffalo's defense has allowed that in
{buf_allowed[0]} of {buf_allowed[1]}. It's lower than the Bills' call for two reasons of about equal size: Buffalo passes better, and Buffalo defends the pass better.
The model works from New England's full season, mostly Maye's dropbacks; if he doesn't play, treat 59% as too high.

**How good is the passing model?** We built it on 2018-2024 games and tested it on {bt['n']} calls from {bt['n'] // 2} games in 2025 and 2026 that it never saw. Its calls scored
{bt['brier']:.3f} on our scorecard (0 is perfect), against {bt['brier_base']:.3f} for always guessing the training-years rate of {base:.0%}. When it said 60-70%, as for the
Bills' call, the passing game helped more than it hurt {band.y.mean():.0%} of the time ({len(band)} calls). When it said 50-60%, as for the Patriots' call, it happened
{band5.y.mean():.0%} of the time ({len(band5)} calls). It's a modest edge, and we're treating it that way.

## The rest of the matchup

| | Bills | Patriots | League average |
|---|---|---|---|
| Passing offense, points a dropback | {b.pass_off:+.2f} ({ordn(int(b.pass_off_rk))}) | {n.pass_off:+.2f} ({ordn(int(n.pass_off_rk))}) | {lg_pass:+.2f} |
| Pass defense, allowed a dropback | {b.pass_def:+.2f} ({ordn(int(b.pass_def_rk))}) | {n.pass_def:+.2f} ({ordn(int(n.pass_def_rk))}) | {lg_pass:+.2f} |
| Running game, points a designed run | {b.run_off:+.2f} ({ordn(int(b.run_off_rk))}) | {n.run_off:+.2f} ({ordn(int(n.run_off_rk))}) | {float(p[p.designed_run].epa.mean()):+.2f} |
| Run defense, allowed a designed run | {b.run_def:+.2f} ({ordn(int(b.run_def_rk))}) | {n.run_def:+.2f} ({ordn(int(n.run_def_rk))}) | {float(p[p.designed_run].epa.mean()):+.2f} |

Full season through Week {THRU}, every snap counted, ranks out of 32. QB scrambles count as dropbacks, not runs. Buffalo's running game ({ordn(int(b.run_off_rk))}) meets a
Patriots run defense that ranks {ordn(int(n.run_def_rk))}; New England's running game ({ordn(int(n.run_off_rk))}) has been below average.

## The weather

Friday morning's National Weather Service forecast for Foxborough during the game: {min(temps)}-{max(temps)} degrees, wind {max(winds)} mph or less with gusts up to {gmax} mph,
and a {max(pops)}% chance of rain at most. It shouldn't matter.

## For the stat-heads

- Units: EPA/play, 2026 weeks 1-{THRU}, regular season. Dropbacks = `pass == 1` (attempts, sacks, scrambles); designed runs = `rush == 1` and not a scramble.
  Spikes, kneels, two-point tries, no-plays out. Not opponent-adjusted. League EPA/play {lg:+.3f}, per dropback {lg_pass:+.3f}.
- Splits, WP 10-90% (dropbacks early / late): BUF pass def {sf['BUF_pass_def'][0]:+.3f} -> {sf['BUF_pass_def'][1]:+.3f} ({sf['BUF_pass_def'][3]}/{sf['BUF_pass_def'][4]});
  NE pass off {sf['NE_pass_off'][0]:+.3f} -> {sf['NE_pass_off'][1]:+.3f} ({sf['NE_pass_off'][3]}/{sf['NE_pass_off'][4]}); NE pass def {sf['NE_pass_def'][0]:+.3f} -> {sf['NE_pass_def'][1]:+.3f};
  BUF pass off {sf['BUF_pass_off'][0]:+.3f} -> {sf['BUF_pass_off'][1]:+.3f}. All snaps: BUF pass def {sw['BUF_pass_def'][0]:+.3f} -> {sw['BUF_pass_def'][1]:+.3f} ({ordn(sw['BUF_pass_def'][2])});
  NE pass off {sw['NE_pass_off'][0]:+.3f} -> {sw['NE_pass_off'][1]:+.3f}; NE pass def {sw['NE_pass_def'][0]:+.3f} -> {sw['NE_pass_def'][1]:+.3f}; BUF pass off {sw['BUF_pass_off'][0]:+.3f} -> {sw['BUF_pass_off'][1]:+.3f}.
  Not opponent-adjusted; New England's Weeks 1-4 opponents defended the pass better than its later ones, so part of its gain is schedule.
- Full season, WP 10-90%: BUF pass off {vals['filt'][0]:+.3f} ({vals['filt'][8]}), pass def {vals['filt'][1]:+.3f} ({vals['filt'][9]}), run off {vals['filt'][2]:+.3f} ({vals['filt'][10]}),
  run def {vals['filt'][3]:+.3f} ({vals['filt'][11]}); NE pass off {vals['filt'][4]:+.3f} ({vals['filt'][12]}), pass def {vals['filt'][5]:+.3f} ({vals['filt'][13]}),
  run off {vals['filt'][6]:+.3f} ({vals['filt'][14]}), run def {vals['filt'][7]:+.3f} ({vals['filt'][15]}).
- NE dropbacks by QB: Maye {ne_maye[0]} at {ne_maye[1]:+.3f}; others {ne_other[0]} at {ne_other[1]:+.3f}. Maye: 5 dropbacks in Week 10, inactive Week 12 (raw_rosters_weekly INA), ACT for Week 13.
- Win: points-win-v0.1, ratings through week {THRU} (clean_drives checked complete against raw_schedules), home = NE; projections {pb:.2f} / {pn:.2f};
  out-of-sample MAE {miss_model:.2f} vs {miss_lg:.2f}; Brier {brier_win:.4f} (50/50 = 0.25); ties scored as half.
- Pass calls: {pg.VERSION}, logistic on season-to-date offense EPA/dropback and defense EPA/dropback allowed (through the prior week), trained 2018-2024 from week 4;
  test {bt['n']} calls, Brier {bt['brier']:.4f} vs {bt['brier_base']:.4f} (base rate {base:.3f}). Buckets: 60-70% mean p {band.p.mean():.3f}, observed {band.y.mean():.3f} (n {len(band)});
  50-60% mean p {band5.p.mean():.3f}, observed {band5.y.mean():.3f} (n {len(band5)}). Last-4-games inputs instead: Brier {l4['last4']:.4f} vs {l4['season']:.4f} season-to-date ({l4['n']} calls, week 5 on).
- Weather: NWS gridpoint BOX/67,88, updated {fc['updateTime']}; saved in reports/weather/.
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Bills at Patriots, Sunday 4:25 p.m. ET",
        "big": [[f"{p_win:.0%}", "Buffalo's chance to beat the only team that has beaten it, per our model"],
                [ordn(sf['BUF_pass_def'][2]), "where the Bills' pass defense ranks since that Week 4 loss, competitive snaps only"]],
        "note": "Drake Maye was hurt in Week 10 and missed Week 12. His status shapes Sunday.",
    }, indent=1))
    print(md)


PBP26_FINGERPRINT = (30878, -282.0167)       # 2026 weeks 1-12, as loaded Dec. 4
PINS = {"rec": [[10, 1, 0], [6, 5, 0]], "w4": [0.278, 42], "lg": [0.009, 0.038], "b": [0.147, -0.031, 0.066, -0.028, 7, 9, 2, 18], "n": [0.093, 0.081, -0.056, -0.05, 10, 23, 19, 9], "filt": [0.159, -0.024, 0.038, -0.01, 0.112, 0.103, -0.069, -0.074, 6, 9, 9, 23, 10, 26, 19, 6], "swing": {"BUF_pass_off": [0.229, 0.1, 11, 136, 234], "NE_pass_def": [-0.038, 0.145, 29, 139, 254], "NE_pass_off": [-0.022, 0.164, 7, 148, 241], "BUF_pass_def": [0.149, -0.139, 2, 166, 277]}, "swing_f": {"BUF_pass_off": [0.218, 0.124, 9, 115, 191], "NE_pass_def": [-0.053, 0.211, 30, 115, 166], "NE_pass_off": [0.015, 0.194, 5, 128, 152], "BUF_pass_def": [0.067, -0.076, 3, 122, 215]}, "lg_late_f": 0.036, "buf_pd_early_rk": 17, "ne_qb": [323, 0.13, 66, -0.086], "l4": [578, 289, 0.2372, 0.2325], "band5": [267, 0.555, 0.528], "brier_win": 0.2232, "qb": [9, 8, 28, -0.019, 0.246], "win": [0.601, 26.3, 23.6, 7.48, 7.93, 0.637, 673], "pass_calls": [0.656, 0.586, 0.147, 0.081, 0.093, -0.031], "pg_bt": [710, 0.2324, 0.2447, 242, 0.646, 0.686, 0.569], "bills_pos": [9, 11], "ne_pos": [7, 11], "buf_allowed": [6, 11], "ne_allowed_pos": [9, 11], "wx": [42, 43, 5, 3, 9]}

if __name__ == "__main__":
    main()
