# Editor review (stage 3): 2026-12-04-sabres-van-pregame

**One-sentence version:** Vancouver allows more goals than anyone because it gives up the most chances and its goalies are 31st of 32; our model counts only the chances and still gives Buffalo a 56% chance, even on the second night of a back-to-back.

**Verdict: NEEDS EDITS** (light: wording only, no restructuring; about 10 minutes of work). The section order, headline-with-the-call, lead, hero and chart already match the settled Calgary format. No banned phrases ("lopsided", "the home kind", "go the other way", "in reverse", "good end/bad end") in the story, hero, chart or chart generator. No jargon in the body. Every number in the replacement text already appears in the story. Ledger template line ignored as instructed.

## Ranked edits (most important first)

### 1. Prediction: the fan isn't told the model ignores the back-to-back, and "on the history below" is awkward
The matchup tells fans Buffalo played last night, but only the stat-heads section says the model has no rest term. A fan who sees "56%" next to "second night of a back-to-back" will think we missed it.
Replace: `It doesn't count finishing or goaltending, so it treats Vancouver's goalies as average.
That leaves out one of the Canucks' two biggest weaknesses this season, and on the history below, the part least likely to last.`
With: `It doesn't count finishing or goaltending, so it treats Vancouver's goalies as average. That leaves out one of the
Canucks' two biggest weaknesses, though as the history below shows, it's also the one least likely to last. The model also
doesn't account for Buffalo playing its second game in two nights.`

### 2. "Will it last?" bullets: "above the league average" and "their chances" are ambiguous
For chances *allowed*, "13 goals' worth above the league average" reads like a good thing. "Their chances" reads as the team's own shots.
Replace: `- **Bad goaltending mostly didn't last.** The quarter of teams whose goalies were worst in the first half allowed about 14 more goals than their chances were worth.`
With: `- **Bad goaltending mostly didn't last.** The quarter of teams whose goalies were worst in the first half allowed about 14 more goals than the chances they faced were worth.`
Replace: `- **Allowing lots of chances mostly did.** The quarter of teams that allowed the most chances in the first half were about 13 goals' worth above the league average.
  In the second half they were still about 9 above.`
With: `- **Allowing lots of chances mostly did.** The quarter of teams that allowed the most chances in the first half gave up about 13 goals' worth more than the league average.
  In the second half they still gave up about 9 more.`

### 3. Lead: the San Jose aside splits the sentence from its "17"
Replace: `The Canucks allow the most chances a game in the NHL, a hair
ahead of San Jose: about 17 goals' worth more than an average team would in as many games.`
With: `The Canucks allow the most chances a game in the NHL, a hair
more than San Jose. Over 30 games, that's about 17 goals' worth more than an average team would allow.`

### 4. Generic section headers; make them tell the story (same standard as "How Calgary got to the bottom")
Replace: `## How we measure chances`
With: `## Where the 18 extra goals come from`
Replace: `## Will it last?`
With: `## Will Vancouver's problems last?`

### 5. "Will it last?" closer: "defense" can read as the defensemen
Replace: `So Vancouver's goaltending is the part most likely to improve. Its defense is the part most likely to stay as it is.`
With: `So Vancouver's goaltending is the part most likely to improve. Giving up lots of chances is the part most likely to stay.`

### 6. Lead: "without a win" dangles at the end of the sentence
Replace: `and Vancouver comes home from a four-game road trip without a win.`
With: `and Vancouver comes home winless from a four-game road trip.`

### 7. Optional, needs the Quant's OK: connect 123 to the 131 in the lead
A fan sees 131 goals allowed in the lead, 123 here, and about 4.1 a game on the chart's y-axis. "Not counting empty nets" explains it, but only if the reader makes the link.
Replace: `They've scored 123, not counting empty nets: about 18 more than the chances were worth.`
With: `They've scored 123 of the 131 goals Vancouver has allowed (the rest went into empty nets): about 18 more than the chances were worth.`
Use this only if the Quant confirms that all 8 of the remaining goals are empty-net goals. Otherwise leave it as is.

## Checked and fine (no change)
- Hero: all three lines read on their own. The label has "ET", the 4.37 has a unit, and the 56% says "tonight, per our model".
- Chart: the title is the takeaway, it reads in five seconds, the "Above the line" note explains the diagonal, the footer has no jargon, and Sabres/Canucks/San Jose are labeled. No change needed. (The y-axis leaves out empty nets, so Vancouver sits at about 4.1, not the hero's 4.37. The axis label covers it, and edit 7 helps.)
- Goalie table, matchup bullets, method paragraph: they match the settled Calgary wording.

## FYI for the Quant (no edit, numbers untouched)
- Stat-heads: VAN is +16.6 above the league-average pace, and SJS is +16.7. The lead's "a hair ahead of San Jose" is right per game (3.497 vs 3.484), but on season totals San Jose is a hair higher, presumably on games played. Edit 3 keeps the per-game framing for the comparison and ties the 17 to Vancouver's 30 games. Confirm that's how you want it.
