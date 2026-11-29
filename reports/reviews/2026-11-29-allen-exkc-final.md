# Final check: 2026-11-29-allen-exkc (commit 80beba6f)

**Verdict: pass.**

- Made a clean clone of /home/claude/bq-p, checked out 80beba6f and symlinked data/ in. `python3 -m src.reports.allen_exkc_nov29` exited 0, with every pinned assert holding, including the 2026 play-by-play fingerprint 28843 / -180.1391 and the KC weather text.
- Regenerated files are byte-identical to the committed ones (`cmp`, and `git diff` in the clone is clean):
  - reports/2026-11-29-allen-exkc.md (sha256 5768424d212ee1ab...)
  - reports/allen-exkc-nov29-cooloff.png (sha256 fd72f14b30cbcb59...)
  - reports/2026-11-29-allen-exkc.hero.json (sha256 6ff07899d1064cb2...)
- Changes since the round-1 Quant review: headline/dek/hero wording, chart y-limit and labels, the new "+0.08 to +0.16" and "0.20 vs 0.18 below" sentences, table labels, and the forecast sentence. All were re-verified against my independent queries in rounds 2-3, and none breaks a number or claim.
- Still to do at publish: the new PNG is not yet in reports/published_images.json, so run `python3 scripts/freeze_images.py`.
