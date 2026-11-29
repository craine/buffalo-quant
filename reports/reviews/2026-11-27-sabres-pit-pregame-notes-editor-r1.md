# Editor review: Game Notes, Penguins at Sabres (Nov. 27) + share images

File: `reports/gamenotes/2026-11-27-sabres-pit-pregame-notes.md` (sha256 ca48df0d...d0f3), commit 90ae9aeb.
Verdict: **FAIL**. The one-liner's pronoun is wrong, and the page is published after the game without the result. Point 2's
missing subject is also an Editor issue; see the Quant report.

## Passes

- Plain English throughout. No stat terms (xG, GSAx, PDO, Corsi) in the body.
- None of Charlie's rejected phrases ("lopsided", "the home kind", "go the other way", "in reverse", "good end/bad end").
- No betting language: no odds, lines, spreads, picks, locks or over/under. "The side we favored" is used in the
  Ledger sense, not the betting sense, and the page says "No betting content."
- Structure works for a social stat sheet: one-liner, three numbers, the call, sourcing.

## Blocking issues

**1. The one-liner's "them" points at the wrong chances.** "The Penguins get their share of the chances; they just haven't
finished them or stopped them." Both "them"s refer to the Penguins' chances. A team doesn't "stop" its own chances. The
story's point is that Pittsburgh hasn't finished its own chances and its goalies haven't stopped the other team's.
- Old: `**The one-liner:** Pittsburgh is better than its record. The Penguins get their share of the chances; they just haven't finished them or stopped them.`
- New: `**The one-liner:** Pittsburgh is better than its record. The Penguins get their share of the chances; they just haven't finished their own or stopped the other team's.`

Otherwise it's accurate to the story: the story's headline is "Pittsburgh is better than its record," and the body says the
season was sunk by finishing and goaltending while the Penguins get 50% of the chances.

**2. Pregame title, post-game publication, and a missing result.** A stat sheet built from a preview can keep a pregame
title, because the numbers are as of before the game. But this page will go up after P0026 was graded a miss
(`ledger/grades.csv`: outcome 0, "BUF 3, PIT 6 (REG)", graded 2026-11-28T12:38:53Z). It still says only "Graded after, hit or
miss." Shared on social after the loss, a 51% Sabres call without its grade reads like we're hiding a miss. That cuts
against Receipts (brand rule 2). The title alone could also read as an upcoming game. Fix both:
- Title. Old: `# Game notes: Penguins at Sabres, Fri. Nov. 27, 8 p.m.` New: `# Pregame notes: Penguins at Sabres, Fri. Nov. 27, 8 p.m.`
  (or keep "Game notes" and add a line under it: `*Numbers as of before the game, from our preview.*`)
- Call line. When the call has a row in `grades.csv`, `ledger_lines` should add the grade from that row:
  - Old: `- **Our call:** Sabres 51% (P0026), logged at 7:32 p.m. ET, Nov. 27, before the game. Graded after, hit or miss.`
  - New: `- **Our call:** Sabres 51% (P0026), logged at 7:32 p.m. ET, Nov. 27, before the game. Result: miss (Penguins 6, Sabres 3).`
  - Build the score from `actual_value`. The text is then fixed by the append-only CSVs, so re-runs stay reproducible.

## Non-blocking

- Point 3 should say Thompson is a Sabre. The team-label fix in the Quant report covers this.
- Sourcing paragraph: use the Quant's replacement, which says the call and record come from the Ledger.

## Share images (viewed both PNGs)

- Sabres card (navy, gold tag) and Bills card (Bills blue `#00338D`, light-red tag): large number, bold label and lighter note
  are all readable at 1200x675. No overlaps or clipping. The note text ends well left of the "BUFFALO QUANT DESK /
  buffaloquant.com" brand block. The brand line is clear at bottom right on both.
- The Sabres note wraps a lone "miss." onto line 2. It's cosmetic, but on the miss card that's the word that matters most. A
  wrap width near 70 for the note would keep it on one line. Optional.
- "NUMBER OF THE NIGHT" fits both: Friday-night NHL and a Thursday-night NFL game.
- The Bills note matches its hero JSON. It is shorter than the story's sentence and drops the story's "by both teams"
  qualifier on the kicking-game figure. That's not this change's fault (the hero JSON was reviewed with the story), but a
  standalone X card is where the qualifier matters most. Consider it next time the hero note is written.
