import base64
import io
import json
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "region_covers.json"

TARGETS = {
    "kanto":  "File:Lets Go Pikachu EN boxart.png",
    "johto":  "File:Gold Silver EU VC boxart.png",
    "hoenn":  "File:Emerald EN boxart.jpg",
    "paldea": "File:Pokémon Scarlet and Pokémon Violet Double Pack eShop.jpg",
}


def get_thumb_url(file_title, width=260):
    params = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "titles": file_title,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": str(width),
    })
    url = f"https://archives.bulbagarden.net/w/api.php?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "PokemonLearningApp/4.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
    pages = data.get("query", {}).get("pages", {})
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        return ii.get("thumburl") or ii.get("url")
    return None


def fetch_bytes(url):
    req = urllib.request.Request(url, headers={"User-Agent": "PokemonLearningApp/4.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read()


def main():
    covers = {}
    for region_id, title in TARGETS.items():
        img_url = get_thumb_url(title, width=260)
        assert img_url, f"Could not resolve image URL for {title}"
        raw = fetch_bytes(img_url)
        img = Image.open(io.BytesIO(raw)).convert("RGBA")
        # 保留封面完整視覺比例，縮放至高畫質小縮圖（最大寬 120px、最大高 84px）
        img.thumbnail((120, 84), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="WEBP", quality=82, method=5)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        covers[region_id] = f"data:image/webp;base64,{b64}"
        print(f"{region_id:7s}: {img.size[0]}x{img.size[1]} -> {len(buf.getvalue())/1024:.1f} KB ({title})")

    OUT_PATH.write_text(json.dumps(covers, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Saved {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
