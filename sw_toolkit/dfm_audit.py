import argparse
import json
import math
from pathlib import Path
from . import sw_connect as sw


def audit(doc, allowance=3, max_kg=1000):
    if not math.isfinite(allowance) or allowance < 0 or not 0 < max_kg < math.inf:
        raise ValueError("Invalid allowance or mass threshold")
    box = sw.interface(doc, "IPartDoc").GetPartBox(True)
    size = [round(1000 * (box[i+3] - box[i]), 4) for i in range(3)]
    mass = sw.mass_kg(doc)
    flags = []
    if not (doc.MaterialIdName or sw.fields(doc, sw.config(doc)).get("Material", "")).strip():
        flags.append("Missing material")
    if not 0 < mass <= max_kg:
        flags.append("Suspicious mass")
    if sw.read(doc.Extension, "NeedsRebuild2"):
        flags.append("Rebuild required")
    count = 0
    for feature in sw.features(doc):
        count += int(bool(sw.read(feature, "IsSuppressed")))
        status = feature.GetErrorCode2(False)
        if sw.result(status):
            flags.append(f"{feature.Name} code {sw.result(status)}")
    return dict(mass_kg=mass, bbox_mm=size, allowance_mm=allowance,
                stock_mm=[x + 2 * allowance for x in size], suppressed=count, flags=flags)


def report(data, out):
    out.mkdir(parents=True, exist_ok=True)
    (out / "audit.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    (out / "audit.md").write_text("# DFM audit\n\n" + sw.table(
        [dict(Check=k, Result=v) for k, v in data.items()], ["Check", "Result"]), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("part")
    parser.add_argument("out", type=Path)
    parser.add_argument("--allowance", type=float, default=3)
    parser.add_argument("--max-kg", type=float, default=1000)
    args = parser.parse_args()
    with sw.opened(sw.connect(), args.part) as model:
        report(audit(model, args.allowance, args.max_kg), args.out)

