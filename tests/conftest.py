from pathlib import Path
from types import SimpleNamespace as Obj
import pytest


class Manager(dict):
    Get = dict.get
    GetNames = dict.keys

    def Add3(self, key, kind, value, mode):
        assert (kind, mode) == (30, 2)
        self[key] = value
        return 0


class Model:
    def __init__(self, path):
        self.path = path
        self.Extension = self
        self.ConfigurationManager = Obj(ActiveConfiguration=Obj(Name="Default"))
        self.props = {"": Manager(PartNo="P1"), "Default": Manager(), "Alt": Manager()}
        self.FirstFeature = None
        self.MaterialIdName = ""
        self.NeedsRebuild2 = 0
        self.items = []
        self.saved = False

    def GetPathName(self):
        return str(self.path)

    def GetTitle(self):
        return self.path.name

    def IsOpenedReadOnly(self):
        return False

    def ClearSelection2(self, all_views):
        assert all_views

    def ShowConfiguration2(self, name):
        self.ConfigurationManager.ActiveConfiguration.Name = name
        return True

    def GetConfigurationNames(self):
        return ["Default", "Alt"]

    def CustomPropertyManager(self, name):
        return self.props[name]

    def GetComponents(self, top):
        assert not top
        return self.items

    def GetPartBox(self, metric):
        assert metric
        return (-.01, 0, 0, .01, .04, .005)

    def CreateMassProperty(self):
        return Obj(Mass=2.5)

    def Save3(self, options, errors, warnings):
        self.saved = True
        return True, 0, 0

    def SaveAs(self, target, version, options, data, errors, warnings):
        Path(target).write_bytes(b"mock")
        return True, 0, 0

    def ExportToDWG2(self, target, source, action, single, align, x, y, mask, views):
        assert (source, action, single, x, y) == (str(self.path), 1, True, False, False)
        self.mask = mask
        Path(target).touch()
        return True


class App:
    RevisionNumber = "34.0"

    def __init__(self):
        self.closed = []

    def GetOpenDocumentByName(self, path):
        return None

    def OpenDoc6(self, path, kind, options, cfg, errors, warnings):
        assert options in (1, 3)
        self.ActiveDoc = Model(Path(path))
        return self.ActiveDoc, 0, 0

    def ActivateDoc3(self, title, prefs, option, error):
        assert title == self.ActiveDoc.GetTitle()

    def CloseDoc(self, title):
        self.closed.append(title)


@pytest.fixture
def app():
    return App()


@pytest.fixture
def doc(tmp_path):
    return Model(tmp_path / "plate.sldprt")

# Hypothesis' cache stores absolute paths; keep it out of the repository.
import tempfile  # noqa: E402

from hypothesis.configuration import set_hypothesis_home_dir  # noqa: E402

set_hypothesis_home_dir(tempfile.gettempdir() + "/hypothesis-cache")
