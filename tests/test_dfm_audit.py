from types import SimpleNamespace as Obj
import pytest
from sw_toolkit.dfm_audit import audit, report


def test_audit(doc, tmp_path):
    doc.FirstFeature = Obj(IsSuppressed=True, GetErrorCode2=lambda warn: (7, False),
                           Name="Cut", GetNextFeature=None)
    doc.NeedsRebuild2 = 1
    data = audit(doc, max_kg=1)
    assert data["stock_mm"] == [26,46,11]
    assert len(data["flags"]) == 4 and data["suppressed"] == 1
    report(data, tmp_path)
    assert "Cut" in (tmp_path / "audit.md").read_text()


def test_allowance(doc):
    with pytest.raises(ValueError):
        audit(doc, -1)

