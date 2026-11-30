# Editor review: Sabres at Oilers preview (Dec. 1, 2026)

**One-sentence version:** Edmonton doesn't make many chances but has been finishing them better than anyone, that almost never lasts,
and our model, which ignores the hot finishing, still gives the Oilers the edge at home: Sabres 44%.

## Verdict: needs edits (FAIL for now)

The story is strong: the angle is clear, the "Will it last?" section earns its place, the "where the number comes from" paragraph has
real examples, and no banned phrases appear ("lopsided", "the home kind", "go the other way", "in reverse", "good end/bad end": none).
No betting content. Numbers below are shown as published; the Quant's corrections (Nov. 28 games missing) must be applied first.

## Edits, most important first

1. **Game Notes point 2 doesn't stand alone.** "this well" has no referent: point 2 is about Edmonton *under*-finishing in past seasons.
   - Replace: `Teams that finish this well in the first half of a season have mostly come back to average in the second.`
   - With: `Teams that finish as well as Edmonton has this season have mostly come back to average in the second half.`
   (Change it in `src/reports/notes_sabres_edm_dec1.py`, the second string of the "Edmonton history" tuple. The story lead can keep its
   wording, where "this well" follows the +22.)

2. **Chart title is hard to parse** (it's the screenshot that travels).
   - Replace: `No team scores more beyond what its chances are worth than Edmonton`
   - With: `Edmonton scores more beyond what its chances are worth than any NHL team`
   Same change in the story's image alt text (line 11).

3. **Chart arrow label doesn't read alone.** "+0.76 a game" of what?
   - Replace: `f"+{e.fin:.2f} a game"`  → `f"+{e.fin:.2f} goals a game\nbeyond its chances"`

4. **Lead: bare decimals look like stats.**
   - Replace: `the next best is +0.56 a game to Edmonton's +0.76.`
   - With: `Edmonton is 0.76 goals a game beyond its chances; the next-best team is 0.56.`
   (Numbers update to 0.74 / 0.64 after the Quant fix.)

5. **Show how we checked it** (Charlie's rule: source, reasoning, math, and how we checked). The body never names the source or the check.
   Add after "Add those up and you get what a team's chances were worth.":
   `The shots come from the NHL's public play-by-play. We tested the shot values on a full season the model never saw (2025-26), and each season we scale them so the league's chances add up to the league's goals.`
   (Both facts are in CLAUDE.md / `src/metrics/nhl_xg.py`; no new number.)

6. **Optional, betting-adjacent wording.** "Favorite" has a betting ring even though it's the model's number.
   - `makes Edmonton the favorite at home: Sabres 44%.` → `still gives Edmonton the edge at home: Sabres 44%.`
   - `Even then, Edmonton is favored,` → `Even then, Edmonton has the edge,`

7. **Game Notes point 3:** fine, but `Tage Thompson has 17 goals` → `The Sabres' Tage Thompson has 17 goals` so it reads alone for a non-Buffalo reader.

## Checked and fine

- Headline, section headers, table header and rows (each row has team, goalie, games, save %, goals saved vs. average with rank "of 79").
- Hero lines and site dek read alone ("Buffalo's chance to win in Edmonton, our model"; "+22 goals Edmonton has scored beyond what its
  chances were worth, the most in the NHL"). Numbers must follow the Quant fix (43%, +21).
- Share image: clean, legible; will need regenerating with the corrected 43%.
- No jargon in the body; stat terms confined to "For the stat-heads".
