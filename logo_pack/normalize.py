from PIL import Image, ImageDraw
from pathlib import Path


def apply_rounded_mask(img: Image.Image, radius: int) -> Image.Image:
    img = img.convert("RGBA")
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=radius, fill=255)
    result = img.copy()
    result.putalpha(mask)
    return result


def normalize_logo(
    src_path: Path,
    dest_path: Path,
    size: int = 256,
    padding: int = 12,
    background: str = "transparent",
    rounded: bool = False,
    radius: int = 12,
) -> bool:
    try:
        img = Image.open(str(src_path)).convert("RGBA")
    except Exception as e:
        print(f"  [error] normalize {src_path.name}: {e}")
        return False

    inner_size = size - padding * 2
    img.thumbnail((inner_size, inner_size), Image.LANCZOS)

    if background == "white":
        canvas_color = (255, 255, 255, 255)
    elif background == "black":
        canvas_color = (0, 0, 0, 255)
    else:
        canvas_color = (0, 0, 0, 0)

    canvas = Image.new("RGBA", (size, size), canvas_color)

    x = (size - img.width) // 2
    y = (size - img.height) // 2
    canvas.paste(img, (x, y), img)

    if rounded:
        canvas = apply_rounded_mask(canvas, radius)

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(str(dest_path), "PNG")
    return True


def resize_for_scale(src_path: Path, dest_path: Path, base_size: int, scale: int) -> bool:
    try:
        img = Image.open(str(src_path)).convert("RGBA")
        target = base_size * scale
        img = img.resize((target, target), Image.LANCZOS)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(str(dest_path), "PNG")
        return True
    except Exception as e:
        print(f"  [error] resize {src_path.name} @{scale}x: {e}")
        return False
