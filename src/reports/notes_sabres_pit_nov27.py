"""Game Notes for the Sabres-Penguins preview (Nov. 27, 2026). Writes reports/gamenotes/2026-11-27-sabres-pit-pregame-notes.md."""
from src.db import ROOT
from src.reports.game_notes import write

STORY = ROOT / "reports" / "2026-11-27-sabres-pit-pregame.md"


def main():
    out = write(
        STORY, "sabres-penguins-pregame-nov-27", "Penguins at Sabres, Fri. Nov. 27, 8 p.m.",
        "Pittsburgh is better than its record. The Penguins get their share of the chances; they just haven't finished their own or stopped the other team's.",
        [("Penguins", "The Penguins have 16 points, 2nd-fewest in the NHL.",
          "But they get 50% of the chances in their games, 14th in the league, more than Buffalo (48%, 22nd)."),
         ("Penguins", "they've scored about 8 fewer goals than their chances were worth (28th of 32),",
          "and their goalies have allowed about 7 more than an average goalie would (27th)."),
         ("Who to watch", "Tage Thompson has 17 goals, 5th in the NHL.",
          "Tommy Novak and Rickard Rakell lead the Penguins with 9 goals each.")],
        call_id="P0026")
    print(out.read_text())


if __name__ == "__main__":
    main()
