"""Home page ("Game Day Desk") and Ledger page ("The Receipts").

Home: the next Bills or Sabres game and our call on it, the record, the last result with its graded call, the other team's
next game, the latest stories by team. Ledger: the record first, then every call as a receipt.
Reads only committed files: reports/schedule/upcoming.json (scripts/build_schedule.py), ledger/*.csv, reports/*.hero.json.
"""
import html
import json
import re
import shutil
from pathlib import Path
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd

from src.db import ROOT

ET = ZoneInfo("America/New_York")
SCHEDULE = ROOT / "reports" / "schedule" / "upcoming.json"
TEAM_OF_SPORT = {"NFL": "Bills", "NHL": "Sabres"}
PREVIEW_WORDS = ("pregame", "preview", "prediction")

CSS = """
.gd-next{background:var(--navy);color:#fff}
.gd-next .wrap{max-width:1160px;display:flex;flex-wrap:wrap;gap:32px;align-items:flex-end;justify-content:space-between;padding-top:44px;padding-bottom:40px}
.gd-tag{display:inline-block;font-size:12px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;border-radius:4px;padding:4px 8px}
.gd-next .gd-tag{background:#fff;color:var(--navy)}.gd-up{font-size:13px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#C9D6F2;margin-left:8px}
.gd-next h1{font-family:Inter,-apple-system,"Segoe UI",sans-serif;font-weight:800;font-size:clamp(38px,6vw,60px);line-height:1.02;letter-spacing:-.02em;margin:14px 0 8px;color:#fff}
.gd-when{font-size:20px;color:#DCE3F5;margin:0}
.gd-call{flex:0 1 380px;background:#fff;color:var(--ink);border-radius:12px;padding:22px 24px}
.gd-k{font-size:12px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#4B5563}
.gd-p{font-size:clamp(28px,4vw,40px);font-weight:800;color:var(--navy);line-height:1.1;margin:6px 0 8px}
.gd-call p{margin:0 0 14px;font-size:15px;line-height:1.45;color:#374151}
.gd-btn{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:8px;background:var(--navy);color:#fff;font-weight:700;text-decoration:none}.gd-btn:hover{color:#fff;background:#001E5A}
.gd-rec{background:#fff;border-bottom:1px solid var(--line)}
.gd-rec .wrap{max-width:1160px;display:flex;flex-wrap:wrap;gap:8px 28px;align-items:baseline;padding-top:14px;padding-bottom:14px;font-size:15px}
.gd-rec .mono{font-variant-numeric:tabular-nums;color:#4B5563;font-size:14px}.gd-rec a{margin-left:auto;font-weight:700}
.gd-row{display:flex;flex-wrap:wrap;gap:24px}
.gd-box{background:#fff;border:1px solid var(--line);border-radius:12px;padding:24px;min-width:0}
.gd-box.big{flex:1 1 520px}.gd-box.side{flex:1 1 340px}
.gd-head{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;align-items:center}
.gd-stamp{font-size:13px;font-weight:800;border:1.5px solid currentColor;border-radius:4px;padding:2px 8px}.gd-stamp.hit{color:var(--navy)}.gd-stamp.miss{color:var(--red)}
.gd-box h2{font-size:26px;line-height:1.18;margin:12px 0 14px}.gd-box h2 a{color:var(--ink);text-decoration:none}
.gd-nums{display:flex;flex-wrap:wrap;gap:28px}.gd-n{font-size:42px;font-weight:800;color:var(--navy);line-height:1}.gd-nl{font-size:14px;color:#4B5563;margin-top:6px;max-width:260px}
.gd-more{display:inline-block;margin-top:16px;font-weight:700}
.gd-last{border-top:1px solid var(--line);margin-top:14px;padding-top:12px;font-size:15px;line-height:1.5;color:#374151}
.gd-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:24px;margin-top:14px}
.gd-col{display:flex;flex-direction:column;gap:10px}.gd-ct{font-size:13px;font-weight:800;letter-spacing:.12em;text-transform:uppercase}
.gd-story{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px;color:var(--ink);font-weight:700;line-height:1.35;text-decoration:none}.gd-story:hover{border-color:#B9C2D3}
.gd-tools{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between}
.gd-tools div:last-child{display:flex;flex-wrap:wrap;gap:10px}.gd-tools a.gd-btn{background:#0B1530}
.rc-hero{display:flex;flex-wrap:wrap;gap:36px;align-items:flex-end;margin:10px 0 36px}
.rc-hero>div:first-child{flex:1 1 480px;min-width:0}.rc-hero h1{font-family:Georgia,"Times New Roman",serif;font-size:clamp(32px,4.4vw,48px);line-height:1.08;margin:10px 0 14px}
.rc-trio{flex:0 1 420px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border:2px solid var(--ink);background:#fff}
.rc-trio>div{padding:16px 14px;border-right:1px solid var(--ink)}.rc-trio>div:last-child{border-right:0}
.rc-big{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:30px;font-weight:700;font-variant-numeric:tabular-nums}.rc-l{font-size:13px;color:#4B5563}
.rc-mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:13px;color:#4B5563;letter-spacing:.04em}
.rc-team{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px;margin:8px 0 34px}
.rc-team>div{background:#fff;border:1px solid var(--line);padding:18px}
.rc-table{min-width:760px;border-top:2px solid var(--ink)}
.rc-r{display:grid;grid-template-columns:70px 110px minmax(0,1fr) 64px 170px 84px;gap:12px;align-items:center;padding:12px 4px;border-bottom:1px solid var(--line);font-size:15px}
.rc-r .res{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:700}.rc-r .res.hit{color:var(--navy)}.rc-r .res.miss{color:var(--red)}.rc-r .res.open{color:#4B5563}
.nn-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:20px;margin-top:14px}
.nn-fig{display:flex;flex-direction:column;gap:8px;text-decoration:none;color:var(--ink);font-weight:700;line-height:1.35}
.nn-fig img{width:100%;height:auto;border-radius:10px;display:block}.nn-fig:hover span{text-decoration:underline}
.gd-new{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px;margin-top:14px}
.gd-card{display:flex;flex-direction:column;gap:10px;background:#fff;border:1px solid var(--line);border-top:4px solid var(--navy);border-radius:12px;padding:20px 22px;color:var(--ink);text-decoration:none}
.gd-card.sabres{border-top-color:#0B1530}.gd-card:hover{border-color:#B9C2D3;color:var(--ink)}.gd-card:hover .gd-ctl{text-decoration:underline}
.gd-cmeta{display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:12px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#4B5563}
.gd-cmeta .new{background:var(--red);color:#fff;border-radius:4px;padding:2px 7px}
.gd-cn{font-size:40px;font-weight:800;color:var(--navy);line-height:1}.gd-cnl{font-size:14px;color:#4B5563;line-height:1.4}
.gd-ctl{font-size:20px;font-weight:800;line-height:1.25}.gd-cd{font-size:15px;color:#374151;line-height:1.45;margin:0}
.rc-r small{display:block;color:#4B5563;font-size:12.5px}
.rc-big{white-space:nowrap}@media(max-width:600px){.rc-trio .rc-big{font-size:22px}.rc-trio>div{padding:12px 10px}}
"""


def _when(start_utc):
    t = datetime.strptime(start_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(ET)
    h = t.strftime("%-I:%M")
    return f"{t.strftime('%a.')} {t.strftime('%b.')} {t.day} · {h} {'p.m.' if t.hour >= 12 else 'a.m.'} ET"


def load_games(now=None):
    """Remaining games, soonest first, dropping any that started more than 4 hours before `now`."""
    if not SCHEDULE.exists():
        return []
    now = now or datetime.now(timezone.utc)
    cut = (now - timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return [g for g in json.loads(SCHEDULE.read_text())["games"] if g["start_utc"] > cut]


def ledger_frame(m):
    """Ledger rows with team, graded flag and 'right side' flag. A call is right when the side we gave more than 50% happened."""
    m = m.copy()
    m["team"] = m.sport.map(TEAM_OF_SPORT)
    m["prob"] = m.probability.astype(float)
    m["graded"] = m.outcome.astype(str).isin(["0", "1", "0.0", "1.0"])
    out = pd.to_numeric(m.outcome, errors="coerce")
    m["right"] = m.graded & (((m.prob > .5) & (out == 1)) | ((m.prob < .5) & (out == 0)))
    return m


def record(m):
    g = m[m.graded]
    br = float(pd.to_numeric(g.brier, errors="coerce").mean()) if len(g) else None
    by = {t: (int(g[g.team == t].right.sum()), int((g.team == t).sum())) for t in ("Bills", "Sabres")}
    return dict(n=len(g), right=int(g.right.sum()), brier=br, by=by)


def _art_date(a):
    return datetime.strptime(a[2], "%Y-%m-%d").date()


def _team(a):
    return "Sabres" if a[3].lower().startswith("sabres") else "Bills"


def _title(texts, slug):
    return re.match(r"# (.+)", texts[slug]).group(1)


def share_images(articles):
    """[(article, png file name)] newest first: stories with a "Number of the Night" image in reports/share/."""
    out = []
    for a in articles:
        f = ROOT / "reports" / "share" / f"{Path(a[1]).stem}.png"
        if f.exists():
            out.append((a, f.name))
    return out


def copy_share_images(site, articles):
    d = site / "numbers"
    d.mkdir(exist_ok=True)
    for a, name in share_images(articles):
        shutil.copy(ROOT / "reports" / "share" / name, d / name)


def _night_fig(a, name, texts, up=""):
    alt = html.escape(f"Number of the Night: {_title(texts, a[0])}")
    return (f'<a class="nn-fig" href="{up}analysis/{a[0]}.html"><img src="{up}numbers/{name}" alt="{alt}" width="1200" height="675" loading="lazy">'
            f'<span>{html.escape(_title(texts, a[0]))}</span></a>')


def build_numbers(articles, texts, page, site):
    copy_share_images(site, articles)
    figs = "".join(_night_fig(a, n, texts, "../") for a, n in share_images(articles))
    body = ('<div class="kicker">Number of the Night</div><h1>One number from every game</h1>'
            '<p class="dek">The stat that told the story, from each of our recaps. Every number comes from the story it links to.</p>'
            f'<div class="nn-grid">{figs or "<p>None yet.</p>"}</div>')
    (site / "numbers" / "index.html").write_text(page("Number of the Night | Buffalo Quant Desk", body, "", 1))


def _new_card(a, texts, today):
    """A story card for the top of the home page: team, date, headline number (from its hero file), title, summary."""
    hj = ROOT / "reports" / a[1].replace(".md", ".hero.json")
    num = ""
    if hj.exists():
        n, l = json.loads(hj.read_text())["big"][0]
        num = f'<div><div class="gd-cn">{html.escape(str(n))}</div><div class="gd-cnl">{html.escape(l)}</div></div>'
    d = _art_date(a)
    flag = '<span class="new">New</span>' if (today - d).days <= 2 else ""
    return (f'<a class="gd-card {_team(a).lower()}" href="analysis/{a[0]}.html"><div class="gd-cmeta">'
            f'<span>{"NHL" if _team(a) == "Sabres" else "NFL"} · {_team(a)} · {d.strftime("%b.")} {d.day}</span>{flag}</div>'
            f'{num}<div class="gd-ctl">{html.escape(_title(texts, a[0]))}</div><p class="gd-cd">{html.escape(a[4])}</p></a>')


NEW_ON_HOME = 3   # newest stories shown as cards right under the record strip


def _call_for(m, game):
    c = m[(m.game_id == game["ledger_game_id"]) & (m.metric == "BUF_win")]
    return c.iloc[-1] if len(c) else None


def _preview_for(articles, game):
    day = datetime.strptime(game["start_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(ET).date()
    for a in articles:
        if _team(a) == game["team"] and any(w in a[0] for w in PREVIEW_WORDS) and day - timedelta(days=3) <= _art_date(a) <= day:
            return a
    return None


def _matchup(g):
    return f"{g['team']} vs. {g['opp']}" if g["home"] else f"{g['team']} at {g['opp']}"


def _call_html(m, articles, g):
    c = _call_for(m, g)
    when = "kickoff" if g["league"] == "NFL" else "puck drop"
    pv = _preview_for(articles, g)
    btn = f'<a class="gd-btn" href="analysis/{pv[0]}.html">Read the preview</a>' if pv else '<a class="gd-btn" href="ledger.html">See every call</a>'
    if c is not None:
        return (f'<div class="gd-k">Our call</div><div class="gd-p">{g["team"]} {c.prob:.0%}</div>'
                f'<p>{html.escape(c.claim_text)}. Logged {c.created_at_utc} UTC, before {when}. Graded after the game, hit or miss.</p>{btn}')
    return (f'<div class="gd-k">Our call</div><div class="gd-p">Posts before {when}</div>'
            f'<p>Every call is timestamped on the Ledger before the game and graded after it. Misses stay up.</p>{btn}')


def build_home(articles, texts, m, page, site):
    m = ledger_frame(m)
    games = load_games()
    rec = record(m)
    nxt = games[0] if games else None
    other = next((g for g in games if nxt and g["team"] != nxt["team"]), None)

    if nxt:
        top = (f'<section class="gd-next"><div class="wrap"><div style="flex:1 1 480px;min-width:0">'
               f'<span class="gd-tag">{nxt["league"]} · {nxt["team"]}</span><span class="gd-up">Next up</span>'
               f'<h1 id="gd-title">{html.escape(_matchup(nxt))}</h1><p class="gd-when" id="gd-when">{_when(nxt["start_utc"])}</p></div>'
               f'<div class="gd-call">{_call_html(m, articles, nxt)}</div></div></section>')
    else:
        top = ""
    br = f"{rec['brier']:.3f}" if rec["brier"] is not None else "–"
    strip = (f'<div class="gd-rec"><div class="wrap"><b>Our record: {rec["right"]} right, {rec["n"] - rec["right"]} wrong</b>'
             f'<span>{rec["n"]} graded calls · Bills {rec["by"]["Bills"][0]}-{rec["by"]["Bills"][1] - rec["by"]["Bills"][0]}'
             f' · Sabres {rec["by"]["Sabres"][0]}-{rec["by"]["Sabres"][1] - rec["by"]["Sabres"][0]}</span>'
             f'<span class="mono">Accuracy score {br} (coin flip 0.250, lower is better)</span><a href="ledger.html">Every call &rarr;</a></div></div>')

    # last result: the latest graded "Buffalo wins" call, with its recap if we wrote one
    wins = m[m.graded & (m.metric == "BUF_win")]
    last_html, used = "", set()
    if len(wins):
        r = wins.iloc[-1]
        stamp = "hit" if r.right else "miss"
        game_day = datetime.strptime(str(r.resolves_at_utc)[:10], "%Y-%m-%d").date() - timedelta(days=1)
        recap = next((a for a in articles if _team(a) == r.team and "postgame" in a[0] and _art_date(a) >= game_day), None)
        nums = ""
        if recap:
            used.add(recap[0])
            hj = ROOT / "reports" / recap[1].replace(".md", ".hero.json")
            if hj.exists():
                big = json.loads(hj.read_text())["big"][:2]
                nums = '<div class="gd-nums">' + "".join(f'<div><div class="gd-n">{n}</div><div class="gd-nl">{html.escape(l)}</div></div>' for n, l in big) + "</div>"
            head = f'<a href="analysis/{recap[0]}.html">{html.escape(_title(texts, recap[0]))}</a>'
            more = f'<a class="gd-more" href="analysis/{recap[0]}.html">Read the recap &rarr;</a>'
        else:
            head, more = html.escape(f"{r.claim_text}: {r.actual_value}"), ""
        last_html = (f'<article class="gd-box big"><div class="gd-head"><span class="gd-k">Last result · {"NHL" if r.team == "Sabres" else "NFL"} · {r.team}</span>'
                     f'<span class="gd-stamp {stamp}">Our {r.prob:.0%} call: {stamp.upper()}</span></div><h2>{head}</h2>{nums}{more}</article>')
    side = ""
    if other:
        prev = m[m.graded & (m.team == other["team"])]
        last_line = ""
        if len(prev):
            gid = prev.iloc[-1].game_id
            gm = prev[prev.game_id == gid]
            w = gm[gm.metric == "BUF_win"]
            score = f"Last time: {w.iloc[-1].actual_value}." if len(w) else "Last graded game:"
            hits = int(gm.right.sum())
            verdict = "Both calls hit." if (len(gm) == 2 and hits == 2) else f"{hits} of {len(gm)} call{'s' if len(gm) != 1 else ''} hit."
            last_line = f'<div class="gd-last"><b>{html.escape(score)}</b> {verdict}</div>'
        side = (f'<article class="gd-box side"><div class="gd-head"><span><span class="gd-tag" style="background:var(--navy);color:#fff">{other["league"]} · {other["team"]}</span>'
                f'<span class="gd-up" style="color:#4B5563">After that</span></span></div>'
                f'<h2>{html.escape(_matchup(other))}</h2><p style="margin:0;color:#374151">{_when(other["start_utc"])}</p>{last_line}</article>')

    # the newest stories, as cards near the top; skip the preview the headline already links and the recap shown above
    hero_pv = _preview_for(articles, nxt)[0] if nxt and _preview_for(articles, nxt) else None
    fresh = [a for a in articles if a[0] not in used and a[0] != hero_pv][:NEW_ON_HOME]
    used |= {a[0] for a in fresh}
    if hero_pv:
        used.add(hero_pv)
    today = datetime.now(ET).date()
    new_html = ('<section><div class="shead"><h2>New on the desk</h2><a href="analysis/">All stories &rarr;</a></div>'
                f'<div class="gd-new">{"".join(_new_card(a, texts, today) for a in fresh)}</div></section>') if fresh else ""

    latest = {}
    for a, name in share_images(articles):
        if a[0] not in used:
            latest.setdefault(_team(a), (a, name))
    night = ""
    if latest:
        used |= {a[0] for a, _ in latest.values()}   # each story shows once on the home page
        night = ('<section><div class="shead"><h2>Number of the Night</h2><a href="numbers/">Every one &rarr;</a></div>'
                 '<div class="nn-grid">' + "".join(_night_fig(a, n, texts) for t in ("Bills", "Sabres") if t in latest for a, n in [latest[t]])
                 + '</div></section>')
    cols = ""
    for t in ("Bills", "Sabres"):
        recaps = [_art_date(a) for a in articles if _team(a) == t and "postgame" in a[0]]
        latest_recap = max(recaps) if recaps else None
        # a preview drops off once a later recap is out: the recap carries the graded call
        stale = lambda a: any(w in a[0] for w in PREVIEW_WORDS) and latest_recap is not None and _art_date(a) <= latest_recap
        picks = [a for a in articles if _team(a) == t and a[0] not in used and not stale(a)][:3]
        cols += (f'<div class="gd-col"><div class="gd-ct" style="color:{"var(--navy)" if t == "Bills" else "#0B1530"}">{t}</div>'
                 + "".join(f'<a class="gd-story" href="analysis/{a[0]}.html">{html.escape(_title(texts, a[0]))}</a>' for a in picks) + "</div>")

    games_js = json.dumps([{**g, "title": _matchup(g), "when": _when(g["start_utc"])} for g in games[:8]])
    # The page is static; if it was built before the listed game started, move the headline to the next game in the browser.
    js = (f"<script>(()=>{{const G={games_js};const now=Date.now()-4*3600e3;const g=G.find(x=>Date.parse(x.start_utc)>now);"
          f"if(!g||!G.length||g===G[0])return;const t=document.getElementById('gd-title'),w=document.getElementById('gd-when');"
          f"if(t&&w){{t.textContent=g.title;w.textContent=g.when;}}}})();</script>")
    body = f"""{top}{strip}<div class="wrap">
{new_html}
<section><div class="gd-row">{last_html}{side}</div></section>
{night}
<section><div class="shead"><h2>Latest</h2><a href="analysis/">All {len(articles)} stories &rarr;</a></div><div class="gd-cols">{cols}</div></section>
<section class="gd-box gd-tools"><div><b style="font-size:18px">Look up any player</b><div style="color:#4B5563">Player cards for NHL and NFL players, updated after each game.</div></div>
<div><a class="gd-btn" href="cards/index.html">NHL player cards</a><a class="gd-btn" href="cards/nfl/index.html">NFL player cards</a></div></section>
</div>{js}"""
    (site / "index.html").write_text(page("Buffalo Quant Desk | Bills and Sabres analytics", body, "Home", full=True))
    return dict(next=nxt, other=other, record=rec)


def build_ledger(m, page, site):
    if m.empty:
        (site / "ledger.html").write_text(page("The Ledger | Buffalo Quant Desk", "<h1>The Ledger</h1><p>No calls logged yet.</p>", "Ledger"))
        return
    m = ledger_frame(m)
    rec = record(m)
    games = load_games()
    wrong = rec["n"] - rec["right"]
    br = f"{rec['brier']:.3f}" if rec["brier"] is not None else "–"
    hero = (f'<div class="rc-hero"><div><div class="rc-mono">THE LEDGER · BILLS AND SABRES</div>'
            f'<h1>We call every game before it starts. {rec["right"]} right, {wrong} wrong, all still posted.</h1>'
            f'<p class="dek" style="margin:0">Each prediction gets a probability and a timestamp before the game, then a grade after. '
            f'Nothing gets deleted or edited. {rec["n"]} graded calls is still a small sample.</p></div>'
            f'<div class="rc-trio"><div><div class="rc-big">{rec["n"]}</div><div class="rc-l">calls graded</div></div>'
            f'<div><div class="rc-big">{rec["right"]}-{wrong}</div><div class="rc-l">right side won</div></div>'
            f'<div><div class="rc-big">{br}</div><div class="rc-l">accuracy score (coin flip 0.250, lower is better)</div></div></div></div>')
    team = ""
    for t in ("Bills", "Sabres"):
        r_, n_ = rec["by"][t]
        g = next((x for x in games if x["team"] == t), None)
        c = _call_for(m, g) if g else None
        if not g:
            nxt = "No game scheduled."
        elif c is not None:
            nxt = f"Next: {_matchup(g)}, {_when(g['start_utc'])}. Our call: {t} {c.prob:.0%}."
        else:
            nxt = f"Next: {_matchup(g)}, {_when(g['start_utc'])}. Call posts before {'kickoff' if t == 'Bills' else 'puck drop'}."
        team += f'<div><div class="rc-mono">{t.upper()} CALLS</div><div class="rc-big" style="font-size:36px;margin:6px 0">{r_}-{n_ - r_}</div><div style="color:#374151">{html.escape(nxt)}</div></div>'
    opn = m[~m.graded]
    for r in opn.itertuples():
        team += (f'<div><div class="rc-mono">STILL OPEN · {r.id}</div><div class="rc-big" style="font-size:36px;margin:6px 0">{r.prob:.0%}</div>'
                 f'<div style="color:#374151">{html.escape(r.claim_text)}</div></div>')
    rows = []
    for r in m.iloc[::-1].itertuples():
        if r.graded:
            cls, lab = ("hit", "✓ HIT") if r.right else ("miss", "✕ MISS")
            res = html.escape(str(r.actual_value))
        else:
            cls, lab, res = "open", "OPEN", "Not graded yet"
        rows.append(f'<div class="rc-r"><span class="rc-mono">{r.id}</span><b>{"NHL" if r.team == "Sabres" else "NFL"} · {r.team}</b>'
                    f'<span>{html.escape(r.claim_text)}<small>logged {r.created_at_utc}</small></span>'
                    f'<span class="rc-mono" style="color:var(--ink);font-size:15px">{r.prob:.0%}</span><span>{res}</span><span class="res {cls}">{lab}</span></div>')
    body = f"""{hero}<div class="rc-team">{team}</div>
<div class="shead"><h2>Every receipt</h2><a href="ledger/predictions.csv">Download the CSV &rarr;</a></div>
<p class="small" style="margin:4px 0 12px">Newest first. A call is right when the side we gave more than 50% happened.</p>
<div class="tablewrap" style="overflow-x:auto"><div class="rc-table">{"".join(rows)}</div></div>
<h2>How grading works</h2><ul class="rules">
<li><b>Before the game or it doesn't count.</b> The system rejects any call logged after kickoff or puck drop.</li>
<li><b>Probabilities, not hot takes.</b> A 70% call should come true about 70% of the time.</li>
<li><b>Accuracy score</b> (Brier score) = (probability &minus; outcome)&sup2;, averaged. 0 is perfect, 0.25 is a coin flip.</li>
<li><b>Benchmarks</b> are a naive baseline and public models. Never betting lines.</li>
<li><b>Append-only.</b> Corrections are new rows that reference the old one. The full record is downloadable as <a href="ledger/predictions.csv">CSV</a>.</li></ul>"""
    (site / "ledger.html").write_text(page("The Ledger | Buffalo Quant Desk", body, "Ledger"))
