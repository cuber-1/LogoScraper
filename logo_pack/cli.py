import argparse
import sys
from pathlib import Path

from .utils import load_brands, zip_directory, safe_name
from .fetch import fetch_logo
from .normalize import normalize_logo
from .ios import export_ios_imageset, ensure_xcassets_structure


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="logo-pack",
        description="Fetch, normalize, and export brand logos.",
    )
    subparsers = parser.add_subparsers(dest="command")

    gen = subparsers.add_parser("generate", help="Fetch and process logos from a brands JSON file")
    gen.add_argument("brands_file", metavar="brands.json", help="Path to brands JSON file")
    gen.add_argument("--size", type=int, default=256, help="Canvas size in pixels (default: 256)")
    gen.add_argument("--padding", type=int, default=12, help="Padding around logo in pixels (default: 12)")
    gen.add_argument(
        "--background",
        choices=["transparent", "white", "black"],
        default="transparent",
        help="Canvas background color (default: transparent)",
    )
    gen.add_argument("--rounded", action="store_true", help="Apply rounded corners")
    gen.add_argument("--radius", type=int, default=12, help="Corner radius when --rounded is set (default: 12)")
    gen.add_argument("--ios", action="store_true", help="Generate iOS Assets.xcassets image sets")
    gen.add_argument("--output", default="./output", help="Output directory (default: ./output)")
    gen.add_argument("--zip", action="store_true", help="Zip the output directory")
    gen.add_argument("--token", default=None, help="logo.dev API token (required for production use)")

    return parser


def run_generate(args: argparse.Namespace) -> int:
    try:
        brands = load_brands(args.brands_file)
    except (FileNotFoundError, ValueError) as e:
        print(f"[error] {e}", file=sys.stderr)
        return 1

    output_dir = Path(args.output)
    logos_dir = output_dir / "logos"
    logos_dir.mkdir(parents=True, exist_ok=True)

    xcassets_dir = None
    if args.ios:
        xcassets_dir = output_dir / "Assets.xcassets"
        ensure_xcassets_structure(xcassets_dir)

    total = len(brands)
    ok = 0
    failed = []

    for brand in brands:
        name = brand["name"]
        domain = brand["domain"]
        slug = safe_name(name)
        print(f"Processing {name} ({domain})...")

        raw_path = logos_dir / f"{slug}_raw.png"
        norm_path = logos_dir / f"{slug}.png"

        if not fetch_logo(domain, raw_path, token=args.token):
            failed.append(name)
            continue

        if not normalize_logo(
            src_path=raw_path,
            dest_path=norm_path,
            size=args.size,
            padding=args.padding,
            background=args.background,
            rounded=args.rounded,
            radius=args.radius,
        ):
            failed.append(name)
            continue

        raw_path.unlink(missing_ok=True)

        if xcassets_dir is not None:
            export_ios_imageset(
                normalized_path=norm_path,
                xcassets_dir=xcassets_dir,
                brand_name=name,
                base_size=args.size,
            )

        ok += 1
        print(f"  [ok] {name}")

    print(f"\nDone: {ok}/{total} succeeded" + (f", {len(failed)} failed: {failed}" if failed else ""))

    if args.zip:
        zip_path = output_dir.parent / f"{output_dir.name}.zip"
        zip_directory(output_dir, zip_path)
        print(f"Zipped output to {zip_path}")

    return 0 if not failed else 1


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "generate":
        sys.exit(run_generate(args))
    else:
        parser.print_help()
        sys.exit(1)
