# Editor review: 2026-wk13-ne-preview, version 1 (Maye out), stage 3

**One-sentence version:** If Drake Maye sits, our model gives the Bills a 70% chance to win at New England, up from 60% with him, and the matchup turns on the NFL's best pass defense since the bye against a backup quarterback.

**Verdict: needs edits.** The story is sound. All fixes are wording and order, and every number in the replacement text is already in the story. The lead is close, but "with Maye out" (the reason for the 70%) arrives only in the third sentence, after the Week 4 recap. Call 1 also puts its "how we checked it" in the middle of the math. I kept the Quant-required meaning in every edit: the sentence "The Patriots haven't announced his status; this version assumes he's out." is kept verbatim, the model still counts neither team's other injuries, and the version-1 box is unchanged.

**Banned phrases:** I grepped the story and hero for all five. None appear.

## Ranked edits

### 1. Lead: put "if Maye is out" in the first sentence (top issue)
A fan reads "70%" and has to wait two sentences to learn why it isn't the 60% the rematch framing suggests. The Maye condition is the story, so it goes first and the rematch goes second.

Current (lines 3-4):
> **Our model gives the Bills a 70% chance to win at New England on Sunday, in a rematch of their only loss: 29-26 in Orchard Park in Week 4, on a 23-yard Drake Maye touchdown pass with 1:55 left.
> He has a fibula injury and hasn't practiced this week. The Patriots haven't announced his status; this version assumes he's out.**

Replace with:
> **Our model gives the Bills a 70% chance to win at New England on Sunday if Drake Maye doesn't play, up from 60% with him.**
> Maye has a fibula injury and hasn't practiced this week. The Patriots haven't announced his status; this version assumes he's out.
> It's a rematch of Buffalo's only loss: 29-26 in Orchard Park in Week 4, on a 23-yard Maye touchdown pass with 1:55 left.

The lead now has only one bold sentence. "Buffalo's" replaces "their", which could be misread as the Patriots.

Then, because the 60% is now in the lead, line 6 changes:
Current:
> Maye's absence is worth about 10 percentage points of win chance to Buffalo: with him, the same model would say 60%. And he isn't the Patriots' only injury.

Replace with:
> Maye's absence is worth about 10 percentage points of win chance to Buffalo. And he isn't the Patriots' only injury.

(Keep the rest of that paragraph, including "Our model doesn't count any of those, or the Bills' own injuries (James Cook missed Thursday's practice with an illness).")

### 2. Call 1: math first, then "How we checked it"
At the moment the check sits between the backup-QB effect and "Applied to Sunday", so a fan loses the thread from 2.5 points to 27.2 to 70%. The paragraph also never says "that's the 70%". In "its win chances got more accurate", "its" is ambiguous.

Current (lines 47-53):
> Then we account for the quarterback. In games from 2019 through 2025 (from Week 3 on), we checked whether a team started someone other than its main quarterback that season:
> 648 games. Compared with the model's projections, those teams scored 2.5 points fewer than teams starting their main quarterback (give or take 0.4),
> and their opponents scored 0.9 more. **How we checked it:** we measured the effect on 2019-2023 only and applied it to 2024-2026 games the model hadn't seen. In the 233
> of those games with a backup starting, its win chances got more accurate.
> Applied to Sunday, that's Buffalo 27.2, New England 21.2. To turn that into a win chance, we look at how far real scores have landed from the model's projections in past games.
> Tested on seasons it never saw (2024, 2025 and 2026 so far, from Week 2 on), the model missed a team's score by 7.5 points on average,
> against 7.9 for guessing the league average, and the team it favored won 64% of 673 games.

Replace with:
> Then we account for the quarterback. In games from 2019 through 2025 (from Week 3 on), we checked whether a team started someone other than its main quarterback that season:
> 648 games. Compared with the model's projections, those teams scored 2.5 points fewer than teams starting their main quarterback (give or take 0.4),
> and their opponents scored 0.9 more. Applied to Sunday, that's Buffalo 27.2, New England 21.2. To turn that into a win chance, we look at how far real scores
> have landed from the model's projections in past games. That gives the 70%.
>
> **How we checked it:** we measured the backup-quarterback effect on 2019-2023 games only, then tried it on 2024-2026 games it hadn't seen. In the 233 of those games
> with a backup starting, win chances were more accurate with it than without. The scoring model itself, tested on seasons it never saw (2024, 2025 and 2026 so far,
> from Week 2 on), missed a team's score by 7.5 points on average, against 7.9 for guessing the league average, and the team it favored won 64% of 673 games.

### 3. "Competitive snaps" used before it's explained
Line 11 is the first place a fan meets the term. It isn't defined until line 25. The hero already uses the plain version.

Current (line 11):
> Since Buffalo's Week 7 bye, its pass defense has been the best in the NFL on competitive snaps.

Replace with:
> Since Buffalo's Week 7 bye, its pass defense has been the best in the NFL, leaving out blowout snaps.

### 4. The "Without Maye" bullet quietly switches to every snap
The section says "Here we count only competitive snaps". But the Maye/without-Maye numbers (323 + 66 = 389 dropbacks, the stat-heads line) count every snap. Line 31 flags its own switch; this bullet doesn't. "DeVito ... went +0.23" also reads like a stat line, and DeVito is never introduced.

Current (lines 32-33):
> - **Without Maye:** New England's passing has gained +0.13 a dropback with Maye this season (323 dropbacks) and -0.09 without him
>   (66 dropbacks, too few to judge on their own; DeVito's only start, in Week 12, went +0.23).

Replace with:
> - **Without Maye:** Counting every snap, New England's passing has gained +0.13 a dropback with Maye this season (323 dropbacks) and -0.09 without him
>   (66 dropbacks, too few to judge on their own; in backup Tommy DeVito's only start, in Week 12, it gained +0.23 a dropback).

(Writer: confirm that the +0.13/-0.09 split is all snaps before applying this. 389 = 323 + 66 exceeds the competitive-snap counts, so it should be. "Tommy" is a name, not a number. Drop it if the desk wants only what's already in the story.)

### 5. Second call sentence is clunky
Current (line 13):
> We also call that the Bills' passing game helps more than it hurts (66%).

Replace with:
> Our other call: the Bills' passing game helps more than it hurts (66%).

### 6. "Term" is model jargon
Current (lines 59-60):
> We tested adding a "backup quarterback starting" term to the passing model. On 448 calls from 2025 it predicted no better than leaving
> it out, including the 105 where a backup started.

Replace with:
> We tested telling the passing model when a backup quarterback was starting. On 448 calls from 2025 it predicted no better than leaving
> that out, including the 105 calls where a backup started.

### 7. Chart: keep the title, but note what it doesn't show
The title "Bills' pass defense is the NFL's best since its bye; Patriots' passing has cooled" still reads on its own and is still true. It is the right chart for the "What decides Sunday" section, which is still in the story. Two limitations:
- It doesn't show the new headline (70% vs 60%, or with vs. without Maye). The Patriots line is mostly Maye's passing, so "Patriots' passing has cooled" is about the quarterback who probably won't play. It's not wrong, but it's no longer the story's main point. The PNG is frozen and unchanged since the earlier version, so I recommend no change now. If the desk wants the chart to carry the headline, the writer would need a new, separately named chart (for example, win chance with and without Maye: 60% vs 70%). That's a build task, not an edit.
- Smaller: the subtitle no longer says "Buffalo's bye was Week 7", and the x-axis doesn't mark it. So "since its bye" in the title can't be matched to a segment from the chart alone. Fix it only if the chart is regenerated: add "Buffalo's bye was Week 7." back to the subtitle. That needs a `freeze_images.py --change`.

To place the chart beside what it illustrates, move the image line (line 20) to just below the "## What decides Sunday" header (line 22), so it doesn't sit under the version box before any explanation.

### 8. Share card label (low)
The share card says "NUMBER OF THE NIGHT" for a Sunday 4:25 p.m. game, posted Friday. If that label is a template field, use something like "NUMBER OF THE WEEK" or "SUNDAY'S NUMBER". Otherwise leave it. The rest of the card reads alone well: 70%, "with Drake Maye out", "Version 1 (Friday)", 60% with Maye, other injuries not counted.

### 9. Headline (optional)
"Bills at Patriots: Buffalo 70% with Drake Maye out" is acceptable sports shorthand, and the Quant accepted it with the version-1 box. If the desk wants the H1 to carry the condition when it's shared alone, use: "Bills at Patriots: Buffalo 70% if Drake Maye sits". The hero/share wording stays as is.

## Checked and fine
- The new lead (after edit 1) passes the radio-host test: "70% if Maye doesn't play, 60% if he does."
- The version-1 box (lines 17-18) and the Ledger line (line 42) are clear, and they agree with each other and with the hero note.
- The injury section and line 74 ("Our win call accounts only for the quarterback...") repeat the not-counted point. The repetition is acceptable because the list sits far from the lead.
- Call 2 reads on its own and uses the required wording. The table rows and the scramble note are unchanged and fine.
- Hero: both big lines and the note read on their own; "blowout snaps left out" is plain English.
- No betting language.
