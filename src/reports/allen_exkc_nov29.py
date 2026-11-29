"""Update to the Nov. 29 Allen midseason story: what changes without the Kansas City rain game (Week 12)?

Same unit and filters as src/reports/allen_midseason_nov29.py: EPA per dropback (passes, sacks, scrambles; two-point
tries and no-plays excluded), games with 15+ dropbacks, regular season, 2026 through Week 12.
Fair check: drop the worst game in games 7-11 from EVERY quarterback season (2018-2025), not just Allen's, and re-rank.

Writes reports/2026-11-29-allen-exkc.md, allen-exkc-nov29-cooloff.png and a hero JSON.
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
SLUG = "2026-11-29-allen-exkc"
PNG = "allen-exkc-nov29-cooloff.png"
WK = 12
PBP26_FINGERPRINT = (28843, -180.1391)
ALLEN = "00-0034857"
KC_GAME = "2026_12_KC_BUF"
FILT = ("season_type = 'REG' AND epa IS NOT NULL AND (pass = 1 OR qb_scramble = 1) "
        "AND COALESCE(two_point_attempt, 0) != 1 AND COALESCE(play_type, '') != 'no_play'")


def per_game():
    d = query(f"""SELECT season, week, game_id, defteam, COALESCE(passer_player_id, rusher_player_id) qb, epa, interception
                  FROM raw_pbp WHERE {FILT} AND COALESCE(passer_player_id, rusher_player_id) IS NOT NULL
                  AND (season <= 2025 OR (season = 2026 AND week <= {WK}))""")
    g = (d.groupby(["season", "qb", "game_id", "week", "defteam"])
         .agg(n=("epa", "size"), eps=("epa", "sum"), ints=("interception", "sum")).reset_index())
    g = g[g.n >= 15].sort_values(["season", "qb", "week"])
    g["gn"] = g.groupby(["season", "qb"]).cumcount() + 1
    return g


def rate(x):
    return x.eps.sum() / x.n.sum()


def windows(x, drop_worst=False):
    f, m, r = x[x.gn <= 6], x[(x.gn >= 7) & (x.gn <= 11)], x[x.gn >= 12]
    if drop_worst and len(m):
        m = m.drop((m.eps / m.n).idxmin())
    return pd.Series({"first": rate(f), "mid": rate(m), "rest": rate(r) if len(r) else np.nan, "games": int(x.gn.max())})


def ranked(q, first, mid):
    """Fit games 7-11 on the first 6, then: share of seasons whose shortfall is smaller than (first, mid)'s; forecast and chance."""
    b, a = np.polyfit(q["first"], q.mid, 1)
    short = q.mid - (a + b * q["first"])
    s = mid - (a + b * first)
    q15 = q[q.games >= 15]
    X = np.c_[np.ones(len(q15)), q15["first"], q15.mid]
    c, *_ = np.linalg.lstsq(X, q15["rest"], rcond=None)
    sd = float((q15["rest"] - X @ c).std())
    fc = float(c[0] + c[1] * first + c[2] * mid)
    return dict(expect=float(a + b * first), short=float(s), bigger=float((short > s).mean()), fc=fc,
                p=0.5 * (1 + erf((fc - mid) / sd / sqrt(2))), n=len(q), n15=len(q15))


def main():
    fp = query(f"SELECT COUNT(*) n, ROUND(SUM(epa), 4) s FROM raw_pbp WHERE season = 2026 AND season_type = 'REG' AND week <= {WK} AND epa IS NOT NULL").iloc[0]
    assert (int(fp.n), float(fp.s)) == PBP26_FINGERPRINT, f"2026 play-by-play changed: {tuple(fp)}"
    wx = query(f"SELECT DISTINCT weather, temp FROM raw_pbp WHERE game_id = '{KC_GAME}'").iloc[0]
    assert "Rain" in wx.weather and "33" in wx.weather and "19 mph" in wx.weather and pd.isna(wx.temp)

    g = per_game()
    a26 = g[(g.qb == ALLEN) & (g.season == 2026)].copy()
    a26["epa_db"] = a26.eps / a26.n
    first, mid_g = a26[a26.gn <= 6], a26[(a26.gn >= 7) & (a26.gn <= 11)]
    kc = mid_g[mid_g.game_id == KC_GAME]
    assert len(kc) == 1 and kc.index[0] == mid_g.epa_db.idxmin()         # KC is his worst game of games 7-11
    ex = mid_g[mid_g.game_id != KC_GAME]
    f26, m26, x26, k26 = rate(first), rate(mid_g), rate(ex), float(kc.epa_db.iloc[0])
    worst_other = float(mid_g.drop(kc.index).epa_db.min())

    past = g[g.season <= 2025]
    q_all = past.groupby(["season", "qb"]).apply(windows).reset_index()
    q_all = q_all[q_all.games >= 12]
    q_fair = past.groupby(["season", "qb"]).apply(windows, drop_worst=True).reset_index()
    q_fair = q_fair[q_fair.games >= 12]
    typ_all, typ_fair = float(q_all.mid.mean()), float(q_fair.mid.mean())   # a typical starter's games 7-11, all 5 vs. worst dropped
    with_kc = ranked(q_all, f26, m26)          # the published story's numbers
    only_allen = ranked(q_all, f26, x26)       # KC removed from Allen only (not a fair comparison)
    fair = ranked(q_fair, f26, x26)            # every season loses its worst midseason game

    assert (round(f26, 3), round(m26, 3), int(mid_g.n.sum()), round(x26, 3), int(ex.n.sum()), round(k26, 3), int(kc.n.iloc[0])) == \
        (0.275, -0.021, 169, 0.044, 143, -0.378, 26)
    assert (round(with_kc["bigger"], 3), round(with_kc["p"], 3), round(with_kc["fc"], 3)) == (0.913, 0.862, 0.136)
    assert (round(only_allen["bigger"], 3), round(only_allen["p"], 3), round(only_allen["expect"], 3)) == (0.786, 0.77, 0.155)
    assert (round(fair["bigger"], 3), round(fair["expect"], 3), round(fair["short"], 3), fair["n"]) == (0.898, 0.239, -0.196, 196)
    assert (round(typ_all, 3), round(typ_fair, 3), round(with_kc["short"], 3)) == (0.076, 0.158, -0.176)
    assert round(worst_other, 3) == -0.032 and f"{fair['bigger']:.0%}" == "90%"

    # ---- chart: the story's chart, redone with every season's worst midseason game dropped (Allen 2026: Kansas City)
    b, a = np.polyfit(q_fair["first"], q_fair.mid, 1)
    al = q_fair[(q_fair.qb == ALLEN) & (q_fair.season >= 2020)].set_index("season")
    assert len(al) == 6
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200)
    ax.scatter(q_fair["first"], q_fair.mid, s=14, color="#B8BEC8", alpha=0.7, lw=0, zorder=1)
    xs = np.linspace(-0.35, 0.55, 50)
    ax.plot(xs, xs, color="#D5D8DE", lw=1, ls="--", zorder=0)
    ax.text(0.53, 0.56, "Same as the first 6", color=MUTED, fontsize=8.5, ha="right")
    ax.plot(xs, a + b * xs, color=INK, lw=1.8, zorder=2)
    ax.text(0.53, a + b * 0.53 - 0.09, "What usually happens,\ngiven the first 6", color=INK, fontsize=9, ha="right", va="top")
    ax.scatter(al["first"], al.mid, s=60, color=BLUE, edgecolor="white", lw=1.2, zorder=4)
    for yr, r in al.iterrows():
        ax.annotate(str(yr), (r["first"], r.mid), xytext=(-33, 4) if yr in (2021, 2023) else (7, 4), textcoords="offset points",
                    fontsize=9, color=BLUE, fontweight="bold")
    ax.scatter([f26], [m26], s=110, facecolor="white", edgecolor=RED, lw=1.5, zorder=5)
    ax.annotate("2026, all 5 games", (f26, m26), xytext=(10, -4), textcoords="offset points", fontsize=9, color=RED)
    ax.annotate("", (f26, x26), xytext=(f26, m26), arrowprops=dict(arrowstyle="->", color=RED, lw=1.2), zorder=5)
    ax.scatter([f26], [x26], s=110, color=RED, edgecolor="white", lw=1.5, zorder=6)
    ax.annotate("2026 without KC (his worst game)", (f26, x26), xytext=(10, 2), textcoords="offset points", fontsize=10, color=RED, fontweight="bold")
    ax.axhline(0, color="#EEF0F3", lw=1, zorder=0)
    ax.set_xlim(-0.35, 0.55); ax.set_ylim(-0.4, 0.9)
    ax.set_xlabel("First 6 games: points added per pass play")
    ax.set_ylabel("Games 7-11, worst game left out:\npoints added per pass play")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    finish(fig, "Drop every quarterback's worst midseason game and Allen's 2026 is still far below normal",
           "Every NFL quarterback season, 2018-2025 (gray), Josh Allen 2020-2025 (blue), Allen in 2026 (red). Games 7-11 without each season's worst game.",
           "")
    fig.texts[-1].set_text(f"Source: nflverse play-by-play. Regular season, 2018 through Week {WK} of 2026. Allen's worst game of games 7-11 in 2026 was Kansas City (Week 12).\n"
                           f"{fair['n']} quarterback seasons with 12+ games of 15+ pass plays. Points added = expected points added per dropback, sacks and scrambles included, two-point tries excluded.")
    fig.savefig(OUT / PNG)
    plt.close(fig)

    pc = lambda v: f"{v:+.2f}"
    md = f"""# Take out the Kansas City rain game and Allen's numbers rise, but his dip is still bigger than 9 in 10 seasons

**Update to [Josh Allen's midseason dip](josh-allen-midseason-dip.html) (Nov. 29, 2026).** Fans asked: what if you throw out the
Kansas City game, played in rain, 33 degrees and a 19 mph wind? It was his worst game of the year, at {pc(k26)} per pass play.
Without it, his games 7-11 come in at {pc(x26)} instead of {pc(m26)}. But to be fair, you have to throw out every quarterback's
worst midseason game, not just Allen's. Do that, and his dip is still bigger than {fair['bigger']:.0%} of quarterback seasons since 2018,
almost exactly where it was ({with_kc['bigger']:.0%}) with the rain game in.

![Drop every quarterback's worst midseason game and Allen's 2026 is still far below normal]({PNG})

## The numbers

| Allen's games 7-11 | Pass plays | Points added per pass play | Dip bigger than |
|---|---|---|---|
| All 5 games, Kansas City included | {int(mid_g.n.sum())} | {pc(m26)} | {with_kc['bigger']:.0%} of seasons |
| Without KC, vs. other QBs' full 5 games (not fair) | {int(ex.n.sum())} | {pc(x26)} | {only_allen['bigger']:.0%} of seasons |
| Without KC, vs. other QBs without their worst game (fair) | {int(ex.n.sum())} | {pc(x26)} | {fair['bigger']:.0%} of seasons |

## Why the fair version matters

Almost every quarterback has a bad game in a five-game stretch: weather, injuries, a great defense. Drop each season's worst one
and the typical quarterback's games 7-11 jump from {pc(typ_all)} to {pc(typ_fair)}. Allen's worst outside Kansas City
was {pc(worst_other)}. If you drop only his worst game, you're comparing his best four against everyone else's full five, which makes
anyone look better. When every quarterback loses his worst midseason game, the bar rises too: after a start like Allen's
({pc(f26)}), the other four games usually land around {pc(fair['expect'])}. His four are at {pc(x26)}, {abs(fair['short']):.2f} below that: a touch further below normal than with all five games
({abs(with_kc['short']):.2f} below).

## How we checked it

Same data and rules as the original story: every pass play (throws, sacks and scrambles), games with 15 or more, {fair['n']}
quarterback seasons from 2018 to 2025 with at least 12 such games. We dropped each season's single worst game in games 7-11
(by points added per pass play) and redrew the line for what usually happens. Kansas City was Allen's worst game of the five, so
the same rule removes it.

What doesn't change: the original story's forecast and our {with_kc['p']:.0%} forecast compare the rest of his season with all five games,
including Kansas City.

## For the stat-heads

- Unit: nflverse `epa` on `pass` = 1 or `qb_scramble` = 1, two-point tries and no-plays excluded; quarterback =
  `COALESCE(passer_player_id, rusher_player_id)`; games with 15+ dropbacks. 2026 through Week {WK}.
- "Dip bigger than": share of QB-seasons whose games 7-11 residual (vs. OLS on the first 6) is less negative than Allen's.
  Full stretch: expectation {pc(with_kc['expect'])}, Allen residual {pc(m26 - with_kc['expect'])} (with KC) and {pc(only_allen['short'])} (without).
  Worst-game-removed: expectation {pc(fair['expect'])}, Allen residual {pc(fair['short'])}.
- KC weather: nflverse play-by-play `weather` text for {KC_GAME}; the numeric `temp` field is blank for that game.
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Allen without the KC rain game",
        "big": [[pc(x26), "Allen's points added per pass play in games 7-11 without Kansas City (with it: " + pc(m26) + ")"],
                [f"{fair['bigger']:.0%}", "of quarterback seasons since 2018 had a smaller midseason dip than Allen's 2026, even with everyone's worst midseason game dropped"]],
        "note": f"Taking out the rain game lifts Allen's numbers, but take out everyone's worst game too and his dip is still bigger than {fair['bigger']:.0%} of quarterback seasons.",
    }, indent=1))
    print(md)
    return dict(f26=f26, m26=m26, x26=x26, k26=k26, with_kc=with_kc, only_allen=only_allen, fair=fair, a26=a26, wx=wx, worst_other=worst_other)


if __name__ == "__main__":
    main()
