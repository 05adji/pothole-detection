"""Audit data hasil konversi: hitungan, ukuran kotak, duplikat, contoh visual.

    python -m src.audit
"""
import csv
import json
import random
from collections import Counter, defaultdict

from PIL import Image, ImageDraw

from src.config import ROOT, load_config


def dhash(path, size=8):
    """Sidik jari gambar sederhana untuk menemukan foto yang nyaris sama."""
    with Image.open(path) as im:
        px = im.convert("L").resize((size + 1, size)).tobytes()
    bits = 0
    for row in range(size):
        for col in range(size):
            i = row * (size + 1) + col
            bits = (bits << 1) | (px[i] > px[i + 1])
    return bits


def read_boxes(label_path):
    return [tuple(map(float, line.split()[1:])) for line in label_path.read_text().splitlines()]


def crop_tile(image_path, box, tile=320):
    """Potongan di sekitar satu kotak, dengan konteks, kotaknya digambar merah."""
    with Image.open(image_path) as im:
        im = im.convert("RGB")
        w, h = im.size
        cx, cy, bw, bh = box[0] * w, box[1] * h, box[2] * w, box[3] * h
        ImageDraw.Draw(im).rectangle(
            [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], outline="red", width=3)
        side = max(bw, bh, 80) * 2
        crop = im.crop((int(cx - side / 2), int(cy - side / 2),
                        int(cx + side / 2), int(cy + side / 2)))
    return crop.resize((tile, tile))


def contact_sheet(samples, out_path, cols=5, tile=320):
    rows = (len(samples) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile, rows * tile), "white")
    draw = ImageDraw.Draw(sheet)
    for i, (path, box) in enumerate(samples):
        x, y = (i % cols) * tile, (i // cols) * tile
        sheet.paste(crop_tile(path, box, tile), (x, y))
        draw.rectangle([x, y, x + 34, y + 16], fill="black")
        draw.text((x + 4, y + 2), str(i + 1), fill="white")
    sheet.save(out_path, quality=90)


def main(n_samples=50, seed=42, imgsz=640):
    cfg = load_config()
    data = ROOT / cfg["paths"]["processed"]
    out = ROOT / cfg["paths"]["audit"]
    out.mkdir(parents=True, exist_ok=True)
    with open(data / "manifest.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    stats = defaultdict(Counter)
    boxes_by_country = defaultdict(list)
    hashes, near = defaultdict(list), defaultdict(list)
    for r in rows:
        c = stats[r["country"]]
        image = data / "images" / r["file"]
        boxes = read_boxes(data / "labels" / f"{image.stem}.txt")
        c["images"] += 1
        c["images_with_pothole"] += bool(boxes)
        c["boxes"] += len(boxes)
        scale = imgsz / max(int(r["width"]), int(r["height"]))
        for b in boxes:
            area = b[2] * int(r["width"]) * scale * b[3] * int(r["height"]) * scale
            c["small_boxes"] += area < 32 * 32
            boxes_by_country[r["country"]].append((image, b))
        hashes[r["sha1"]].append(r["file"])
        near[dhash(image)].append(r["file"])

    report = {
        "per_country": {k: dict(v) for k, v in stats.items()},
        "exact_duplicate_groups": [g for g in hashes.values() if len(g) > 1],
        "near_duplicate_groups": [g for g in near.values() if len(g) > 1],
        "sample_filenames": [r["file"] for r in rows[:5]],
    }
    (out / "report.json").write_text(json.dumps(report, indent=2))

    rng = random.Random(seed)
    for country, items in boxes_by_country.items():
        picked = rng.sample(items, min(n_samples, len(items)))
        contact_sheet(picked, out / f"contact_sheet_{country}.jpg")

    for country, c in report["per_country"].items():
        print(f"{country}: {c}")
    print(f"Duplikat persis: {len(report['exact_duplicate_groups'])} grup")
    print(f"Nyaris sama: {len(report['near_duplicate_groups'])} grup")
    print(f"Laporan dan lembar contoh ada di {out}")


if __name__ == "__main__":
    main()
