#!/usr/bin/env python3
"""Higgsfield çıktısını (ya da sohbete yüklenmiş bir dosyayı) projeye kaydeder ve log.csv'ye yazar.

Dosya adı her zaman sürümlüdür: renders/S01_v1.mp4, frames/S01_ilk_v1.png, audio/seslendirme_v1.wav

Örnekler:
  # Higgsfield URL'sinden video
  python3 scripts/indir.py projects/ornek-kumru-kahve/tanitim --ad S01 --tur video --url https://... \
      --model seedance_2_5 --id <uretim-id> --prompt prompts/S01_v1.md

  # Sohbete yüklenmiş dosyadan kare (uzantısız olabilir, içerikten bulunur)
  python3 scripts/indir.py projects/ornek-kumru-kahve/tanitim --ad S01_ilk --tur gorsel --yerel ~/Downloads/kare.png

  # Toplu: JSON listesi (her öğe yukarıdaki alanları taşır: ad, tur, url|yerel, model, id, prompt, kredi, not)
  python3 scripts/indir.py projects/ornek-kumru-kahve/tanitim --toplu /tmp/indir.json
"""

import argparse
import json
import shutil
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import LOG_KOLONLARI, TUR_KLASORU, csv_satir_ekle, hata, proje_yolu, sonraki_surum  # noqa: E402

BILINEN_UZANTILAR = {".mp4", ".mov", ".webm", ".png", ".jpg", ".jpeg", ".webp", ".gif",
                     ".wav", ".mp3", ".m4a", ".ogg"}


def uzanti_bul(ilk_baytlar, ipucu=""):
    """Dosya imzasına bakarak uzantı tahmin eder; bulamazsa ipucuna (URL ya da dosya adı) bakar."""
    b = ilk_baytlar
    if b.startswith(b"\x89PNG"):
        return ".png"
    if b[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return ".webp"
    if b[:4] == b"RIFF" and b[8:12] == b"WAVE":
        return ".wav"
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return ".gif"
    if b[4:8] == b"ftyp":
        return ".mov" if b[8:10] == b"qt" else ".mp4"
    if b[:4] == b"\x1a\x45\xdf\xa3":
        return ".webm"
    if b[:3] == b"ID3" or b[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
        return ".mp3"
    if b[:4] == b"OggS":
        return ".ogg"
    uz = Path(ipucu).suffix.lower()
    return uz if uz in BILINEN_UZANTILAR else ""


def indir(url, gecici):
    istek = urllib.request.Request(url, headers={"User-Agent": "video-lab-indirici/1.0"})
    try:
        with urllib.request.urlopen(istek, timeout=120) as yanit, open(gecici, "wb") as f:
            shutil.copyfileobj(yanit, f)
    except (urllib.error.URLError, OSError) as e:
        Path(gecici).unlink(missing_ok=True)
        sunucu = urlparse(url).hostname
        hata(
            f"İndirilemedi: {url}\nNeden: {e}\n"
            f"Bu çoğu zaman ağ izninden kaynaklanır ({sunucu} izinli değil). Seçenekler:\n"
            f"  1) Ortamın ağ izinlerine {sunucu} adresini ekle.\n"
            f"  2) Dosyayı Higgsfield'dan indirip sohbete yükle ve --yerel ile kaydet.",
            kod=2,
        )


def kaydet(proje, oge):
    tur = oge.get("tur", "")
    if tur not in TUR_KLASORU:
        hata(f"tur şunlardan biri olmalı: {', '.join(TUR_KLASORU)} (gelen: {tur!r})")
    ad = oge.get("ad", "").strip()
    if not ad:
        hata("ad gerekli (ör. S01, S01_ilk, char_ece_on)")
    url, yerel = oge.get("url"), oge.get("yerel")
    if bool(url) == bool(yerel):
        hata(f"{ad}: url ya da yerel alanlarından tam olarak biri verilmeli")

    klasor = proje / TUR_KLASORU[tur]
    klasor.mkdir(parents=True, exist_ok=True)
    gecici = klasor / f".{ad}.indiriliyor"

    if url:
        indir(url, gecici)
        ipucu = urlparse(url).path
    else:
        kaynak = Path(yerel).expanduser()
        if not kaynak.is_file():
            hata(f"Yerel dosya bulunamadı: {kaynak}")
        shutil.copyfile(kaynak, gecici)
        ipucu = kaynak.name

    with open(gecici, "rb") as f:
        uzanti = uzanti_bul(f.read(64), ipucu)
    if not uzanti:
        gecici.unlink(missing_ok=True)
        hata(f"{ad}: dosya türü anlaşılamadı (desteklenen: {', '.join(sorted(BILINEN_UZANTILAR))})")

    surum = sonraki_surum(klasor, ad)
    hedef = klasor / f"{ad}_v{surum}{uzanti}"
    gecici.rename(hedef)

    shot_id = oge.get("shot") or ad.split("_")[0]
    satir = {
        "tarih": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "shot_id": shot_id,
        "tur": tur,
        "dosya": str(hedef.relative_to(proje)),
        "surum": f"v{surum}",
        "model": oge.get("model", ""),
        "higgsfield_id": oge.get("id", ""),
        "prompt_dosyasi": oge.get("prompt", ""),
        "url": url or "",
        "kredi": oge.get("kredi", ""),
        "sonuc": "",
        "neden": oge.get("not", ""),
    }
    csv_satir_ekle(proje / "log.csv", LOG_KOLONLARI, satir)
    print(f"kaydedildi: {satir['dosya']}  ({hedef.stat().st_size / 1_000_000:.2f} MB)")
    return satir


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proje", help="proje klasörü, ör. projects/ornek-kumru-kahve/tanitim")
    ap.add_argument("--ad", help="temel dosya adı: S01, S01_ilk, char_ece_on ...")
    ap.add_argument("--tur", choices=sorted(TUR_KLASORU), help="video, gorsel ya da ses")
    ap.add_argument("--url", help="Higgsfield sonuç URL'si")
    ap.add_argument("--yerel", help="yerel dosya (ör. sohbete yüklenmiş dosya)")
    ap.add_argument("--shot", help="log için sahne kimliği (varsayılan: adın ilk parçası)")
    ap.add_argument("--model", default="", help="Higgsfield model id'si")
    ap.add_argument("--id", default="", help="Higgsfield üretim id'si")
    ap.add_argument("--prompt", default="", help="kullanılan prompt dosyası")
    ap.add_argument("--kredi", default="", help="harcanan kredi (biliniyorsa)")
    ap.add_argument("--not", dest="notu", default="", help="log için kısa not")
    ap.add_argument("--toplu", help="JSON listesi dosyası")
    a = ap.parse_args()

    proje = proje_yolu(a.proje)
    if a.toplu:
        ogeler = json.loads(Path(a.toplu).read_text(encoding="utf-8"))
        if not isinstance(ogeler, list):
            hata("--toplu dosyası bir JSON listesi olmalı")
        for oge in ogeler:
            kaydet(proje, oge)
        print(f"toplam {len(ogeler)} dosya kaydedildi")
    else:
        kaydet(proje, {
            "ad": a.ad or "", "tur": a.tur or "", "url": a.url, "yerel": a.yerel, "shot": a.shot,
            "model": a.model, "id": a.id, "prompt": a.prompt, "kredi": a.kredi, "not": a.notu,
        })


if __name__ == "__main__":
    main()
