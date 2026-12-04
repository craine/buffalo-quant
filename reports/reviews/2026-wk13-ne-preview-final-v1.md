# Stage-4 final check (Quant): 2026-wk13-ne-preview, version 1

**Verdict: PASS.** The story can go out as committed (HEAD 3987f39e). There are two logger fixes to make before Sunday's run. They don't change the story text.

Scope: `git diff 754b346d..HEAD`. I worked read-only. The DB was opened with `mode=ro` (src.db.connect was monkeypatched in a scratch copy of the repo), Python ran with `-B`, and the logger wasn't run. Scratch: /tmp/qa-ne/final-v1/ (run_gen.py, indep.py, indep2.py, gen.log).

## Issues

1. **SHOULD FIX before Sunday (logger): wrong version tag on the Maye-plays path.** `src/ledger/log_bills_ne_wk13.py` hard-codes `"points-win-v0.1+qb"`, so `--maye-plays` would log the unadjusted 60% under the +qb version.
   Fix: `"points-win-v0.1+qb" if out else "points-win-v0.1"`.
2. **SHOULD FIX (logger): both flags are accepted.** Passing `--maye-out --maye-plays` together silently logs Maye-out.
   Fix: `if ("--maye-out" in sys.argv) == ("--maye-plays" in sys.argv): raise SystemExit("pass exactly one of --maye-out / --maye-plays")`.
3. **NIT (rule 5, stat-heads only): two numbers are typed in, not computed.** "without it the call is about 68%" and "dropping those games moves the call by about 1 point" don't come from code. I confirmed the first independently (67.6%). The v1 Quant got 69.0 vs 70.0 for the second.
   Fix: compute both in the generator (e.g. `1 - pm.win_chance(pn0 + qe['team'], pb0, pairs)`) and pin them, or leave as is, since both are confirmed.
4. **NIT:** "in backup Tommy DeVito's only start, in Week 12, it gained +0.23" is based on 25 dropbacks, and the count isn't shown. Fix: "...gained +0.23 a dropback, on 25 dropbacks". Optionally also say "his only start this season".
5. **INFO:** the working tree has uncommitted changes to reports/reviews/2026-wk13-ne-preview-editor.md and reports/reviews/2026-wk13-ne-preview.json, which aren't mine. Make sure the review-gate JSON committed with this check covers the exact final text.

## Verified
1. **Reproducibility.** I re-ran the generator in a copy against the read-only DB. The md, hero JSON and bills-ne-wk13-preview.png came out **byte-identical** to the committed files. The CHECK and PINS asserts all passed, including the 2026 pbp fingerprint (30878, -282.0167).
2. **Numbers, recomputed independently:**
   - Win chance: with Maye 26.34 / 23.61, giving 0.601. Adjusted 27.19 / 21.16, giving **0.7005**. I re-ran the pair replay myself and got the same. The difference is 9.9 points, which supports "about 10 percentage points". Without the opponent term it's 0.676.
   - qb_effect: −2.45 (SE 0.42), +0.85, 648 games (pinned). My own starter flags give 651/3294 before the merge with the points frame, which is consistent. NE 2026 is flagged as a backup start only in Week 12.
   - qb_adjust_test, with my own flags: fit 2019-23 gives −2.5235 / +0.1028. On 675 games, 233 had a backup starting. Brier 0.2232 → 0.2199 overall and 0.2302 → 0.2206 on the backup games. That matches exactly, so "more accurate with it than without" holds.
   - NE by QB, all snaps: Maye 323 at +0.130, others 66 at −0.086 (DeVito 65 + one other). Week 12 non-Maye: 25 dropbacks, all T.DeVito (00-0038476), at +0.226. Week 10: Maye 5, DeVito 31.
   - Stretches at WP 10-90%: BUF pass defense +0.067 (17th, n 122), +0.239 (30th, n 94), −0.321 (1st, n 121). NE pass offense +0.015 (20th), +0.418 (1st, n 71), −0.002 (19th). On all snaps, BUF Weeks 8-12 is also 1st, so the hero's "1st" holds either way.
   - Week 4 NE: +0.278 on 42 dropbacks.
   - Pass call: BUF offense +0.147 (7th), NE defense +0.081 (23rd), league +0.038. BUF above zero in 9 of 11 games; NE allowed above zero in 9 of 11. 66% is pinned.
   - Injuries match reports/injuries/2026-wk13-buf-ne-thursday.json: NE DNP Wed/Thu Barmore, Elliss, Maye; 8 NE players limited Thursday; BUF Cook DNP Thursday, Benford and Sanders limited.
   - Weather matches the NWS JSON: 4-7 PM ET, 42-43°F, wind ≤5 mph, gusts ≤9 mph from 21Z, PoP ≤3%. Updated 09:13Z Friday.
3. **Editor reorder.** It's clean and doesn't change meaning:
   - "That gives the 70%" now follows the adjusted projections and the replay of the misses, which is correct.
   - "How we checked it" now clearly separates the backup-QB test (233 games) from the base-model test (7.5 vs 7.9, 64% of 673).
   - "Counting every snap" correctly labels the 323/66 split as unfiltered.
   - The lede, "up from 60% with him", is conditional and accurate.
4. **Logger** (code read, not run):
   - It refuses to run without --maye-out or --maye-plays.
   - It asserts (0.70, 0.66) for Maye out and (0.60, 0.66) for Maye playing. Both match the pins.
   - model_version is points-win-v0.1+qb, but see issue 1.
   - The claim texts match the story's two calls. The Patriots passing call is gone.
   - ledger/predictions.csv has no BUF_win or BUF_pass_epa_pos row for 2026_13_BUF_NE. Only P0028, the earlier Allen season-long call, shares the game id. Nothing has been logged.
5. **Brand.** None of the banned phrases appear, and there are no betting terms ("favored" refers to the model's pick in the backtest, as before). The version-1 box and the Ledger line agree: not logged yet, logged Sunday morning before kickoff, changes go in a separate dated update.
6. **Share image.** reports/share/2026-wk13-ne-preview.png reads "70%" / "Buffalo's chance to win at New England with Drake Maye out, per our model" / "Version 1 (Friday). With Maye, the same model would say 60%. Other injuries aren't counted." That matches the hero exactly. Its sha256 b910bba1... matches published_images.json. The chart's 68fa456f... also matches.
