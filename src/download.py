"""Unduh hanya negara yang diperlukan dari arsip RDD2022 di Figshare.

Arsip penuh sekitar 13 GB. Dengan HTTP range request, hanya bagian untuk
negara yang dipilih yang diambil.

    python -m src.download
    python -m src.download --archive /path/RDD2022.zip   # arsip sudah diunduh manual
"""
import argparse
import shutil
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

import requests
from remotezip import RemoteZip

from src.config import ROOT, load_config

API = "https://api.figshare.com/v2/articles/{}"


def find_archive_url(article_id):
    reply = requests.get(API.format(article_id), timeout=60)
    reply.raise_for_status()
    zips = [f for f in reply.json()["files"] if f["name"].lower().endswith(".zip")]
    if not zips:
        raise SystemExit("Tidak ada file .zip di artikel Figshare. Cek halamannya.")
    biggest = max(zips, key=lambda f: f["size"])
    print(f"Arsip: {biggest['name']} ({biggest['size'] / 1e9:.1f} GB)")
    return biggest["download_url"]


def wanted_member(name):
    """Hanya gambar dan anotasi dari folder train (test tidak punya anotasi)."""
    parts = PurePosixPath(name).parts
    return "train" in parts and name.lower().endswith((".jpg", ".jpeg", ".xml"))


def safe_extract(archive, member, dest):
    target = (dest / member).resolve()
    if not target.is_relative_to(dest.resolve()):
        raise ValueError(f"Path mencurigakan di dalam zip: {member}")
    target.parent.mkdir(parents=True, exist_ok=True)
    with archive.open(member) as src, open(target, "wb") as out:
        shutil.copyfileobj(src, out)


def extract_country(archive, country, dest):
    """Mendukung dua susunan: zip per negara di dalam arsip, atau folder langsung."""
    out = dest / country
    names = archive.namelist()
    nested = [
        n for n in names
        if n.lower().endswith(".zip") and country.lower() in PurePosixPath(n).name.lower()
    ]
    if nested:
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            inner_path = Path(tmp) / "inner.zip"
            print(f"[{country}] mengunduh {nested[0]} ...")
            with archive.open(nested[0]) as src, open(inner_path, "wb") as f:
                shutil.copyfileobj(src, f, length=1 << 20)
            with zipfile.ZipFile(inner_path) as inner:
                members = [n for n in inner.namelist() if wanted_member(n)]
                for member in members:
                    safe_extract(inner, member, out)
    else:
        members = [n for n in names if country in PurePosixPath(n).parts and wanted_member(n)]
        for i, member in enumerate(members, 1):
            safe_extract(archive, member, out)
            if i % 500 == 0:
                print(f"[{country}] {i}/{len(members)}")
    if not members:
        raise SystemExit(
            f"Data {country} tidak ditemukan. Contoh isi arsip: {names[:20]}"
        )
    print(f"[{country}] {len(members)} file diekstrak ke {out}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", help="path zip lokal (lewati unduhan)")
    parser.add_argument("--url", help="URL zip langsung (lewati API Figshare)")
    args = parser.parse_args()

    cfg = load_config()
    dest = ROOT / cfg["paths"]["raw"]
    dest.mkdir(parents=True, exist_ok=True)
    pending = [c for c in cfg["rdd2022"]["countries"] if not (dest / c / ".done").exists()]
    if not pending:
        print("Semua negara sudah diunduh.")
        return

    if args.archive:
        opener = lambda: zipfile.ZipFile(args.archive)
    else:
        url = args.url or find_archive_url(cfg["rdd2022"]["figshare_article_id"])
        opener = lambda: RemoteZip(url)

    with opener() as archive:
        for country in pending:
            extract_country(archive, country, dest)
            (dest / country / ".done").touch()


if __name__ == "__main__":
    main()
