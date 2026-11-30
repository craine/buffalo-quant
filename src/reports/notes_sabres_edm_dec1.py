"""Game Notes for the Sabres-Oilers preview (Dec. 1, 2026). Writes reports/gamenotes/2026-12-01-sabres-edm-pregame-notes.md."""
from src.db import ROOT
from src.reports.game_notes import write

STORY = ROOT / "reports" / "2026-12-01-sabres-edm-pregame.md"


def main():
    out = write(
        STORY, "sabres-oilers-pregame-dec-1", "Sabres at Oilers, Tue. Dec. 1, 8 p.m.",
        "Edmonton makes few scoring chances but has finished them better than any team in the NHL. That has rarely lasted.",
        [("Oilers", "They don't get many scoring chances: theirs have been worth 2.71 goals a game, 27th of 32.",
          "But they've scored 3.45 a game, 4th-most, about 21 more goals than their chances were worth."),
         ("Edmonton history", "the Oilers scored 17 fewer goals than their chances were worth in 2023-24, 21 fewer in 2024-25, and about 3 more in 2025-26.",
          "The best-finishing teams in the first half of a season have mostly come back to average in the second half."),
         ("Who to watch", "Leon Draisaitl leads the NHL with 25 goals.",
          "The Sabres' Tage Thompson has 17 goals, 6th in the NHL.")])
    print(out.read_text())


if __name__ == "__main__":
    main()
