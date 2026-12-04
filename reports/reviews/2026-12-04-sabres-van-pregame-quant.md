# Quant review (stage 2): 2026-12-04 Sabres at Canucks pregame

## Verdict: PUBLISH WITH FIXES

Every number re-derives exactly from the raw tables. The model's 56% matches my own build of the ratings. One must-fix: the "most chances" claim is a near-tie with San Jose, and on one of the two measures the story uses (goals' worth above an average team), San Jose is actually first.

## Issues, ranked

### 1. MUST FIX: "most chances" is a near-tie with San Jose, and the lead's supporting number ranks Vancouver 2nd
Exact text:
- Lead: "The Canucks allow more chances than any team: about 17 goals' worth more than an average team would in as many games."
- Matchup: "**Vancouver's defense** allows 3.50 goals' worth of chances a game, the most in the NHL."
- Chart title: "Vancouver allows the most chances, and its goalies add to it"
- Hero note: "They allow the most chances in the league, and their goalies make it worse."

Evidence (rescaled xG, unblocked non-EN, games through Dec 3, league xGA/gp 2.944):
| Team | GP | xGA total | xGA/gp | xGA above league-average pace |
|---|---|---|---|---|
| SJS | 31 | 108.0 | 3.484 | **+16.7** |
| VAN | 30 | 104.9 | **3.497** | +16.6 |
| CHI | 29 | 95.0 | 3.275 | +9.6 |

- Per game, Vancouver is first by 0.013 goals a game (about 0.4 goals over 30 games), well inside model noise. The rescale is one multiplier per season, so it can't change the order, but any model change could.
- In total, San Jose has allowed more (108.0 vs 104.9).
- The lead backs up "more chances than any team" with "about 17 goals' worth more than an average team". On that measure San Jose is first (+16.7) and Vancouver second (+16.6). Both round to 17.
- The chart shows it: the SJS dot (3.48, 3.58) sits right under the Canucks' dot at nearly the same x, while the title says Vancouver alone.

Fix:
- Lead: "The Canucks allow more chances a game than any team except, nearly, San Jose ... about 17 goals' worth more than an average team would in 30 games." Or: "Only San Jose allows chances at nearly the same rate."
- Matchup bullet: "...the most in the NHL, a hair ahead of San Jose (3.48)."
- Hero note: "They allow the most chances a game in the league (San Jose is a hair behind)." Or: "They're tied near the top for chances allowed."
- Chart: label the San Jose dot, or retitle: "Vancouver and San Jose allow the most chances; Vancouver's goalies add to it."
- Stat-heads: add "SJS xGA/gp 3.484 (2); SJS above-pace +16.7".

### 2. SHOULD FIX: "the Canucks' biggest weakness" is a slim call
Text: "That leaves out the Canucks' biggest weakness this season, and on the history below, the part least likely to last."
Evidence: Vancouver's goaltending is -18.1. Its chances allowed are +16.6 over average, and its chance creation is -14.7 (73.7 xGF against an average-pace 88.3). Goaltending is the largest, but only by 1.5 goals over 30 games.
Fix: "one of the Canucks' two biggest weaknesses this season". Or keep it and accept that the margin is slim.

### 3. MINOR: "Bad goaltending mostly didn't last" is true on the mean, less clean underneath
The bottom quarter went from -14.0 to -1.8 on average (reproduced exactly, n=24). But the median second half is -3.5, and 16 of 24 teams stayed below average.
A second way to check it supports the direction: the first-half-to-second-half correlation is 0.22 for goaltending and 0.68 for chances allowed. The top quarter for chances allowed: 18 of 24 were still above average in the second half.
Wording is acceptable as is. Optional: "most of the gap closed". That phrase matches the CGY story.

### 4. PROCESS: the Ledger line is still the pre-log placeholder
The story says "This is our model's number. It counts once it's logged...". After the logger runs, regenerate so the line shows the logged timestamp, as the CGY story did. The PINS are unaffected.
The logger matches the story:
- claim_text "Sabres beat the Canucks in Vancouver (any result: regulation, OT or shootout)", the same form as P0027 and P0029
- probability round(0.563, 2) = 0.56; model nhl-game-v0.1; ratings before 2026-12-04
- puck drop 02:00 UTC Dec 5, which matches raw_nhl_schedule start_utc
- notes give data through 2026-12-03
- VAN isn't in ledger/predictions.csv yet

### 5. NOTE (no change needed)
- The 4.37 goals a game includes 8 empty-net goals, and the "two things behind that" explain the 123 non-empty-net goals exactly: 88.3 (average pace) + 16.6 (chances) + 18.1 (goalies) = 123.0. Fine.
- On goaltending, Utah (-18.7) is just behind Vancouver (-18.1), and the story correctly says 31st.

## What I verified (independent code in /tmp/qa-van: a.py, b.py, c.py, d.py)
- Data: 459 regular-season 2026-27 games through Dec 3, all OFF. The schedule shows nothing missing, and every game has shots. Rescale factor 0.996.
- Records:
  - BUF 12-11-5 (29 points); 7-4-5 on the road
  - VAN 6-22-2 (14 points); 2-10-0 at home
  - VAN's last 5: home vs CHI, then at DET, PHI, BOS (OT loss) and WSH, so 0-3-1 on the four-game trip
  - BUF won 4-0 at CGY on Dec 3
  - Dec 4 is a Friday and Dec 3 a Thursday, so Buffalo is on a back-to-back; VAN last played Dec 1, so 2 days off
  - 2025-26: BUF won 3-2 at VAN and 5-3 at home
- GA: VAN 131 in 30 games = 4.367, 1st. SJS is next at 3.968. 131 = 123 non-EN + 8 EN, with no shootout goals against.
- VAN:
  - xG share 0.413 (32nd; CHI next at 0.422)
  - xGF/gp 2.456 (31st)
  - xGA/gp 3.497 (1st, near-tie, see issue 1)
  - xGA - GA -18.1 (31st, total and per game)
  - xGA 104.9 against 123 goals
  - above-pace +16.6
- BUF: share 0.480 (23rd), xGF/gp 2.999 (12th), xGA/gp 3.244 (4th-most), xGA - GA +1.8 (13th).
- Shot examples, this season: within 10 ft 13.3% (n 5,560); 40 ft or more 2.2% (n 12,983).
- Goalies (80 ranked):
  - Luukkonen 17 GP, 88.7%, +2.3 (21st)
  - Ellis 9 GP, 87.7%, +0.9 (31st)
  - Lyon 5 GP, 89.7%, -1.4 (49th)
  - Merilainen 21 GP, 88.4%, -5.3 (70th)
  - Lankinen 11 GP, 82.2%, -13.9 (80th)
  - Tolopilo (2 GP, +1.1) is correctly excluded. The goalies sum to their team totals. All 5 card links exist, and the slug rule matches src/site/build.py.
- Split-half: 96 team-seasons, all with 82 games. Goaltending -14.0 -> -1.8 (n 24); chances allowed +12.9 -> +8.9 (n 24).
- Model: I rebuilt the ratings myself (K=10, prior keep 0.5, league ratio 1.0575, last season's prior) using the training coefficients -0.254 / 1.032 / 0.272 and p_ot 0.545, the same as the EDM and CGY stories. I get mu BUF 3.52, VAN 3.06, P(BUF) 0.563, regulation tie 0.156. It uses only games before Dec 4, so there is no leakage. On neutral ice it would be BUF 61%.
- Chart: looked at the image. Points match (VAN 3.50 / 4.10; BUF 3.24 / 3.18). The footer has source, 32 teams, 459 games. The near-tie with San Jose is visible (issue 1).
- Brand: no betting language. The body has no jargon, and the stat terms are only in the stat-heads section. The method wording matches the CGY story.
