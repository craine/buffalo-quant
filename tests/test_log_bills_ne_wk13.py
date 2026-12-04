import pytest

from src.ledger.log_bills_ne_wk13 import maye_out


def test_maye_flag_required_and_exclusive():
    assert maye_out(["x", "--maye-out"]) is True
    assert maye_out(["x", "--maye-plays"]) is False
    for argv in (["x"], ["x", "--maye-out", "--maye-plays"]):
        with pytest.raises(SystemExit):
            maye_out(argv)
