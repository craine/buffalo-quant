# Final check, round 4: 2026-11-29-allen-breakdown (commit 3eea4d03)

**Verdict: PASS.**
- Clean clone of 3eea4d03 in /tmp/final4, with data/ symlinked.
- `python3 -m src.reports.allen_breakdown_nov29` exited 0, with all pins and asserts passing (including NS == 6).
- The regenerated md, hero.json and all three PNGs are byte-identical to the commit and to the working tree.
- The clone was clean afterwards (only the data symlink was untracked).
