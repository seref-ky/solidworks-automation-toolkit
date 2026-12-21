from types import SimpleNamespace as Obj
from sw_toolkit.sheetmetal_dxf import export, OPTIONS


def test_mask(doc, tmp_path):
    doc.FirstFeature = Obj(GetTypeName2="SheetMetal", GetDefinition=Obj(
        Thickness=.002, BendRadius=.003, KFactor=.42))
    row = export(doc, tmp_path / "flat.dxf", list(OPTIONS))
    assert doc.mask == 2175
    assert (row["thickness_mm"], row["radius_mm"], row["k_factor"]) == (2, 3, .42)
    assert (tmp_path / "flat.manifest.csv").is_file()


def test_unknown(doc, tmp_path):
    assert export(doc, tmp_path / "flat.dxf", ["geometry"])["thickness_mm"] == ""

