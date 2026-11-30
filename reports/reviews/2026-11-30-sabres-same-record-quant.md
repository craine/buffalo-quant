# Quant review, round 2: 2026-11-30-sabres-same-record (commit 8dff1d8b)

**Verdict: publish.** No blocking issues.

## Coverage check (first)

I checked raw_nhl_games against clean_nhl_shots_xg in the shared DB. bq-p/data and buffalo-quant/data are the same
file (same inode). Every game has shots: 2026-27 has 427/427 games through 2026-11-28, and each earlier season has
1312/1312. The fewest shots in any game is 74. The generator's new guard (`missing` assert) would catch a repeat.

## Re-derived independently (own queries; own qualifier logic; simulation re-run with my own cut and conditional code)

- **Rescale factors:** 1.0000 (2026-27) and 0.9713 (2025-26).
- **Per game, this year / first 26 last year / the run:**
  - Chances created: 2.974 / 2.828 / 2.922
  - Chances allowed: 3.178 / 2.763 / 2.974
  - 5v5 share: 50.0 / 52.1 / 50.3%
  - Finishing: +0.026 / +0.095 / +0.292
  - Goals saved: -0.168 / -0.237 / +0.420
  - Shorthanded chances: 0.764 / 0.627 / 0.585
  - Shorthanded goals: 0.885 / 0.308 / 0.607 (23 / 8 / 34 goals)
  - Records, goals for and goals against are unchanged from round 1 and still verified.
- **Ranks and league average:**
  - Chances allowed: 6th-most; league average 2.955.
  - Shorthanded goals against: 6th-most.
  - Chances created: 14th-most.
  - Goals saved: 8th-worst.
  - The direction words in the body and in the stat-heads section are right.
- **Shot examples:** 13.4% (within 10 feet) and 2.2% (40 feet or more).
- **Simulation (20,000 runs, seed 7):**
  - Buffalo: 18.70%, median 85 points.
  - East cut: median 92, 10th-90th percentile 89-96.
  - Playoff rate when Buffalo finishes on exactly 93 points: 0.608, shown as 61%.
  - 66 needed is 1.14 a game. 29-20-9 makes 58 games and 93 points.
- **What-ifs:**
  - Conversion: model slope 1.0316 × ratio 1.0610.
  - Goaltending at this season's level (-0.168): 10.0%, 82 points.
  - Last year's goaltending (+0.420, rating -0.384): 54.3%, 93 points. 54.3 / 18.7 = 2.9x, so "nearly triples" holds.
  - League-average chances allowed (rating -0.162): 31.2%, 88 points.
  - Both changes: 71.1%, 96 points.
  - The method is sound, as in round 1. "As things stand" is labeled as average goaltending, so the comparison is fair.
- **Base rate:** 10 of 35 teams with 24-28 points after 26 games. Last year's Sabres (26 points, qualified) are included.
- **Ledger P0017:** 16%, Nov. 15, graded after the season. The story describes it correctly.
- **Hero, share image and site dek:** consistent with the story. They say "hot goaltending", 92, 66 and 58.
- **Charts:** both PNGs viewed. The what-if chart shows the new values, and its footer has 2.95 / 3.18. The race chart has no shot-based numbers and is unchanged.
- **Labels and brand rules:** the small sample is labeled (23 vs. 8 goals). No betting language.

## Optional (not blocking)

The "Chances allowed cut to league average" bullet repeats 31% twice. See the Editor report.
