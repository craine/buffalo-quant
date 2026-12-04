# Editor review: 2026-wk13-ne-preview (stage 3)

**One-sentence version:** The Bills are 60% to win at New England because their pass defense has been the NFL's best since the bye while the Patriots' passing has cooled, and the big unknown is whether Drake Maye plays.

**Verdict: needs edits.** Numbers and structure are sound. A fan has to get through four sentences of setup before the 60%, the story never says "here's what decides Sunday", and one banned phrase is still in. Fixes are wording and order only. Every number in the replacement text is already in the story.

Banned-phrase scan: "go the other way" appears once (issue 2). None of the others appear.

## Ranked edits

### 1. Lead: put the 60% first and say what decides Sunday
Right now the 60% is the last sentence of an all-bold paragraph, and the reader never hears "this is the matchup that decides it."

Current:
> **New England is the only team to beat the Bills this season: 29-26 in Orchard Park in Week 4, on a 23-yard Drake Maye touchdown pass with 1:55 left.
> Since its Week 7 bye, Buffalo's pass defense has been the best in the NFL on competitive snaps. New England's passing peaked right after that win, then cooled.
> And Drake Maye was hurt early in Week 10 and didn't play in Week 12; he hasn't been put on injured reserve, but whether he plays won't be known until about
> 90 minutes before kickoff. Our model gives the Bills a 60% chance to win, and makes two more calls: the Bills' passing game helps more than it hurts (66%), and so does the Patriots' (59%).**

Replace with:
> **Our model gives the Bills a 60% chance to win at New England on Sunday, in a rematch of their only loss: 29-26 in Orchard Park in Week 4, on a 23-yard Drake Maye touchdown pass with 1:55 left.**
>
> What decides it: Buffalo's pass defense against New England's passing game. Since Buffalo's Week 7 bye, its pass defense has been the best in the NFL on competitive snaps. New England's passing peaked right after that Week 4 win, then cooled.
>
> The big unknown is Maye. He was hurt early in Week 10 and didn't play in Week 12. He hasn't been put on injured reserve, but whether he plays won't be known until about 90 minutes before kickoff.
>
> We also make two more calls: the Bills' passing game helps more than it hurts (66%), and so does the Patriots' (59%).

### 2. Banned phrase in call 3: "went the other way"
Current:
> on the backups' 66 it would say 46%, but DeVito's one start went the other way, so our numbers can't tell how much a backup would change it.

Replace with:
> on the backups' 66 dropbacks it would say 46%. But in DeVito's one start, New England's passing gained +0.23 a dropback, so our numbers can't tell how much a backup would change this call.

(+0.23 is already in the story, in the Maye bullet. This also fixes "the backups' 66", which is missing its noun.)

### 3. The section header should tell the story
Current:
> ## The two stretches that matter

Replace with:
> ## What decides Sunday: Buffalo's pass defense vs. New England's passing

### 4. Lead each bullet with the rank, not the decimal
Fans read "17th" in a second. "+0.07 a dropback" looks like a stat line. Same numbers, new order.

Current:
> - **The Bills' pass defense** allowed +0.07 a dropback in Weeks 1-4 (17th in the NFL). It got worse in the two games right after the loss to New England
>   (+0.24, 30th). Since the Week 7 bye it has allowed -0.32, 1st in the league, on 121 dropbacks.

Replace with:
> - **The Bills' pass defense** was 17th in the NFL in Weeks 1-4 (+0.07 allowed a dropback). It fell to 30th in the two games right after the loss to New England
>   (+0.24). Since the Week 7 bye it has been 1st in the league (-0.32, on 121 dropbacks).

Current:
> - **The Patriots' passing game** gained +0.01 a dropback in Weeks 1-4 (20th), then +0.42 in Weeks 5-7 (1st in the NFL),
>   then about zero in Weeks 8-12 (19th). In the Week 4 win it gained +0.28 a dropback, every snap counted.

Replace with:
> - **The Patriots' passing game** was 20th in Weeks 1-4 (+0.01 a dropback), jumped to 1st in the NFL in Weeks 5-7 (+0.42),
>   then fell to 19th in Weeks 8-12 (about zero). In the Week 4 win over Buffalo it gained +0.28 a dropback, every snap counted.

### 5. Remove the scorecard decimals from the body
"Scored 0.232 on our scorecard (0 is perfect)" is a Brier score with the label taken off. It's jargon, and the exact figures are already in "For the stat-heads". The bucket sentence after it is the fan-readable proof, so keep that.

Current:
> Its calls scored
> 0.232 on our scorecard (0 is perfect), against 0.245 for always guessing the training-years rate of 57%.

Replace with:
> Its calls were more accurate than always guessing 57%, the rate from the years it was built on.

### 6. Call 1's conversion sentence is hard to follow
Current:
> To turn that into a win chance, we replay how far real games have
> landed from its projections.

Replace with:
> To turn that into a win chance, we look at how far real scores have landed from its projections in past games.

### 7. "Every snap counted" vs. "competitive snaps": tell the fan why they switch
The stretches use competitive snaps. Calls 2 and 3 and the table count every snap. A fan won't notice the switch without help.

Current (call 2):
> That means Buffalo's average points per dropback on Sunday, every snap counted, is above zero.

Replace with:
> That means Buffalo's average points per dropback on Sunday is above zero, counting every snap, blowout or not.

### 8. Hero: say what makes Maye's status matter, and drop "competitive snaps only"
The hero is seen without the story, and "competitive snaps only" is our term, not a fan's.

Current: `"where the Bills' pass defense ranks since its Week 7 bye, competitive snaps only"`
Replace: `"where the Bills' pass defense ranks since its Week 7 bye, blowout snaps left out"`

Current: `"Drake Maye was hurt in Week 10 and missed Week 12. His status shapes Sunday."`
Replace: `"Drake Maye was hurt in Week 10 and missed Week 12. Whether he plays won't be known until about 90 minutes before kickoff."`

### 9. Chart (optional; the PNG would need regenerating before it's frozen)
The title is the takeaway and the chart reads well. The one five-second problem is that the two lines are good in opposite directions. The subtitle only covers one of them.

Current subtitle: `Competitive snaps only. For the Bills' defense, lower is better. Ranks in parentheses. Buffalo's bye was Week 7.`
Replace: `Competitive snaps only. Lower is better for the Bills' defense; higher is better for the Patriots' passing. Ranks in parentheses. Buffalo's bye was Week 7.`

### 10. Small cleanups
- Current: `Buffalo's running game (2nd) meets a Patriots run defense that ranks 9th; New England's running game (19th) has been below average.`
  Replace: `Buffalo's running game (2nd) meets a Patriots run defense that ranks 9th. New England's running game (19th) has been below average.`
- Unbold the lead after its first sentence (done in edit 1). An all-bold paragraph reads as a wall.

## Checked and fine
- Quant caveats are kept with the same meaning: the Week 8 break was chosen after looking (paragraph unchanged); Maye's status isn't known until inactives (edit 1 and hero); our numbers can't tell how much a backup changes call 3 (edit 2); the passing model's edge is modest ("It's a modest edge" unchanged).
- The Ledger line ("These are our models' numbers. They count once they're logged...") is the pre-logging template. It updates after logging, so no edit.
- Calls 2 and 3 use the required "helps more than it hurts" wording and read on their own. The table rows read on their own, and the note under the table says QB scrambles count as dropbacks.
- The weather section is short and clear. The Maye "9th of 28, one spot behind Josh Allen" line is a good fan nugget, so keep it.
