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
from src.metrics.nfl_playoffs import qb_adjust_test, qb_effect
from src.reports.wk11_postgame import finish, ordn

OUT = ROOT / "reports"
SLUG = "2026-wk13-ne-preview"
PNG = "bills-ne-wk13-preview.png"
FORECAST = OUT / "weather" / "2026-12-06-foxborough-nws-2026-12-04T0913Z.json"
INJURIES = OUT / "injuries" / "2026-wk13-buf-ne-thursday.json"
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
    # three stretches, competitive snaps: Weeks 1-4 (through the first meeting), 5-7, 8-12. The Week 8 break was picked after looking at the data.
    STRETCH = ((1, 4), (5, 7), (8, 12))
    st3 = {}
    for lab, df in (("f", pf), ("all", p)):
        for w in STRETCH:
            uu = units(df[df.week.between(*w)])
            st3[f"{lab}_{w[0]}"] = dict(bpd=float(uu.loc["BUF", "pass_def"]), bpd_rk=int(uu.loc["BUF", "pass_def_rk"]), bpd_n=int(uu.loc["BUF", "n_pass_def"]),
                                         npo=float(uu.loc["NE", "pass_off"]), npo_rk=int(uu.loc["NE", "pass_off_rk"]), npo_n=int(uu.loc["NE", "n_pass_off"]),
                                         lg=float(df[df.dropback & df.week.between(*w)].epa.mean()))
    assert 7 not in set(p[p.posteam == "BUF"].week) and 11 not in set(p[p.posteam == "NE"].week)      # byes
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
    p_win, pb, pn = win_call()                       # DeVito starting: backup-QB adjustment on
    p_win0, pb0, pn0 = win_call(ne_backup_qb=False)  # same model if Maye played
    p_noopp = win_call(opp_term=False)[0]             # stat-heads: without the opponent bump
    p_drop = win_call(drop_ne_off_weeks=(10, 12))[0]  # stat-heads: NE's DeVito games left out of its ratings
    assert round(p_noopp, 2) == 0.68 and round((p_win - p_drop) * 100) == 1, (p_noopp, p_drop)
    qe = qb_effect()
    qa = qb_adjust_test()
    assert qa["brier_backup_adj"] < qa["brier_backup"] and qa["brier_adj"] < qa["brier"]
    inj = json.loads(INJURIES.read_text())
    assert inj["latest_update"] == "2026-12-03" and not inj["game_statuses_posted"]
    ne_dnp = inj["NE"]["did_not_participate_wed_thu"]
    ne_lim = inj["NE"]["limited_thu"]
    bt_qb = pg.backup_term_test()
    assert bt_qb["with"] >= bt_qb["without"] - 0.0005 and bt_qb["with_backup_games"] >= bt_qb["without_backup_games"] - 0.0005   # no gain from the flag
    sn = query("""SELECT player, AVG(offense_pct) o, AVG(defense_pct) d, COUNT(DISTINCT week) g FROM raw_snap_counts
                   WHERE season = 2026 AND team = 'NE' AND game_type = 'REG' AND week <= 12 GROUP BY player""").set_index("player")
    snap = {nm: round(100 * float(max(sn.loc[nm, "o"], sn.loc[nm, "d"]))) for nm in ("Christian Elliss", "Christian Barmore", "Will Campbell", "Morgan Moses", "Jared Wilson")}
    p_bp, bo, nd, m, base, g = pg.call("BUF", "NE", thru=THRU)
    p_np, no, bd = pg.call("NE", "BUF", thru=THRU)[:3]
    bt = pg.backtest(g, m, base)
    p_np_maye = float(m.predict_proba([[ne_maye[1], bd]])[0, 1])
    p_np_backups = float(m.predict_proba([[ne_other[1], bd]])[0, 1])
    dv = nd_[(nd_.qb != MAYE) & (nd_.week == 12)]
    dv_start = (len(dv), float(dv.epa.mean()))
    l4 = pg.last4_test(thru=THRU)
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
    brier_5050 = float(((0.5 - gw.won) ** 2).mean())
    bpg = g[(g.season == 2026) & (g.posteam == "BUF")]
    dg = p[p.dropback].groupby(["game_id", "posteam", "defteam"]).epa.mean().reset_index()      # every game, weeks 1-12
    dg["y"] = (dg.epa > 0).astype(int)
    bpos, nneg = dg[dg.posteam == "BUF"], dg[dg.defteam == "NE"]
    ne_pos = (int(dg[dg.posteam == "NE"].y.sum()), int((dg.posteam == "NE").sum()))
    buf_allowed = (int(dg[dg.defteam == "BUF"].y.sum()), int((dg.defteam == "BUF").sum()))
    assert (len(bpos), len(nneg)) == (11, 11)

    led = pd.read_csv(ROOT / "ledger" / "predictions.csv")
    lp = led[(led.game_id == GAME) & led.metric.isin(["BUF_win", "BUF_pass_epa_pos"])]     # P0028 shares this game id
    if len(lp):
        lt = pd.Timestamp(lp.created_at_utc.min()).tz_convert("America/New_York")
        ledger_status = (f"Both were logged on the [Ledger](../ledger.html) {lt.strftime('%A')} at {lt.strftime('%-I:%M %p').replace('AM', 'a.m.').replace('PM', 'p.m.')} Eastern,"
                         " before kickoff. We'll grade them Monday, hit or miss.")
    else:
        ledger_status = ("These are version 1 numbers, not yet on the [Ledger](../ledger.html). We'll log the final calls Sunday morning, before kickoff; "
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
                ne_qb=(ne_maye[0], rnd(ne_maye[1]), ne_other[0], rnd(ne_other[1])), l4=(l4["n"], l4["games"], round(l4["last4"], 4), round(l4["season"], 4), l4["min_week"], l4["both_seasons"]),
                band5=(len(band5), round(float(band5.p.mean()), 3), round(float(band5.y.mean()), 3)),
                st3={k: {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in st3.items()},
                np_range=(round(p_np_maye, 3), round(p_np_backups, 3), dv_start[0], rnd(dv_start[1])), brier_5050=round(brier_5050, 4), brier_win=round(brier_win, 4), qb=(maye_rk, allen_rk, n_qb, rnd(maye_e), rnd(maye_l)),
                qa={k: (round(v, 4) if isinstance(v, float) else v) for k, v in qa.items()}, snap=snap, bt_qb={k: (round(v, 4) if isinstance(v, float) else v) for k, v in bt_qb.items()}, win0=(round(p_win0, 3), round(float(pb0), 1), round(float(pn0), 1)), qe=(round(qe['team'], 2), round(qe['team_se'], 2), round(qe['opp'], 2), qe['n_backup']),
                win=(round(p_win, 3), round(float(pb), 1), round(float(pn), 1), round(miss_model, 2), round(miss_lg, 2), round(fav_right, 3), n_games),
                pass_calls=(round(p_bp, 3), round(p_np, 3), rnd(bo), rnd(nd), rnd(no), rnd(bd)),
                pg_bt=(bt["n"], round(bt["brier"], 4), round(bt["brier_base"], 4), len(band), round(float(band.p.mean()), 3), round(float(band.y.mean()), 3), round(base, 3)),
                bills_pos=(int(bpos.y.sum()), len(bpos)), ne_pos=ne_pos, buf_allowed=buf_allowed, ne_allowed_pos=(int(nneg.y.sum()), len(nneg)), wx=(min(temps), max(temps), max(winds), max(pops), gmax))
    print(json.dumps(vals, indent=1, default=str))
    if CHECK:
        assert json.loads(json.dumps(vals)) == json.loads(json.dumps(PINS)), "numbers moved; re-check before publishing"

    # ---- chart: the two units that decide it, three stretches, competitive snaps
    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=200)
    xs = [0, 1, 2]
    labs = ["Weeks 1-4\n(through the first meeting)", "Weeks 5-7", "Weeks 8-12"]
    offs = {"bpd": [(0, 12), (14, -6), (14, 0)], "npo": [(0, -18), (0, 12), (14, -12)]}
    for key, rk, col, name in (("bpd", "bpd_rk", BLUE, "Bills pass defense (points allowed a dropback)"), ("npo", "npo_rk", NE_NAVY, "Patriots passing (points gained a dropback)")):
        ys = [st3[f"f_{w[0]}"][key] for w in STRETCH]
        ax.plot(xs, ys, color=col, lw=2.4, marker="o", ms=9, label=name, zorder=3)
        for k_, (x_, y_, w) in enumerate(zip(xs, ys, STRETCH)):
            ox, oy = offs[key][k_]
            ax.annotate(f"{(0.0 if abs(y_) < 0.005 else y_):+.2f} ({ordn(st3[f'f_{w[0]}'][rk])})", (x_, y_), xytext=(ox, oy), textcoords="offset points",
                        ha="left" if ox else "center", va="center", fontsize=9.5, color=col, fontweight="bold")
    lgs = [st3[f"f_{w[0]}"]["lg"] for w in STRETCH]
    ax.plot(xs, lgs, color=GRAY, lw=1.2, ls="--", label="League average", zorder=2)
    ax.axhline(0, color="#D5D8DE", lw=1, zorder=1)
    ax.set_xticks(xs, labs, fontsize=10)
    ax.set_xlim(-0.4, 2.55)
    ax.set_ylim(-0.42, 0.5)
    ax.set_ylabel("Points per dropback")
    ax.legend(loc="lower left", fontsize=9.5, frameon=False)
    ax.grid(axis="y", color="#EEF0F3"); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.subplots_adjust(left=0.1, right=0.97, bottom=0.16, top=0.8)
    nmin = min(min(st3[f"f_{w[0]}"]["bpd_n"], st3[f"f_{w[0]}"]["npo_n"]) for w in STRETCH)
    nmax = max(max(st3[f"f_{w[0]}"]["bpd_n"], st3[f"f_{w[0]}"]["npo_n"]) for w in STRETCH)
    finish(fig, "Bills' pass defense is the NFL's best since its bye; Patriots' passing has cooled",
           "Competitive snaps only. Lower is better for the Bills' defense; higher is better for the Patriots' passing. Ranks in parentheses.", "x")
    fig.texts[-1].set_text(f"Source: nflverse play-by-play, 2026 weeks 1-{THRU}. Snaps with win probability 10-90%. Dropbacks include sacks and scrambles; {nmin}-{nmax} per dot.")
    fig.savefig(OUT / PNG)
    plt.close(fig)

    sw, sf = swing, swing_f
    md = f"""# Bills at Patriots: Buffalo {p_win:.0%} with Drake Maye out

**Our model gives the Bills a {p_win:.0%} chance to win at New England on Sunday if Drake Maye doesn't play, up from {p_win0:.0%} with him.**
Maye has a fibula injury and hasn't practiced this week. The Patriots haven't announced his status; this version assumes he's out.
It's a rematch of Buffalo's only loss: 29-26 in Orchard Park in Week 4, on a 23-yard Maye touchdown pass with 1:55 left.

Maye's absence is worth about 10 percentage points of win chance to Buffalo. And he isn't the Patriots' only injury. Linebacker Christian Elliss,
who plays {snap['Christian Elliss']}% of their defensive snaps, and defensive tackle Christian Barmore ({snap['Christian Barmore']}%) missed both practices this week. Eight more players were limited Thursday,
including tackles Will Campbell ({snap['Will Campbell']}% of offensive snaps) and Morgan Moses ({snap['Morgan Moses']}%) and center Jared Wilson ({snap['Jared Wilson']}%). Our model doesn't count any of those, or the Bills' own injuries
(James Cook missed Thursday's practice with an illness).

What decides it: Buffalo's pass defense against a backup quarterback. Since Buffalo's Week 7 bye, its pass defense has been the best in the NFL, leaving out blowout snaps.

Our other call: the Bills' passing game helps more than it hurts ({p_bp:.0%}).

*Bills ({b_rec[0]}-{b_rec[1]}) at Patriots ({n_rec[0]}-{n_rec[1]}), Sunday, Dec. 6, 4:25 p.m. ET. Numbers through Week {THRU}.*

> **Version 1, Friday morning.** This is our first prediction, built on the injury report through Thursday. The Patriots' final injury report with game statuses
> comes out Friday afternoon. We'll log our calls on the Ledger Sunday morning, before kickoff, and post any changes then as a separate, dated update. This version stays as it is.

## What decides Sunday: Buffalo's pass defense vs. New England's passing

![Bills' pass defense is the NFL's best since its bye; Patriots' passing has cooled]({PNG})

We measure each play by how much it changed a team's expected points, based on down, distance and field position. Average it over a team's dropbacks (passes,
sacks and scrambles) and you get points per dropback. Above zero means the passing game added points. Here we count only competitive snaps, when
neither team's chance of winning was below 10%, so blowouts don't skew it.

- **The Bills' pass defense** was {ordn(st3['f_1']['bpd_rk'])} in the NFL in Weeks 1-4 ({st3['f_1']['bpd']:+.2f} allowed a dropback). It fell to {ordn(st3['f_5']['bpd_rk'])} in the two games right after the loss to New England
  ({st3['f_5']['bpd']:+.2f}). Since the Week 7 bye it has been {ordn(st3['f_8']['bpd_rk'])} in the league ({st3['f_8']['bpd']:+.2f}, on {st3['f_8']['bpd_n']} dropbacks).
- **The Patriots' passing game** was {ordn(st3['f_1']['npo_rk'])} in Weeks 1-4 ({st3['f_1']['npo']:+.2f} a dropback), jumped to {ordn(st3['f_5']['npo_rk'])} in the NFL in Weeks 5-7 ({st3['f_5']['npo']:+.2f}),
  then fell to {ordn(st3['f_8']['npo_rk'])} in Weeks 8-12 ({('about zero' if abs(st3['f_8']['npo']) < 0.005 else format(st3['f_8']['npo'], '+.2f'))}). In the Week 4 win over Buffalo it gained {w4_ne_pass:+.2f} a dropback, every snap counted.
- **Without Maye:** Counting every snap, New England's passing has gained {ne_maye[1]:+.2f} a dropback with Maye this season ({ne_maye[0]} dropbacks) and {ne_other[1]:+.2f} without him
  ({ne_other[0]} dropbacks, too few to judge on their own; in backup Tommy DeVito's only start, in Week 12, it gained {dv_start[1]:+.2f} a dropback). That's why we lean on the history of backup quarterbacks below,
  not on those 66 dropbacks.

We picked the Week 8 break after looking at the numbers, and stretches of two to five games (small samples: {nmin} to {nmax} dropbacks) swing a lot by chance. So the calls below don't use them:
they use full-season numbers. We checked that choice: on {l4['n']} calls from {l4['games']} games in 2025 and 2026 (from Week {l4['min_week']} on), season-long numbers predicted
a little better than each team's last four games did, in both seasons.

## Our calls

{ledger_status}

**1. Bills win, {p_win:.0%}.** Our scoring model projects points from each offense's points per drive and each defense's points allowed per drive,
blended with last season's, plus home field. With Maye, it has Buffalo {pb0:.1f}, New England {pn0:.1f}, and the Bills at {p_win0:.0%}.

Then we account for the quarterback. In games from 2019 through 2025 (from Week 3 on), we checked whether a team started someone other than its main quarterback that season:
{qe['n_backup']} games. Compared with the model's projections, those teams scored {abs(qe['team']):.1f} points fewer than teams starting their main quarterback (give or take {qe['team_se']:.1f}),
and their opponents scored {qe['opp']:.1f} more. Applied to Sunday, that's Buffalo {pb:.1f}, New England {pn:.1f}. To turn that into a win chance, we look at how far real scores
have landed from the model's projections in past games. That gives the {p_win:.0%}.

**How we checked it:** we measured the backup-quarterback effect on 2019-2023 games only, then tried it on 2024-2026 games it hadn't seen. In the {qa['n_backup']} of those games
with a backup starting, win chances were more accurate with it than without. The scoring model itself, tested on seasons it never saw (2024, 2025 and 2026 so far,
from Week 2 on), missed a team's score by {miss_model:.1f} points on average,
against {miss_lg:.1f} for guessing the league average, and the team it favored won {fav_right:.0%} of {n_games} games.

**2. The Bills' passing game helps more than it hurts, {p_bp:.0%}.** That means Buffalo's average points per dropback on Sunday, counting every snap, blowout or not, is above zero.
It has been in {vals['bills_pos'][0]} of the Bills' {vals['bills_pos'][1]} games, and New England's defense has allowed it in {vals['ne_allowed_pos'][0]} of {vals['ne_allowed_pos'][1]}.
The call weighs Buffalo's passing this season ({bo:+.2f} a dropback) against New England's pass defense ({nd:+.2f} allowed). It doesn't count the Patriots' defensive injuries.

**Why no call on the Patriots' passing?** We tested telling the passing model when a backup quarterback was starting. On {bt_qb['n']} calls from 2025 it predicted no better than leaving
that out, including the {bt_qb['n_backup']} calls where a backup started. We won't log a number we can't stand behind.

**How good is the passing model?** We built it on 2018-2024 games and tested it on {bt['n']} calls from {bt['n'] // 2} games in 2025 and 2026 that it never saw. Its calls were
more accurate than always guessing {base:.0%}, the rate from the years it was built on. When it said 60-70%, as for the
Bills' call, the passing game helped more than it hurt {band.y.mean():.0%} of the time ({len(band)} calls). It's a modest edge, and we're treating it that way.

## Who's hurt

From the official injury report through Thursday (game statuses come out Friday):

- **Patriots, missed Wednesday and Thursday practice:** {", ".join(f"{x[0]} {x[1]} ({x[2].lower()})" for x in ne_dnp)}.
- **Patriots, limited Thursday:** {", ".join(f"{x[0]} {x[1]} ({x[2].lower()})" for x in ne_lim)}.
- **Bills:** {", ".join(f"{x[0]} {x[1]} ({x[2].lower()})" for x in inj["BUF"]["did_not_participate_thu"])} missed Thursday; {", ".join(f"{x[0]} {x[1]} ({x[2].lower()})" for x in inj["BUF"]["limited"])} were limited.

Our win call accounts only for the quarterback. We don't yet have a tested way to put a number on other injuries, so the rest of this list isn't in it.

## The rest of the matchup

| | Bills | Patriots | League average |
|---|---|---|---|
| Passing offense, points a dropback | {b.pass_off:+.2f} ({ordn(int(b.pass_off_rk))}) | {n.pass_off:+.2f} ({ordn(int(n.pass_off_rk))}) | {lg_pass:+.2f} |
| Pass defense, allowed a dropback | {b.pass_def:+.2f} ({ordn(int(b.pass_def_rk))}) | {n.pass_def:+.2f} ({ordn(int(n.pass_def_rk))}) | {lg_pass:+.2f} |
| Running game, points a designed run | {b.run_off:+.2f} ({ordn(int(b.run_off_rk))}) | {n.run_off:+.2f} ({ordn(int(n.run_off_rk))}) | {float(p[p.designed_run].epa.mean()):+.2f} |
| Run defense, allowed a designed run | {b.run_def:+.2f} ({ordn(int(b.run_def_rk))}) | {n.run_def:+.2f} ({ordn(int(n.run_def_rk))}) | {float(p[p.designed_run].epa.mean()):+.2f} |

Full season through Week {THRU}, every snap counted, ranks out of 32. QB scrambles count as dropbacks, not runs. Buffalo's running game ({ordn(int(b.run_off_rk))}) meets a
Patriots run defense that ranks {ordn(int(n.run_def_rk))}. New England's running game ({ordn(int(n.run_off_rk))}) has been below average.

## The weather

Friday morning's National Weather Service forecast for Foxborough during the game: {min(temps)}-{max(temps)} degrees, wind {max(winds)} mph or less with gusts up to {gmax} mph,
and a {max(pops)}% chance of rain at most. It shouldn't matter.

## For the stat-heads

- Units: EPA/play, 2026 weeks 1-{THRU}, regular season. Dropbacks = `pass == 1` (attempts, sacks, scrambles); designed runs = `rush == 1` and not a scramble.
  Spikes, kneels, two-point tries, no-plays out. Not opponent-adjusted. League EPA/play {lg:+.3f}, per dropback {lg_pass:+.3f}.
- Full season, WP 10-90%: BUF pass off {vals['filt'][0]:+.3f} ({vals['filt'][8]}), pass def {vals['filt'][1]:+.3f} ({vals['filt'][9]}), run off {vals['filt'][2]:+.3f} ({vals['filt'][10]}),
  run def {vals['filt'][3]:+.3f} ({vals['filt'][11]}); NE pass off {vals['filt'][4]:+.3f} ({vals['filt'][12]}), pass def {vals['filt'][5]:+.3f} ({vals['filt'][13]}),
  run off {vals['filt'][6]:+.3f} ({vals['filt'][14]}), run def {vals['filt'][7]:+.3f} ({vals['filt'][15]}).
- Injuries: patriots.com Week 13 report through Thursday, Dec. 3, saved in reports/injuries/. Not modeled beyond the QB. Snap shares: raw_snap_counts, 2026 weeks 1-12, average per game played.
- Backup-QB term in the pass model (2025 test, {bt_qb['n']} calls): Brier {bt_qb['with']:.4f} with vs {bt_qb['without']:.4f} without; backup starts ({bt_qb['n_backup']}) {bt_qb['with_backup_games']:.4f} vs {bt_qb['without_backup_games']:.4f}.
- NE dropbacks by QB: Maye {ne_maye[0]} at {ne_maye[1]:+.3f}; others {ne_other[0]} at {ne_other[1]:+.3f}. Maye: 5 dropbacks in Week 10, inactive Week 12 (raw_rosters_weekly INA); Week 13 shows ACT, which before game day only means not on injured reserve.
- Win: points-win-v0.1, ratings through week {THRU} (clean_drives checked complete against raw_schedules), home = NE; projections with Maye {pb0:.2f} / {pn0:.2f};
  backup-QB adjustment (src/metrics/nfl_playoffs.qb_effect, 2019-2025, week 3 on): team {qe['team']:+.2f} (SE {qe['team_se']:.2f}), opponent {qe['opp']:+.2f} (SE {qe['opp_se']:.2f}), {qe['n_backup']} backup starts;
  adjusted {pb:.2f} / {pn:.2f}. Out of sample (fit 2019-23: team {qa['eff_team']:+.2f}, opponent {qa['eff_opp']:+.2f}; applied to 2024-26): Brier {qa['brier']:.4f} -> {qa['brier_adj']:.4f}
  on {qa['n']} games, {qa['brier_backup']:.4f} -> {qa['brier_backup_adj']:.4f} on {qa['n_backup']} with a backup starting. The opponent term is the less stable half; without it the call is about 68%.
  NE's ratings already include DeVito's Week 10 relief and Week 12 start; dropping those games moves the call by about 1 point.
  out-of-sample MAE {miss_model:.2f} vs {miss_lg:.2f}; Brier {brier_win:.4f} (50/50 = {brier_5050:.4f}); ties scored as half.
- Pass calls: {pg.VERSION}, logistic on season-to-date offense EPA/dropback and defense EPA/dropback allowed (through the prior week), trained 2018-2024 from week 4;
  test {bt['n']} calls, Brier {bt['brier']:.4f} vs {bt['brier_base']:.4f} (base rate {base:.3f}). Buckets: 60-70% mean p {band.p.mean():.3f}, observed {band.y.mean():.3f} (n {len(band)});
  50-60% mean p {band5.p.mean():.3f}, observed {band5.y.mean():.3f} (n {len(band5)}). Last-4-games inputs instead: Brier {l4['last4']:.4f} vs {l4['season']:.4f} season-to-date ({l4['n']} calls, week {l4['min_week']} on; better in both 2025 and 2026).
- Stretches (WP 10-90%): BUF pass def {st3['f_1']['bpd']:+.3f}/{st3['f_5']['bpd']:+.3f}/{st3['f_8']['bpd']:+.3f} (n {st3['f_1']['bpd_n']}/{st3['f_5']['bpd_n']}/{st3['f_8']['bpd_n']});
  NE pass off {st3['f_1']['npo']:+.3f}/{st3['f_5']['npo']:+.3f}/{st3['f_8']['npo']:+.3f} (n {st3['f_1']['npo_n']}/{st3['f_5']['npo_n']}/{st3['f_8']['npo_n']}). All snaps:
  BUF {st3['all_1']['bpd']:+.3f}/{st3['all_5']['bpd']:+.3f}/{st3['all_8']['bpd']:+.3f} (ranks {st3['all_1']['bpd_rk']}/{st3['all_5']['bpd_rk']}/{st3['all_8']['bpd_rk']}); NE {st3['all_1']['npo']:+.3f}/{st3['all_5']['npo']:+.3f}/{st3['all_8']['npo']:+.3f}
  (ranks {st3['all_1']['npo_rk']}/{st3['all_5']['npo_rk']}/{st3['all_8']['npo_rk']}). Break points chosen after looking. Not opponent-adjusted.
- Weather: NWS gridpoint BOX/67,88, updated {fc['updateTime']}; saved in reports/weather/.
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Bills at Patriots, Sunday 4:25 p.m. ET (version 1)",
        "big": [[f"{p_win:.0%}", "Buffalo's chance to win at New England with Drake Maye out, per our model"],
                [ordn(st3['f_8']['bpd_rk']), "where the Bills' pass defense ranks since its Week 7 bye, blowout snaps left out"]],
        "note": f"Version 1 (Friday). With Maye, the same model would say {p_win0:.0%}. Other injuries aren't counted.",
    }, indent=1))
    print(md)


PBP26_FINGERPRINT = (30878, -282.0167)       # 2026 weeks 1-12, as loaded Dec. 4
PINS = {"rec": [[10, 1, 0], [6, 5, 0]], "w4": [0.278, 42], "lg": [0.009, 0.038], "b": [0.147, -0.031, 0.066, -0.028, 7, 9, 2, 18], "n": [0.093, 0.081, -0.056, -0.05, 10, 23, 19, 9], "filt": [0.159, -0.024, 0.038, -0.01, 0.112, 0.103, -0.069, -0.074, 6, 9, 9, 23, 10, 26, 19, 6], "swing": {"BUF_pass_off": [0.229, 0.1, 11, 136, 234], "NE_pass_def": [-0.038, 0.145, 29, 139, 254], "NE_pass_off": [-0.022, 0.164, 7, 148, 241], "BUF_pass_def": [0.149, -0.139, 2, 166, 277]}, "swing_f": {"BUF_pass_off": [0.218, 0.124, 9, 115, 191], "NE_pass_def": [-0.053, 0.211, 30, 115, 166], "NE_pass_off": [0.015, 0.194, 5, 128, 152], "BUF_pass_def": [0.067, -0.076, 3, 122, 215]}, "lg_late_f": 0.036, "buf_pd_early_rk": 17, "ne_qb": [323, 0.13, 66, -0.086], "l4": [576, 288, 0.2374, 0.2325, 6, True], "band5": [267, 0.555, 0.528], "st3": {"f_1": {"bpd": 0.067, "bpd_rk": 17, "bpd_n": 122, "npo": 0.015, "npo_rk": 20, "npo_n": 128, "lg": 0.061}, "f_5": {"bpd": 0.239, "bpd_rk": 30, "bpd_n": 94, "npo": 0.418, "npo_rk": 1, "npo_n": 71, "lg": 0.054}, "f_8": {"bpd": -0.321, "bpd_rk": 1, "bpd_n": 121, "npo": -0.002, "npo_rk": 19, "npo_n": 81, "lg": 0.023}, "all_1": {"bpd": 0.149, "bpd_rk": 26, "bpd_n": 166, "npo": -0.022, "npo_rk": 22, "npo_n": 148, "lg": 0.062}, "all_5": {"bpd": 0.269, "bpd_rk": 31, "bpd_n": 96, "npo": 0.405, "npo_rk": 1, "npo_n": 108, "lg": 0.047}, "all_8": {"bpd": -0.355, "bpd_rk": 1, "bpd_n": 181, "npo": -0.032, "npo_rk": 21, "npo_n": 133, "lg": 0.011}}, "np_range": [0.611, 0.455, 25, 0.226], "brier_5050": 0.2493, "brier_win": 0.2232, "qb": [9, 8, 28, -0.019, 0.246], "qa": {"eff_team": -2.5235, "eff_opp": 0.1028, "n": 675, "n_backup": 233, "brier": 0.2232, "brier_adj": 0.2199, "brier_backup": 0.2302, "brier_backup_adj": 0.2206}, "snap": {"Christian Elliss": 95, "Christian Barmore": 45, "Will Campbell": 91, "Morgan Moses": 84, "Jared Wilson": 97}, "bt_qb": {"without": 0.2334, "without_backup_games": 0.2471, "with": 0.2334, "with_backup_games": 0.2477, "n": 448, "n_backup": 105}, "win0": [0.601, 26.3, 23.6], "qe": [-2.45, 0.42, 0.85, 648], "win": [0.7, 27.2, 21.2, 7.48, 7.93, 0.637, 673], "pass_calls": [0.656, 0.586, 0.147, 0.081, 0.093, -0.031], "pg_bt": [710, 0.2324, 0.2447, 242, 0.646, 0.686, 0.569], "bills_pos": [9, 11], "ne_pos": [7, 11], "buf_allowed": [6, 11], "ne_allowed_pos": [9, 11], "wx": [42, 43, 5, 3, 9]}

if __name__ == "__main__":
    main()
