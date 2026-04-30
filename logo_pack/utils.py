import json
import zipfile
from pathlib import Path


def load_brands(json_path: str) -> list[dict]:
    path = Path(json_path)
    if not path.exists():
        raise FileNotFoundError(f"Brands file not found: {json_path}")

    with open(path) as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("brands.json must be a JSON array")

    validated = []
    for i, entry in enumerate(data):
        if not isinstance(entry, dict):
            raise ValueError(f"Entry {i} is not an object")
        if "name" not in entry or "domain" not in entry:
            raise ValueError(f"Entry {i} missing 'name' or 'domain'")
        validated.append({"name": str(entry["name"]), "domain": str(entry["domain"])})

    return validated


def zip_directory(source_dir: Path, zip_path: Path) -> None:
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in source_dir.rglob("*"):
            if file.is_file():
                zf.write(file, file.relative_to(source_dir.parent))


def safe_name(brand_name: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in brand_name)
