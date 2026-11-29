# Final check: 2026-11-29-allen-midseason (commit 56f286b1)

**Verdict: PASS.**

Clean clone of 56f286b1 (`git clone` + `git checkout 56f286b1`, working tree clean apart from the `data/` symlink to
/home/claude/bq-p/data). Ran `PYTHONPATH=. python3 -m src.reports.allen_midseason_nov29`: exit 0, all pins passed,
including the 2026 play-by-play fingerprint.

Byte comparison of regenerated vs committed (`cmp` and SHA-256):

| File | SHA-256 | Result |
|---|---|---|
| reports/2026-11-29-allen-midseason.md | af96ec487c69f1931c5ca5490a09e578c36ca4cd5c735fa8d9bdd3f14ade64c8 | identical |
| reports/allen-midseason-nov29-cooloff.png | 1ee3be89a39f429d7a4e61c46311ff7e922f85d088f959a3097cbbcb5644fbb2 | identical |
| reports/2026-11-29-allen-midseason.hero.json | e8272e3990dc721b40bf031b08730fd96a15b328faf40b9d1e4b4545b2922069 | identical |

Since the last full Quant review (round 2), the only change is the hero note's "On average," which round 3 checked. The
edits didn't break any number or claim. Logger not run; the Ledger call's no-games case is still Charlie's call.
Before publishing, the PNG still has to be frozen with `scripts/freeze_images.py`.
