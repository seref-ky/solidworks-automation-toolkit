import csv
from contextlib import contextmanager
from pathlib import Path

swDocPART, swDocASSEMBLY, swDocDRAWING = 1, 2, 3
TYPES = {".sldprt": 1, ".sldasm": 2, ".slddrw": 3}


def read(obj, name):
    value = getattr(obj, name)
    return value() if callable(value) and not hasattr(value, "_oleobj_") else value


def version(app):
    return 1992 + int(read(app, "RevisionNumber").split(".")[0])


def connect(client=None):
    if client is None:
        try:
            import win32com.client as client
        except ImportError as exc:
            raise RuntimeError("Install pywin32 on Windows first") from exc
    try:
        app = client.GetActiveObject("SldWorks.Application")
        if hasattr(client, "gencache"):
            lib, _ = app._oleobj_.GetTypeInfo().GetContainingTypeLib()
            guid, lcid, _, major, minor, _ = lib.GetLibAttr()
            client.gencache.EnsureModule(guid, lcid, major, minor)
            app = client.Dispatch(app._oleobj_)
        version(app)
        return app
    except Exception as exc:
        raise RuntimeError("Open a licensed SOLIDWORKS session at the same privilege level") from exc


def result(value):
    return value[0] if isinstance(value, tuple) else value


@contextmanager
def opened(app, path, write=False):
    path = Path(path).resolve()
    doc = app.GetOpenDocumentByName(str(path))
    owned = doc is None
    if owned:
        doc = result(app.OpenDoc6(str(path), TYPES[path.suffix.lower()],
                                  1 if write else 3, "", 0, 0))
    if doc is None or Path(read(doc, "GetPathName")).resolve() != path:
        raise RuntimeError(f"Cannot open requested document: {path}")
    try:
        if write and (not owned or read(doc, "IsOpenedReadOnly")):
            raise RuntimeError("Close the model and ensure write access before import")
        yield doc
    finally:
        if owned:
            app.CloseDoc(read(doc, "GetTitle"))


def config(doc):
    return doc.ConfigurationManager.ActiveConfiguration.Name


@contextmanager
def configured(doc, name):
    old = config(doc)
    if old != name and not doc.ShowConfiguration2(name):
        raise RuntimeError(f"Cannot activate {name}")
    try:
        yield
    finally:
        if old != name and not doc.ShowConfiguration2(old):
            raise RuntimeError(f"Cannot restore {old}")


def properties(doc, scope):
    manager = doc.Extension.CustomPropertyManager(scope)
    return {key: manager.Get(key) or "" for key in read(manager, "GetNames") or ()}


def mass_kg(doc):
    prop = read(doc.Extension, "CreateMassProperty")
    prop.UseSystemUnits = True
    return prop.Mass


def fields(doc, scope):
    return {**properties(doc, ""), **(properties(doc, scope) if scope else {})}


def interface(obj, name):
    """Query a specific dispatch interface when makepy returned a base object."""
    if not hasattr(obj, "_oleobj_"):
        return obj
    from win32com.client import CastTo
    return CastTo(obj, name)


def components(doc):
    doc = interface(doc, "IAssemblyDoc")
    for item in doc.GetComponents(False) or ():
        if not read(item, "IsSuppressed"):
            yield item


def features(doc):
    feature = read(doc, "FirstFeature")
    while feature is not None:
        yield feature
        feature = read(feature, "GetNextFeature")


def csv_file(path, rows, keys, encoding="utf-8"):
    with Path(path).open("w", newline="", encoding=encoding) as stream:
        writer = csv.DictWriter(stream, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def table(rows, keys):
    def line(values):
        return "| " + " | ".join(str(v).replace("|", "\\|").replace("\n", " ") for v in values) + " |"
    return "\n".join([line(keys), line(["---"] * len(keys)),
                      *(line(row[k] for k in keys) for row in rows)]) + "\n"


