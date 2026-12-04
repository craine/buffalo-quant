# Quant review, stage 2: Sabres 4, Flames 0 (Dec. 3, 2026). reports/2026-12-03-sabres-cgy-postgame.md

## Verdict: PUBLISH WITH FIXES (two must-fix items before it goes out)

Every number re-derived independently from clean_nhl_shots_xg / raw_nhl_games / raw_nhl_plays / ledger CSVs (scripts in /tmp/qa-cgypost/a.py-d.py). The game facts and this-season rank hold. Two claims don't: the season-total line drops the games Luukkonen was pulled from, and the "2nd of 8,292" all-time rank is a 0.014-goal margin that the daily rescale would have reversed two weeks ago.

## Ranked issues

### 1. MUST FIX. The season-total line leaves out the three games he was pulled from, and the sign flips
Text: "Before Thursday, Luukkonen had allowed about 1.9 fewer goals this season than an average goalie would have. One game moved him to about 7.1 fewer." (also stat-heads "+1.9 before, +7.1 after", which says "complete games only"; the body says nothing about it)
Evidence: Luukkonen's 2026-27 appearances (rescaled xG):
- Complete games only: +1.90 before, +7.06 after (this matches the draft)
- All 17 appearances: **-2.83 before, +2.33 after**
The three excluded games are his worst: Oct 12 (+0.92, the only good one), Nov 11 (5 GA on 2.78 xGA, -2.22), Nov 27 vs PIT (4 GA on 0.57 xGA in 12 shots, -3.43). Leaving out the games a goalie gets pulled from is survivorship bias. Before Thursday he was about 2.8 goals *worse* than average, not 1.9 better.
Fix: use all appearances. "Before Thursday, Luukkonen had allowed about 2.8 more goals this season than an average goalie would have. One game moved him to about 2.3 fewer." Stat-heads: "Luukkonen 2026-27 GSAx (all appearances): -2.8 before, +2.3 after." The single-game "faced every shot" rule is fine for ranking games. It is not fine for a season total.

### 2. MUST FIX. "2nd of 8,292" is effectively a tie and depends on the rescale
Text: "Every NHL goalie since 2023-24: 2nd of 8,292. Only 1 goalie game saved more." and "Don't count on a repeat: only 1 goalie game in the NHL since 2023-24 saved more." (stat-heads "all 2/8292")
Evidence: #1 is Ilya Sorokin (NYI), Jan 15, 2026: 5.179 (xGA 5.179, GA 0). Luukkonen has 5.165. The gap is 0.014 goals.
- Luukkonen passes Sorokin if the 2026-27 rescale factor goes above 0.9989. As of Dec 3 it is 0.9963. It was **1.0011 on Nov 22** and 1.0006 on Nov 29. CLAUDE.md says this season's rescale moves numbers each day by design, so the order can flip on the cards within days.
- Sorokin's game is from 2025-26, which is in the final model's training set (nhl_xg.FULL). Luukkonen's game is out of sample. A 0.014 difference between an in-sample and an out-of-sample number is noise.
- Ties: there are no exact ties. Only these two games are within 0.05 of each other, and #3 is far behind (Vejmelka 4.74).
Fix: "Every NHL goalie since 2023-24: essentially tied for the most of 8,292 (Ilya Sorokin's Jan. 15, 2026 shutout was 5.18 to Luukkonen's 5.17)." Rework "Don't count on a repeat: only 1 goalie game ... saved more" to "only one other goalie game since 2023-24 comes close". Stat-heads: give both values and the margin.

### 3. SHOULD FIX. The shutouts line counts this game in its own "only 2"
Text: "Shutouts: of 448 shutouts since 2023-24, only 2 came against chances worth this much." / stat-heads "2 of 448"
Evidence: the 2 are Sorokin (5.179) and Luukkonen himself (5.165). Readers will take it as two others. Also, 5 of the 448 "shutouts" are goalies who lost a 0-0 game in a shootout (official GA 1: Sorokin 2023-11-25, Tarasov 2025-01-18 and 2026-10-10, Daccord 2025-11-23, Vejmelka 2026-11-12). That is because the model's GA excludes shootout goals. Using the official score, single-goalie shutouts = 443.
Fix: "Of 443 shutouts since 2023-24, only one other (Sorokin's) came against chances worth this much." Or keep 448 and define it as "games with no goals allowed before a shootout".

### 4. SHOULD FIX. "Best game" headline and hero are broader than the measure
Text: H1 "Luukkonen's shutout was the best game by any NHL goalie this season". Hero: "the best goalie game in the NHL this season".
Evidence: true only as "most goals saved vs. an average goalie". The lead says this properly. The headline and hero travel alone. Rank 1 of 870 is solid (next is Tolopilo 4.13, a 1.04 margin) and still holds with all 966 appearances, split games included.
Fix: "...was the most goals saved vs. an average goalie in any NHL game this season". Hero: "...the most goals saved vs. an average goalie in any NHL game this season".

### 5. MINOR. The shots-on-goal "matches the NHL's own running count" check overstates its independence
Text: "our shot-by-shot count of shots on goal (23 for Buffalo, 35 for Calgary) matches the NHL's own running count."
Evidence: the NHL running count on the last event is 19 BUF / 35 CGY. It counts shot-on-goal events only, and goal rows carry no counter, so 23 = 19 + 4 goals added by us. It is the same events counted again, not a second source.
Fix: "matches the NHL's running count of saves-plus-goals", or drop the claim.

### 6. MINOR. The "870 goalie games" denominator in the lead
Text: "out of 870 goalie games". This season had 966 goalie appearances. 870 are games where one goalie played the whole way. The rank is 1st either way, so this is only a definition issue. Suggest "out of 870 games where one goalie played the whole way", or just say "in any NHL game this season".

### 7. INFO (no story change needed). Ledger note names the unpublished preview
The story correctly does not cite the Dec. 3 preview: the 52% is attributed to the Ledger only. But P0029's `notes` field ends "story: Sabres at Flames", a story that wasn't published. The Ledger is append-only, so don't edit it. If the Ledger page shows notes, Charlie may want a correction row or a site-side note. Flagging only.

## Verified (matches the draft)
- Game: CGY 0, BUF 4, REG, Thursday Dec. 3, 2026; puck drop 01:00Z (8 PM ET). P0029 logged 13:51Z, before puck drop.
- Chances: BUF 4.078, CGY 5.165 (CGY share 0.559 -> 56%). CGY 55 unblocked shots, BUF 42, total 97 (chart footer). No empty-net shots.
- By period, CGY led every period: 1.86/1.52, 1.65/1.56, 1.65/1.00.
- SOG 23 BUF / 35 CGY (19+4 and 35+0 from the NHL events).
- Goals: Samuelsson P2 (23 ft), Benson P2 (12 ft), Samuelsson P3 (51.0 ft), McLeod P3 (29 ft), all 5v5.
- 2026-27 rescale factor 0.996 (0.996319).
- Goalie-game ranks: 2026-27 1/870 (next Tolopilo 4.13, VAN, Nov 16); BUF since 2023-24 1/257 (next Lyon 3.745, Oct 18, 2025); all 2/8292 (see issue 2).
- Excluding split games hides nothing. With every appearance (9,288 total, 966 this season, 291 BUF) the ranks are the same, and the team-level totals with both goalies combined don't change the order either.
- 448 model shutouts and 2 with xGA >= 5.165 reproduce (see issue 3 on what they mean).
- Record 12-11-5, 29 points, 28 GP. Last five: L TBL, W NYR, L PIT, W EDM (SO), W CGY = 3. Shutouts: at SJS Oct 27, at CGY Dec 3 = 2nd.
- CGY fewest goals per game in the NHL: 2.43 (73 in 30). Next is DET at 2.50.
- Ledger: P0029 p=0.52, outcome 1, Brier 0.2304. Record 17 of 27 (NFL 10/15 + NHL 7/12), no p=0.5 rows; this continues the Dec 1 story's "16 right out of 26".
- Model description: the features include distance, angle, shot type, rebound, rush and skaters. 2026-27 is never in training, and the 2025-26 out-of-sample test is accurate, though the final fit includes 2025-26 (relevant to issue 2).
- Chart reviewed. Numbers and labels match (5.2 no goals, 4.1 four goals), goal dots sit on the Sabres line, the footer has the source and sample size, and there is no jargon. The "Sabres goals" label floats a little above the first dot. That's cosmetic.
- Brand: no betting language. The body has no jargon (GSAx/xG appear only in stat-heads).
