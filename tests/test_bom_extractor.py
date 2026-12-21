from types import SimpleNamespace as Obj
import pytest
from sw_toolkit.bom_extractor import extract, report


def test_rollup(doc, tmp_path):
    doc.props["Alt"]["Revision"] = "B"
    item = Obj(IsSuppressed=False, ExcludeFromBOM=False, GetPathName=doc.GetPathName,
               ReferencedConfiguration="Alt", GetModelDoc2=lambda: doc)
    doc.items = [item, item, Obj(IsSuppressed=True)]
    rows = extract(doc)
    assert rows[0]["TotalKg"] == 5
    assert rows[0]["Missing"] == "Material, Description"
    assert doc.ConfigurationManager.ActiveConfiguration.Name == "Default"
    report(rows, tmp_path)
    assert (tmp_path / "excel.csv").read_bytes().startswith(bytes.fromhex("efbbbf"))
    item.GetModelDoc2 = None
    with pytest.raises(RuntimeError):
        extract(doc)

