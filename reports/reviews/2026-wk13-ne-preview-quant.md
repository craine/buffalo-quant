# Quant stage-2 review: 2026-wk13-ne-preview, version 1 (Maye out)

**Verdict: PUBLISH WITH FIXES.** The 70% holds up. The backup-QB adjustment reproduces exactly, it isn't materially double counted, and it improves win calls on games it wasn't built from. The snap shares, the injury list and the dropped Patriots call all check out. Two sentences need fixing before this goes out: one states facts with no source, and one makes a one-sided "understates" claim. The share image's frozen hash is also stale.

Scope: `git diff HEAD~3` (acc8af7f..1f4b1f16) for the story, hero, generator, logger and pass_game_model, plus the current story. I worked read-only: the DB was opened with `mode=ro`, Python ran with `-B`, and the logger was not run. Scratch is in /tmp/qa-ne/v1/ (qb.py, win.py, joint.py, oos.py, bt.py).

## Issues (ranked)

### 1. MUST FIX: unsourced facts in the lede
Text: "He has a **broken fibula**, hasn't practiced this week, and **Tommy DeVito has been working as the starter**."
Evidence: the official report (patriots.com, which I fetched today, and reports/injuries/...thursday.json) lists Maye's injury only as "Fibula", with DNP Wed/Thu. It never says broken or fractured, and it names no starter. The only DeVito hint on the page is a video title quoting him about his "first start", and that's an inference. Nothing in the repo sources either claim (I grepped). Brand rule 5 applies.
Fix: "He has a fibula injury and hasn't practiced this week." Cut the DeVito clause, or save the source for it (team or press-conference quote) in reports/injuries/ and cite it in the stat-heads line. "Maye isn't expected to play" is fine as reporting only if it's attributed (e.g. "isn't expected to play" + source). Otherwise say "He hasn't practiced this week (fibula), and the Patriots haven't announced his status yet; this version assumes he's out." The hero and share image ("with Drake Maye out") are conditional enough as long as the version-1 box stays.

### 2. MUST FIX: one-sided overclaim
Text: "Our model doesn't count any of those, so if anything, 70% understates Buffalo's chances."
Evidence: the model also ignores Buffalo's own injuries, which the story lists: James Cook III DNP Thursday, and Benford and Sanders limited. No game statuses are posted yet, and most "limited" players play. We have no tested measure of either side's non-QB injuries, so the direction isn't supported. The adjustment's own uncertainty also cuts both ways. Reasonable variants give 67% to 74% (see Verified).
Fix: "Our model doesn't count any of those, or the Bills' own injuries (James Cook missed Thursday's practice with an illness)." Drop "understates". The later sentence "Our win call accounts only for the quarterback..." already says the rest correctly.

### 3. SHOULD FIX: "DeVito's 66 dropbacks" is wrong attribution
Text: "...not on DeVito's 66 dropbacks."
Evidence: the 66 non-Maye dropbacks are 65 DeVito plus 1 Chism trick play. This was settled in the earlier final check ("the other 66 dropbacks").
Fix: "not on those 66 dropbacks."

### 4. SHOULD FIX: what the 2.5 points is measured against, and "every game"
Text: "In every game from 2019 through 2025 ... 648 games. Those teams scored 2.5 points fewer than the model expected (give or take 0.4), and their opponents scored 0.9 more."
Evidence: −2.45 is a *difference*. Backup-QB teams' average miss was −1.91, and main-QB teams' was +0.54. So the backups scored 1.9 fewer than the model expected, which is 2.45 fewer *than teams with their main QB*. The flag also needs two earlier games, so Weeks 1-2 are excluded: it covers 3,266 team-games from Week 3 on. The opponent number is likewise a difference (+0.85).
Fix: "In every game from Week 3 on, 2019 through 2025, ... Compared with the model's projections, those teams scored 2.5 points fewer than teams starting their main quarterback (give or take 0.4), and their opponents scored 0.9 more."

### 5. SHOULD FIX: the adjustment has no "how we checked it" sentence
The only out-of-sample test in call 1 ("Tested on seasons it never saw ... 7.5 ... 64% of 673") is for the unadjusted model. Coming right after the adjusted numbers, it reads as if the adjustment was tested. It wasn't in the story, but it does pass when tested. I estimated the effect on 2019-2023 only (team −2.52, opponent +0.10) and applied it to 2024-2026 (through Week 12) win chances. Brier on 233 games with a backup starting: 0.2302 unadjusted, **0.2206 adjusted**. For the 202 games with exactly one backup: 0.2283 to 0.2172. Across all 675 games: 0.2232 to 0.2199.
Fix: add the check to the code and one plain sentence, e.g. "We checked the adjustment on 2024-2026 games it wasn't built from: in 233 games where a backup started, win chances with it were more accurate than without." Also note in stat-heads that the opponent term is the shakier half: +0.10 on 2019-23 alone, against +0.85 on 2019-25. Without the opponent term, the call is 67.6%, which still rounds to 68-70%.

### 6. SHOULD FIX (logger, not run): version tag and the Maye condition
- `model_version="points-win-v0.1"` for an adjusted call mixes the adjusted and unadjusted calls in any per-version calibration. Suggest `points-win-v0.1+qb`, or at least keep the qb_effect note (it's there).
- `win_call(ne_backup_qb=True)` is the default, with nothing tied to Maye's actual status. Sunday morning's run should be gated on a confirmed status (Friday's report showing him Out, or Charlie's go-ahead), e.g. a required `--maye-out` argument, and the assert should be re-pinned if anything changes. As written, the asserts are correct: (0.70, 0.66), two calls (BUF_win, BUF_pass_epa_pos), and the Patriots call is removed from both the claim list and the ledger_status filter.

### 7. SHOULD FIX (build): stale frozen hash for the share image
The manifest has `share/2026-wk13-ne-preview.png` = 28042cd1..., but the file is now 40b874e2... (it changed in a64be039 to the 70% card). `make test` will fail. The story isn't on origin/main yet, so a plain re-freeze is fine (`scripts/freeze_images.py`). The chart PNG is unchanged and matches its manifest hash (68fa456f...). The share card itself reads fine: 70%, "with Drake Maye out", 60% with Maye, no betting language. Nit: it doesn't say "version 1"/"Friday", and it travels without the story. Consider adding "Friday's call".

### Nits
- "worth about 10 points of win chance" could be misread as game points. Use "about 10 percentage points".
- "What decides it: Buffalo's pass defense against a backup quarterback" is a framing claim that the win model doesn't use (it's drive-points based). It carries over from the approved framing, and I can live with it.

## What I verified (independently)
- **qb_effect: method and numbers.** I rebuilt the starter (first dropback, COALESCE passer/rusher) and the main QB (most dropbacks before that week, two or more prior games) from raw_pbp myself and recomputed misses. Results: 648 backup starts of 3,266 team-games (19.8%). Team −2.450 (SE 0.416), opponent +0.852 (SE 0.431). These match the repo exactly. 2026 NE: Week 12 is flagged as a backup start, Weeks 3-10 aren't (Maye started Week 10), and Sunday would be backup start #2.
- **Projections and win.** With Maye: 26.34 / 23.61, giving 0.601. Adjusted: 27.19 / 21.16, giving **0.700**. That's +9.9 points of win chance. 0.42 is 1 SE ("give or take").
- **Double counting: not material, and if anything it runs the other way.** NE's ratings include Week 10 (Maye 5 dropbacks) and the Week 12 DeVito start. With those two offensive games removed, NE's projection with Maye is 23.81 (vs 23.61) and the adjusted win is 69.0% (vs 70.0%). That's at most 1 point. But the historical estimate already carries the same contamination: split by prior backup starts that season, the effect is first −3.94 (n 144), second −3.32 (n 111) and 3+ −1.66 (n 393). Sunday is a second start, and the second-start effect gives 72.1%. Other ways of doing it: joint 2×2 cell means (team −2.62, opponent +0.80) on both-main-QB pairs give 70.6%. Real paired misses from 175 home-backup games, with no shift, give 67.4%. ±1 SE gives 68.8-71.0%. The applied shifts measure the right difference: the pooled-pair level offset cancels in win chance.
- **Patriots passing call dropped / backup_term_test.** I reproduced it with my own code: 448 calls (2025, Week 4 on), 105 backup starts. Brier 0.2334 with vs 0.2334 without; backup starts 0.2477 vs 0.2471. Text and stat-heads are correct. The call was never logged (no NE_pass_epa_pos row in ledger/predictions.csv; only P0028 shares the game id), so dropping it deletes no receipt. "Predicted no better" is accurate. Backups did underperform in training (0.40 actual vs 0.51 predicted, n 527), but the flag didn't help on 2025.
- **Injuries.** The section matches the JSON and the live patriots.com page (latest update Thu Dec 3, 5:39 PM; no game statuses). Barmore, Elliss and Maye were DNP Wed and Thu. Eight NE players were limited Thursday (Campbell and Davis DNP Wed, then limited; Wilson newly listed). BUF: Cook DNP Thu (illness); Benford and Sanders limited. Correct.
- **Snap shares** (raw_snap_counts, PFR pct, 2026 Weeks 1-12, average per game played): Elliss 94.6 (11 games), Barmore 45.1 (10), Campbell 90.7 (11), Moses 83.8 (11), Wilson 97.4 (11). These round to 95/45/91/84/97 as published, and the method is disclosed in stat-heads.
- **Version-1 language.** It says calls aren't on the Ledger yet, will be logged Sunday morning before kickoff, and changes will be a separate, dated update. That's consistent with the generator's ledger_status branch and with the logger. There's no betting language: I grepped for odds, spread, line, favorite, bet and units. The "two to five games" fix from the final check is applied.
- Hero JSON matches the generator strings. The chart PNG is unchanged.
