import base64
import concurrent.futures
import io
import json
import os
import urllib.request
from PIL import Image

from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "pokemon_151_raw.json"

def fetch_url(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "PokemonLearningApp/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()

def fetch_one(pid):
    # 1. Fetch species info for official zh-Hant name & color
    species_url = f"https://pokeapi.co/api/v2/pokemon-species/{pid}"
    species_data = json.loads(fetch_url(species_url).decode("utf-8"))
    zh_hant = None
    for n in species_data.get("names", []):
        if n["language"]["name"] == "zh-Hant":
            zh_hant = n["name"]
            break
    color = species_data.get("color", {}).get("name", "gray")

    # 2. Fetch official artwork & convert to compact 120x120 WebP base64
    art_url = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{pid}.png"
    img_bytes = fetch_url(art_url)
    img = Image.open(io.BytesIO(img_bytes)).convert("RGBA")
    img.thumbnail((120, 120), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="WEBP", quality=76, method=5)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    return {
        "id": pid,
        "name": zh_hant,
        "color": color,
        "img": f"data:image/webp;base64,{b64}",
        "bytes": len(buf.getvalue()),
    }

def main():
    results = []
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        futs = {ex.submit(fetch_one, pid): pid for pid in range(1, 152)}
        for fut in concurrent.futures.as_completed(futs):
            pid = futs[fut]
            try:
                results.append(fut.result())
            except Exception as e:
                errors.append((pid, str(e)))
    results.sort(key=lambda x: x["id"])
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False)
    total_kb = sum(r["bytes"] for r in results) / 1024
    print(f"Fetched {len(results)}/151, errors={len(errors)}, total raw webp={total_kb:.1f} KB")
    if errors:
        print("Errors:", errors[:10])
    # Print character length distribution
    from collections import Counter
    lens = Counter(len(r["name"]) for r in results if r["name"])
    print("Name length distribution:", dict(sorted(lens.items())))
    for r in results:
        print(f"{r['id']:03d} {r['name']} ({len(r['name'])})")

if __name__ == "__main__":
    main()
