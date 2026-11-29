# Quant review: Game Notes, Penguins at Sabres (Nov. 27) + share images

File: `reports/gamenotes/2026-11-27-sabres-pit-pregame-notes.md` (sha256 ca48df0d...d0f3), commit 90ae9aeb.
Verdict: **FAIL** (two blocking issues; the numbers themselves all check out).

## What checks out

**Stat lines vs. the preview** (`reports/2026-11-27-sabres-pit-pregame.md`, review READY). All six fragments appear word for
word after whitespace and `*`/`_` are flattened; the only change is the capital T on point 2.

| Notes line | Where in the preview |
|---|---|
| The Penguins have 16 points, 2nd-fewest in the NHL. / But they get 50% ... (48%, 22nd). | Lead paragraph |
| they've scored about 8 fewer goals ... (28th of 32), / and their goalies have allowed about 7 more ... (27th). | Lead paragraph (line break inside "worth (28th") |
| Tage Thompson has 17 goals, 5th in the NHL. | Who to watch (name bolded in the story) |
| Tommy Novak and Rickard Rakell lead the Penguins with 9 goals each. | Who to watch (names bolded) |

Stat-heads section agrees: PIT share 0.504 (14), G-xG -8.2 (28), xGA-GA -7.0 (27); BUF share 0.479 (22).

**Call line, re-derived from `ledger/predictions.csv`.** P0026, NHL, "Sabres beat the Penguins (any result...)", probability
0.51 -> 51%. created_at_utc 2026-11-28T00:32:32Z = 7:32:32 p.m. EST, Nov. 27. resolves_at_utc 2026-11-28T01:00:00Z = 8:00 p.m.
ET, matching the 8 p.m. puck drop in the preview and the ledger notes. Logged 27.5 minutes before puck drop. Matches.

**Record line, re-derived.** Predictions created before 00:32:32Z: P0001-P0025 (25). P0017 (season playoff call) is ungraded.
All other 24 were graded before 00:32:32Z (latest P0024/P0025 at 2026-11-27T15:55:04Z). Side favored won in 15; misses are
P0004, P0006, P0010, P0014, P0015, P0016 (favored side lost) and P0019, P0022, P0023 (we were under 50% and the Sabres won).
No 50% calls. **15 of 24.** Matches. (Win-only calls would be 9 of 13. "Graded calls" covers all types, so the line is accurate as worded.)

**Share images.** Both are 1200x675.
- `reports/share/2026-11-27-sabres-pit-postgame.png`: big "5", label and note match `2026-11-27-sabres-pit-postgame.hero.json`
  `big[0]` and `note` word for word, nothing cut off (label 2 lines, note 2 lines; caps 2 and 3). Tag "SABRES · NOV. 27":
  `raw_nhl_games` 2026020413 is PIT at BUF on 2026-11-27. Right.
- `reports/share/2026-wk12-kc-postgame.png`: big number, label and note match `2026-wk12-kc-postgame.hero.json` `big[0]` and
  `note` word for word, nothing cut off (2 and 3 lines). Tag "BILLS · NOV. 26": `raw_schedules` 2026_12_KC_BUF is Thursday
  2026-11-26, 20:20. Nov. 26, 2026 is the fourth Thursday of November (Thanksgiving). Right.
- Both parent stories are READY in the review gate, and both hero JSONs agree with their stories' text.

## Blocking issues

**1. Point 2 loses its subject.** In the preview, "they've scored ..." follows "What has sunk them is finishing and
goaltending:", so "they" is clearly Pittsburgh. In the notes it follows point 1, which ends "more than Buffalo (48%, 22nd)."
The nearest team named is Buffalo. These lines are meant to be lifted one at a time for social posts, and on its own
"They've scored about 8 fewer goals than their chances were worth" names no team. That breaks CLAUDE.md's "Every call and
label reads on its own." The same applies, more mildly, to point 3: Thompson is not said to be a Sabre.
The quote can't be reworded under the word-for-word rule, so the fix belongs in the template: add a team label
outside the quote.

- `src/reports/game_notes.py`: let each point carry a label, rendered as `{i}. **{label}:** {stat} {ctx}`, and keep the word-for-word
  assert on stat and ctx. With a label, don't capitalize the quote.
- `src/reports/notes_sabres_pit_nov27.py`: labels "Penguins", "Penguins", "Sabres and Penguins" (or "Scorers").
- Result for point 2:
  - Old: `2. **They've scored about 8 fewer goals than their chances were worth (28th of 32),** and their goalies have allowed about 7 more than an average goalie would (27th).`
  - New: `2. **Penguins:** they've scored about 8 fewer goals than their chances were worth (28th of 32), and their goalies have allowed about 7 more than an average goalie would (27th).`
  - (Any equivalent that names the Penguins before the quote is fine.)

**2. The sourcing paragraph says something untrue.** It says every number "comes from public play-by-play ... and appears in
the full story." The record (15 of 24) does not appear in the preview. The call and the record come from the Ledger, not from
play-by-play. Fix:
- Old: `Every number comes from public play-by-play, run through our own code, and appears in the full story: [read it here](../analysis/sabres-penguins-pregame-nov-27.html). Share any stat with a link to buffaloquant.com. No betting content.`
- New: `The three numbers come from public play-by-play, run through our own code, and appear in the full story: [read it here](../analysis/sabres-penguins-pregame-nov-27.html). The call and the record come from our [Ledger](../ledger.html), where every call is logged before the game and graded after. Share any stat with a link to buffaloquant.com. No betting content.`

## Publishing paths (non-blocking, but recommended)

- `reports/notes/` (internal Streak Watch tip sheets) can't publish. `build_notes` globs only `reports/gamenotes/*.md`. Nothing
  in `src/site/` or `src/site/gameday.py` reads `reports/notes`. The site copies only named PNGs, `ledger/*.csv`, hero JSON,
  schedule JSON and card JSON. Even a file copied into `gamenotes/` would need its own READY record on its exact SHA.
- Unreviewed or edited notes can't publish. `notes_ready` requires all four stages to pass, and the final SHA must match the
  current bytes. Today's status is BLOCKED, so the story link and `/notes/` page are suppressed, as intended.
- Gap: `build_notes` publishes any READY notes file without checking that its parent story is in `ARTICLES`, or that the
  story passes its own gate. Notes for a story that's pulled or not yet on the site would still publish, with a broken "read it
  here" link. Recommend: skip (or fail) unless `f"{story_stem}.md"` is an `ARTICLES` src, and run `check_reviews` first.
- Gap: `share_card.render` silently truncates the label to 2 lines and the note to 3 (`[:2]`, `[:3]`). A longer hero
  note would ship cut mid-sentence, which could change its meaning. Both current cards fit. Recommend raising an error instead of slicing.
- Share PNGs aren't shown on the site, so they're outside `published_images.json`. That's fine, but there's no freeze or record
  of what was posted to X. Consider adding them to the manifest anyway.
- Docstring nit: `src/reports/notes_sabres_pit_nov27.py` says it writes `reports/notes/2026-11-27-sabres-pit-pregame.md`.
  It actually writes `reports/gamenotes/2026-11-27-sabres-pit-pregame-notes.md`. Given that `reports/notes` is the never-publish
  folder, fix the docstring so nobody "corrects" the code to match it.
- `tests/test_share_and_notes.py`: 6 passed.
