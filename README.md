# logo-pack

CLI tool to fetch, normalize, and export brand logos.

## Install

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py generate brands.json [options]
```

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--size INT` | `256` | Output canvas size (px) |
| `--padding INT` | `12` | Padding around logo (px) |
| `--background` | `transparent` | Canvas color: `transparent`, `white`, `black` |
| `--rounded` | off | Apply rounded corners |
| `--radius INT` | `12` | Corner radius (used with `--rounded`) |
| `--ios` | off | Generate `Assets.xcassets` image sets |
| `--output PATH` | `./output` | Output directory |
| `--zip` | off | Zip the output directory |
| `--token STR` | none | [logo.dev](https://logo.dev) API token (required) |

## Examples

Basic fetch + normalize:
```bash
python main.py generate brands.json --token YOUR_TOKEN
```

White background, rounded corners, 512px:
```bash
python main.py generate brands.json --token YOUR_TOKEN --size 512 --background white --rounded --radius 24
```

iOS export + zip:
```bash
python main.py generate brands.json --token YOUR_TOKEN --ios --zip --output ./my-logos
```

Get a free API token at https://logo.dev

## brands.json format

```json
[
  { "name": "Apple", "domain": "apple.com" },
  { "name": "GitHub", "domain": "github.com" },
  { "name": "Stripe", "domain": "stripe.com" }
]
```

## Output structure

```
output/
  logos/
    Apple.png
    GitHub.png
    ...
  Assets.xcassets/          # with --ios
    Contents.json
    Apple.imageset/
      image.png
      image@2x.png
      image@3x.png
      Contents.json
output.zip                  # with --zip
```
