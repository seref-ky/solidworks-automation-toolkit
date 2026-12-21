import re
from string import Formatter


def filename(template, stem, props, config):
    values = dict(PART_NO=props.get("PartNo") or stem,
                  REV=props.get("Revision") or "NA", CONFIG=config, STEM=stem)
    for _, key, spec, conversion in Formatter().parse(template):
        if key is not None and (key not in values or spec or conversion):
            raise ValueError(f"Invalid placeholder: {key}")
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", template.format(**values)).strip(" .")
    if not name or len(name) > 200 or re.fullmatch(
            r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", name.split(".")[0], re.I):
        raise ValueError("Unsafe Windows filename")
    return name

