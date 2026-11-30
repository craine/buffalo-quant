"""Who reaches the Super Bowl? Record after 11 games, the rest of the schedule, playoff seed, and AFC vs. NFC (Nov. 30, 2026).

- Records: every regular-season game 1999-2025 from raw_schedules (nflverse). Ties count as half a win. 861 team-seasons
  (16 games through 2020, 17 from 2021).
- Opponent strength: each opponent's final win share in that season, leaving out its games against the team itself.
- Seeds: src/metrics/nfl_seeds.py (1990-2025, checked against the playoff bracket on every load).
- The Bills' 2026 record: their 11 regular-season games through AS_OF.
Writes reports/2026-11-30-nfl-super-bowl-paths.md, two PNGs and a hero JSON.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

from src.db import ROOT, query
from src.metrics.nfl_seeds import seeds
from src.reports.defense_baseline import BLUE, INK, MUTED, RED
from src.reports.wk11_postgame import finish, ordn

OUT = ROOT / "reports"
SLUG = "2026-11-30-nfl-super-bowl-paths"
PNG_REC, PNG_SEED = "nfl-sb-paths-nov30-record.png", "nfl-sb-paths-nov30-seed.png"
AS_OF = "2026-11-26"          # Bills' 11th game (Thanksgiving); their next game is Dec. 6
CUT = 11
FIRST, LAST = 1999, 2025
GRAY = "#C9CDD4"


def team_games(g):
    rows = []
    for side, opp in (("home", "away"), ("away", "home")):
        rows.append(g.rename(columns={f"{side}_team": "team", f"{opp}_team": "opp", f"{side}_score": "pf", f"{opp}_score": "pa"})
                    [["season", "week", "gameday", "team", "opp", "pf", "pa"]])
    t = pd.concat(rows, ignore_index=True)
    t["w"] = (t.pf > t.pa).astype(float) + 0.5 * (t.pf == t.pa)
    return t.sort_values(["season", "team", "week"]).reset_index(drop=True)


def main():
    # ---- every regular-season game and every playoff result, 1999-2025
    g = query(f"SELECT season, game_type, week, gameday, home_team, away_team, home_score, away_score FROM raw_schedules "
              f"WHERE season BETWEEN {FIRST} AND {LAST} AND home_score IS NOT NULL")
    reg = g[g.game_type == "REG"]
    t = team_games(reg)
    t["gn"] = t.groupby(["season", "team"]).cumcount() + 1
    t["cw"] = t.groupby(["season", "team"]).w.cumsum()
    fin = t.groupby(["season", "team"]).agg(gp=("w", "size"), fw=("w", "sum")).reset_index()
    assert len(fin) == 861 and set(fin.gp) == {16, 17}

    # opponent strength: opponent's final win share leaving out its games against this team
    pair = t.groupby(["season", "team", "opp"]).agg(n=("w", "size"), w=("w", "sum")).reset_index()   # team's results vs opp
    tot = fin.set_index(["season", "team"])
    t = t.merge(pair.rename(columns={"team": "opp", "opp": "team", "n": "h2h_n", "w": "opp_w_vs"}), on=["season", "team", "opp"])
    t["opp_gp"] = [tot.gp[(s, o)] for s, o in zip(t.season, t.opp)]
    t["opp_fw"] = [tot.fw[(s, o)] for s, o in zip(t.season, t.opp)]
    t["opp_str"] = (t.opp_fw - t.opp_w_vs) / (t.opp_gp - t.h2h_n)
    t = t.sort_values(["season", "team", "gn"]).reset_index(drop=True)

    po = g[g.game_type != "REG"]
    in_po = set(zip(po.season, po.home_team)) | set(zip(po.season, po.away_team))
    sb = po[po.game_type == "SB"]
    in_sb = set(zip(sb.season, sb.home_team)) | set(zip(sb.season, sb.away_team))
    won = set(zip(sb.season, np.where(sb.home_score > sb.away_score, sb.home_team, sb.away_team)))
    assert len(sb) == LAST - FIRST + 1

    a = t[t.gn == CUT][["season", "team", "cw"]].merge(fin, on=["season", "team"])
    rest = t[t.gn > CUT].groupby(["season", "team"]).opp_str.mean().rename("rest_str")
    a = a.merge(rest.reset_index(), on=["season", "team"])
    a["po"] = [(s, x) in in_po for s, x in zip(a.season, a.team)]
    a["sb"] = [(s, x) in in_sb for s, x in zip(a.season, a.team)]
    a["won"] = [(s, x) in won for s, x in zip(a.season, a.team)]
    a["rest_w"] = a.fw - a.cw
    assert len(a) == 861 and a.sb.sum() == 2 * len(sb) and a.won.sum() == len(sb)

    a["wb"] = np.floor(a.cw).astype(int)             # a tie counts half a win; group 8-2-1 with 8 wins
    by = a.groupby("wb").agg(n=("team", "size"), po=("po", "mean"), sb=("sb", "mean"), won=("won", "mean"),
                             sb_n=("sb", "sum"), won_n=("won", "sum"))

    # ---- the Bills now
    b26 = team_games(query(f"SELECT season, game_type, week, gameday, home_team, away_team, home_score, away_score FROM raw_schedules "
                           f"WHERE season = 2026 AND game_type = 'REG' AND home_score IS NOT NULL AND gameday <= '{AS_OF}' "
                           f"AND (home_team = 'BUF' OR away_team = 'BUF')"))
    b26 = b26[b26.team == "BUF"]
    bw = float(b26.w.sum())
    bl = len(b26) - bw
    assert len(b26) == CUT
    B = by.loc[int(bw)]
    at_least = a[a.cw >= bw]

    # ---- the rest of the schedule: same record, easier vs. harder remaining opponents
    def split(lo, hi):
        x = a[(a.wb >= lo) & (a.wb <= hi)].copy()
        x["third"] = pd.qcut(x.rest_str, 3, labels=["easiest", "middle", "hardest"])
        return x, x.groupby("third", observed=True).agg(n=("team", "size"), str_=("rest_str", "mean"), rest_w=("rest_w", "mean"),
                                                         left=("gp", "mean"), po=("po", "mean"), sb=("sb", "mean"))
    a["wb"] = np.floor(a.cw).astype(int) if "wb" not in a else a.wb
    mid_x, mid = split(6, 7)                 # bubble teams: 6 or 7 wins after 11
    top_x, top = split(8, 11)                # contenders: 8+ wins
    mx = a[(a.cw >= 4) & (a.cw <= 9)]
    r_sched = float(np.corrcoef(mx.rest_str, mx.rest_w / (mx.gp - CUT))[0, 1])

    # ---- seeds, 1990-2025
    s = seeds(LAST)
    sd = s.groupby("seed").agg(n=("team", "size"), sb=("sb", "sum"), won=("won", "sum"))
    conf = s.groupby(["seed", "conf"]).agg(sb=("sb", "sum"), won=("won", "sum")).unstack()
    titles = s[s.won].groupby("conf").size()
    wild = s[(s.seed >= 5) & s.sb].sort_values("season")
    top_two = s[s.sb & (s.seed <= 2)].groupby("conf").size()
    early = s[(s.season <= 2001)]
    one_early, one_late = int(early[early.seed == 1].sb.sum()), int(s[(s.season >= 2002) & (s.seed == 1)].sb.sum())
    rep = s[s.sb].groupby(["conf", "franchise"]).size()
    afc_two = rep.loc["AFC"].sort_values(ascending=False)
    bills = s[(s.franchise == "BUF") & s.sb].sort_values("season")
    seven = s[s.seed == 7]

    nfc_top = rep.loc["NFC"].sort_values(ascending=False)
    s02 = s[s.season >= 2002].set_index(["season", "team"]).seed
    a02 = a[a.season >= 2002].copy()
    a02["seed"] = [s02.get((x, y), np.nan) for x, y in zip(a02.season, a02.team)]
    assert a02[a02.po].seed.notna().all() and a02[~a02.po].seed.isna().all()
    # does the seed matter at the same record? 10-1 teams since 2002, by whether they finished as the 1 seed
    ten = a02[a02.wb == int(bw)]
    ten_one, ten_other = ten[ten.seed == 1], ten[ten.seed != 1]
    # does an easy finish buy a better seed? contenders (8+ wins after 11) since 2002, by thirds of remaining schedule
    tx = top_x[top_x.season >= 2002].merge(a02[["season", "team", "seed"]], on=["season", "team"])
    top_seed = tx.groupby("third", observed=True).agg(n=("team", "size"), one=("seed", lambda v: (v == 1).mean()), top2=("seed", lambda v: (v <= 2).mean()))
    by_rec = mid_x.groupby(["wb", "third"], observed=True).po.agg(["size", "mean"]).unstack()
    four_since = s[(s.season >= 2002)].groupby("seed").agg(n=("team", "size"), sb=("sb", "sum"))
    wild_all = s[s.wild & s.sb].sort_values("season")
    wild_old = wild_all[wild_all.season <= 2001]
    pin = lambda d: {k: round(float(v), 3) for k, v in d.items()}
    assert (len(ten), len(ten_one), int(ten_one.sb.sum()), len(ten_other), int(ten_other.sb.sum())) == (25, 15, 7, 10, 3)
    assert pin(top_seed.one) == {"easiest": 0.275, "middle": 0.314, "hardest": 0.302} and pin(top_seed.top2) == {"easiest": 0.667, "middle": 0.51, "hardest": 0.509}
    assert top_seed.n.tolist() == [51, 51, 53]
    assert by_rec[("mean", "easiest")].round(3).to_dict() == {6: 0.44, 7: 0.865} and by_rec[("mean", "hardest")].round(3).to_dict() == {6: 0.429, 7: 0.51}
    assert by_rec[("size", "easiest")].to_dict() == {6: 50, 7: 37} and by_rec[("size", "hardest")].to_dict() == {6: 35, 7: 49}
    assert four_since.sb.to_dict() == {1: 25, 2: 11, 3: 3, 4: 5, 5: 2, 6: 2, 7: 0} and four_since.n[4] == 48
    assert wild_all[["season", "franchise", "seed"]].values.tolist() == [[1992, "BUF", 4], [1997, "DEN", 4], [1999, "TEN", 4], [2000, "BAL", 4],
                                                                         [2005, "PIT", 6], [2007, "NYG", 5], [2010, "GB", 6], [2020, "TB", 5]]
    assert int(wild_all.won.sum()) == 6 and len(wild) == 4 and wild.won.all()
    old_names = {"BUF": "Bills", "DEN": "Broncos", "TEN": "Titans", "BAL": "Ravens"}
    six = a[(a.wb == 6) & a.sb].sort_values("season")           # reached the Super Bowl from 6 wins after 11
    worst = a[a.sb].sort_values(["fw", "season"]).iloc[0]
    eleven = a[a.wb == 11]

    # ---- pins
    pin = lambda d: {k: round(float(v), 3) for k, v in d.items()}
    assert by.n.to_dict() == {0: 10, 1: 21, 2: 55, 3: 87, 4: 133, 5: 128, 6: 124, 7: 130, 8: 87, 9: 53, 10: 26, 11: 7}
    assert by.sb_n.to_dict() == {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 2, 7: 13, 8: 9, 9: 16, 10: 10, 11: 4}
    assert by.won_n.to_dict() == {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 2, 7: 7, 8: 4, 9: 9, 10: 4, 11: 1}
    assert pin(by.po) == {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.011, 4: 0.03, 5: 0.172, 6: 0.419, 7: 0.7, 8: 0.92, 9: 1.0, 10: 1.0, 11: 1.0}
    assert (bw, bl, int(B.n), int(B.sb_n), int(B.won_n), len(at_least), int(at_least.sb.sum()), int(at_least.won.sum())) == (10.0, 1.0, 26, 10, 4, 33, 14, 5)
    assert pin(mid.po) == {"easiest": 0.621, "middle": 0.59, "hardest": 0.476} and mid.n.tolist() == [87, 83, 84]
    assert pin(mid.rest_w) == {"easiest": 3.126, "middle": 2.976, "hardest": 2.631}
    assert pin(top.sb) == {"easiest": 0.328, "middle": 0.193, "hardest": 0.155} and top.n.tolist() == [58, 57, 58]
    assert pin(mid.str_) == {"easiest": 0.428, "middle": 0.507, "hardest": 0.578} and round(r_sched, 3) == -0.195
    assert sd.sb.to_dict() == {1: 37, 2: 19, 3: 3, 4: 9, 5: 2, 6: 2, 7: 0} and sd.won.to_dict() == {1: 16, 2: 9, 3: 2, 4: 5, 5: 2, 6: 2, 7: 0}
    assert sd.n.to_dict() == {1: 72, 2: 72, 3: 72, 4: 72, 5: 72, 6: 72, 7: 12}
    assert titles.to_dict() == {"AFC": 17, "NFC": 19} and top_two.to_dict() == {"AFC": 27, "NFC": 29} and (one_early, one_late) == (12, 25)
    assert wild[["season", "team", "seed"]].values.tolist() == [[2005, "PIT", 6], [2007, "NYG", 5], [2010, "GB", 6], [2020, "TB", 5]] and wild.won.all()
    assert afc_two.head(3).to_dict() == {"NE": 11, "KC": 5, "BUF": 4} and bills[["season", "seed"]].values.tolist() == [[1990, 1], [1991, 1], [1992, 4], [1993, 1]]
    assert (len(seven), int(seven.sb.sum())) == (12, 0) and not bills.won.any()
    assert nfc_top.head(3).to_dict() == {"NYG": 4, "SF": 4, "SEA": 4} and int(nfc_top.max()) == 4
    assert six[["season", "team"]].values.tolist() == [[2001, "NE"], [2011, "NYG"]] and six.won.all()
    nine = a[a.sb & (a.fw == 9)].sort_values("season")
    assert nine[["season", "team", "gp"]].values.tolist() == [[2008, "ARI", 16], [2011, "NYG", 16]] and a[a.sb].fw.min() == 9
    assert eleven[["season", "team"]].values.tolist() == [[2005, "IND"], [2007, "NE"], [2009, "IND"], [2009, "NO"], [2011, "GB"], [2015, "CAR"], [2020, "PIT"]]
    assert int(eleven.sb.sum()) == 4 and eleven[eleven.won].team.tolist() == ["NO"]
    tied4 = sorted(afc_two[afc_two == afc_two["BUF"]].index)
    n_one = int((bills.seed == 1).sum())
    names = {"BUF": "Buffalo", "DEN": "Denver", "PIT": "Pittsburgh", "LV": "the Raiders", "TEN": "the Titans", "IND": "Indianapolis"}
    assert tied4 == ["BUF", "DEN", "PIT"] and n_one == 3
    ne16 = fin[(fin.season == 2007) & (fin.team == "NE")].fw.iloc[0]
    assert ne16 == 16

    # ---- chart 1: record after 11 games
    show = by.loc[5:11]
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200)
    xs = np.arange(len(show)); w_ = 0.38
    is_b = [k == int(bw) for k in show.index]
    ax.bar(xs - w_ / 2, show.sb, width=w_, color=[BLUE if b_ else "#8FA3C7" for b_ in is_b], label="Reached the Super Bowl", zorder=2)
    ax.bar(xs + w_ / 2, show.won, width=w_, color=[RED if b_ else "#E3A0AE" for b_ in is_b], label="Won it", zorder=2)
    for x_, (k, r) in zip(xs, show.iterrows()):
        ax.text(x_ - w_ / 2, r.sb + 0.012, f"{int(r.sb_n)} of {int(r.n)}", ha="center", va="bottom", fontsize=8.5, color=INK)
        ax.text(x_ + w_ / 2, r.won + 0.012, f"{int(r.won_n)}", ha="center", va="bottom", fontsize=8.5, color=INK)
    ax.set_xticks(xs, [f"{k}-{CUT - k}" + ("\nBills now" if k == int(bw) else "") for k in show.index], fontsize=10.5)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    ax.set_ylim(0, 0.68); ax.set_xlabel(f"Record after {CUT} games (a tie counts as half a win, rounded down)")
    ax.set_ylabel("Share of teams"); ax.legend(frameon=False, loc="upper left", fontsize=10)
    ax.grid(axis="y", color="#EEF0F3"); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    finish(fig, f"Even a {int(bw)}-{int(bl)} start reaches the Super Bowl less than 2 times in 5",
           f"Every NFL team since 1999, by its record after {CUT} games: how often it reached that season's Super Bowl, and how often it won it.",
           "x")
    fig.texts[-1].set_text(f"Source: nflverse schedules and results, {FIRST}-{LAST} ({len(a)} team-seasons, {len(sb)} Super Bowls). "
                           f"Records of 4-7 or worse: no team reached a Super Bowl ({int(by.loc[:4].n.sum())} teams).")
    fig.savefig(OUT / PNG_REC)
    plt.close(fig)

    # ---- chart 2: by seed, 1990-2025
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200)
    xs = np.arange(len(sd))
    ax.bar(xs - w_ / 2, sd.sb / sd.n, width=w_, color=BLUE, label="Reached the Super Bowl", zorder=2)
    ax.bar(xs + w_ / 2, sd.won / sd.n, width=w_, color=RED, label="Won it", zorder=2)
    for x_, (k, r) in zip(xs, sd.iterrows()):
        ax.text(x_ - w_ / 2, r.sb / r.n + 0.012, f"{int(r.sb)} of {int(r.n)}", ha="center", va="bottom", fontsize=8.5, color=INK)
        ax.text(x_ + w_ / 2, r.won / r.n + 0.012, f"{int(r.won)}", ha="center", va="bottom", fontsize=8.5, color=INK)
    ax.set_xticks(xs, [f"{k} seed" + ("\n(since 2020)" if k == 7 else "") for k in sd.index], fontsize=10.5)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    ax.set_ylim(0, 0.62); ax.set_ylabel("Share of teams with that seed"); ax.legend(frameon=False, loc="upper right", fontsize=10)
    ax.grid(axis="y", color="#EEF0F3"); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    finish(fig, "Half of all Super Bowl teams since 1990 were No. 1 seeds",
           f"Every NFL playoff team, {s.season.min()}-{LAST}, by its seed in its conference: how often it reached the Super Bowl, and how often it won it.",
           "x")
    fig.texts[-1].set_text(f"Source: seeds from nfldata standings (2002-{LAST}) and each season's Wikipedia playoff page (1990-2001), all checked against the\n"
                           f"playoff bracket; results from nflverse. {len(s)} playoff teams, {s.season.nunique()} Super Bowls. Six playoff teams per conference 1990-2019, seven since 2020. Before 2002 the 4 seed was a wild card.")
    fig.savefig(OUT / PNG_SEED)
    plt.close(fig)

    pc = lambda v: f"{v:.0%}"
    row = lambda k: f"| {k}-{CUT - k} | {int(by.n[k])} | {pc(by.po[k])} | {int(by.sb_n[k])} ({pc(by.sb[k])}) | {int(by.won_n[k])} ({pc(by.won[k])}) |"
    srow = lambda k: f"| {k}{' (since 2020)' if k == 7 else ''} | {int(sd.n[k])} | {int(sd.sb[k])} ({pc(sd.sb[k] / sd.n[k])}) | {int(sd.won[k])} ({pc(sd.won[k] / sd.n[k])}) |"
    md = f"""# The Bills are {int(bw)}-{int(bl)}. Here's how often teams like that reach the Super Bowl

**Since 1999, {int(B.n)} NFL teams have won {int(bw)} of their first {CUT} games, as the Bills have this season. Every one made the playoffs. {int(B.sb_n)} reached the
Super Bowl ({pc(B.sb)}) and {int(B.won_n)} won it ({pc(B.won)}). Even the 11-0 teams reached it only {int(eleven.sb.sum())} times in {len(eleven)}, and only one won. A great record
gets you in; the No. 1 seed is what gets you there most often. Since 2002, the {len(ten_one)} teams that started {int(bw)}-{int(bl)} and finished as No. 1 seeds
reached {int(ten_one.sb.sum())} Super Bowls; the {len(ten_other)} that didn't reached {int(ten_other.sb.sum())}. Since 1990, No. 1 seeds have filled {int(sd.sb[1])} of the {s.season.nunique() * 2} Super Bowl spots, and no other seed comes close.**

![Even a {int(bw)}-{int(bl)} start reaches the Super Bowl less than 2 times in 5]({PNG_REC})

## How we counted

We took every team's regular season since 1999 ({len(a)} team-seasons) and its record after its {CUT}th game, then checked whether it played in that season's
Super Bowl and whether it won. For example, the 2009 Saints were 11-0 after {CUT} games and won it all. The 2011 Giants were 6-5 and won it too.
A tie counts as half a win, rounded down for the table: an 8-2-1 team is in the 8-3 row.

| Record after {CUT} games | Teams | Made the playoffs | Reached the Super Bowl | Won it |
|---|---|---|---|---|
{chr(10).join(row(k) for k in range(11, 4, -1))}
| 4-7 or worse | {int(by.loc[:4].n.sum())} | {pc((a[a.wb <= 4].po).mean())} | 0 (0%) | 0 (0%) |

- **No team has reached the Super Bowl from 4-7 or worse** since 1999. The lowest final records to get there were 9-7: the 2008 Cardinals and the 2011 Giants.
- **The best start isn't safe either.** Of the seven 11-0 teams (a small group), the 2009 Saints were the only champions. The 2007 Patriots went {int(ne16)}-0 and lost the Super Bowl.
- **Late runs happen.** The 2001 Patriots and 2011 Giants were 6-5 after {CUT} games and won it.

## Does the rest of the schedule matter?

A little, and mostly for getting in. We rated every remaining opponent by how often it won its other games that season (leaving out its games against the team
in question), then split teams with similar records into thirds by how hard their last games were.

- **Teams on the bubble (6-5 or 7-4):** with the easiest remaining schedules (opponents who won {mid.str_['easiest']:.0%} of their other games), {pc(mid.po['easiest'])} made the playoffs.
  With the hardest ({mid.str_['hardest']:.0%}), {pc(mid.po['hardest'])}. They won about half a game fewer down the stretch ({mid.rest_w['easiest']:.1f} against {mid.rest_w['hardest']:.1f}).
  Nearly all of that gap is 7-4 teams ({pc(by_rec[('mean', 'easiest')][7])} against {pc(by_rec[('mean', 'hardest')][7])}); for 6-5 teams the schedule made no difference ({pc(by_rec[('mean', 'easiest')][6])} against {pc(by_rec[('mean', 'hardest')][6])}).
  These groups are small, {int(by_rec['size'].min().min())} to {int(by_rec['size'].max().max())} teams each.
- **Contenders (8-3 or better):** {pc(top.sb['easiest'])} of those with the easiest finish reached the Super Bowl, against {pc(top.sb['hardest'])} with the hardest. That's {int(round(top.sb['easiest'] * top.n['easiest']))} teams against {int(round(top.sb['hardest'] * top.n['hardest']))},
  a small sample.

A soft finish is worth about half a win down the stretch. That can move a team up the seeding, but it didn't make contenders more likely to land the
No. 1 seed: since 2002, {pc(top_seed.one['easiest'])} of those with the easiest finish got it, against {pc(top_seed.one['hardest'])} with the hardest.

## The seed

![Half of all Super Bowl teams since 1990 were No. 1 seeds]({PNG_SEED})

| Seed | Teams | Reached the Super Bowl | Won it |
|---|---|---|---|
{chr(10).join(srow(k) for k in sd.index)}

Before 2002 each conference had three divisions, so seeds 1-3 were division winners and 4-6 were wild cards. Since 2002, seeds 1-4 are division
winners and 5-7 are wild cards (the 7 seed was added in 2020).

- **The No. 1 seed is half the battle.** It reached {int(sd.sb[1])} of {s.season.nunique() * 2} Super Bowl spots since 1990: {one_early} of 24 in 1990-2001 and {one_late} of 48 since. Only the top seed gets a week off now (since 2020); before, the top two did.
- **Wild cards rarely get there, but they often finish.** Wild-card teams have reached {len(wild_all)} Super Bowls since 1990 and won {int(wild_all.won.sum())}. {['None', 'One', 'Two', 'Three', 'Four', 'Five'][len(wild)]} of
  those trips came as 5 or 6 seeds, and {'all of them' if wild.won.all() else str(int(wild.won.sum()))} won: the 2005 Steelers, 2007 Giants, 2010 Packers and 2020 Buccaneers. Before 2002 the 4 seed was a wild card
  too: the {', '.join(f"{x.season} {old_names[x.franchise]}" for x in list(wild_old.itertuples())[:-1])} and the {list(wild_old.itertuples())[-1].season} {old_names[list(wild_old.itertuples())[-1].franchise]}.
- **The 3 seed has the worst record of any division winner:** {int(sd.sb[3])} trips in {int(sd.n[3])} tries. Since 2002, when the 4 seed became a division winner, the 4 seed
  has made {int(four_since.sb[4])} trips in {int(four_since.n[4])} and the 3 seed {int(four_since.sb[3])}.
- **No 7 seed has made it** in {len(seven)} tries since the format began in 2020.

## AFC vs. NFC

The pattern by seed is about the same in both conferences: the 1 or 2 seed represented the AFC {top_two['AFC']} times in {s.season.nunique()} and the NFC {top_two['NFC']} times.
The NFC's No. 1 seeds have won more titles ({int(conf[('won', 'NFC')][1])} to {int(conf[('won', 'AFC')][1])}), and the NFC leads in titles overall, {titles['NFC']} to {titles['AFC']}.

The big difference is who. Since 1990, New England reached {afc_two['NE']} Super Bowls and Kansas City {afc_two['KC']}: {afc_two['NE'] + afc_two['KC']} of the AFC's {s.season.nunique()}.
In the NFC no franchise has more than {int(nfc_top.max())}.

## The Bills' four trips

Buffalo is tied with {' and '.join(names[x] for x in tied4 if x != 'BUF')} for third on the AFC list, with {len(bills)} trips, all in a row from 1990 to 1993, as the
{', '.join(str(x) for x in bills.seed.tolist()[:-1])} and {bills.seed.tolist()[-1]} seed (the 1992 team was a wild card). {['None', 'One', 'Two', 'Three', 'All four'][n_one]} of the four came as the No. 1 seed, and Buffalo lost all four.

## How we checked it

- Records and results come from the nflverse schedules file, every game since 1999. Each season has exactly two Super Bowl teams and one winner.
- Seeds since 2002 come from the nfldata standings file. Seeds for 1990-2001 come from each season's Wikipedia playoff page, and every Super Bowl matchup was
  checked against a second page. Every season's seeds pass the bracket test: the higher seed hosted every wild-card game, the matchups paired the right seeds,
  and teams with a week off never played that weekend. For 1999-2001, the seeds' wild-card games match our own game results exactly.
- Every number in this story is computed in code and checked each time the story builds.

## For the stat-heads

- Team-seasons {FIRST}-{LAST}: {len(a)} ({int((fin.gp == 16).sum())} of 16 games, {int((fin.gp == 17).sum())} of 17). Wins after game {CUT}, ties = 0.5, binned by floor.
- Remaining-schedule strength: mean over games {CUT + 1}+ of the opponent's final win share excluding its games against the team. It uses the
  opponents' final records, so it is hindsight: a team couldn't have known it at the time. The groups are small and the gaps are
  modest (bubble {pc(mid.po['easiest'])} vs {pc(mid.po['hardest'])} made the playoffs; contenders {int(round(top.sb['easiest'] * top.n['easiest']))} vs {int(round(top.sb['hardest'] * top.n['hardest']))} Super Bowl teams). Thirds within each
  record group (6-7 wins: n {len(mid_x)}; 8+ wins: n {len(top_x)}). Correlation of remaining strength with rest-of-season win share, 4-9 wins after {CUT}: r = {r_sched:.2f}.
- Seeds: `src/metrics/nfl_seeds.py`, {len(s)} playoff teams, {s.season.min()}-{LAST}. 7 seed exists only from 2020.
"""
    (OUT / f"{SLUG}.md").write_text(md)
    (OUT / f"{SLUG}.hero.json").write_text(json.dumps({
        "label": "Who reaches the Super Bowl",
        "big": [[pc(B.sb), f"of the {int(B.n)} NFL teams that started {int(bw)}-{int(bl)} since 1999 reached the Super Bowl; {int(B.won_n)} won it"],
                [f"{int(sd.sb[1])} of {s.season.nunique() * 2}", "Super Bowl teams since 1990 that were No. 1 seeds"]],
        "note": "A great record gets you in. The No. 1 seed is what gets you there most often.",
    }, indent=1))
    return dict(B=B)


if __name__ == "__main__":
    main()
