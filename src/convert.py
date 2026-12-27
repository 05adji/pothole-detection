"""Konversi anotasi Pascal VOC RDD2022 ke format YOLO, satu kelas: pothole.

Gambar tanpa lubang tetap disimpan dengan label kosong (contoh negatif).
Split train/val/test BELUM dibuat di tahap ini.

    python -m src.convert
"""
import csv
import hashlib
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

from src.config import ROOT, load_config


def voc_boxes(xml_path, class_name):
    boxes = []
    for obj in ET.parse(xml_path).getroot().iter("object"):
        if (obj.findtext("name") or "").strip() != class_name:
            continue
        bnd = obj.find("bndbox")
        boxes.append(tuple(float(bnd.findtext(k)) for k in ("xmin", "ymin", "xmax", "ymax")))
    return boxes


def to_yolo(box, width, height):
    """Potong kotak ke batas gambar. None bila lebarnya atau tingginya habis."""
    x1, y1, x2, y2 = box
    x1, x2 = max(0.0, x1), min(float(width), x2)
    y1, y2 = max(0.0, y1), min(float(height), y2)
    if x2 - x1 < 1 or y2 - y1 < 1:
        return None
    return ((x1 + x2) / 2 / width, (y1 + y2) / 2 / height,
            (x2 - x1) / width, (y2 - y1) / height)


def convert_country(country_dir, out_dir, class_name):
    images = {p.stem: p for p in country_dir.rglob("*") if p.suffix.lower() in (".jpg", ".jpeg")}
    rows, missing, dropped = [], 0, 0
    for xml_path in sorted(country_dir.rglob("*.xml")):
        image = images.get(xml_path.stem)
        if image is None:
            missing += 1
            continue
        with Image.open(image) as im:
            width, height = im.size   # ukuran asli, bukan yang tertulis di XML
        lines = []
        for box in voc_boxes(xml_path, class_name):
            yolo = to_yolo(box, width, height)
            if yolo is None:
                dropped += 1
                continue
            lines.append("0 " + " ".join(f"{v:.6f}" for v in yolo))
        shutil.copy2(image, out_dir / "images" / image.name)
        (out_dir / "labels" / f"{image.stem}.txt").write_text("".join(l + "\n" for l in lines))
        rows.append({
            "file": image.name,
            "country": country_dir.name,
            "width": width,
            "height": height,
            "n_pothole": len(lines),
            "sha1": hashlib.sha1(image.read_bytes()).hexdigest(),
        })
    print(f"[{country_dir.name}] {len(rows)} gambar, {missing} anotasi tanpa gambar, "
          f"{dropped} kotak rusak dibuang")
    return rows


def main():
    cfg = load_config()
    raw = ROOT / cfg["paths"]["raw"]
    out = ROOT / cfg["paths"]["processed"]
    if out.exists():
        shutil.rmtree(out)
    (out / "images").mkdir(parents=True)
    (out / "labels").mkdir()

    rows = []
    for country in cfg["rdd2022"]["countries"]:
        rows += convert_country(raw / country, out, cfg["rdd2022"]["pothole_class"])
    if not rows:
        raise SystemExit("Tidak ada data. Jalankan `python -m src.download` dulu.")
    with open(out / "manifest.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Manifest: {out / 'manifest.csv'} ({len(rows)} gambar)")


if __name__ == "__main__":
    main()
