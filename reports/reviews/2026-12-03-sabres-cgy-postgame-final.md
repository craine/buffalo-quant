# Quant final check (stage 4): Sabres 4, Flames 0 (Dec. 3, 2026)

## Verdict: PASS

Every new or reworded number and claim was re-derived independently from buffalo.db (read-only; script /tmp/qa-cgypost/final/v.py, which reads the tables directly and does not call the generator). Both stage-2 must-fix items and all should-fix items are resolved correctly. No new errors.

## Verified (re-derived)
- **Luukkonen's season total, all 17 appearances** (17 games with him in net in the play-by-play, matching 17 with shots faced): -2.833 before, +2.332 after. The story says "about 2.8 more ... about 2.3 fewer: better than average" and stat-heads -2.8/+2.3. Correct. Item 1 is fixed.
- **Sorokin near-tie:** Sorokin (NYI) won 1-0 at EDM on Jan. 15, 2026, an official shutout: 5.1785. Luukkonen: 5.1655. These round to 5.18 and 5.17. "Essentially tied for first ... too close to call" matches the stage-2 rescale-drift finding. Rank 2 of 8,292 full games and 2 of 9,288 counting every appearance. No. 3 is Vejmelka at 4.74, so "only one other game by a goalie comes close" holds. Item 2 is fixed.
- **Shutouts:** 448 model shutouts minus 5 losses in 0-0 shootouts leaves 443 under the official score. Two of those had xGA >= 5.165: Sorokin and this game. "Only one other, Sorokin's" is correct. Item 3 is fixed.
- **Single-shot example:** Calgary's highest-value shot was Adam Klapka's (CGY roster, team_id 20), period 2, 5.83 ft (rounds to 6 feet). It was worth 0.5105 rescaled (0.5124 raw), so "about 51%" is right either way. It was saved (on goal, no goal).
- **"870 times one played a full game":** 870 single-goalie games this season, out of 966 appearances. Luukkonen is 1st by both counts (Tolopilo is next at 4.13). For Buffalo he is 1st of 257 full games and 1st of 291 appearances. Next is Lyon at 3.75. The "ranks didn't change" claim holds.
- **Record:** 12-11-5 = 29 points in 28 games (1.04 a game, so "a little better than a point a game"). Last 5: W at TBL 6-2, W vs NYR 5-1, L vs PIT 3-6, OTL at EDM 2-3 SO, W at CGY 4-0, so 3 of 5 is correct. Shutouts: at SJS Oct. 27 and at CGY Dec. 3, so "second" is correct. Note: the stage-2 report listed this sequence wrong ("L TBL ... W EDM (SO)"), but its count of 3 was right. The story is unaffected.
- **Game facts unchanged:** CGY 55 unblocked shots worth 5.165, BUF 4.078 (97 in the chart footer). 2026-27 rescale factor 0.9963.
- **Headline/hero:** "saved more goals vs. an average goalie than any NHL goalie has in a game this season" is true for full games and for all appearances. The hero's "5.2 ... let none in" and "1st of 870 ... out of 870 full games by NHL goalies this season" are accurate and read on their own. Item 4 is fixed.
- **Chart:** the title "Calgary's chances added up to 5.2 goals. Luukkonen let none in" matches the data, and the alt text matches. The end labels read 5.2/no goals and 4.1/4 goals. The footer has the source and n = 97. There is no jargon in the body, and no betting language.

## Non-blocking notes
1. INFO: "of 443 shutouts" also leaves out 6 combined two-goalie shutouts. There are 449 official team shutouts since 2023-24. That matches the NHL convention, which credits no goalie with a combined shutout, so the text stands. If you want it airtight, the stat-heads line could read "443; 0-0 shootout losses and combined shutouts excluded".
2. RELEASE STEP: reports/sabres-cgy-dec3-postgame.png (sha256 868c3986...) is not yet in reports/published_images.json. Run scripts/freeze_images.py before publishing, or make test will fail.
3. Cosmetic (carried over): the "Sabres goals" label floats above the first dot. The generator docstring still says "best single game"; it isn't published.
