# Quant review, round 3: Sabres at Oilers preview (Dec. 1, 2026)

Reviewed commit 657ad003, focusing on what changed since b0b85187 (round 2) and anything those changes touch. No files edited.

## Verdict: PASS

- Quant A applied word for word in the lede, notes point 2 (via `notes_sabres_edm_dec1.py`), hero note, site dek and share image:
  "The best-finishing teams in the first half of a season have mostly come back to average in the second half." / "The NHL's best finishers
  usually come back to average." Both are backed by the top quarter (n 24: +13.8 -> -0.5) and the five best first halves (4 of 5 kept less than half).
- Quant B applied: "We checked the method on a full season it wasn't built on (2025-26), this season's shots are never used to build it". This
  matches `nhl_xg.py`, where validation trains on 2023-24 and 2024-25 and tests on 2025-26, and the final fit uses FULL = 2023-24 to 2025-26 only.
- The generator diff touches only those text lines. Pins, the guard, the chart and the numbers are unchanged from round 2, which I verified independently
  (43%, EDM 2.71 / 3.45 / +21.4, BUF 6th-most, Draisaitl 25, Thompson 6th, Levi 15, goalie table, home/away correct in the generator and logger).
- The share image was checked visually: 43%, the new note, no clipping. Logger unchanged (asserts 0.43).
- No betting content and no new numbers.
