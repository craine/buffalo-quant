# Final check: 2026-11-29-allen-breakdown (commit 66e68569)

**Verdict: PASS.**

- Clean clone of 66e68569 in /tmp/final, with data/ symlinked to the working DB.
- Ran `python3 -m src.reports.allen_breakdown_nov29`. It exited 0, and every pin and assert passed (including the round-3 drop-rate and scramble asserts).
- Byte-compared the regenerated files against both the committed files and the working tree. All are identical:
  - 2026-11-29-allen-breakdown.md
  - 2026-11-29-allen-breakdown.hero.json
  - allen-breakdown-nov29-points.png
  - allen-breakdown-nov29-placement.png
  - allen-breakdown-nov29-pressure-runs.png
- The clone's working tree was clean after the run (only the data symlink was untracked).
- The edited text is the round-3 text that Quant and Editor passed. The site dek in build.py is unchanged since round 2 and matches the story.
