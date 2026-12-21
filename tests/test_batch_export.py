import json
from types import SimpleNamespace
import pytest
from sw_toolkit import sw_connect as sw
from sw_toolkit.batch_export import run


def test_connect(app):
    assert sw.version(sw.connect(SimpleNamespace(GetActiveObject=lambda name: app))) == 2026
    with pytest.raises(RuntimeError):
        sw.connect(object())


@pytest.mark.parametrize("ext,fmt", [("SLDPRT","iges"), ("sldasm","stl"),
                                    ("slddrw","pdf"), ("slddrw","dwg"), ("slddrw","dxf")])
def test_recursive(tmp_path, app, ext, fmt):
    sub = tmp_path / "nested"
    sub.mkdir()
    (sub / ("A." + ext)).touch()
    out = tmp_path / "out"
    def execute(**kwargs):
        return run(app, tmp_path, out, [fmt], **kwargs)[0]["status"]
    assert execute(dry_run=True) == "planned"
    assert not list(out.glob("*." + fmt))
    assert execute() == "saved"
    assert execute(skip_unchanged=True) == "skipped"
    assert len(app.closed) == 3
    assert json.loads((out / "run.json").read_text())[0]["status"] == "skipped"


def test_collision(tmp_path, app):
    for name in ["a", "b"]:
        (tmp_path / (name + ".sldprt")).touch()
    assert "collision" in run(app, tmp_path, tmp_path, ["stl"])[1]["status"]


def test_existing_model(app, doc):
    app.GetOpenDocumentByName = lambda path: doc
    with pytest.raises(RuntimeError):
        with sw.opened(app, doc.path, write=True):
            pytest.fail()
    assert not app.closed


@pytest.mark.parametrize("success", [True, False])
def test_step_restore(app, doc, tmp_path, success):
    from sw_toolkit import batch_export
    assert batch_export.step_preference() == 75
    app.ActiveDoc = doc
    calls = []
    app.GetUserPreferenceIntegerValue = lambda key: 203
    app.SetUserPreferenceIntegerValue = lambda key, value: calls.append(value) is None
    target = tmp_path / "test.step"
    if success:
        batch_export.save(app, doc, target)
    else:
        doc.SaveAs = lambda *args: (False, 1, 0)
        with pytest.raises(RuntimeError):
            batch_export.save(app, doc, target)
    assert calls == [214, 203]
