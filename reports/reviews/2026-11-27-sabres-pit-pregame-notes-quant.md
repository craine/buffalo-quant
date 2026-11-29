# Quant review, round 2: Game Notes, Penguins at Sabres (Nov. 27) + share images

File: `reports/gamenotes/2026-11-27-sabres-pit-pregame-notes.md` (sha256 1685b521...27bf), commit 3d2aaddd.
Round 1: `2026-11-27-sabres-pit-pregame-notes-quant-r1.md` (FAIL).
Verdict: **PASS**

## Round-1 blockers

1. **Point 2's subject: fixed.** Every point now carries a label outside the quote ("Penguins", "Penguins", "Who to watch"),
   and each quote is printed exactly as it is in the story, with no capitalization change. Point 2 now reads "**Penguins:**
   they've scored ...". Each line names its team when lifted on its own. Thompson's line still doesn't say "Sabres", but in a
   Sabres pregame sheet, beside a line naming the Penguins' scorers, that's acceptable.
2. **Sourcing paragraph: fixed.** Play-by-play numbers are now attributed to the story, and the call and record to the Ledger.
   The Ledger sentence appears only when there is a call.

## Re-checked on the new text

- **Quotes:** all six quoted fragments are still word for word in `reports/2026-11-27-sabres-pit-pregame.md` (asserted by
  `write()`, and re-checked by hand).
- **Call:** P0026, Sabres 51%, logged 2026-11-28T00:32:32Z = 7:32 p.m. ET, Nov. 27, before the 8 p.m. puck drop
  (resolves 01:00Z).
- **Result:** `grades.csv` P0026 has outcome 0 and actual_value "BUF 3, PIT 6 (REG)". A 0.51 call with outcome 0 is a miss.
  The "(REG)" suffix is stripped, giving "Result: miss (BUF 3, PIT 6)." This matches `raw_nhl_games` 2026020413 (BUF 3, PIT 6, REG).
- **Record:** still 15 of 24 graded before the call. Unchanged from round 1.
- **Share cards:** big[0], label and note still match each hero JSON word for word.
  - Sabres card: the note is now one line.
  - Bills card: 2 label lines, 3 note lines, no text dropped.
  - The date tags (Nov. 27; Nov. 26, Thanksgiving Thursday) are still right.
  - `render` now raises instead of truncating.
- **Publishing paths:**
  - `build_notes` now skips notes whose story isn't in `ARTICLES`.
  - It still requires READY on the exact SHA.
  - It still reads only `reports/gamenotes/`. `reports/notes/` (Streak Watch) still has no path to the site.
- **Tests:** `tests/test_share_and_notes.py` and `tests/test_review_gate.py`: 8 passed.

## Non-blocking

- `ledger_lines`: a call at exactly 0.50 would print "Result: miss" whatever the outcome. The record count excludes 0.50
  calls, so the two would disagree. No such call exists today. Consider "Result: no favorite (50%)" for that case.
- Stale comment in `write()`: "only the first letter may be capitalized below". The code no longer capitalizes anything.
- "The 3 numbers above": the three points carry more than three figures. "The stats above" would be more exact. The heading
  "Three numbers" uses a word where this sentence uses a digit.
