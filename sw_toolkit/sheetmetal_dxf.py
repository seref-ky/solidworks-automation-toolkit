import argparse
from pathlib import Path
from . import sw_connect as sw

OPTIONS = dict(geometry=1, hidden_edges=2, bend_lines=4, sketches=8,
               merge_coplanar=16, library_features=32, forming_tools=64, bounding_box=2048)


def export(doc, target, options):
    mask = sum(OPTIONS[k] for k in set(options))
    info = dict(file=target.name, mask=mask, thickness_mm="", radius_mm="", k_factor="")
    for feature in sw.features(doc):
        if sw.read(feature, "GetTypeName2") == "SheetMetal":
            data = sw.interface(sw.read(feature, "GetDefinition"), "ISheetMetalFeatureData")
            for key, attr, scale in [("thickness_mm", "Thickness", 1000),
                                     ("radius_mm", "BendRadius", 1000), ("k_factor", "KFactor", 1)]:
                try:
                    info[key] = round(getattr(data, attr) * scale, 6)
                except (AttributeError, TypeError):
                    pass
            break
    doc.ClearSelection2(True)
    if not sw.interface(doc, "IPartDoc").ExportToDWG2(str(target), sw.read(doc, "GetPathName"), 1, True,
                            None, False, False, mask, None) or not target.is_file():
        raise RuntimeError("Flat pattern failed. Check active part and body selection")
    sw.csv_file(target.with_suffix(".manifest.csv"), [info], list(info))
    return info


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("part", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--options", nargs="+", choices=OPTIONS, default=["geometry"])
    args = parser.parse_args()
    if args.part.suffix.lower() != ".sldprt" or args.output.suffix.lower() != ".dxf":
        parser.error("Expected a part and a DXF path")
    app = sw.connect()
    with sw.opened(app, args.part) as model:
        app.ActivateDoc3(sw.read(model, "GetTitle"), False, 0, 0)
        export(model, args.output.resolve(), args.options)

