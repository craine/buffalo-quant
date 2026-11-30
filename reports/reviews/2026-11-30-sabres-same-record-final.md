# Final check: 2026-11-30-sabres-same-record (commit 8dff1d8b)

**Verdict: pass.**

## Reproducibility

I made a clean clone of 8dff1d8b at /tmp/qsr/final, symlinked data/ to the shared DB (full shot coverage confirmed),
and ran `python3 -m src.reports.sabres_lastyear_nov30`. All pins passed and the clone had no changes against the
commit. Every output is byte-identical to the committed file:

| File | sha256 (first 16) |
|---|---|
| reports/2026-11-30-sabres-same-record.md | 0c0a0341e6c6df25 |
| reports/sabres-same-record-nov30-race.png | 4fa546f93b636477 |
| reports/sabres-same-record-nov30-whatif.png | 5dcedbfbf0620b8d |
| reports/2026-11-30-sabres-same-record.hero.json | fac3d6d68ce902b8 |

## Edited text

The Quant and Editor round-2 reviews ran on this exact text. Since then, nothing has broken any number or claim.
