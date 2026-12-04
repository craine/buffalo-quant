# Quant stage-4 final re-check (r2): 2026-wk13-ne-preview

**Verdict: PASS.** The blocking Maye issue is fixed and all three optional fixes are correct. Before publishing, make one one-word fix in the sentence that was edited (item A below). It doesn't need another review.

Scope: `git diff HEAD~1` (acc8af7f) and anything it touches. I worked read-only: the DB was opened with `mode=ro`, no bytecode or pytest cache was written, and the logger was not run. Scratch is in /tmp/qa-ne/final2/v.py.

## 1. Maye wording: PASS
- Lede: "He hasn't been put on injured reserve, and our data can't tell whether he'll play: the final word on who's active comes about 90 minutes before kickoff." This now claims only what our data shows (no RES status, and no way to see his game status). The second clause states the general timing of inactives. It no longer says his status "won't be known" until then, so a Friday ruling or a named starter doesn't make it false.
- Hero note: "Drake Maye was hurt in Week 10 and missed Week 12. Our data can't tell whether he plays Sunday." This is correct.
- The generator strings (`src/reports/bills_ne_preview_wk13.py` lines 243-244 and 334) match the committed md and hero.json word for word.

## 2. Optional fixes
- **"the other 66 dropbacks": PASS.** It's exact (65 DeVito plus 1 Chism trick play). The 46% is unchanged.
- **"(small samples: 71 to 128 dropbacks)": PASS on the bounds.** It's computed, not typed in: `nmin`/`nmax` are taken over all three stretches for BUF pass defense and NE passing, the same values as the chart footer. I re-derived them from raw_pbp (competitive snaps, spikes, 2-pt tries and no-plays out):
  - Weeks 1-4: BUF def 122 (4 games), NE off 128 (4 games)
  - Weeks 5-7: BUF def 94 (**2 games**), NE off 71 (3 games)
  - Weeks 8-12: BUF def 121 (5 games), NE off 81 (4 games)
  - Min 71 and max 128 match the stretches the sentence means. Labelling the 121-128 samples "small" too is conservative but acceptable.
- **grade() final-game assert: PASS.** It checks `raw_schedules.home_score` is not null, and requires exactly one row, so a bad game_id fails too. `2026_13_BUF_NE` raises "isn't final yet". Final games still grade: 2026_04_NE_BUF NE gives (1, +0.2785, 42) and 2026_12_NE_LAC NE gives (1, +0.2259, 25), the same as r1. `tests/test_pass_game_model.py` passes. Nits, not blocking: it uses an f-string instead of `query(..., params=)`, and it doesn't cross-check the pbp final score against the schedule.
- **Docstring: PASS.** "a full four-game window (in practice, week 6 on)" matches `min_week = 6`.

## 3. Nothing else changed: PASS
The only changes to the story, hero or generator are the four strings above, plus the grade() lines and the docstring. The chart PNG, metrics, clean, ingest and ledger are untouched. There are also review files: reports/reviews/2026-wk13-ne-preview-final-r1.md and the json were committed, the json has an uncommitted edit, and an untracked reviews/...-final.md exists. None of these are story content.

## A. Fix before publishing (one word, in the edited sentence; it predates this change, and I missed it in r1)
"stretches of **three** to five games": Buffalo's Weeks 5-7 stretch is only **2 games** (Week 7 bye). The body itself says "the two games right after the loss". Fix: "stretches of **two** to five games" in the generator line 265, then regenerate. No other numbers change.
