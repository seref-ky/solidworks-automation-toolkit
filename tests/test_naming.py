import pytest
from sw_toolkit.naming import filename


@pytest.mark.parametrize("bad", ["CON", "nul.txt", "..", "{BAD}", "{REV.__class__}", "x"*201])
def test_invalid(bad):
    with pytest.raises(ValueError):
        filename(bad, "A", {}, "C")


def test_format():
    assert filename("{PART_NO}_{REV}_{CONFIG}", "A/B", {}, "C") == "A_B_NA_C"

