import json
from pathlib import Path
from .normalize import resize_for_scale


CONTENTS_JSON_TEMPLATE = {
    "images": [
        {"idiom": "universal", "scale": "1x", "filename": "image.png"},
        {"idiom": "universal", "scale": "2x", "filename": "image@2x.png"},
        {"idiom": "universal", "scale": "3x", "filename": "image@3x.png"},
    ],
    "info": {
        "author": "xcode",
        "version": 1,
    },
}


def export_ios_imageset(
    normalized_path: Path,
    xcassets_dir: Path,
    brand_name: str,
    base_size: int,
) -> bool:
    safe_name = brand_name.replace(" ", "_")
    imageset_dir = xcassets_dir / f"{safe_name}.imageset"
    imageset_dir.mkdir(parents=True, exist_ok=True)

    scales = {1: "image.png", 2: "image@2x.png", 3: "image@3x.png"}
    success = True
    for scale, filename in scales.items():
        dest = imageset_dir / filename
        if not resize_for_scale(normalized_path, dest, base_size, scale):
            success = False

    contents_path = imageset_dir / "Contents.json"
    contents_path.write_text(json.dumps(CONTENTS_JSON_TEMPLATE, indent=2))

    return success


def ensure_xcassets_structure(xcassets_dir: Path) -> None:
    xcassets_dir.mkdir(parents=True, exist_ok=True)
    contents = {"info": {"author": "xcode", "version": 1}}
    (xcassets_dir / "Contents.json").write_text(json.dumps(contents, indent=2))
