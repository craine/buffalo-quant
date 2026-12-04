"""Static site -> site/. Cloudflare Pages runs this on every deploy (`python -m src.site.build`); site/ is not committed.

Content comes only from committed files: reports/*.md + PNGs and ledger/*.csv.
"""
import html
import os
import sys
import re
import shutil
from pathlib import Path
from datetime import datetime, timezone

import markdown
import pandas as pd

from src.db import ROOT
from src.ledger.ledger import GRADE_COLS, GRADE_CSV, PRED_COLS, PRED_CSV, _read

SITE = ROOT / "site"
DOMAIN = "https://buffaloquant.com"
ARTICLES = [  # newest first: (slug, report file, date, kicker, dek, hero image)
    ("bills-patriots-preview-wk13", "2026-wk13-ne-preview.md", "2026-12-05", "Bills &middot; Preview",
     "The Patriots are the only team to beat Buffalo. Since then, Drake Maye's passing has taken off, and so has the Bills' pass defense. Our model: Bills 64%.",
     "bills-ne-wk13-preview.png"),
    ("sabres-canucks-pregame-dec-4", "2026-12-04-sabres-van-pregame.md", "2026-12-04", "Sabres &middot; Preview",
     "Vancouver allows the most goals in the NHL: the most chances, and goalies who add to it. Our model: Sabres 56%.",
     "sabres-van-dec4-allowed.png"),
    ("sabres-flames-postgame-dec-3", "2026-12-03-sabres-cgy-postgame.md", "2026-12-04", "Sabres &middot; Recap",
     "Calgary's chances were worth 5.2 goals, and Ukko-Pekka Luukkonen let none in: the most goals saved vs. an average goalie by any NHL goalie in a game this season.",
     "sabres-cgy-dec3-postgame.png"),
    ("sabres-oilers-postgame-dec-1", "2026-12-01-sabres-edm-postgame.md", "2026-12-03", "Sabres &middot; Recap",
     "Buffalo outshot Edmonton 7-0 in overtime, then lost the shootout. Since 2023-24, the team with more overtime shots on goal has won the shootout about as often as a coin flip.",
     "sabres-edm-dec1-postgame.png"),
    ("sabres-oilers-pregame-dec-1", "2026-12-01-sabres-edm-pregame.md", "2026-12-01", "Sabres &middot; Preview",
     "Edmonton makes few scoring chances but has finished them better than any team in the NHL. The NHL's best finishers usually come back to average. Our model: Sabres 43%.",
     "sabres-edm-dec1-finishing.png"),
    ("nfl-who-reaches-the-super-bowl", "2026-11-30-nfl-super-bowl-paths.md", "2026-11-30", "Bills &middot; History",
     "Since 1999, 26 teams have started 10-1. Ten reached the Super Bowl and four won it. Since 1990, half of all Super Bowl teams were No. 1 seeds. Record, schedule, seed and conference.",
     "nfl-sb-paths-nov30-record.png"),
    ("sabres-same-record-as-last-year", "2026-11-30-sabres-same-record.md", "2026-11-30", "Sabres &middot; Playoff race",
     "11-11-4 after 26 games, exactly like a year ago. Last year hot goaltending carried them to 109 points. This year's team also allows more chances. What it takes from here.",
     "sabres-same-record-nov30-race.png"),
    ("josh-allen-slump-breakdown", "2026-11-29-allen-breakdown.md", "2026-11-29", "Bills &middot; Josh Allen",
     "Not pressure, not shorter throws: fewer of Allen's passes are being caught, partly his misses and partly his receivers' drops, and he's scrambling far less. Game by game, throw by throw.",
     "allen-breakdown-nov29-points.png"),
    ("josh-allen-midseason-dip", "2026-11-29-allen-midseason.md", "2026-11-29", "Bills &middot; Josh Allen",
     "Allen does cool off midseason, but so do most quarterbacks who start that hot. This year's dip is far bigger, and dips like it usually bounce back.",
     "allen-midseason-nov29-cooloff.png"),
    ("sabres-penguins-postgame-nov-27", "2026-11-27-sabres-pit-postgame.md", "2026-11-28", "Sabres &middot; Recap",
     "Buffalo had 62% of the chances and lost 6-3. Pittsburgh scored 5 on chances worth 1.8. Since 2023-24, a team has scored 5 or more on chances that thin only 21 times in 8,700 team-games.",
     "sabres-pit-nov27-postgame.png"),
    ("sabres-penguins-pregame-nov-27", "2026-11-27-sabres-pit-pregame.md", "2026-11-27", "Sabres &middot; Preview",
     "Pittsburgh has the 2nd-fewest points in the NHL but gets half the chances. Its shooting and goaltending have let it down, and history says neither usually lasts. Our model: Sabres 51%.",
     "sabres-pit-nov27-chances.png"),
    ("bills-chiefs-postgame-wk12", "2026-wk12-kc-postgame.md", "2026-11-27", "Bills &middot; Recap",
     "James Cook carried 32 times, Tyler Bass hit from 54 and 57, and the kicks and returns swung Buffalo's chances more than anything else. Both Ledger calls hit.",
     "bills-kc-wk12-postgame-wp.png"),
    ("bills-chiefs-preview-wk12", "2026-wk12-kc-preview.md", "2026-11-26", "Bills &middot; Preview",
     "Our two Ledger calls for Thursday night: Bills win, 55%, and Josh Allen runs 4+ times, 80%. Where they come from, and a wetter forecast.",
     "bills-kc-wk12-preview.png"),
    ("sabres-rangers-postgame-nov-25", "2026-11-25-sabres-nyr-postgame.md", "2026-11-26", "Sabres &middot; Recap",
     "Even chances, a 5-1 win. Over four games the Sabres scored 18 goals on chances worth about 10, cancelling out an unlucky first 21 games. What lasts: they get 48% of the chances, 22nd.",
     "sabres-nyr-nov25-postgame.png"),
    ("josh-allen-gunslinger-champions", "2026-11-25-allen-yolo.md", "2026-11-25", "Bills &middot; Josh Allen",
     "We ranked all 60 Super Bowl-winning QBs against that season's starters. Champions threw downfield, but 25 of 60 were among the quarter with the fewest interceptions. Only 10 were in the quarter with the most.",
     "allen-yolo-nov25-champions.png"),
    ("bills-chiefs-rain-and-wind", "2026-wk12-kc-weather.md", "2026-11-25", "Bills &middot; Chiefs week, part 4",
     "Thursday's forecast is light rain all game with a 10-13 mph wind. In rain, NFL teams have each scored 3 to 4 fewer points, hit a few fewer long passes and run more. That leans on Buffalo's run defense.",
     "bills-kc-wk12-weather.png"),
    ("bills-chiefs-slowing-mahomes", "2026-wk12-kc-mahomes.md", "2026-11-25", "Bills &middot; Chiefs week, part 3",
     "In 55 Mahomes starts since 2023, defenses that slowed him got pressure, took away big plays and stopped the run. Buffalo is 4th in pressure, 20th against big plays and 27th against the run.",
     "bills-kc-wk12-mahomes.png"),
    ("sabres-rangers-pregame-nov-25", "2026-11-25-sabres-nyr-pregame.md", "2026-11-25", "Sabres &middot; Preview",
     "The Rangers get more of the chances in their games than Buffalo does, but only two teams finish them worse. Their goalies have covered for it. Our model: Sabres 49%.",
     "sabres-nyr-nov25-finish.png"),
    ("bills-chiefs-whos-left", "2026-wk12-kc-whos-left.md", "2026-11-24", "Bills &middot; Chiefs week, part 2",
     "From the January 2025 AFC title game, 13 of 21 Bills regulars are still Bills and 12 of 23 Chiefs are still Chiefs. Buffalo kept its offense. Both secondaries turned over.",
     "bills-kc-wk12-whos-left.png"),
    ("bills-chiefs-leonhard-file", "2026-wk12-kc-leonhard.md", "2026-11-24", "Bills &middot; Chiefs week, part 1",
     "Greg Rousseau leads the NFL in pressures and Buffalo is tied for 3rd as a team. But the Bills have fewer sacks than at this point last year. Here's where the pass rush stands before Mahomes.",
     "bills-kc-wk12-leonhard.png"),
    ("bills-lab-game-wk11", "2026-wk11-lab.md", "2026-11-23", "Bills &middot; Analysis",
     "For the first time in 135 regular-season games where he played more than a handful of plays, Josh Allen didn't run once. A fake punt, an onside-kick look with a 14-point lead, and more. Against Miami, the Bills looked like a team trying things out.",
     "wk11lab-season.png"),
    ("sabres-lightning-postgame-nov-22", "2026-11-22-sabres-tbl-swing.md", "2026-11-22", "Sabres &middot; Recap",
     "Eleven days apart, same matchup, opposite results: 8-3 Tampa Bay, then 6-2 Buffalo. Finishing and saves swung it. Finishing rarely lasts, goaltending only partly. Chances do.",
     "sabres-tbl-nov22-swing.png"),
    ("bills-dolphins-postgame-wk11", "2026-wk11-postgame.md", "2026-11-22", "Bills &middot; Post-game",
     "Bills 26, Dolphins 9. The defense held Miami without a touchdown. Five Josh Allen throws that usually get caught fell incomplete or were picked off.",
     "wk11d-allen-throws.png"),
    ("sabres-lightning-pregame-nov-22", "2026-11-22-sabres-tbl-pregame.md", "2026-11-22", "Sabres &middot; Preview",
     "Our model gives Buffalo a 35% chance to win in Tampa. Road teams on the second night of a back-to-back against a rested team win 39% of the time, and Tampa Bay is 10-1 at home.",
     "sabres-tbl-nov22-rest.png"),
    ("sabres-panthers-postgame-nov-21", "2026-11-22-sabres-fla.md", "2026-11-22", "Sabres &middot; Post-game",
     "Panthers 4, Sabres 3. Buffalo hit two of its three keys: no Florida power-play goals and more of the five-on-five chances. Its only lead lasted 18 seconds.",
     "sabres-fla-post-flow.png"),
    ("sabres-panthers-pregame-nov-21", "2026-11-21-sabres-fla-pregame.md", "2026-11-21", "Sabres &middot; Preview",
     "Our model gives Buffalo a 37% chance to win in Florida on Saturday. Three keys: hold Florida's power play to one goal or fewer, score first and keep it, and get more of the chances at five-on-five.",
     "sabres-fla-keys.png"),
    ("sabres-capitals-postgame-nov-19", "2026-11-20-sabres-wsh.md", "2026-11-20", "Sabres &middot; Post-game",
     "Sabres 6, Capitals 3. The five-game skid is over, but Washington's chances were worth twice Buffalo's. The Sabres made the most of what they got: four goals in the first period.",
     "sabres-wsh-post-flow.png"),
    ("nfl-mismatches", "2026-11-19-nfl-mismatches.md", "2026-11-19", "Bills &middot; By the numbers",
     "When an NFL team is much better than its opponent, it still loses about 1 game in 5. Our model gives the Bills an 81% chance to beat Miami on Sunday.",
     "nfl-mismatch-history.png"),
    ("sabres-capitals-pregame-nov-19", "2026-11-19-sabres-wsh-pregame.md", "2026-11-18", "Sabres &middot; Preview",
     "Our model gives Buffalo a 42% chance in Washington. Alex Tuch leads the Capitals in goals, and Buffalo's leaky penalty kill meets one of the league's quieter power plays.",
     "sabres-wsh-special.png"),
    ("sabres-if-i-were-gm", "2026-11-18-sabres-then-now.md", "2026-11-18", "Sabres &middot; If I were GM",
     "By Charlie. Same 8-9-4 start as last year's 50-win team, but a different Sabres team. What changed, and how I'd fix it: the penalty kill first, patience with the shooters, and don't sell.",
     "sabres-then-now-gm.png"),
    ("sabres-flyers-postgame-nov-17", "2026-11-18-sabres-phi.md", "2026-11-18", "Sabres &middot; Post-game",
     "Flyers 4, Sabres 3. Buffalo tied it with 15:29 left; Christian Dvorak won it 52 seconds later on a shot with about a 2% chance of going in. Philadelphia's chances were worth 2.8 goals to Buffalo's 2.2, the difference mostly on the power play.",
     "sabres-phi-post-flow.png"),
    ("nfl-playoff-odds-wk11", "2026-wk11-nfl-playoff-odds.md", "2026-11-17", "Bills &middot; NFL playoff chances",
     "Every team's playoff chances after week 10, with quarterback injuries built in. The Bills win the AFC East 95% of the time, most often locking it up in week 14 or 15.",
     "wk11-odds-afc-ladder.png"),
    ("nfl-mvp-wk11", "2026-wk11-nfl-mvp.md", "2026-11-17", "Bills &middot; NFL MVP vote",
     "Our MVP vote after 10 weeks, by points added: Joe Burrow first, Brock Purdy second, Josh Allen fourth. Run back over the last seven full seasons, this count had the real MVP in its top three six times.",
     "wk11-mvp-board.png"),
    ("sabres-flyers-pregame-nov-17", "2026-11-17-sabres-phi-pregame.md", "2026-11-17", "Sabres &middot; Pregame",
     "Our model: Sabres 48%, Flyers 52%, a toss-up. Four straight losses and a six-game road trip don't change it: teams on a 4+ game skid won 46% of their next game, exactly what the model expected.",
     "sabres-phi-myths.png"),
    ("bills-jets-postgame", "2026-wk10-postgame.md", "2026-11-15", "Bills &middot; Week 10 post-game",
     "We projected the Bills for 29.9. They scored 31 and won, and our surest call, on Buffalo's passing game, hit. Two of our three misses were run calls: counting every run, the Bills had the best running game of any team this season.",
     "wk10d-proj-vs-final.png"),
    ("bills-jets-prediction", "2026-wk10-bills-at-jets.md", "2026-11-14", "Bills &middot; Week 10 preview",
     "We project Bills 29.9, Jets 22.1: a 75% chance Buffalo wins. The biggest mismatch is the Bills' passing game against one of the NFL's leakiest pass defenses.",
     "wk10-calls.png"),
    ("sabres-playoff-chances", "2026-11-15-sabres-playoff-chances.md", "2026-11-15", "Sabres &middot; Season outlook",
     "Our model gives the Sabres about a 1-in-6 playoff chance. The cold shooting and goaltending usually don't last; the scoring chances they give up are more likely to. Cut those to league average and the playoff chance doubles.",
     "sabres-playoffs-points.png"),
    ("sabres-stars-postgame-nov-14", "2026-11-15-sabres-dal.md", "2026-11-15", "Sabres &middot; Post-game",
     "Dallas kept Buffalo away from the net: 9 shots from close in and no rebounds. Jake Oettinger stopped all 22 that reached him. Our pregame call, that the Stars were more likely to win, was right.",
     "sabres-dal-post-flow.png"),
    ("sabres-stars-pregame-nov-14", "2026-11-14-sabres-dal-pregame.md", "2026-11-14", "Sabres &middot; Pregame",
     "Our model: Stars 62%, Sabres 38%. Dallas allows the 4th-fewest chances in the NHL. And Dallas's 8-3 loss Thursday doesn't make a bounce-back more likely: teams coming off a blowout won 46% of their next game, a little less than usual.",
     "sabres-dal-bounce.png"),
    ("sabres-blackhawks-postgame-nov-12", "2026-11-13-sabres-chi.md", "2026-11-13", "Sabres &middot; Post-game",
     "Buffalo had more of the chances over 60 minutes and led 2-1 into the third. Chicago tied it and won in overtime, the pattern our pregame flagged for tired road teams.",
     "sabres-chi-post-flow.png"),
    ("sabres-blackhawks-pregame-nov-12", "2026-11-12-sabres-chi-pregame.md", "2026-11-12", "Sabres &middot; Pregame",
     "Our model: Sabres 57%, Blackhawks 43%. Chicago creates the fewest chances in the NHL. But Buffalo played last night, and tired road teams have won less often than our model expects.",
     "sabres-chi-b2b.png"),
    ("sabres-lightning-postgame-nov-11", "2026-11-12-sabres-tbl.md", "2026-11-12", "Sabres &middot; Post-game",
     "Tampa had better than twice Buffalo's chances while the game was close, then the Sabres had one of the worst nights in goal in the NHL this season.",
     "sabres-tbl-post-flow.png"),
    ("sabres-hot-cold", "2026-11-11-sabres-hot-cold.md", "2026-11-11", "Sabres &middot; Players",
     "Power, Quinn and Benson are running furthest ahead of their history; McLeod, Doan and Norris are likely to heat up. Our player rating, tested on last season, beat going by pace.",
     "sabres-hotcold-pace.png"),
    ("sabres-lightning-pregame-nov-11", "2026-11-11-sabres-tbl-pregame.md", "2026-11-11", "Sabres &middot; Pregame",
     "Our model: Lightning 53%, Sabres 47%. Buffalo's second chances meet a Tampa Bay defense that's 3rd at keeping shots away from its net, and the Sabres allow the 6th-most chances in the league.",
     "sabres-tbl-chances.png"),
    ("bills-trade-amani-hooker", "2026-11-10-hooker-trade.md", "2026-11-10", "Bills &middot; Trade",
     "Amani Hooker has 5 of Tennessee's 8 interceptions and tackles well. He also steps into the spot next to Cole Bishop, where the pass defense has tracked with whoever's played there.",
     "hooker-ten-ints.png"),
    ("bills-vikings-postgame", "2026-wk09-postgame.md", "2026-11-10", "Bills &middot; Week 9 post-game",
     "We projected the Bills for 23.4. They scored 23. We projected the Vikings for 22.8. They scored 6. Five of our seven calls hit; here's every one, graded.",
     "wk09d-proj-vs-final.png"),
    ("bills-vikings-prediction", "2026-wk09-prediction.md", "2026-11-09", "Bills &middot; Week 9 preview, part 3",
     "As close as games get: our model projects Bills 23.4, Vikings 22.8. That small Buffalo edge shows up at nearly every scoreline and gives the Bills a 53% chance to win.",
     "wk09c-ladder.png"),
    ("sabres-vegas-postgame-nov-8", "2026-11-08-sabres-vgk.md", "2026-11-08", "Sabres &middot; Post-game",
     "Buffalo's chances were worth more than Vegas's. Adin Hill stopped 28 of 29 and had one of the league's best goalie nights. Our model leaned slightly to Vegas, a hit, but a near coin flip.",
     "sabres-vgk-post-flow.png"),
    ("bills-offense-vs-vikings-defense", "2026-wk09-bills-offense-vs-vikings-defense.md", "2026-11-09", "Bills &middot; Week 9 preview, part 2",
     "The Vikings send five or more rushers on 73% of dropbacks, more than any defense by a mile. Josh Allen has been one of the best in the league against it.",
     "wk09-blitz.png"),
    ("wentz-vs-bills-defense", "2026-wk09-wentz-vs-bills-defense.md", "2026-11-08", "Bills &middot; Week 9 preview, part 1",
     "Carson Wentz starts for Minnesota. Here's where his tendencies meet the Bills defense's weak spots, and what we expect Monday.",
     "wk09a-bills-short-deep.png"),
    ("sabres-vegas-pregame-nov-8", "2026-11-08-sabres-vgk-pregame.md", "2026-11-08", "Sabres &middot; Pregame",
     "Vegas allows fewer chances than almost anyone. Buffalo allows more than most. Where the Sabres' rebound game fits in.",
     "sabres-vgk-chances.png"),
    ("sabres-blue-jackets-nov-6", "2026-11-06-sabres-cbj.md", "2026-11-07", "Sabres &middot; Post-game",
     "Buffalo's most dangerous night of the season came from living around Columbus's crease: 10 rebound shots, their most this year.",
     "sabres-cbj-flow.png"),
    ("sabres-50-win-mirage", "sabres-50-win-mirage.md", "2026-11-06", "Sabres &middot; Why they fell off",
     "Based on the chances they created, last year's Sabres should have had about 91 points. They got 109. Here's what that means now.",
     "sabres-mirage.png"),
    ("josh-allen-2018-to-now", "2026-josh-allen.md", "2026-11-05", "Bills &middot; Josh Allen",
     "Nine seasons, three play-callers, every dropback. Through week 8 he leads the league in passing efficiency, and he's winning off script.",
     "allen-seasons.png"),
    ("bills-defense-fixed", "2026-defense-baseline.md", "2026-11-05", "Bills &middot; Defense",
     "The run defense improved. The pass defense collapsed. Seven games of evidence, opponent-adjusted.",
     "defense-rank-shift.png"),
]

CSS = """
:root{--navy:#00338D;--red:#C60C30;--ink:#14171F;--muted:#5B6270;--line:#E3E6EB;--bg:#FBFBF9;--card:#fff}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif}
a{color:var(--navy)}a:hover{color:var(--red)}
.wrap{max-width:860px;margin:0 auto;padding:0 22px}
header.site{background:#0B1B3F}
header.site .wrap{display:flex;align-items:center;justify-content:space-between;height:68px;gap:16px}
.mark{font-weight:900;letter-spacing:.16em;font-size:15px;text-decoration:none;color:#fff;white-space:nowrap}
.mark b{color:#FF5A6E}
nav{display:flex;align-items:center}
nav a,nav summary{margin-left:22px;text-decoration:none;font-weight:600;font-size:15px;color:#fff;cursor:pointer}
nav a.on,nav summary.on,nav a:hover,nav summary:hover,nav details[open] summary{color:#FFB3BD}
nav details{position:relative}nav summary{list-style:none;white-space:nowrap}nav summary::-webkit-details-marker{display:none}
nav summary::after{content:"";display:inline-block;margin-left:6px;border:4px solid transparent;border-top:5px solid currentColor;transform:translateY(2px)}
nav .menu{position:absolute;right:0;top:calc(100% + 12px);background:#fff;border:1px solid var(--line);border-radius:10px;box-shadow:0 12px 30px rgba(11,27,63,.22);min-width:230px;padding:6px;z-index:50}
nav .menu a{display:block;margin:0;padding:10px 12px;color:var(--ink);border-radius:6px;font-weight:600}
nav .menu a:hover{background:#F1F3F7;color:var(--navy)}nav .menu a small{display:block;font-weight:400;font-size:13px;color:#5A6170}
.kicker{font-size:12px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--red);margin:44px 0 8px}
h1{font-family:Georgia,"Times New Roman",serif;font-size:clamp(32px,5vw,48px);line-height:1.1;margin:0 0 14px;letter-spacing:-.01em}
h2{font-family:Georgia,serif;font-size:26px;margin:40px 0 10px}
.dek{font-size:20px;color:var(--muted);margin:0 0 24px}
.meta{font-size:13px;color:var(--muted);margin-bottom:28px}
img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:6px;background:#fff}
table{border-collapse:collapse;width:100%;font-size:15px;margin:14px 0 22px;background:#fff}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
td:not(:first-child),th:not(:first-child){font-variant-numeric:tabular-nums}
.tablewrap{overflow-x:auto}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:22px 24px;margin:22px 0}
.card h3{margin:0 0 6px;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--navy)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:18px 0}
.stat{background:#fff;border:1px solid var(--line);border-radius:8px;padding:16px}
.stat .n{font-size:34px;font-weight:800;line-height:1;font-variant-numeric:tabular-nums}
.stat .l{font-size:13px;color:var(--muted);margin-top:6px}
.rules{padding-left:20px}.rules li{margin:6px 0}
.hit{color:#0A7A3E;font-weight:700}.miss{color:var(--red);font-weight:700}.open{color:var(--muted)}
blockquote{margin:18px 0;padding:4px 0 4px 18px;border-left:4px solid var(--red);font-size:19px}
footer{border-top:1px solid var(--line);margin-top:70px;padding:26px 0 40px;font-size:13px;color:var(--muted)}
.hero{background:var(--navy);color:#fff}
.hgrid{display:flex;flex-wrap:wrap;gap:44px;align-items:center;padding-top:56px;padding-bottom:64px;max-width:1160px}
.hcopy{flex:1 1 480px;min-width:0}.hk{font-size:13px;font-weight:800;letter-spacing:.18em;text-transform:uppercase;color:#FFB3BD}
.hero h1{font-family:Inter,-apple-system,"Segoe UI",sans-serif;font-weight:800;font-size:clamp(32px,4.6vw,50px);line-height:1.06;letter-spacing:-.02em;margin:14px 0 16px;color:#fff}
.hdek{font-size:20px;line-height:1.5;color:#D6E0F5;margin:0 0 26px}
.btn{display:inline-block;background:var(--red);color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:8px}.btn:hover{color:#fff;background:#A50A28}
.hpanel{flex:1 1 360px;min-width:0;background:#0B1B3F;border-radius:16px;padding:30px}.hpanel img{border:0}
.hlabel{font-size:13px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#9FB3DA}
.bigs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:18px 0 24px}
.bign{font-size:clamp(56px,8vw,86px);font-weight:800;line-height:1;font-variant-numeric:tabular-nums}.bign.dim{color:#9FB3DA}
.bigl{font-size:15px;color:#D6E0F5;margin-top:8px}
.hbar{display:flex;align-items:center;gap:12px;margin:8px 0}.hbar span{display:block;height:14px;background:#fff;border-radius:4px}.hbar span.dim{background:#9FB3DA}.hbar b{font-size:14px;font-weight:600}
.hnote{font-size:14px;color:#9FB3DA;margin:18px 0 0}
main.home .wrap{max-width:1160px}main.home .wrap>section{margin-top:52px}main.home h2{font-family:Inter,-apple-system,"Segoe UI",sans-serif;font-weight:800;letter-spacing:-.01em}
header.site .wrap,footer .wrap{max-width:1160px}
.shead{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:10px}.shead h2{margin:0}
.sdek{color:var(--muted);margin:6px 0 18px}.small{font-size:13px;color:var(--muted);margin-top:12px}
.lgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.lcard{background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px}.lcard.wide{grid-column:span 2}
.lk{font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}.lt{font-weight:800;font-size:20px;margin-top:6px}
.lp{font-size:40px;font-weight:800;color:var(--navy);line-height:1.1}.ls{font-size:15px;color:#4A5160;margin-top:6px}
.agrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:20px;margin-top:18px}
.acard{display:flex;flex-direction:column;gap:8px;background:#fff;border:1px solid var(--line);border-top:8px solid var(--navy);border-radius:12px;padding:20px 22px;text-decoration:none;color:var(--ink)}
.acard.sabres{border-top-color:var(--red)}.acard:hover{border-color:#B9C2D3}
.ak{font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--navy)}.acard.sabres .ak{color:var(--red)}
.at{font-weight:800;font-size:19px;line-height:1.3}.ad{font-size:15px;color:#4A5160;line-height:1.5}
.how{background:#fff;border:1px solid var(--line);border-radius:16px;padding:30px;display:flex;flex-wrap:wrap;gap:32px;align-items:center}
.how>div:first-child{flex:1 1 400px;min-width:0}.how .kicker{margin:0 0 6px}.how h2{margin:0 0 10px}.how p{color:#4A5160;margin:0 0 10px}
.xbars{flex:1 1 340px;min-width:0}.xbar{display:flex;align-items:center;gap:12px;margin:10px 0}
.xl{width:72px;font-size:14px;color:#4A5160}.xt{flex:1}.xt span{display:block;height:22px;background:var(--navy);border-radius:4px}.xv{width:52px;font-size:14px;font-variant-numeric:tabular-nums}
@media(max-width:600px){.lcard.wide{grid-column:auto}.hgrid{padding-top:36px;padding-bottom:40px}}
.bio{display:flex;flex-wrap:wrap;gap:28px;align-items:flex-start;background:#fff;border:1px solid var(--line);border-radius:12px;padding:26px;margin:28px 0}
.bio img{width:180px;height:180px;object-fit:cover;border-radius:50%;border:4px solid var(--navy)}.bio>div{flex:1 1 380px;min-width:0}.bio h2{margin:0 0 8px}.bio .btn{margin-top:4px}
@media(max-width:600px){header.site .wrap{flex-direction:column;align-items:flex-start;justify-content:center;height:auto;padding-top:12px;padding-bottom:10px;gap:6px}nav a,nav summary{margin:0 16px 0 0;font-size:14px}nav .menu{left:0;right:auto}.mark{font-size:14px}}

.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:26px;margin:28px 0}
.gc{perspective:1200px;height:440px;cursor:pointer}
.gc input{display:none}
.gci{position:relative;width:100%;height:100%;transition:transform .6s;transform-style:preserve-3d}
.gc input:checked+.gci{transform:rotateY(180deg)}
.gf,.gb{position:absolute;inset:0;backface-visibility:hidden;border-radius:14px;border:8px solid var(--tc);background:#FFFDF6;box-shadow:0 6px 18px rgba(20,23,31,.14);overflow:hidden}
.gb{transform:rotateY(180deg);padding:16px 16px 12px;font-size:13px}
.gtop{background:var(--tc);color:#fff;padding:12px 16px 10px;display:flex;justify-content:space-between;align-items:flex-start}
.gtop .tm{font-size:11px;font-weight:800;letter-spacing:.16em}.gtop .no{font-size:44px;font-weight:900;line-height:.9;color:var(--ta)}
.gname{font-family:Georgia,serif;font-size:24px;font-weight:700;line-height:1.1;margin:12px 16px 2px}
.gpos{margin:0 16px;font-size:11px;letter-spacing:.14em;color:var(--muted);font-weight:700}
.gbig{margin:14px 16px 4px;display:flex;align-items:baseline;gap:10px}.gbig .v{font-size:46px;font-weight:900;color:var(--ink);line-height:1}
.gbig .l{font-size:12px;color:#4A5160;line-height:1.25}
.grow{display:grid;grid-template-columns:1fr 1fr 1fr;margin:10px 16px 0;border-top:2px solid var(--tc)}
.grow div{padding:8px 0 4px}.grow b{display:block;font-size:18px}.grow span{font-size:10.5px;color:var(--muted);letter-spacing:.06em;text-transform:uppercase}
.gspark{margin:8px 16px 0}.gspark small{display:block;font-size:10.5px;color:var(--muted)}
.gflip{position:absolute;bottom:8px;right:12px;font-size:10.5px;color:var(--muted);letter-spacing:.08em}
.gsmall{position:absolute;bottom:8px;left:14px;font-size:10.5px;color:var(--red);font-weight:700;letter-spacing:.06em}
.gb h4{margin:0 0 8px;font-family:Georgia,serif;font-size:18px}.gb table{width:100%;border-collapse:collapse;font-size:12.5px;font-variant-numeric:tabular-nums}
.gb th{font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);text-align:right;padding:4px 2px;border-bottom:2px solid var(--tc)}
.gb th:first-child,.gb td:first-child{text-align:left}.gb td{text-align:right;padding:5px 2px;border-bottom:1px solid var(--line)}
.gb p{margin:10px 0 0;line-height:1.45;color:#3B4150}

.cards.one{grid-template-columns:minmax(260px,330px)}
.plist{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin:12px 0 26px}
.pcard{display:flex;align-items:center;gap:14px;background:#fff;border:1px solid var(--line);border-left:10px solid var(--tc);border-radius:10px;padding:12px 16px;text-decoration:none;color:var(--ink)}
.pcard:hover{border-color:var(--tc)}.pn{font-size:30px;font-weight:900;color:var(--ta);min-width:44px;text-align:center}.pm{font-size:14px;color:#4A5160}.pm b{color:var(--ink);font-size:16px}
"""

from src.site.gameday import CSS as GD_CSS
CSS += GD_CSS

import hashlib
CSS_V = hashlib.sha1(CSS.encode()).hexdigest()[:8]  # changes whenever the CSS changes, so browsers refetch it

NAV = [("index.html", "Home", None),
       (None, "NHL", [("analysis/sabres.html", "Sabres stories", "Previews, post-games and deep dives"),
                      ("cards/index.html", "NHL player cards", "Every skater and goalie, all 32 teams")]),
       (None, "NFL", [("analysis/bills.html", "Bills stories", "Previews, post-games and deep dives"),
                      ("cards/nfl/index.html", "NFL player cards", "Every player, all 32 teams")]),
       ("rankings/index.html", "Rankings", None), ("ledger.html", "Ledger", None), ("about.html", "About", None)]
NAV_JS = ("<script>document.addEventListener('click',e=>{document.querySelectorAll('nav details[open]')"
          ".forEach(d=>{if(!d.contains(e.target))d.removeAttribute('open')})});</script>")   # one menu open at a time


def page(title, body, active, depth=0, desc="Buffalo Bills and Sabres analytics with receipts.", og="allen-seasons.png", full=False):
    up = "../" * depth
    def item(h, n, sub):
        if sub is None:
            return f'<a href="{up}{h}" class="{"on" if n == active else ""}">{n}</a>'
        menu = "".join(f'<a href="{up}{sh}">{sn}<small>{sd}</small></a>' for sh, sn, sd in sub)
        return f'<details><summary class="{"on" if n == active else ""}">{n}</summary><div class="menu">{menu}</div></details>'
    links = "".join(item(*x) for x in NAV)
    t = html.escape(title)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{DOMAIN}/analysis/{og}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}favicon.svg"><link rel="stylesheet" href="{up}style.css?v={CSS_V}"></head><body>
<header class="site"><div class="wrap"><a class="mark" href="{up}index.html">BUFFALO <b>QUANT</b> DESK</a><nav>{links}</nav></div></header>{NAV_JS}
<main class="{"home" if full else "wrap"}">{body}</main>
<footer><div class="wrap">Buffalo Quant Desk. Every number is computed from public play-by-play
(NFL data via nflverse; NHL data from the league's public game feed). Analysis, not wagering advice. Not affiliated with the Buffalo Bills,
Buffalo Sabres, the NFL or the NHL.</div></footer>
<!-- Cloudflare Web Analytics: cookie-free page counts --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "a26a7c50a2a7415992abfa6838b4ebd6"}}'></script>
</body></html>"""


def md_to_html(text):
    h = markdown.markdown(text, extensions=["tables"])
    return h.replace("<table>", '<div class="tablewrap"><table>').replace("</table>", "</table></div>")


def ledger_rows():
    p, g = _read(PRED_CSV, PRED_COLS), _read(GRADE_CSV, GRADE_COLS)
    if p.empty:
        return p, None
    m = p.merge(g, left_on="id", right_on="prediction_id", how="left")
    return m, g


def build_ledger():
    m, g = ledger_rows()
    if m.empty:
        stats = ('<div class="stats"><div class="stat"><div class="n">0</div><div class="l">calls logged</div></div>'
                 '<div class="stat"><div class="n">0</div><div class="l">graded</div></div>'
                 '<div class="stat"><div class="n">&ndash;</div><div class="l">Brier score (lower is better)</div></div></div>')
        table = ('<div class="card"><h3>First card</h3>The first calls are logged before kickoff of '
                 'Bills at Vikings, Monday Night Football, November 9. They appear here the moment they are logged.</div>')
    else:
        graded = m[m.outcome.notna() & (m.outcome != "")]
        brier = f"{graded.brier.astype(float).mean():.3f}" if len(graded) else "&ndash;"
        stats = (f'<div class="stats"><div class="stat"><div class="n">{len(m)}</div><div class="l">calls logged</div></div>'
                 f'<div class="stat"><div class="n">{len(graded)}</div><div class="l">graded</div></div>'
                 f'<div class="stat"><div class="n">{brier}</div><div class="l">Brier score (coin flip = 0.250)</div></div></div>')
        rows = []
        for r in m.itertuples():
            if isinstance(r.outcome, str) and r.outcome != "":
                res = '<span class="hit">Hit</span>' if (float(r.probability) >= .5) == (r.outcome == "1") else '<span class="miss">Miss</span>'
                if float(r.probability) < .5:
                    res += " (we gave it under 50%)"
                res += f" &middot; {html.escape(str(r.actual_value))}"
            else:
                res = '<span class="open">Open</span>'
            rows.append(f"<tr><td>{r.id}</td><td>{html.escape(r.claim_text)}<br><small>{r.game_id} &middot; logged {r.created_at_utc}</small></td>"
                        f"<td>{float(r.probability):.0%}</td><td>{res}</td></tr>")
        table = ('<div class="tablewrap"><table><tr><th>ID</th><th>Call</th><th>Prob.</th><th>Result</th></tr>'
                 + "".join(rows) + "</table></div>")
    body = f"""<div class="kicker">The Ledger</div><h1>Every call. Every miss. Forever.</h1>
<p class="dek">Each prediction is logged with a probability and a timestamp before kickoff, then graded
from the play-by-play. Nothing is deleted or edited.</p>{stats}{table}
<h2>How grading works</h2><ul class="rules">
<li><b>Before kickoff or it doesn't count.</b> The system rejects any call logged after the game starts.</li>
<li><b>Probabilities, not hot takes.</b> A 70% call should hit about 70% of the time. Calibration is the score.</li>
<li><b>Brier score</b> = (probability &minus; outcome)&sup2;, averaged. 0 is perfect, 0.25 is a coin flip.</li>
<li><b>Benchmarks</b> are a naive baseline and public models. Never betting lines.</li>
<li><b>Append-only.</b> Corrections are new rows that reference the old one. The full record is downloadable as <a href="ledger/predictions.csv">CSV</a>.</li></ul>"""
    (SITE / "ledger.html").write_text(page("The Ledger | Buffalo Quant Desk", body, "Ledger"))


# Stories published before the review gate existed (2026-11-08). Everything else must pass docs/editorial-process.md.
LEGACY = {"bills-offense-vs-vikings-defense", "wentz-vs-bills-defense", "sabres-vegas-pregame-nov-8", "sabres-blue-jackets-nov-6",
          "sabres-50-win-mirage", "josh-allen-2018-to-now", "bills-defense-fixed"}


def league_of(kicker):
    """Stories are Sabres (NHL) or Bills (NFL); the kicker starts with the team."""
    if kicker.startswith("Sabres"):
        return "NHL"
    if kicker.startswith("Bills"):
        return "NFL"
    raise ValueError(f"story kicker must start with Sabres or Bills: {kicker!r}")


def check_reviews(articles=None):
    from src.site.review_gate import problems
    bad = {s: problems(ROOT / "reports" / src) for s, src, *_ in (articles or ARTICLES) if s not in LEGACY}
    bad = {s: p for s, p in bad.items() if p}
    if bad:
        raise SystemExit("Review gate (docs/editorial-process.md) blocks:\n" + "\n".join(f"  {s}: {'; '.join(p)}" for s, p in bad.items()))


def build_articles():
    check_reviews()
    out = SITE / "analysis"
    out.mkdir(parents=True, exist_ok=True)
    cards = []
    for slug, src, date, kicker, dek, hero in ARTICLES:
        text = (ROOT / "reports" / src).read_text()
        title = re.match(r"# (.+)", text).group(1)
        text = re.sub(r"^# .+\n", "", text, count=1)
        for img in re.findall(r"\]\(([^)]+\.png)\)", text):
            shutil.copy(ROOT / "reports" / img, out / img)
        when = datetime.strptime(date, "%Y-%m-%d").strftime("%B %-d, %Y")
        body = (f'<div class="kicker">{kicker}</div><h1>{html.escape(title)}</h1>'
                f'<p class="dek">{html.escape(dek)}</p><div class="meta">{when} &middot; Buffalo Quant Desk</div>'
                + md_to_html(text))
        if notes_ready(src):
            body += f'<p class="small"><a href="../notes/{Path(src).stem}.html">Game notes: the stats from this story, ready to share &rarr;</a></p>'
        league = league_of(kicker)
        (out / f"{slug}.html").write_text(page(f"{title} | Buffalo Quant Desk", body, league, 1, dek, hero))
        cards.append((league, f'<div class="card"><h3>{when}</h3><a href="{slug}.html"><b>{html.escape(title)}</b></a><br>{html.escape(dek)}</div>'))
    idx = '<div class="kicker">Analysis</div><h1>The work</h1>' + "".join(c for _, c in cards)
    (out / "index.html").write_text(page("Analysis | Buffalo Quant Desk", idx, "", 1))
    for league, team, fname, other in (("NHL", "Sabres", "sabres.html", "bills.html"), ("NFL", "Bills", "bills.html", "sabres.html")):
        mine = "".join(c for lg, c in cards if lg == league)
        body = (f'<div class="kicker">{league} &middot; {team}</div><h1>{team} stories</h1>' + mine +
                f'<p class="small"><a href="{other}">{"Bills" if team == "Sabres" else "Sabres"} stories</a> &middot; <a href="index.html">All stories</a></p>')
        (out / fname).write_text(page(f"{team} stories | Buffalo Quant Desk", body, league, 1))
    return ARTICLES, {a[0]: (ROOT / "reports" / a[1]).read_text() for a in ARTICLES}


NOTES = ROOT / "reports" / "gamenotes"   # Game Notes only; reports/notes is internal and never published


def notes_ready(story_src):
    """A story's Game Notes publish only after their own review passes (src/reports/game_notes.py)."""
    from src.site.review_gate import status
    f = NOTES / f"{Path(story_src).stem}-notes.md"
    return f.exists() and status(f).startswith("READY")


def build_notes():
    out = SITE / "notes"
    out.mkdir(exist_ok=True)
    n = 0
    for f in sorted(NOTES.glob("*.md")) if NOTES.exists() else []:
        story_stem = f.stem.removesuffix("-notes")
        if not any(Path(a[1]).stem == story_stem for a in ARTICLES):   # never publish notes for a story that isn't live
            print(f"notes not published (story not on the site): {f.name}", file=sys.stderr)
            continue
        if not notes_ready(f"{story_stem}.md"):
            print(f"notes not published (review not READY): {f.name}", file=sys.stderr)
            continue
        text = f.read_text()
        title = re.search(r"^# (.+)$", text, re.M).group(1)
        body = '<div class="kicker">Game notes</div>' + md_to_html(re.sub(r"^<!--.*?-->\n", "", text))
        (out / f"{story_stem}.html").write_text(page(f"{title} | Buffalo Quant Desk", body, "", 1))
        n += 1
    return n


def team_of(kicker):
    return "sabres" if kicker.lower().startswith("sabres") else "bills"


HOME_PER_TEAM = 3  # stories per team on the home page, besides the lead; the rest live on the team and archive pages


def build_home(articles, texts):
    import json
    slug, src, date, kicker, dek, hero = articles[0]
    title = re.match(r"# (.+)", texts[slug]).group(1)
    hj = ROOT / "reports" / src.replace(".md", ".hero.json")
    hd = json.loads(hj.read_text()) if hj.exists() else None
    if hd:
        numeric = all(isinstance(n, (int, float)) for n, _ in hd["big"])
        top = max(n for n, _ in hd["big"]) if numeric else 1
        nums = "".join(f'<div><div class="bign{" dim" if i else ""}">{n}</div><div class="bigl">{html.escape(l)}</div></div>'
                       for i, (n, l) in enumerate(hd["big"]))
        bars = "".join(f'<div class="hbar"><span style="width:{n / top:.0%}"{" class=dim" if i else ""}></span><b>{n}</b></div>'
                       for i, (n, l) in enumerate(hd["big"])) if numeric else ""
        panel = (f'<div class="hpanel"><div class="hlabel">{html.escape(hd["label"])}</div><div class="bigs">{nums}</div>'
                 f'{bars}<p class="hnote">{html.escape(hd["note"])}</p></div>')
    else:
        panel = f'<div class="hpanel"><img src="analysis/{hero}" alt=""></div>'
    m, _ = ledger_rows()
    if m.empty:
        lcards = ('<div class="lcard"><div class="lk">Next up</div><div class="lt">Bills at Vikings</div>'
                  '<div class="ls">Monday Night Football, Nov. 9</div></div>'
                  '<div class="lcard wide"><div class="ls">The first calls are logged before kickoff and appear here the moment '
                  'they are. Every one gets graded after the game, hit or miss.</div></div>')
        record = "No calls graded yet."
    else:
        open_ = m[~m.outcome.astype(str).isin(["0", "1", "0.0", "1.0"])].tail(3)
        show = open_ if len(open_) else m.tail(3)
        lcards = "".join(f'<div class="lcard"><div class="lp">{float(r.probability):.0%}</div>'
                         f'<div class="ls">{html.escape(r.claim_text)}</div></div>' for r in show.itertuples())
        g = m[m.outcome.astype(str).isin(["0", "1", "0.0", "1.0"])]
        hits = sum((g.probability.astype(float) >= .5) == (g.outcome.astype(float) == 1))
        record = f"Record so far: {hits}-{len(g) - hits} on {len(g)} graded calls." if len(g) else "No calls graded yet."
    def acard(s, k, d):
        return (f'<a class="acard {team_of(k)}" href="analysis/{s}.html"><span class="ak">{k}</span>'
                f'<span class="at">{html.escape(re.match(r"# (.+)", texts[s]).group(1))}</span><span class="ad">{html.escape(d)}</span></a>')
    rest = articles[1:]  # the lead story is already the hero
    per_team = {t: [a for a in rest if team_of(a[3]) == t][:HOME_PER_TEAM] for t in ("bills", "sabres")}
    team_secs = "".join(
        f'<section><div class="shead"><h2>Latest {name}</h2><a href="analysis/{t}.html">All {name} stories &rarr;</a></div>'
        f'<div class="agrid">{"".join(acard(s, k, d) for s, _, _, k, d, _ in per_team[t])}</div></section>'
        for t, name in (("bills", "Bills"), ("sabres", "Sabres")) if per_team[t])
    how = ""
    if hd and "explainer" in hd:
        e = hd["explainer"]; mx = max(abs(v) for _, v in e["bars"])
        rows = "".join(f'<div class="xbar"><span class="xl">{html.escape(l)}</span><span class="xt"><span style="width:{max(v, 0) / mx:.0%}"></span></span>'
                       f'<span class="xv">{(f"{v:.1f} pts" if e.get("fmt") == "pts" else f"{v:+.0f} per 100" if e.get("fmt") == "per100" else f"{v:+.1f} goals" if e.get("fmt") == "goals" else f"{v:.2f}" if e.get("fmt") == "score" else f"{v:.1f}".removesuffix(".0") if e.get("fmt") == "num" else f"{v:.1%}")}</span></div>' for l, v in e["bars"])
        how = (f'<section class="how"><div><div class="kicker">{html.escape(e["kicker"])}</div><h2>{html.escape(e["title"])}</h2>'
               f'<p>{html.escape(e["text"])}</p><a href="analysis/{slug}.html">How we measure it &rarr;</a></div><div class="xbars">{rows}</div></section>')
    body = f"""<section class="hero"><div class="wrap hgrid"><div class="hcopy">
<div class="hk">{kicker}</div><h1>{html.escape(title)}</h1><p class="hdek">{html.escape(dek)}</p>
<a class="btn" href="analysis/{slug}.html">Read the story</a></div>{panel}</div></section>
<div class="wrap">
<section><div class="shead"><h2>The Ledger</h2><a href="ledger.html">Every call, graded in public &rarr;</a></div>
<p class="sdek">Every prediction is timestamped before kickoff and graded after. Misses stay up.</p>
<div class="lgrid">{lcards}</div><p class="small">{record}</p></section>
{team_secs}<p class="small"><a href="analysis/">All {len(articles)} stories &rarr;</a></p>
{how}</div>"""
    (SITE / "index.html").write_text(page("Buffalo Quant Desk | Bills and Sabres analytics", body, "Home", full=True))


LINKEDIN = "https://www.linkedin.com/in/charliecraine/"


def build_about():
    body = f"""<div class="kicker">About</div><h1>Buffalo's quant desk.</h1>
<p class="dek">Most sports coverage tells you what happened. We try to tell you what happens next,
put a probability on it, and show our work.</p>
<section class="bio"><img src="charlie.jpg" alt="Charlie Craine" width="180" height="180">
<div><h2>Charlie Craine</h2>
<p>Charlie grew up in Western New York and has been a Bills and Sabres fan his whole life. He has spent two decades
building digital products and data teams, including nearly ten years as a CTO.</p>
<p>He also spent more than three years at Amazon Web Services as Global Head of Startups for Digital Customer Experience, across AWS's
$6 billion startup business.</p>
<p>He's a Kaggle Grandmaster, the top tier of the world's largest data science competition platform, and builds
AI and machine-learning systems, including his own stock trading models. Buffalo Quant Desk uses the same approach on
the Bills and Sabres: start from every play, measure what actually repeats, put a probability on what happens next, and
keep score in public.</p>
<p><a class="btn" href="{LINKEDIN}" rel="noopener">Connect on LinkedIn</a></p></div></section>
<h2>How we work</h2><ul class="rules">
<li><b>Every play, every shot.</b> Everything starts from the leagues' own public play-by-play. Nothing is hand-entered.</li>
<li><b>Plain English.</b> Every story explains where its numbers come from, with real examples, and saves the jargon for the end.</li>
<li><b>Receipts.</b> Every prediction lives on the <a href="ledger.html">Ledger</a>, logged before kickoff and graded in public.</li>
<li><b>Checked twice.</b> Every story is recomputed by an independent review before it's published.</li></ul>
<h2>What we cover</h2><ul class="rules"><li><b>Bills:</b> game previews with logged predictions, post-game reports, and deep dives on players and coaches.</li>
<li><b>Sabres:</b> built on our own expected-goals model, which measures how good a team's scoring chances really are.</li></ul>
<h2>What we don't do</h2><p>Betting content. No odds, lines, picks or units. Projections are analysis, not wagering advice.</p>
<h2>Media</h2><p>Available for radio, podcast and TV segments on the Bills and Sabres. Reach Charlie on
<a href="{LINKEDIN}" rel="noopener">LinkedIn</a>.</p>"""
    (SITE / "about.html").write_text(page("About | Buffalo Quant Desk", body, "About"))


TEAM_COLORS = {  # card colors are our own approximations of each club's palette
    "BUF": ("#003087", "#FFB81C", "SABRES"), "VGK": ("#333F42", "#B4975A", "GOLDEN KNIGHTS"),
    "ANA": ("#F47A38", "#B9975B", "DUCKS"), "BOS": ("#111111", "#FFB81C", "BRUINS"), "CAR": ("#CE1126", "#111111", "HURRICANES"),
    "CBJ": ("#002654", "#CE1126", "BLUE JACKETS"), "CGY": ("#C8102E", "#F1BE48", "FLAMES"), "CHI": ("#CF0A2C", "#111111", "BLACKHAWKS"),
    "COL": ("#6F263D", "#236192", "AVALANCHE"), "DAL": ("#006847", "#8F8F8C", "STARS"), "DET": ("#CE1126", "#1F1F1F", "RED WINGS"),
    "EDM": ("#041E42", "#FF4C00", "OILERS"), "FLA": ("#041E42", "#C8102E", "PANTHERS"), "LAK": ("#111111", "#A2AAAD", "KINGS"),
    "MIN": ("#154734", "#A6192E", "WILD"), "MTL": ("#AF1E2D", "#192168", "CANADIENS"), "NJD": ("#CE1126", "#111111", "DEVILS"),
    "NSH": ("#041E42", "#FFB81C", "PREDATORS"), "NYI": ("#00539B", "#F47D30", "ISLANDERS"), "NYR": ("#0038A8", "#CE1126", "RANGERS"),
    "OTT": ("#111111", "#DA1A32", "SENATORS"), "PHI": ("#F74902", "#111111", "FLYERS"), "PIT": ("#111111", "#FCB514", "PENGUINS"),
    "SEA": ("#001628", "#99D9D9", "KRAKEN"), "SJS": ("#006D75", "#EA7200", "SHARKS"), "STL": ("#002F87", "#FCB514", "BLUES"),
    "TBL": ("#002868", "#8E9090", "LIGHTNING"), "TOR": ("#00205B", "#A2AAAD", "MAPLE LEAFS"), "UTA": ("#111111", "#6CACE4", "MAMMOTH"),
    "VAN": ("#00205B", "#00843D", "CANUCKS"), "WPG": ("#041E42", "#AC162C", "JETS"), "WSH": ("#041E42", "#C8102E", "CAPITALS"),
}


def spark_svg(vals, color, label="Goals saved vs average, running total"):
    if not vals:
        return ""
    w, h = 238, 54
    lo, hi = min(min(vals), 0), max(max(vals), 0)
    rng = (hi - lo) or 1
    xs = [i * w / max(len(vals) - 1, 1) for i in range(len(vals))]
    ys = [h - (v - lo) / rng * h for v in vals]
    zero = h - (0 - lo) / rng * h
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    return (f'<svg viewBox="0 -4 {w} {h + 8}" width="100%" height="{h + 8}" role="img" aria-label="{label}">'
            f'<line x1="0" x2="{w}" y1="{zero:.1f}" y2="{zero:.1f}" stroke="#C9CDD4" stroke-dasharray="3 3"/>'
            f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<circle cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="3.5" fill="{color}"/></svg>')


def card_slug(name):
    import unicodedata
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()   # Sörum -> Sorum
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def card_tile(c, m):
    tc, ta, tname = TEAM_COLORS.get(c["team"], ("#00338D", "#C60C30", c["team"]))
    sign = lambda v: f"{v:+.1f}"
    rows = "".join(f"<tr><td>{r['season']}</td><td>{r['team']}</td><td>{r['gp']}</td><td>{r['sog']}</td>"
                   f"<td>{r['sv']:.3f}</td><td>{sign(r['gsax'])}</td></tr>" for r in c["seasons"])
    close = (f"{c['close_sv']:.3f}" if c["close_sv"] is not None else "&ndash;")
    return f"""<label class="gc" style="--tc:{tc};--ta:{ta}"><input type="checkbox"><div class="gci">
<div class="gf"><div class="gtop"><div class="tm">{tname}<br>{m['season']}</div><div class="no">{c['number'] or ''}</div></div>
<div class="gname">{html.escape(c['name'])}</div><div class="gpos">GOALIE</div>
<div class="gbig"><div class="v">{sign(c['gsax'])}</div><div class="l">goals saved vs. an<br>average goalie<br><b>{c['rk']} of {c['of']}</b> goalies this season</div></div>
<div class="grow"><div><b>{c['gp']}</b><span>Games</span></div><div><b>{c['sv']:.3f}</b><span>Save rate</span></div><div><b>{close}</b><span>Close-in save</span></div></div>
<div class="gspark">{spark_svg(c['spark'], tc)}<small>Goals saved vs. average, running total, game by game (dashed line = average)</small></div>
{'<div class="gsmall">SMALL SAMPLE</div>' if c['small'] else ''}<div class="gflip">TAP TO FLIP &#8635;</div></div>
<div class="gb"><h4>{html.escape(c['name'])}</h4><table><tr><th>Season</th><th>Team</th><th>Games</th><th>Shots</th><th>Save</th><th>vs. Avg</th></tr>{rows}</table>
<p><b>Blended rating: {blend_txt(c['blend'])}</b> goals saved per 100 shots ({c['blend_rk']} of {c['of']}). It mixes this season with seasons back to 2023-24 and
pulls toward average, so a hot or cold dozen games doesn't take over.</p>
<p>Facing {c['sog']} shots this season, an average goalie would have a {c['xsv']:.3f} save rate; he's at {c['sv']:.3f}.
League close-in save rate (within 20 ft): {m['lg_close_sv']:.3f}.</p></div></div></label>"""


def blend_txt(v):
    """'+0.00' reads oddly to fans: say 'right at average' when it rounds to zero."""
    return "0.00 (right at average)" if abs(v) < 0.005 else f"{v:+.2f}"


def card_howto(m):
    return f"""<h2>How to read a card</h2>
<p><b>Goals saved vs. an average goalie</b> is the big number. Every shot that reaches the net or misses it has a chance of going in, based on
where it came from and what kind of shot it was. Add up those chances on every shot a goalie faced and you get how many goals an average goalie
would have allowed. Subtract the goals he actually allowed. Positive means he stopped more than an average goalie would have.</p>
<p><b>Save rate</b> is the share of shots on goal he stopped; the league's is {m['lg_sv']:.3f} this season. <b>Close-in save</b> is the same for
shots from within 20 feet, the hardest ones; the league's is {m['lg_close_sv']:.3f}.</p>
<p><b>The blended rating</b> on the back is our best estimate of how good he is, though goalie numbers bounce around a lot
even over half a season. It adds this season's shots to half the weight of his shots from past
seasons (back to 2023-24), plus {m['shrink']} shots of league-average goaltending, so a dozen games can't swing it too far. As this season's shots
pile up, they take over.</p>
<p><b>The source:</b> the NHL's own play-by-play and our expected-goals model, the same one behind our Sabres stories. Cards marked
<b>small sample</b> have fewer than 300 shots this season. Not affiliated with the NHL or any team; card designs are our own.</p>
<p><b>Updated daily.</b> Cards are rebuilt every morning from the latest games. The value of every shot is re-balanced each day so the league's chances add up to the goals actually scored this season, so a player's chance-based numbers can move by a tenth or so even on a day he didn't play.</p>"""


POS_NAME = {"C": "CENTER", "L": "LEFT WING", "R": "RIGHT WING", "D": "DEFENSE"}


def skater_tile(c, m):
    tc, ta, tname = TEAM_COLORS.get(c["team"], ("#00338D", "#C60C30", c["team"]))
    grp = "forwards" if c["grp"] == "F" else "defensemen"
    rank = (f"<b>{ordn_txt(c['p_rk'])} of {c['of']}</b> {grp} in points per game" if c["p_rk"] else f"fewer than {m['min_gp']} games so far")
    rows = "".join(f"<tr><td>{r['season']}</td><td>{r['team']}</td><td>{r['gp']}</td><td>{r['g']}</td><td>{r['a']}</td>"
                   f"<td>{r['p']}</td><td>{r['ixg']:.1f}</td></tr>" for r in c["seasons"])
    fo = f"{c['fo_pct']:.1%} on {c['fo_n']}" if c["fo_pct"] is not None else "&ndash;"
    ixg_rk = f" ({ordn_txt(c['ixg_rk'])} of {c['of']} {grp})" if c["ixg_rk"] else ""
    return f"""<label class="gc" style="--tc:{tc};--ta:{ta}"><input type="checkbox"><div class="gci">
<div class="gf"><div class="gtop"><div class="tm">{tname}<br>{m['season']}</div><div class="no">{c['number'] or ''}</div></div>
<div class="gname">{html.escape(c['name'])}</div><div class="gpos">{POS_NAME.get(c['pos'], c['pos'])}</div>
<div class="gbig"><div class="v">{c['p']}</div><div class="l">{'point' if c['p'] == 1 else 'points'} ({plural(c['g'], 'goal')}, {plural(c['a'], 'assist')})<br>{rank}</div></div>
<div class="grow"><div><b>{c['gp']}</b><span>Games</span></div><div><b>{c['ixg']:.1f}</b><span>Chances created</span></div><div><b>{c['fin']:+.1f}</b><span>Finishing</span></div></div>
<div class="gspark">{spark_svg(c['spark'], tc, "Points, running total")}<small>Points, running total, game by game</small></div>
{'<div class="gsmall">SMALL SAMPLE</div>' if c['small'] else ''}<div class="gflip">TAP TO FLIP &#8635;</div></div>
<div class="gb"><h4>{html.escape(c['name'])}</h4><table><tr><th>Season</th><th>Team</th><th>GP</th><th>G</th><th>A</th><th>P</th><th>Chances</th></tr>{rows}</table>
<p><b>This season:</b> {plural(c['ppg'], 'power-play goal')}, {c['sog']} shots on goal; {c['close']} shots from within 20 feet and {c['reb']} rebound shots (on goal or missed).
Chances created {c['ixg']:.1f}, or {c['ixg_pg']:.2f} a game{ixg_rk}. Faceoffs won: {fo}.</p>
<p>{c['hits']} hits, {c['blocks']} blocked shots, {c['take']} takeaways, {c['give']} giveaways.</p>{expect_back(c, m)}</div></div></label>"""


def plural(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


def expect_back(c, m):
    if c.get("rate_p82") is None:
        return ""
    return (f"<p><b>Our rating:</b> about {round(c['rate_p82'])} points per 82 games ({round(c['rate_g82'])} goals). "
            f"If he plays all {c.get('remaining', m['remaining'])} remaining games: about {round(c['proj_g'])} goals, {round(c['proj_p'])} points.</p>")


def expect_li(c, m):
    if c.get("rate_p82") is None:
        return ""
    if c.get("pace_p82") is None:
        pace = ""
    elif c["gp"] < 10:
        pace = f"He's played only {plural(c['gp'], 'game')} this season, too few for a pace to mean much; "
    else:
        pace = f"This season he's on pace for {round(c['pace_p82'])} points per 82 games; "
    return (f"<li><b>What to expect:</b> {pace}our rating, built from every season since 2023-24, says about {round(c['rate_p82'])} "
            f"({round(c['rate_g82'])} goals). If he plays all {c.get('remaining', m['remaining'])} remaining games, that's about {round(c['proj_g'])} goals and "
            f"{round(c['proj_p'])} points for the season.</li>")


def ordn_txt(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def rating_howto(m):
    import json
    p = ROOT / "reports" / "cards" / "player_model_backtest.json"
    if not p.exists():
        return ""
    bt = json.loads(p.read_text())
    t17 = next(t for t in bt["tests"] if t["season"] == 20252026 and t["checkpoint_games"] == 17)
    r = t17["results"]["p"]
    return f"""<p><b>Our rating</b> is our best guess at how many points he'll score per game from here on. It blends his assists and the chances he
creates this season with every season back to 2023-24, counting last season half as much as this one and each season before half as much again,
and pulls a little toward the average forward or defenseman so a hot or cold month can't take over. Goals come from those chances, adjusted for
how well he's finished over his career; that adjustment is pulled toward average, because finishing carries over from year to year much less
than chances do. <b>How we checked it:</b> we set it up using 2024-25, then had it project every skater's rest of 2025-26 after 17
games, using only player stats known at the time ({t17['skaters']} skaters). Its projections missed a player's actual rest-of-season points by
{r['model']['abs_err_rest']:.1f} on average. Going by each player's pace at that point missed by {r['pace']['abs_err_rest']:.1f}; going by last season,
{r['last_season']['abs_err_rest']:.1f}. Projected season totals assume he plays every remaining game; injuries and lineup changes will move them.</p>"""


def skater_howto(m):
    lgf, lgd = m["lg"].get("F", {}), m["lg"].get("D", {})
    return f"""<h2>How to read a skater card</h2>
<p><b>Points</b> are goals plus assists, the big number. The rank compares his points per game with every NHL forward or defenseman who has
played {m['min_gp']} or more games this season ({m['n_groups'].get('F', 0)} forwards, {m['n_groups'].get('D', 0)} defensemen). Forwards in that
group average {lgf.get('p_pg', 0):.2f} points a game; defensemen, {lgd.get('p_pg', 0):.2f}.</p>
<p><b>Chances created</b> is what his own shots were worth in goals. Every shot that reaches the net or misses it has a chance of going in,
based on where it came from and what kind of shot it was; add them up and you get his chances. Shots at an empty net don't count. Forwards average
{lgf.get('ixg_pg', 0):.2f} a game; defensemen, {lgd.get('ixg_pg', 0):.2f}. <b>Finishing</b> is his goals on those shots minus his chances: positive means he's
scored more than the chances were worth. Finishing bounces around much more than chances do. For forwards with 40+ games in back-to-back seasons
({m['carry']['pairs']} pairs, 2023-24 to 2025-26), on a scale where 1 means one season perfectly predicts the next and 0 means not at all, chances
per game scored {m['carry']['chances']:.2f} and finishing {m['carry']['finishing']:.2f}. So a big plus or minus early on often fades.</p>
{rating_howto(m)}
<p><b>On the back:</b> power-play goals (scored while the other team was short-handed by a penalty), shots, close-in and rebound shots,
faceoffs (shown once he's taken 50), and hits, blocked shots, takeaways and giveaways. Those last four are recorded by each rink's scorers.</p>
<p><b>What's not here yet:</b> ice time. Our feed doesn't include shift data yet, so nothing on these cards is per minute or "while he's on
the ice." That's next.</p>
<p><b>The source:</b> the NHL's own play-by-play and our model of each shot's chance of going in, the same one behind our Sabres stories. We checked every
player's goal total against the league feed's own running count. Cards marked <b>small sample</b> have fewer than {m['min_gp']} games.
Not affiliated with the NHL or any team; card designs are our own.</p>
<p><b>Updated daily.</b> Cards are rebuilt every morning from the latest games. The value of every shot is re-balanced each day so the league's chances add up to the goals actually scored this season, so a player's chance-based numbers can move by a tenth or so even on a day he didn't play.</p>"""


def build_skater_cards(out, groups, slugs):
    import json
    src = ROOT / "reports" / "cards" / "skaters_league.json"
    if not src.exists():
        src = ROOT / "reports" / "cards" / "skaters.json"
    if not src.exists():
        return None
    d = json.loads(src.read_text())
    m = d["meta"]
    asof = datetime.strptime(m["as_of"], "%Y-%m-%d").strftime("%B %-d, %Y")
    for c in d["cards"]:
        slug = slugs[("S", c["id"])]
        tc, ta, tname = TEAM_COLORS.get(c["team"], ("#00338D", "#C60C30", c["team"]))
        grp = "forwards" if c["grp"] == "F" else "defensemen"
        rk = f", {ordn_txt(c['p_rk'])} of {c['of']} {grp} in points per game" if c["p_rk"] else ""
        body = f"""<div class="kicker"><a href="index.html">Player cards</a> &middot; {tname.title()}</div><h1>{html.escape(c['name'])}</h1>
<p class="dek">{POS_NAME.get(c['pos'], c['pos']).title()}, {tname.title()}. {plural(c['g'], 'goal')} and {plural(c['a'], 'assist')} in {plural(c['gp'], 'game')}{rk}.
Numbers through {asof}.</p>
<div class="cards one">{skater_tile(c, m)}</div>
<h2>This season</h2><ul class="rules">
<li><b>Chances created {c['ixg']:.1f}</b> ({c['ixg_pg']:.2f} a game): what his own shots at a goalie were worth in goals. He has {plural(c['g'], 'goal')}{(f", {c['en_g']} of them into an empty net" if c['en_g'] else "")}; finishing {c['fin']:+.1f}{(" (empty-net goals don't count toward it)" if c['en_g'] else "")}.</li>
<li><b>{c['sog']} shots on goal</b>; {c['close']} shots from within 20 feet and {c['reb']} rebound shots (on goal or missed). {plural(c['ppg'], 'power-play goal')}.</li>
{'<li><b>Small sample.</b> Fewer than ' + str(m['min_gp']) + ' games; these numbers can move a lot.</li>' if c['small'] else ''}
{expect_li(c, m)}
{f"<li>He also played for another team this season; the card counts his {tname.title()} games, and the rank and the season projection use his whole season ({plural(c['season_g'], 'goal')}, {plural(c['season_p'], 'point')} in all).</li>" if c.get('other_team') else ''}</ul>
{skater_howto(m)}"""
        (out / f"{slug}.html").write_text(page(f"{c['name']} | Player card | Buffalo Quant Desk", body, "NHL", 1,
                                               f"{c['name']}: {plural(c['g'], 'goal')}, {plural(c['a'], 'assist')}, {plural(c['p'], 'point')} this season."))
        groups.setdefault(tname.title() + " skaters", []).append(
            f'<a class="pcard" href="{slug}.html" style="--tc:{tc};--ta:{ta}"><span class="pn">{c["number"] or ""}</span>'
            f'<span class="pm"><b>{html.escape(c["name"])}</b><br>{POS_NAME.get(c["pos"], c["pos"]).title()} &middot; {c["g"]}-{c["a"]}-{c["p"]}</span></a>')
    return asof


def card_slugs():
    """One URL per player. Name slugs (existing Sabres URLs stay put); a name shared by two players gets the team added for non-Sabres."""
    import json
    cards = ROOT / "reports" / "cards"
    pick = lambda a, b: cards / a if (cards / a).exists() else cards / b
    people = [("G", c["id"], c["name"], c["team"], "g") for c in json.loads(pick("goalies_league.json", "goalies.json").read_text())["cards"]]
    if pick("skaters_league.json", "skaters.json").exists():
        people += [("S", c["id"], c["name"], c["team"], "d" if c["grp"] == "D" else "f")
                   for c in json.loads(pick("skaters_league.json", "skaters.json").read_text())["cards"]]
    base = {}
    for k, i, n, tm, ps in people:
        base.setdefault(card_slug(n), []).append((k, i, tm, ps))
    out = {}
    for s, who in base.items():
        same_team = len({tm for _, _, tm, _ in who}) < len(who)
        for k, i, tm, ps in who:
            if len(who) == 1 or (tm == "BUF" and not same_team):
                out[(k, i)] = s
            else:   # e.g. two Elias Petterssons in Vancouver: elias-pettersson-van-f, elias-pettersson-van-d
                out[(k, i)] = f"{s}-{tm.lower()}" + (f"-{ps}" if same_team else "")
    assert len(set(out.values())) == len(out), "card URL collision"
    return out


def build_cards():
    import json
    src = ROOT / "reports" / "cards" / "goalies_league.json"
    if not src.exists():
        src = ROOT / "reports" / "cards" / "goalies.json"
    out = SITE / "cards"
    out.mkdir(exist_ok=True)
    if not src.exists():
        return
    slugs = card_slugs()
    d = json.loads(src.read_text())
    m = d["meta"]
    asof = datetime.strptime(m["as_of"], "%Y-%m-%d").strftime("%B %-d, %Y")
    groups = {}
    for c in d["cards"]:
        slug = slugs[("G", c["id"])]
        tc, ta, tname = TEAM_COLORS.get(c["team"], ("#00338D", "#C60C30", c["team"]))
        close_n = f" on {c['close_sog']} close-in shots" if c["close_sog"] else ""
        body = f"""<div class="kicker"><a href="index.html">Player cards</a> &middot; {tname.title()}</div><h1>{html.escape(c['name'])}</h1>
<p class="dek">Goalie, {tname.title()}. {sign_txt(c['gsax'])} goals saved compared with an average goalie this season, {c['rk']} of {c['of']}
goalies, over {c['gp']} games and {c['sog']} shots on goal. Numbers through {asof}.</p>
<div class="cards one">{card_tile(c, m)}</div>
<h2>This season</h2><ul class="rules">
<li><b>Save rate {c['sv']:.3f}</b>; an average goalie facing his shots would be at {c['xsv']:.3f}. League: {m['lg_sv']:.3f}.</li>
<li><b>Close-in save rate {c['close_sv']:.3f}</b>{close_n}. League: {m['lg_close_sv']:.3f}.</li>
<li><b>Blended rating {blend_txt(c['blend'])}</b> goals saved per 100 shots, {c['blend_rk']} of {c['of']}.</li>
{'<li><b>Small sample.</b> Fewer than 300 shots this season; these numbers can move a lot.</li>' if c['small'] else ''}
{'<li>He also played for another team this season. These numbers cover his whole season; the table on the back of the card splits it by team.</li>' if c.get('other_team') else ''}</ul>
{card_howto(m)}"""
        (out / f"{slug}.html").write_text(page(f"{c['name']} | Goalie card | Buffalo Quant Desk", body, "NHL", 1,
                                               f"{c['name']}: {sign_txt(c['gsax'])} goals saved vs. an average goalie this season."))
        groups.setdefault(tname.title() + " goalies", []).append(
            f'<a class="pcard" href="{slug}.html" style="--tc:{tc};--ta:{ta}"><span class="pn">{c["number"] or ""}</span>'
            f'<span class="pm"><b>{html.escape(c["name"])}</b><br>Goalie &middot; {sign_txt(c["gsax"])} goals saved vs. average</span></a>')
    sk_asof = build_skater_cards(out, groups, slugs)
    order = sorted(groups, key=lambda k: (0 if k.startswith("Sabres") else 1, k.rsplit(" ", 1)[0], 0 if k.endswith("skaters") else 1))
    teams = []
    for k in order:
        tn = k.rsplit(" ", 1)[0]
        if tn not in teams:
            teams.append(tn)
    anchor = lambda tn: card_slug(tn)
    nav = " &middot; ".join(f'<a href="#{anchor(tn)}">{tn}</a>' for tn in teams)
    lists, seen = "", set()
    for k in order:
        tn = k.rsplit(" ", 1)[0]
        idattr = f' id="{anchor(tn)}"' if tn not in seen else ""
        seen.add(tn)
        lists += f'<h2{idattr} class="tgrp">{k}</h2><div class="plist">{"".join(groups[k])}</div>'
    search = ('<p><input id="cardq" type="search" placeholder="Find a player" aria-label="Find a player" '
              'style="width:100%;max-width:420px;padding:10px 12px;font-size:16px;border:1px solid #C9CDD4;border-radius:8px"></p>'
              '<script>document.getElementById("cardq").addEventListener("input",function(e){var q=e.target.value.toLowerCase();'
              'document.querySelectorAll(".pcard").forEach(function(a){a.style.display=a.textContent.toLowerCase().indexOf(q)>-1?"":"none"});'
              'document.querySelectorAll(".plist").forEach(function(l){var v=[].some.call(l.children,function(a){return a.style.display!=="none"});'
              'l.style.display=v?"":"none";l.previousElementSibling.style.display=v?"":"none"})});</script>')
    n_cards = sum(len(v) for v in groups.values())
    body = f"""<div class="kicker">Player cards</div><h1>Player cards</h1>
<p class="dek">One card for every NHL player this season ({n_cards} of them), built from the league's play-by-play: points, chances, a rating
from every season since 2023-24, and a projection. Sabres first. <a href="nfl/index.html"><b>NFL cards, Bills first, are here.</b></a> Skater cards through {sk_asof or asof}; goalie cards through {asof}.</p>
{search}<p class="small">{nav}</p>{lists}"""
    (out / "index.html").write_text(page("Player cards | Buffalo Quant Desk", body, "NHL", 1, "Player cards with receipts."))


def sign_txt(v):
    return f"{v:+.1f}"


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    (SITE / "style.css").write_text(CSS)
    (SITE / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#00338D"/>'
                                      '<path d="M8 22h4V14H8zm6 0h4V9h-4zm6 0h4v-5h-4z" fill="#fff"/><rect x="7" y="24" width="18" height="2" fill="#C60C30"/></svg>')
    articles, texts = build_articles()
    build_notes()
    from src.site import gameday
    m, _ = ledger_rows()
    gameday.build_home(articles, texts, m, page, SITE)
    gameday.build_numbers(articles, texts, page, SITE)
    gameday.build_ledger(m, page, SITE)
    build_about()
    build_cards()
    try:   # an NFL card problem must not stop the NHL cards or the stories from publishing
        from src.site.nfl_cards import build_nfl_cards
        build_nfl_cards()
    except Exception as e:  # noqa: BLE001
        if os.environ.get("CF_PAGES"):   # no tests run on Cloudflare: fail the deploy rather than ship without NFL cards
            raise
        print(f"WARNING: NFL cards not built: {e!r}", file=sys.stderr)
    from src.site.compare import build_compare
    build_compare(SITE, page, card_slugs(), CSS_V)
    shutil.copy(ROOT / "assets" / "charlie.jpg", SITE / "charlie.jpg")
    (SITE / "ledger").mkdir(exist_ok=True)
    for f in (PRED_CSV, GRADE_CSV):
        if f.exists():
            shutil.copy(f, SITE / "ledger" / f.name)
        else:
            (SITE / "ledger" / f.name).write_text(",".join(PRED_COLS if f == PRED_CSV else GRADE_COLS) + "\n")
    (SITE / "404.html").write_text(page("Not found | Buffalo Quant Desk", '<h1 style="margin-top:50px">Not found.</h1><p><a href="/">Home</a></p>', ""))
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    urls = (["", "analysis/", "cards/", "rankings/", "ledger.html", "about.html", "numbers/"] + [f"analysis/{a[0]}.html" for a in ARTICLES]
            + [f"cards/{p.name}" for p in sorted((SITE / "cards").glob("*.html")) if p.name != "index.html"])
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{DOMAIN}/{u}</loc></url>" for u in urls) + "</urlset>")
    print("site built:", sorted(str(p.relative_to(SITE)) for p in SITE.rglob("*") if p.is_file()))


if __name__ == "__main__":
    main()
