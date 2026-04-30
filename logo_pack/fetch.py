from __future__ import annotations

import requests
from pathlib import Path
from PIL import Image
import io


LOGO_BASE_URL = "https://img.logo.dev/{domain}"
TIMEOUT = 10


def fetch_logo(domain: str, dest_path: Path, token: str | None = None) -> bool:
    url = LOGO_BASE_URL.format(domain=domain)
    params = {}
    if token:
        params["token"] = token
    try:
        response = requests.get(url, params=params, timeout=TIMEOUT)
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")
        if "image" not in content_type:
            print(f"  [skip] {domain}: response is not an image ({content_type})")
            return False

        image_data = io.BytesIO(response.content)
        img = Image.open(image_data)
        img.verify()

        image_data.seek(0)
        img = Image.open(image_data)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(str(dest_path), "PNG")
        return True

    except requests.exceptions.Timeout:
        print(f"  [error] {domain}: request timed out")
    except requests.exceptions.ConnectionError:
        print(f"  [error] {domain}: connection failed")
    except requests.exceptions.HTTPError as e:
        print(f"  [error] {domain}: HTTP {e.response.status_code}")
    except Exception as e:
        print(f"  [error] {domain}: {e}")

    return False
