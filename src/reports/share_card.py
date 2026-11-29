"""Share image ("number of the night") for a published story: 1200x675 PNG for X, drawn only from the story's hero JSON.

The hero JSON is written by the story's generator and is covered by the story's review (Final reproduces it byte for byte),
so this card adds no new claims: the big number and its label are hero["big"][0], the second line is hero["note"].

  PYTHONPATH=. python3 -m src.reports.share_card reports/<story>.md --team Sabres --date "Nov. 27"
writes reports/share/<story>.png.
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from src.db import ROOT

OUT = ROOT / "reports" / "share"
THEMES = {"Bills": dict(bg="#00338D", ink="#FFFFFF", sub="#DCE3F5", tag="#FFB3BD"),
          "Sabres": dict(bg="#0B1530", ink="#FFFFFF", sub="#C9D6F2", tag="#FCB514")}
W, H, DPI = 12, 6.75, 100   # 1200 x 675


def _font():
    names = {f.name for f in font_manager.fontManager.ttflist}
    return "Inter" if "Inter" in names else "DejaVu Sans"


def _wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur] if cur else lines


def render(story_md, team, date_label, out=None):
    story_md = Path(story_md)
    hero = json.loads(story_md.with_suffix("").with_suffix(".hero.json").read_text()) if story_md.name.endswith(".md") else None
    if hero is None:
        raise ValueError("pass the story's .md path")
    big, label = hero["big"][0]
    t = THEMES[team]
    fam = _font()
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(t["bg"])
    fig.text(0.053, 0.89, "NUMBER OF THE NIGHT", color=t["ink"], fontsize=15, fontweight="bold", family=fam)
    fig.text(0.947, 0.89, f"{team.upper()} · {date_label.upper()}", color=t["tag"], fontsize=14, fontweight="bold", family=fam, ha="right")
    size = 230 if len(str(big)) <= 3 else 190 if len(str(big)) <= 5 else 150 if len(str(big)) <= 8 else 110
    fig.text(0.045, 0.60, str(big), color=t["ink"], fontsize=size, fontweight="heavy", family=fam, va="center")
    lab = _wrap(str(label), 46)
    note = _wrap(str(hero.get("note", "")), 64)
    if len(note) > 1 and len(note[-1].split()) == 1:   # no single orphaned word on the last line
        note = _wrap(str(hero.get("note", "")), 58)
    if len(lab) > 2 or len(note) > 3:
        raise ValueError(f"hero text too long for a share card ({len(lab)} label lines, {len(note)} note lines): shorten the hero")
    y = 0.36
    fig.text(0.053, y, "\n".join(lab), color=t["ink"], fontsize=26, fontweight="bold", family=fam, va="top", linespacing=1.15)
    fig.text(0.053, y - 0.075 * len(lab) - 0.015, "\n".join(note), color=t["sub"], fontsize=17, family=fam, va="top", linespacing=1.35)
    fig.text(0.947, 0.075, "BUFFALO QUANT DESK", color=t["ink"], fontsize=15, fontweight="bold", family=fam, ha="right")
    fig.text(0.947, 0.04, "buffaloquant.com", color=t["sub"], fontsize=12, family=fam, ha="right")
    OUT.mkdir(parents=True, exist_ok=True)
    out = Path(out) if out else OUT / f"{story_md.stem}.png"
    fig.savefig(out, dpi=DPI, facecolor=t["bg"], metadata={"Software": None})
    plt.close(fig)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story_md")
    ap.add_argument("--team", required=True, choices=sorted(THEMES))
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    print(render(a.story_md, a.team, a.date))
