import base64
import concurrent.futures
import io
import json
import urllib.request
from collections import Counter
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "pokemon_paldea_raw.json"


def fetch_url(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "PokemonLearningApp/4.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_one(pid):
    species_url = f"https://pokeapi.co/api/v2/pokemon-species/{pid}"
    species_data = json.loads(fetch_url(species_url).decode("utf-8"))
    zh_hant = None
    for n in species_data.get("names", []):
        if n["language"]["name"].lower() == "zh-hant":
            zh_hant = n["name"]
            break
    color = species_data.get("color", {}).get("name", "gray")

    art_url = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{pid}.png"
    img_bytes = fetch_url(art_url)
    img = Image.open(io.BytesIO(img_bytes)).convert("RGBA")
    img.thumbnail((112, 112), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="WEBP", quality=74, method=5)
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
        futs = {ex.submit(fetch_one, pid): pid for pid in range(906, 1026)}
        for fut in concurrent.futures.as_completed(futs):
            pid = futs[fut]
            try:
                results.append(fut.result())
            except Exception as e:
                errors.append((pid, str(e)))

    results.sort(key=lambda x: x["id"])
    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False), encoding="utf-8")
    total_kb = sum(r["bytes"] for r in results) / 1024
    print(f"Fetched {len(results)}/120 Paldea Pokémon, errors={len(errors)}, raw webp={total_kb:.1f} KB")
    if errors:
        print("Errors:", errors[:10])
    print("Lengths:", dict(sorted(Counter(len(r["name"]) for r in results if r["name"]).items())))
    for r in results:
        print(f"{r['id']:04d} {r['name']}")


if __name__ == "__main__":
    main()
