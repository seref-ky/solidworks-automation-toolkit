from pathlib import Path
import pytest

files = list((Path(__file__).resolve().parents[1] / "macros").glob("*.bas"))


@pytest.mark.parametrize("file", files, ids=lambda p: p.stem)
def test_module(file):
    assert len(files) == 5
    source = file.read_text(encoding="ascii")
    assert "Option Explicit" in source
    assert source.count("Public Sub main()") == source.count("End Sub") == 1
    assert "On Error GoTo Failed" in source and "Failed:" in source
    assert all(len(line) < 1024 for line in source.splitlines())

