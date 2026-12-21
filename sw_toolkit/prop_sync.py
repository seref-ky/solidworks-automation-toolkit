import argparse
import csv
from pathlib import Path
from uuid import uuid4
from . import sw_connect as sw

KEYS = ["Config", "Name", "Value"]


def snapshot(doc):
    return {(scope, name): value for scope in ["", *(sw.read(doc, "GetConfigurationNames") or ())]
            for name, value in sw.properties(doc, scope).items()}


def dump(path, values):
    sw.csv_file(path, [dict(Config=c, Name=n, Value=v) for (c, n), v in values.items()], KEYS)


def sync(doc, path, dry_run=False):
    old = snapshot(doc)
    changes, seen = [], set()
    scopes = {"", *(sw.read(doc, "GetConfigurationNames") or ())}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != KEYS:
            raise ValueError("Expected Config,Name,Value")
        for row in reader:
            c, n, v = (row[k] for k in KEYS)
            if None in row or c not in scopes or not n or v is None or (c, n.lower()) in seen:
                raise ValueError(f"Invalid or duplicate row {reader.line_num}")
            seen.add((c, n.lower()))
            if old.get((c, n)) != v:
                changes.append(dict(**row, Before=old.get((c, n), "<absent>")))
    print(sw.table(changes, ["Config", "Name", "Before", "Value"]))
    if changes and not dry_run:
        backup = path.with_suffix(f".{uuid4().hex}.backup.csv")
        dump(backup, old)
        print("Backup", backup)
        for row in changes:
            manager = doc.Extension.CustomPropertyManager(row["Config"])
            if manager.Add3(row["Name"], 30, row["Value"], 2) != 0:
                raise RuntimeError(f"Cannot update {row['Name']}")
        if not sw.result(doc.Save3(1, 0, 0)):
            raise RuntimeError("Save failed")
    return changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["export", "import"])
    parser.add_argument("model")
    parser.add_argument("csv", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.csv.suffix.lower() != ".csv":
        parser.error("Expected CSV path")
    with sw.opened(sw.connect(), args.model, args.mode == "import" and not args.dry_run) as model:
        if args.mode == "export":
            if not args.dry_run:
                dump(args.csv, snapshot(model))
        else:
            sync(model, args.csv, args.dry_run)

