"""Game Notes: the stat sheet behind a story, for our own social posts. One page per story at /notes/<story-stem>.html.

Every stat line must appear word for word in the story it comes from (already reviewed), and the call and record come from
the Ledger CSVs, so a notes page adds no new numbers. The one-liner is new wording, so notes go through the same review gate
as stories (python3 scripts/review.py ... reports/gamenotes/<stem>-notes.md) and the site publishes them only when it says READY.
"""
import re
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from src.db import ROOT

OUT = ROOT / "reports" / "gamenotes"   # reports/notes holds Streak Watch internal tip sheets: never published


def _flat(text):
    return re.sub(r"\s+", " ", re.sub(r"[*_]", "", text))


def ledger_lines(call_id):
    p = pd.read_csv(ROOT / "ledger" / "predictions.csv")
    g = pd.read_csv(ROOT / "ledger" / "grades.csv")
    c = p[p.id == call_id].iloc[0]
    before = p[p.created_at_utc < c.created_at_utc].merge(g, left_on="id", right_on="prediction_id")
    before = before[before.graded_at_utc < c.created_at_utc]
    right = int((((before.probability > .5) & (before.outcome == 1)) | ((before.probability < .5) & (before.outcome == 0))).sum())
    team = "Sabres" if c.sport == "NHL" else "Bills"
    t = datetime.strptime(c.created_at_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(ZoneInfo("America/New_York"))
    when = f"{t.strftime('%-I:%M')} {'p.m.' if t.hour >= 12 else 'a.m.'} ET, {t.strftime('%b.')} {t.day}"
    assert c.created_at_utc < c.resolves_at_utc
    gr = g[g.prediction_id == call_id]
    if len(gr):
        o = gr.iloc[-1]
        hit = (c.probability > .5 and o.outcome == 1) or (c.probability < .5 and o.outcome == 0)
        score = re.sub(r"\s*\((REG|OT|SO)\)$", lambda m: {"REG": "", "OT": ", overtime", "SO": ", shootout"}[m.group(1)], str(o.actual_value))
        verdict = "no side (a 50% call)" if c.probability == .5 else ("hit" if hit else "miss")
        result = f"Result: {verdict} ({score})."
    else:
        result = "Graded after the game, hit or miss."
    return (f"**Our call:** {team} {c.probability:.0%} ({call_id}), logged at {when}, before the game. {result}",
            f"**Our record going in:** {right} of {len(before)} graded calls, where the side we favored won.")


def write(story_md, story_slug, title, oneliner, points, call_id=None, kind="Pregame"):
    """points: (label, stat, context): stat and context copied word for word from the story; label names the team or
    player the line is about, so each line reads on its own when posted. kind: "Pregame" or "Postgame"."""
    story = Path(story_md)
    flat = _flat(story.read_text())
    for _, stat, ctx in points:
        for s in (stat, ctx):
            assert _flat(s) in flat, f"not in {story.name}: {s}"   # word for word
    lines = [f"<!-- story: {story.name} -->", f"# {kind} notes: {title}", "",
             f"**The one-liner:** {oneliner}", "", "## Three numbers", ""]
    for i, (label, stat, ctx) in enumerate(points, 1):
        lines += [f"{i}. **{label}:** {stat} {ctx}", ""]
    if call_id:
        call, rec = ledger_lines(call_id)
        lines += ["## The call", "", f"- {call}", f"- {rec}", ""]
    lines += ["## Where the numbers come from", "",
              f"The {len(points)} numbers above come from public play-by-play, run through our own code, and appear in the full story: "
              f"[read it here](../analysis/{story_slug}.html)."
              + (" The call and the record come from our [Ledger](../ledger.html), where every call is logged before the game and graded after."
                 if call_id else "")
              + " Share any stat with a link to buffaloquant.com. No betting content.", ""]
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{story.stem}-notes.md"   # its own name: the review gate keys records by file name
    out.write_text("\n".join(lines))
    return out
