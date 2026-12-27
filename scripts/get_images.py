"""Downloads real food photos from Wikipedia into frontend/public/food.

    python scripts/get_images.py
"""
import time
from pathlib import Path

import httpx

OUT = Path(__file__).resolve().parent.parent / "frontend" / "public" / "food"
PAGES = {
    "biryani": "Biryani", "dosa": "Masala_dosa", "idli": "Idli", "noodles": "Chow_mein",
    "pizza": "Pizza", "burger": "Hamburger", "roll": "Kati_roll", "chaat": "Chaat",
    "dessert": "Gulab_jamun", "paneer": "Paneer_tikka_masala", "chicken": "Butter_chicken",
    "rice": "Fried_rice", "north-indian": "Thali", "default": "Indian_cuisine",
}


def fetch(client, url):
    """Waits and retries when Wikimedia says we are too fast."""
    for attempt in range(4):
        response = client.get(url)
        if response.status_code != 429:
            break
        wait = min(int(response.headers.get("retry-after", 0)) or 10 * (attempt + 1), 60)
        print(f"     rate limited, waiting {wait}s")
        time.sleep(wait)
    return response.raise_for_status()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    credits = OUT / "CREDITS.txt"
    headers = {"User-Agent": "TwiggyGenie/1.0 (https://github.com/azamli/Twiggy-Genie)"}
    with httpx.Client(headers=headers, timeout=30, follow_redirects=True) as client:
        for file, page in PAGES.items():
            target = OUT / f"{file}.jpg"
            if target.exists():
                print("HAVE", file)
                continue
            try:
                info = fetch(client, f"https://en.wikipedia.org/api/rest_v1/page/summary/{page}").json()
                url = info["thumbnail"]["source"]
                target.write_bytes(fetch(client, url).content)
                with credits.open("a", encoding="utf-8") as out:
                    out.write(f"{file}.jpg: {url}\n")
                print("OK  ", file)
            except Exception as exc:
                print("FAIL", file, exc)
            time.sleep(3)


if __name__ == "__main__":
    main()
