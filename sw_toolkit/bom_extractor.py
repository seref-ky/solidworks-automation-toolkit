import argparse
from pathlib import Path
from . import sw_connect as sw

REQUIRED = ["PartNo", "Revision", "Material", "Description"]
KEYS = ["Path", "Config", "Qty", *REQUIRED, "MassKg", "TotalKg", "Missing"]


def extract(doc):
    groups = {}
    for item in sw.components(doc):
        path = sw.read(item, "GetPathName")
        if item.ExcludeFromBOM or path.lower().endswith(".sldasm"):
            continue
        cfg = item.ReferencedConfiguration
        key = path, cfg
        if key not in groups:
            part = sw.read(item, "GetModelDoc2")
            if part is None or not path:
                raise RuntimeError("Resolve all components and save virtual parts")
            props = sw.fields(part, cfg)
            with sw.configured(part, cfg):
                mass = sw.mass_kg(part)
            groups[key] = dict(Path=path, Config=cfg, Qty=0, MassKg=mass,
                               Missing=", ".join(k for k in REQUIRED if not props.get(k, "").strip()),
                               **{k: props.get(k, "") for k in REQUIRED})
        row = groups[key]
        row["Qty"] += 1
        row["TotalKg"] = round(row["Qty"] * row["MassKg"], 9)
    return list(groups.values())


def report(rows, out):
    out.mkdir(parents=True, exist_ok=True)
    sw.csv_file(out / "bom.csv", rows, KEYS)
    sw.csv_file(out / "excel.csv", rows, KEYS, "utf-8-sig")
    total = sum(r["TotalKg"] for r in rows)
    (out / "bom.md").write_text(sw.table(rows, KEYS) + f"\nTotal mass {total:g} kg\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("assembly")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with sw.opened(sw.connect(), args.assembly) as model:
        report(extract(model), args.out)

