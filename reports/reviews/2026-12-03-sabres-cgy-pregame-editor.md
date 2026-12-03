# Editor review (stage 3): 2026-12-03-sabres-cgy-pregame

**One-sentence version:** Calgary is the NHL's lowest-scoring team mostly because it doesn't make chances, and that kind of problem tends to stick. But the Sabres give up a lot of chances, so our model calls it close: Buffalo 52%.

**Verdict: NEEDS EDITS** (wording and order only, nothing structural; doable well before 8 p.m. ET). There are no banned phrases ("lopsided", "the home kind", "go the other way", "in reverse", "good end/bad end") in the story, the hero or the chart. The body has no jargon. All numbers are unchanged: every number in the replacement text already appears in the story.

## Ranked edits (most important first)

### 1. The call is buried. Move the prediction and the matchup up.
The reader tonight wants the hook, the matchup and our call, but "Our prediction" comes last, after two methods sections and the goalie table.
Move the sections into this order: lead, chart, **Our prediction**, **The matchup**, **In goal**, **How Calgary got to the bottom**, **Will Calgary's poor finishing last?**, For the stat-heads. Don't change any section's text except as listed below.

### 2. "could be chance" (line 34): a pun on "chances" that confuses the reader
Replace: `which could mean
something about its shooters, or could be chance; three seasons isn't enough to tell.`
With: `which could mean
something about its shooters, or could be luck; three seasons isn't enough to tell.`

### 3. Lead: "just behind Columbus" is unclear in a lowest-scoring list, and the lead buries the turn
Replace: `Calgary scores fewer goals a game than any team in the NHL: 73 in 29 games, just behind Columbus (63 in 25).`
With: `Calgary scores fewer goals a game than any team in the NHL: 73 in 29 games, a hair below Columbus (63 in 25).`

Replace: `Buffalo is a good opponent for a team like that to face: the Sabres allow the 5th-most chances in the NHL. Two nights after losing in a shootout in Edmonton,
the Sabres are 11-11-5. Our model, which counts chances, not finishing, gives Buffalo a 52% chance to win.**`
With: `The catch for Buffalo: the Sabres allow the 5th-most chances in the NHL. Two nights after losing in a shootout in Edmonton,
the Sabres are 11-11-5. Our model, which counts chances, not finishing, gives Buffalo a 52% chance to win.**`

### 4. Headline: put the call in it
Replace: `# Sabres at Flames: the NHL's lowest-scoring team meets a defense that gives up chances`
With: `# Sabres at Flames: Buffalo 52% against the NHL's lowest-scoring team`
(Optional. If Charlie wants to keep the matchup angle, keep the current headline. Edit 3 still applies.)

### 5. Hero JSON: the lines don't read on their own
- `"label": "Sabres at Flames, Thursday 8 p.m."` -> `"label": "Sabres at Flames, Thursday 8 p.m. ET"` (the game is in Mountain time, so the label needs the zone. "8 p.m. ET" is already in the dek.)
- `"what Calgary's chances are worth a game, 30th of 32"` -> `"goals Calgary's chances are worth a game, 30th of 32 in the NHL"` (without "goals" the 2.47 has no unit)
- `"Buffalo's chance to win in Calgary, our model"` -> `"Buffalo's chance to win in Calgary tonight, per our model"`

### 6. Method paragraph (lines 16-17): comma splice and a stiff word
Replace: `We checked the method on a full season it wasn't built on (2025-26), this season's shots are never used to build it, and each
season we scale the values so the league's chances add up to the league's goals.`
With: `We tested the method on a full season it hadn't seen (2025-26), and this season's shots are never used to build it. Each
season we adjust the values so the whole league's chances add up to the league's actual goals.`

### 7. Section header that doesn't say whose finishing
Replace: `## Will the finishing last?`
With: `## Will Calgary's poor finishing last?`

### 8. "Will the finishing last" bullets: wrong order, and a stray blank line splits the list in two
The league finishing bullet and the league chances bullet belong together, with Calgary's own history after them. Replace lines 27-32 with:
```
- **Teams in the bottom quarter for finishing** in the first half scored about 12 goals fewer than their chances were worth. In the second half, about 2 fewer: most of the gap closed.
- **Chances last longer.** Teams in the bottom quarter for creating chances in the first half were about 12 goals' worth behind the league average. In the second half
  they were still about 11 behind.
- **Calgary's own history:** over full seasons, the Flames scored 5 fewer goals than their chances were worth in 2023-24,
  7 fewer in 2024-25 and 15 fewer in 2025-26.
```
Also cut the reference to the earlier story so this one stands alone:
Replace: `into its first 41 games and its last 41, the same split we used for Edmonton on Tuesday.`
With: `into its first 41 games and its last 41.`

### 9. Prediction paragraph: say "overtime", and fix "favor Buffalo's better chances"
Replace: `with about a 16% chance the game is tied after 60 minutes.`
With: `with about a 16% chance the game goes to overtime.`
Replace: `On neutral ice it would favor Buffalo's
better chances; Calgary's home ice narrows that to close to even.`
With: `On neutral ice it would favor Buffalo, which makes more chances; Calgary's home ice narrows that to close to even.`

### 10. Goalie table intro is choppy
Replace: `Goals saved compared with an average goalie facing the same shots. Positive is good. Goalies with three or more games.`
With: `The last column is goals saved compared with an average goalie facing the same shots: above zero is better than average. Goalies with three or more games.`

### 11. Chart (low priority; do it only if there's time before the images are frozen)
The title is a good takeaway and a fan can read the chart in five seconds.
- The y-axis label `Chances allowed, goals per game (fewer is higher)` is hard to parse. Use `Chances allowed: what opponents' chances were worth, goals per game (higher = fewer allowed)`.
- The footer reads `expected-goals model`, which is jargon on a body image. Use `Buffalo Quant Desk chance model`.

## FYI for the Quant (no edit made, numbers untouched)
- Line 19-20: a reader who subtracts gets 85 - 72 = 13, but the story says "about 14". Unrounded it's 85.4 - 71.6 = 13.8, so the claim is right but it looks like a typo. Consider "about 85" -> one decimal, or keep it and accept the risk. That's the Quant's call.
- Stat-heads: Buffalo's goaltending rank is (24) on line 72 but 23 on line 75 and in the body. Calgary's finishing rank is 25 on line 71 and 24 on line 75. The difference looks like per-game vs. season-total ranks, but line 72 doesn't say which. Label it or make them match.
