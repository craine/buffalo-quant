"""Playoff seeds, 1990-2025 (src/metrics/nfl_seeds.py). The checks themselves run inside seeds(); these pin the totals."""
import json

import pytest

from src.db import ROOT, connect
from src.metrics import nfl_seeds


def _have_db():
    try:
        return connect().execute("SELECT 1 FROM sqlite_master WHERE name = 'raw_nfl_standings'").fetchone() is not None
    except Exception:
        return False


def test_old_seed_file_is_complete():
    d = json.loads((ROOT / "config" / "nfl_seeds_1990_2001.json").read_text())
    assert [s["season"] for s in d["seasons"]] == list(range(1990, 2002))
    assert len(d["sources"]) == 13 and len(d["super_bowls"]) == 12


@pytest.mark.skipif(not _have_db(), reason="needs data/buffalo.db with raw_nfl_standings (make ingest)")
def test_seeds_pass_bracket_checks_and_totals():
    a = nfl_seeds.seeds(2025)
    assert len(a) == 444 and a.season.nunique() == 36
    assert a.groupby("seed").sb.sum().to_dict() == {1: 37, 2: 19, 3: 3, 4: 9, 5: 2, 6: 2, 7: 0}
    assert a.groupby("seed").won.sum().to_dict() == {1: 16, 2: 9, 3: 2, 4: 5, 5: 2, 6: 2, 7: 0}


@pytest.mark.skipif(not _have_db(), reason="needs data/buffalo.db with raw_nfl_standings (make ingest)")
def test_wild_cards_follow_the_division_count():
    a = nfl_seeds.seeds(2025)
    w = a[a.wild]
    assert w[w.season <= 2001].seed.min() == 4 and w[w.season >= 2002].seed.min() == 5
    assert (int(w.sb.sum()), int(w.won.sum())) == (8, 6)
