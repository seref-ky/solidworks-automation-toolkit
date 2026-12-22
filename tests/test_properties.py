from collections import Counter
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import patch

from hypothesis import given, settings, strategies as st

from sw_toolkit import bom_extractor as bom


@settings(max_examples=32, derandomize=True, deadline=None)
@given(st.lists(st.tuples(st.sampled_from(["A", "B"]), st.booleans()), max_size=25))
def test_grouped_bom_conserves_included_instances(extra):
    entries = [("A", False), ("B", False), ("A", True), ("B", False)] + extra
    expected = Counter(cfg for cfg, excluded in entries if not excluded)
    items = [SimpleNamespace(GetPathName="part.SLDPRT", GetModelDoc2=object(),
                             ReferencedConfiguration=cfg, ExcludeFromBOM=excluded)
             for cfg, excluded in entries]
    items.append(SimpleNamespace(GetPathName="sub.SLDASM", ExcludeFromBOM=False,
                                 ReferencedConfiguration="A", GetModelDoc2=object()))
    with patch.multiple(bom.sw, components=lambda doc: items, fields=lambda *args: {},
                        configured=lambda *args: nullcontext(), mass_kg=lambda part: 1.25):
        rows = bom.extract(object())
    assert len(rows) == len(expected)
    assert {r["Config"]: r["Qty"] for r in rows} == expected
    assert sum(r["TotalKg"] for r in rows) == 1.25 * expected.total()
