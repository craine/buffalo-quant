"""Josh Allen's "midseason slump": is it real, and what usually happens next? (Nov. 29, 2026, after Week 12.)

Unit: Allen's pass plays (dropbacks: passes, sacks and scrambles), and how much each raised Buffalo's expected points (nflverse epa).
A game counts when a quarterback had 15+ dropbacks. Regular season, 2018 on. Windows match where 2026 stands (11 games):
his first 6 games, games 7-11, and games 12 on.

Writes reports/2026-11-29-allen-midseason.md, allen-midseason-nov29-cooloff.png and a hero JSON.
"""
import json
from math import erf, sqrt

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.db import ROOT, query
from src.reports.defense_baseline import BLUE, INK, MUTED, RED
from src.reports.wk11_postgame import finish

OUT = ROOT / "reports"
SLUG = "2026-11-29-allen-midseason"
PNG = "allen-midseason-nov29-cooloff.png"
WK = 12
PBP26_FINGERPRINT = (28843, -180.1391)
HOT = 0.20   # a "hot start": first 6 games at +0.20 or better per pass play


def gsis(pfr):
    g = query(f"SELECT DISTINCT gsis_id FROM raw_rosters_weekly WHERE pfr_id = '{pfr}'").gsis_id
    assert len(g) == 1
    return g.iloc[0]


def rate(x):
    return x.eps.sum() / x.n.sum()


def windows(x):
    f, m, r = x[x.gn <= 6], x[(x.gn >= 7) & (x.gn <= 11)], x[x.gn >= 12]
    return pd.Series({"first": rate(f), "mid": rate(m), "rest": rate(r) if len(r) else np.nan, "games": int(x.gn.max()),
                      "mid_n": int(m.n.sum()), "first_int": f.ints.sum() / f.n.sum(), "mid_int": m.ints.sum() / m.n.sum(),
                      "first_ints": int(f.ints.sum()), "mid_ints": int(m.ints.sum()), "first_db": int(f.n.sum())})


def main():
    fp = query(f"SELECT COUNT(*) n, ROUND(SUM(epa), 4) s FROM raw_pbp WHERE season = 2026 AND season_type = 'REG' AND week <= {WK} AND epa IS NOT NULL").iloc[0]
    assert (int(fp.n), float(fp.s)) == PBP26_FINGERPRINT, f"2026 play-by-play changed: {tuple(fp)}"
    allen = gsis("AlleJo02")
    d = query(f"""SELECT season, week, game_id, defteam, COALESCE(passer_player_id, rusher_player_id) qb, epa, interception, temp, roof
                  FROM raw_pbp WHERE season_type = 'REG' AND epa IS NOT NULL AND (pass = 1 OR qb_scramble = 1)
                  AND COALESCE(two_point_attempt, 0) != 1 AND COALESCE(play_type, '') != 'no_play'
                  AND COALESCE(passer_player_id, rusher_player_id) IS NOT NULL AND (season <= 2025 OR (season = 2026 AND week <= {WK}))""")
    g = (d.groupby(["season", "qb", "game_id", "week", "defteam"])
         .agg(n=("epa", "size"), eps=("epa", "sum"), ints=("interception", "sum"), temp=("temp", "first"), roof=("roof", "first")).reset_index())
    g = g[g.n >= 15].sort_values(["season", "qb", "week"])
    g["gn"] = g.groupby(["season", "qb"]).cumcount() + 1

    # every quarterback season 2018-2025 with at least 12 such games (so games 7-11 are complete)
    past = g[g.season <= 2025]
    q = past.groupby(["season", "qb"]).apply(windows).reset_index()
    q = q[q.games >= 12]
    share_drop = float((q["first"] > q.mid).mean())
    hot = q[q["first"] >= HOT]
    hot_drop, hot_mean = float((hot["first"] > hot.mid).mean()), float((hot["first"] - hot.mid).mean())
    b, a = np.polyfit(q["first"], q.mid, 1)          # what games 7-11 usually look like, given the first 6
    q["expect"] = a + b * q["first"]
    q["short"] = q.mid - q["expect"]

    al = q[(q.qb == allen) & (q.season >= 2020)].set_index("season")
    al_drops = int((al["first"] > al.mid).sum())
    al_vs_expect = float((al.mid - al.expect).mean())
    a26 = g[(g.qb == allen) & (g.season == 2026)]
    w26 = windows(a26)
    exp26 = a + b * w26["first"]
    short26 = w26.mid - exp26
    worse_than = float((q.short > short26).mean())     # share of seasons whose games 7-11 came in closer to expectation

    # what came next: seasons with 15+ games, the rest of the season (games 12 on) from the first 6 and games 7-11
    q15 = q[q.games >= 15].copy()
    X = np.c_[np.ones(len(q15)), q15["first"], q15.mid]
    coef, *_ = np.linalg.lstsq(X, q15["rest"], rcond=None)
    sd = float((q15["rest"] - X @ coef).std())
    fc = float(coef[0] + coef[1] * w26["first"] + coef[2] * w26.mid)
    p_up = 0.5 * (1 + erf((fc - w26.mid) / sd / sqrt(2)))
    sim = q15[q15.short <= short26 + 0.05]
    sim_up = float((sim["rest"] > sim.mid).mean())
    resid = (q15["rest"] - X @ coef).to_numpy()                   # second way: the model's actual past misses, not a bell curve
    p_emp = float((fc + resid > w26.mid).mean())
    dip_all = q[q.short <= short26 + 0.05]                        # dips like his, including seasons that ended early
    dip_early = dip_all[dip_all.games < 15]
    league_avg = rate(g[g.season <= 2025])                       # every qualifying game, 2018-2025
    typical_mid = float(q.mid.mean())                            # a typical starter's games 7-11
    # a real 2026 play, for the explainer: Allen's biggest single-play loss in games 7-11
    mid_games = a26[(a26.gn >= 7) & (a26.gn <= 11)].game_id.tolist()
    ex = query(f"""SELECT week, defteam, qtr, down, ydstogo, epa, interception, sack FROM raw_pbp
                    WHERE season = 2026 AND game_id IN ({','.join(repr(x) for x in mid_games)}) AND epa IS NOT NULL
                    AND COALESCE(passer_player_id, rusher_player_id) = '{allen}' AND (pass = 1 OR qb_scramble = 1)
                    AND COALESCE(two_point_attempt, 0) != 1 AND COALESCE(play_type, '') != 'no_play'
                    AND interception = 1 ORDER BY epa LIMIT 1""").iloc[0]

    # other explanations, Allen 2020-2025: opponents, cold, interceptions
    dd = d.groupby(["season", "defteam", "game_id"]).agg(n=("epa", "size"), eps=("epa", "sum")).reset_index()
    tot = dd.groupby(["season", "defteam"])[["n", "eps"]].transform("sum")
    dd["opp"] = (tot.eps - dd.eps) / (tot.n - dd.n)  # what that defense allowed per pass play in its other games
    ag = g[(g.qb == allen) & g.season.between(2020, 2025)].merge(dd[["game_id", "defteam", "opp"]], on=["game_id", "defteam"])
    ag["win"] = np.select([ag.gn <= 6, ag.gn <= 11], ["first", "mid"], "rest")
    opp = ag.groupby("win").opp.mean()
    known = ag[ag.temp.notna()]
    indoor = ag.roof.isin(["dome", "closed"])
    ag["cold"] = (~indoor) & (ag.temp < 40)
    cold = ag.groupby("win").apply(lambda x: (int(x.cold.sum()), len(x)))
    n_indoor = ag[indoor].groupby("win").size()
    n_notemp = ag[(~indoor) & ag.temp.isna()].groupby("win").size()
    ints = ag.groupby("win").apply(lambda x: x.ints.sum() / x.n.sum())
    by_win = ag.groupby("win").apply(rate)

    # pins: the published numbers; a change in the data stops the build rather than changing the story silently
    assert (len(q), round(share_drop, 3), len(hot), round(hot_drop, 3), round(hot_mean, 2)) == (196, 0.505, 48, 0.854, 0.13)
    assert (al_drops, len(al), round(al_vs_expect, 3)) == (6, 6, -0.012)
    assert (round(w26["first"], 3), round(w26.mid, 3), int(w26.mid_n), round(exp26, 3), round(worse_than, 3)) == (0.275, -0.021, 169, 0.155, 0.913)
    assert (len(q15), round(fc, 3), round(p_up, 3), len(sim), round(sim_up, 3)) == (139, 0.136, 0.862, 27, 0.852)
    assert (round(p_emp, 3), len(dip_all), len(dip_early)) == (0.856, 38, 11) and f"{p_emp:.0%}" == f"{p_up:.0%}"
    assert (round(league_avg, 3), round(typical_mid, 3)) == (0.044, 0.076)
    assert abs(opp["mid"] - opp["first"]) < 0.02 and by_win["rest"] > by_win["mid"]     # midseason opponents about the same
    assert (cold["mid"], cold["rest"], int(n_indoor["mid"]), int(n_notemp["mid"])) == ((2, 30), (20, 32), 6, 1)
    assert (round(ints["first"], 3), round(ints["mid"], 3)) == (0.015, 0.029)
    assert (w26.first_ints, w26.first_db, w26.mid_ints, int(w26.mid_n)) == (4, 200, 7, 169)
    assert (int(ex.week), ex.defteam, int(ex.qtr), int(ex.down), int(ex.ydstogo), round(float(ex.epa), 1)) == (8, "BAL", 1, 1, 10, -4.4)

    # ---- chart: every quarterback season, first 6 games vs. games 7-11
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200)
    ax.scatter(q["first"], q.mid, s=14, color="#B8BEC8", alpha=0.7, lw=0, zorder=1)
    xs = np.linspace(-0.35, 0.55, 50)
    ax.plot(xs, xs, color="#D5D8DE", lw=1, ls="--", zorder=0)
    ax.text(0.44, 0.465, "Same as the first 6", color=MUTED, fontsize=8.5, ha="right")
    ax.plot(xs, a + b * xs, color=INK, lw=1.8, zorder=2)
    ax.text(0.53, a + b * 0.53 - 0.09, "What usually happens,\ngiven the first 6", color=INK, fontsize=9, ha="right", va="top")
    ax.scatter(al["first"], al.mid, s=60, color=BLUE, edgecolor="white", lw=1.2, zorder=4)
    for yr, r in al.iterrows():
        ax.annotate(str(yr), (r["first"], r.mid), xytext=(6, 7) if yr != 2020 else (8, -4), textcoords="offset points", fontsize=9, color=BLUE, fontweight="bold")
    ax.scatter([w26["first"]], [w26.mid], s=110, color=RED, edgecolor="white", lw=1.5, zorder=5)
    ax.annotate("2026 so far", (w26["first"], w26.mid), xytext=(10, -4), textcoords="offset points", fontsize=10, color=RED, fontweight="bold")
    ax.axhline(0, color="#EEF0F3", lw=1, zorder=0)
    ax.set_xlim(-0.35, 0.55); ax.set_ylim(-0.4, 0.5)
    ax.set_xlabel("First 6 games: points added per pass play")
    ax.set_ylabel("Games 7-11: points added per pass play")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    finish(fig, "Most hot starts cool off, and Allen's past dips were normal. 2026's is far bigger.",
           f"Every NFL quarterback season, 2018-2025 (gray), Josh Allen 2020-2025 (blue) and Allen in 2026 (red).", 
           f"{len(q)} quarterback seasons with 12+ games of 15+ dropbacks. Through Week {WK} of 2026.")
    fig.texts[-1].set_text(f"Source: nflverse play-by-play. Regular season, 2018 through Week {WK} of 2026.\n"
                           f"{len(q)} quarterback seasons with 12+ games of 15+ pass plays. Points added = expected points added per dropback, sacks and scrambles included, two-point tries excluded.")
    fig.savefig(OUT / PNG)
    plt.close(fig)

    pct = lambda v: f"{v:+.2f}"
    md = f"""# Josh Allen's "midseason slump" is mostly a hot start cooling off. This year's is different

**Fans are right that Josh Allen tends to cool off in the middle of the season: since 2020 he has been better in his first 6 games than in
games 7-11 in all {al_drops} seasons. But more than 4 in 5 quarterbacks who start that hot cool off, and on average Allen's dips have landed right where
his starts predicted. This year is different. His drop is bigger than {worse_than:.0%} of quarterback seasons, and seasons like it usually
bounce back: our forecast gives him about {p_up:.0%} to be better over the rest of the year than in his last five games.**

![Most hot starts cool off, and Allen's past dips were normal. 2026's is far bigger.]({PNG})

## What we measured

Every pass play changes how many points a drive is likely to produce. A completion on 3rd-and-8 raises it; a sack or an interception lowers it.
Add that up over a quarterback's pass plays (throws, sacks and scrambles) and divide by the number of plays, and you get **points added per pass play**.
About +0.20 is excellent. Zero means his pass plays broke even; a typical starter is around {typical_mid:+.2f} in games 7-11.
One real example: his interception on first-and-10 in the first quarter against Baltimore in Week {int(ex.week)} cost Buffalo
{abs(ex.epa):.1f} expected points.

We split each season where 2026 stands now: a quarterback's first 6 games, games 7-11, and the rest. A game counts when he had 15 or more pass plays.

## The pattern is real, but it isn't Allen

From 2020 to 2025, Allen's first 6 games averaged between {al['first'].min():+.2f} and {al['first'].max():+.2f} points per pass play. Games 7-11 came in lower in all {al_drops} seasons
(in 2021 only barely).

Now look at everyone else. Across {len(q)} quarterback seasons since 2018, games 7-11 were worse than the first 6 only about half the time ({share_drop:.0%}),
a coin flip. But among the {len(hot)} seasons that started like Allen's, at {pct(HOT)} or better, {hot_drop:.0%} dropped, by about {hot_mean:.2f} on average.
Hot starts are partly luck (a tipped pass that falls incomplete instead of intercepted), and luck doesn't last.

The chart shows how much. Given a quarterback's first 6 games, the line is where games 7-11 usually land. Allen's six seasons sit on or near it:
on average his games 7-11 came in {abs(al_vs_expect):.2f} {'below' if al_vs_expect < 0 else 'above'} what his start predicted. Essentially no gap.

## What it isn't

- **Tougher opponents.** The defenses Allen faced in games 7-11 had allowed {opp['mid']:+.2f} points per pass play in their other games, versus
  {opp['first']:+.2f} for his first 6 opponents. About the same. Midseason wasn't a tougher stretch.
- **Buffalo weather.** Only {cold['mid'][0]} of his {cold['mid'][1]} games 7-11 were outdoors under 40 degrees ({int(n_indoor['mid'])} were indoors, and
  {int(n_notemp['mid'])} has no temperature on record). The cold comes later: {cold['rest'][0]} of his {cold['rest'][1]} games 12 on, and he has been better in games 12 on ({by_win['rest']:+.2f} per pass play) than in games 7-11 ({by_win['mid']:+.2f}).

## What does change: interceptions

From 2020 to 2025, {ints['first']:.1%} of Allen's pass plays in his first 6 games ended in an interception. In games 7-11 it was {ints['mid']:.1%},
about double. This year it's the same story: {int(w26.first_ints)} interceptions on {int(w26.first_db)} pass plays in the first 6 games ({w26.first_int:.1%}), then {int(w26.mid_ints)} on
{int(w26.mid_n)} in games 7-11 ({w26.mid_int:.1%}).

## 2026 is a bigger drop

Allen's first 6 games this year: {pct(w26['first'])} per pass play, elite again. From a start like that, games 7-11 usually land around {pct(exp26)}.
He's at {pct(w26.mid)}, on {int(w26.mid_n)} pass plays. That's a bigger shortfall than {worse_than:.0%} of quarterback seasons since 2018. Five games is a small sample,
which is exactly why a drop this size tends to reverse.

## What usually happens next

We looked at the {len(q15)} quarterback seasons with at least 15 games and asked: given the first 6 games and games 7-11, how did the rest of the season go?
Both stretches matter; the first 6 games count about twice as much. For Allen that points to about **{pct(fc)}** per pass play the rest of the way. That's not his early-season level,
but well above where he's been.

Of the {len(sim)} seasons with a midseason drop like his (or bigger, given how they started), {sim_up:.0%} were better over the rest of the year than in games 7-11.
Our forecast puts it at {p_up:.0%}. It assumes he keeps playing: of the {len(dip_all)} seasons with a dip like his, {len(dip_early)} ended before a
15th game, and those aren't in the comparison.

**How we checked it.** We worked the chance out a second way, using how far off the forecast actually was for each of the {len(q15)}
past seasons instead of a smooth bell curve. That gives {p_emp:.0%} too.

## For the stat-heads

- EPA per dropback: nflverse `epa` on `pass` = 1 or `qb_scramble` = 1 (sacks included; two-point tries and no-plays excluded), quarterback = `COALESCE(passer_player_id, rusher_player_id)`,
  regular season, games with 15+ dropbacks numbered within each season. 2026 through Week {WK}.
- Expectation for games 7-11: OLS on {len(q)} QB-seasons (2018-2025, 12+ qualifying games): mid = {a:.3f} + {b:.3f} x first-6.
- Rest-of-season forecast: OLS on {len(q15)} QB-seasons with 15+ qualifying games: rest = {coef[0]:.3f} + {coef[1]:.3f} x first-6 + {coef[2]:.3f} x games 7-11,
  residual SD {sd:.3f}; P(rest > games 7-11) from a normal approximation = {p_up:.3f}, from the empirical residuals = {p_emp:.3f}. Similar seasons: shortfall within 0.05 of Allen's or worse (n {len(sim)}).
- Opponents: each defense's EPA per dropback allowed in its other games that season. Temperatures: nflverse `temp`, not recorded for indoor
  games ({int(indoor.sum())} of Allen's {len(ag)} games 2020-2025) or for {int(((~indoor) & ag.temp.isna()).sum())} outdoor games. League average EPA per dropback, 2018-2025
  qualifying games: {league_avg:+.3f}; mean QB-season games 7-11: {typical_mid:+.3f}.
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Josh Allen's midseason dip",
        "big": [[f"{hot_drop:.0%}", "of quarterbacks who start hot cool off by midseason, not just Allen"],
                [f"{p_up:.0%}", "our chance Allen's passing is better the rest of the way than in his last five games"]],
        "note": f"On average, Allen's past dips landed where his hot starts predicted. 2026's dip is bigger than {worse_than:.0%} of quarterback seasons since 2018, and dips like it usually bounce back.",
    }, indent=1))
    print(md)
    return dict(p_up=p_up, mid=float(w26.mid), mid_n=int(w26.mid_n), fc=fc, n15=len(q15), sim=len(sim), sim_up=sim_up)

if __name__ == "__main__":
    main()
