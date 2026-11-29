# Final check: Game Notes, Penguins at Sabres (Nov. 27) + share images

Commit 3d2aaddd. Quant (round 2) and Editor (round 2) both passed on this text.
Verdict: **PASS**

## Reproduction in a clean clone

- `git clone /home/claude/bq-p /tmp/bqfinal`, checked out 3d2aaddd, and symlinked `data` to `/home/claude/bq-p/data`.
  The tree was clean apart from the symlink.
- Ran `PYTHONPATH=. python3 -m src.reports.notes_sabres_pit_nov27`.
- Ran `PYTHONPATH=. python3 -m src.reports.share_card reports/2026-11-27-sabres-pit-postgame.md --team Sabres --date "Nov. 27"`.
- Ran `PYTHONPATH=. python3 -m src.reports.share_card reports/2026-wk12-kc-postgame.md --team Bills --date "Nov. 26"`.
- Afterwards `git status` showed no changes to tracked files, and `cmp` against the worktree found no differences:

| File | SHA-256 |
|---|---|
| reports/gamenotes/2026-11-27-sabres-pit-pregame-notes.md | 1685b5211fbef8a8c378d73aa0504223c16610b2598e6df549abe1df85bb27bf |
| reports/share/2026-11-27-sabres-pit-postgame.png | 9789c1e7cb528d6b4120d22987c687d047e3b7843c5110f8a2b14b1a02e0b196 |
| reports/share/2026-wk12-kc-postgame.png | fcdc8852aaf54dc5096d8fd1fd88e91bcdd0163d3493ff10b8a8a8f9e85fc5db |

All three are byte-identical. The notes SHA matches the text that Quant and Editor passed, so no edits came in after review.
