import pytest
from sw_toolkit.prop_sync import snapshot, dump, sync


def test_backup(doc, tmp_path):
    file = tmp_path / "in.csv"
    dump(file, {("Alt","Revision"): "B"})
    assert sync(doc, file, True) and not doc.saved
    sync(doc, file)
    assert doc.saved and snapshot(doc)["Alt","Revision"] == "B"
    assert "P1" in next(tmp_path.glob("*.backup.csv")).read_text()
    assert not sync(doc, file)


def test_invalid_scope(doc, tmp_path):
    file = tmp_path / "in.csv"
    dump(file, {("bad","Revision"): "C"})
    with pytest.raises(ValueError):
        sync(doc, file)
    assert not doc.saved

