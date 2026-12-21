import argparse
from contextlib import nullcontext
import json
from pathlib import Path
from . import sw_connect as sw
from .naming import filename

MODEL = ("step", "iges", "stl")
DRAWING = ("pdf", "dwg", "dxf")


def step_preference():
    # swUserPreferenceIntegerValue_e.swStepAP in the separate swconst library.
    return 75


def save(app, doc, target):
    error = 0
    app.ActivateDoc3(sw.read(doc, "GetTitle"), False, 0, error)
    if sw.read(app.ActiveDoc, "GetPathName") != sw.read(doc, "GetPathName"):
        raise RuntimeError("Activation failed")
    doc.ClearSelection2(True)
    pref = None
    if target.suffix == ".step":
        pref = step_preference()
        old = app.GetUserPreferenceIntegerValue(pref)
    try:
        if pref is not None and not app.SetUserPreferenceIntegerValue(pref, 214):
            raise RuntimeError("AP214 unavailable")
        status = doc.Extension.SaveAs(str(target), 0, 1, None, 0, 0)
        if not sw.result(status) or not target.is_file():
            raise RuntimeError(f"SaveAs failed: {status}")
    finally:
        if pref is not None and not app.SetUserPreferenceIntegerValue(pref, old):
            raise RuntimeError("Restore STEP preference manually")


def run(app, source, out, formats=MODEL + DRAWING, template="{PART_NO}_{REV}_{CONFIG}",
        dry_run=False, skip_unchanged=False):
    source, out = Path(source).resolve(), Path(out).resolve()
    if not source.exists() or set(formats) - set(MODEL + DRAWING):
        raise ValueError("Check input and requested formats")
    paths = sorted(source.rglob("*")) if source.is_dir() else [source]
    jobs = [(p, "") for p in paths if p.is_file() and p.suffix.lower() in sw.TYPES
            and not p.name.startswith("~$")]
    if source.suffix.lower() == ".sldasm" and source.is_file():
        with sw.opened(app, source) as assembly:
            jobs.extend((Path(sw.read(c, "GetPathName")), c.ReferencedConfiguration)
                        for c in sw.components(assembly))
    out.mkdir(parents=True, exist_ok=True)
    rows, seen = [], set()
    for path, requested in dict.fromkeys(jobs):
        drawing = path.suffix.lower() == ".slddrw"
        try:
            with sw.opened(app, path) as doc:
                cfg = "" if drawing else requested or sw.config(doc)
                with nullcontext() if drawing else sw.configured(doc, cfg):
                    base = filename(template, path.stem, sw.fields(doc, cfg), cfg or "Drawing")
                    for fmt in DRAWING if drawing else MODEL:
                        if fmt not in formats:
                            continue
                        target = out / f"{base}.{fmt}"
                        key = target.name.casefold()
                        try:
                            if key in seen:
                                raise ValueError("Filename collision")
                            seen.add(key)
                            if skip_unchanged and target.is_file() and target.stat().st_mtime >= path.stat().st_mtime:
                                status = "skipped"
                            elif dry_run:
                                status = "planned"
                            else:
                                save(app, doc, target)
                                status = "saved"
                        except Exception as exc:
                            status = f"error: {exc}"
                        rows.append(dict(source=str(path), output=str(target), status=status))
        except Exception as exc:
            rows.append(dict(source=str(path), output="", status=f"error: {exc}"))
    sw.csv_file(out / "run.csv", rows, ["source", "output", "status"])
    (out / "run.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("out")
    parser.add_argument("--formats", nargs="+", type=str.lower, default=MODEL + DRAWING)
    parser.add_argument("--template", default="{PART_NO}_{REV}_{CONFIG}")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-unchanged", action="store_true")
    args = parser.parse_args()
    results = run(sw.connect(), **vars(args))
    raise SystemExit(int(not results or any(r["status"].startswith("error") for r in results)))

