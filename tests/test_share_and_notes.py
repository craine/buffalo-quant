"""Share images (src/reports/share_card.py) and Game Notes (src/reports/game_notes.py)."""
import pytest
from PIL import Image

from src.db import ROOT
from src.reports import game_notes, share_card
from src.site import build

STORY = ROOT / "reports" / "2026-11-27-sabres-pit-pregame.md"


def test_share_card_is_1200_by_675(tmp_path):
    out = share_card.render(ROOT / "reports" / "2026-11-27-sabres-pit-postgame.md", "Sabres", "Nov. 27", tmp_path / "c.png")
    assert Image.open(out).size == (1200, 675)


def test_notes_refuse_a_stat_not_in_the_story(tmp_path, monkeypatch):
    monkeypatch.setattr(game_notes, "OUT", tmp_path)
    with pytest.raises(AssertionError):
        game_notes.write(STORY, "x", "t", "one-liner", [("Penguins", "The Penguins have 99 points.", "Made up.")])


def test_notes_quote_the_story_and_the_ledger(tmp_path, monkeypatch):
    monkeypatch.setattr(game_notes, "OUT", tmp_path)
    out = game_notes.write(STORY, "x", "t", "one-liner",
                           [("Penguins", "they've scored about 8 fewer goals than their chances were worth (28th of 32),",
                             "and their goalies have allowed about 7 more than an average goalie would (27th).")], call_id="P0026")
    text = out.read_text()
    assert "**Penguins:** they've scored" in text and "Sabres 51% (P0026), logged at 7:32 p.m. ET, Nov. 27" in text
    assert "Result: miss (BUF 3, PIT 6" in text
    assert "15 of 24 graded calls" in text   # the record before this call was logged


def test_unreviewed_notes_are_not_published(tmp_path, monkeypatch):
    monkeypatch.setattr(build, "NOTES", tmp_path)
    (tmp_path / "2026-01-01-x-notes.md").write_text("<!-- story: x.md -->\n# Game notes: x\n")
    assert not build.notes_ready("2026-01-01-x.md")


def test_notes_never_share_a_review_record_with_their_story(tmp_path, monkeypatch):
    monkeypatch.setattr(game_notes, "OUT", tmp_path)
    out = game_notes.write(STORY, "x", "t", "one-liner", [("Who to watch", "Tage Thompson has 17 goals, 5th in the NHL.", "Tommy Novak and Rickard Rakell lead the Penguins with 9 goals each.")])
    assert out.stem != STORY.stem


def test_internal_tip_sheets_never_publish():
    assert build.NOTES.name == "gamenotes" and game_notes.OUT.name == "gamenotes"
