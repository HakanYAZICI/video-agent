#!/usr/bin/env python3
"""Bir videodan inceleme kareleri çıkarır: ilk, orta ve son kare + zaman damgalı kontak sayfası.
Ayrıca ilk 2 saniyedeki hareketi ölçer (kanca testi).

Eleştirmen ve kurgucu bu kareleri Read aracıyla açıp videoya "bakar".

Kullanım:
  python3 scripts/kare_cek.py renders/S01_v1.mp4 [--adet 8] [--cikti klasor] [--kanca-esik 0.5]

Varsayılan çıktı: <videonun klasörü>/_kareler/<video adı>/

Kanca testi: video ilk kareden itibaren hareket etmeli (durgun başlık ya da siyahtan açılış olmamalı).
Ölçü, ardışık kareler arasındaki ortalama parlaklık farkıdır (160 px gri). Geçme şartı: ortalama >= 0.5 ve
art arda iki adımın ikisi birden 0.02'nin altında değil. Kumlanma ya da toz durgun karede 0.2-0.3 ölçer,
belirgin bir hareket 0.8-5. Bilerek sakin açılan bir video için --kanca-esik 0.1.
Yöntem cinecode'un qc.py hook kontrolünden uyarlandı (github.com/sarpstar/cinecode, MIT).
"""

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import araclari_kontrol_et, ffmpeg, hata, lufs_olc, medya_bilgisi  # noqa: E402

YAZI_TIPI_ADAYLARI = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
]


def yazi_tipi():
    return next((p for p in YAZI_TIPI_ADAYLARI if Path(p).exists()), None)


def kare_al(video, zaman, cikti, genislik=None, etiket=None):
    filtreler = []
    if genislik:
        filtreler.append(f"scale={genislik}:-2")
    font = yazi_tipi()
    if etiket and font:
        filtreler.append(
            f"drawtext=fontfile='{font}':text='{etiket}':x=12:y=12:fontsize=28:"
            "fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=6"
        )
    arg = ["-ss", f"{zaman:.3f}", "-i", str(video), "-frames:v", "1"]
    if filtreler:
        arg += ["-vf", ",".join(filtreler)]
    ffmpeg(arg + [str(cikti)])


def kontak_sayfasi(video, bilgi, adet, cikti):
    sure = bilgi["sure"]
    sutun = 4 if adet > 4 else adet
    satir = math.ceil(adet / sutun)
    gecici = Path(tempfile.mkdtemp(prefix="kontak_"))
    try:
        for i in range(adet):
            # Her aralığın ortasından kare al, son kareye taşma
            t = min(sure * (i + 0.5) / adet, max(0.0, sure - 0.05))
            kare_al(video, t, gecici / f"k{i:02d}.png", genislik=360, etiket=f"{t:.2f}s")
        ffmpeg(["-i", str(gecici / "k%02d.png"), "-vf",
                f"tile={sutun}x{satir}:padding=6:margin=6:color=black", "-frames:v", "1", str(cikti)])
    finally:
        shutil.rmtree(gecici, ignore_errors=True)


def kanca_olc(video, esik=0.5, sure=2.0):
    """İlk `sure` saniyedeki hareketi ölçer; ses ve renk değil, sadece görüntü değişimi."""
    komut = ["ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-t", f"{sure}", "-i", str(video),
             "-vf", "scale=160:-2,format=gray,tblend=all_mode=difference,signalstats,"
                    "metadata=print:key=lavfi.signalstats.YAVG:file=-",
             "-an", "-f", "null", "-"]
    sonuc = subprocess.run(komut, capture_output=True, text=True)
    degerler = []
    for satir in sonuc.stdout.splitlines():
        if "YAVG=" in satir:
            try:
                degerler.append(float(satir.split("=", 1)[1]))
            except ValueError:
                pass
    if not degerler:
        return None
    ortalama = sum(degerler) / len(degerler)
    # Her iki ardışık adımdan en az biri hareket etmeli (ikişer kare tutulan çizimler geçer, donmuş kare geçmez)
    en_dusuk = min(max(degerler[i:i + 2]) for i in range(max(1, len(degerler) - 1)))
    return {
        "ortalama": round(ortalama, 3),
        "en_dusuk": round(en_dusuk, 3),
        "ilk_adim": round(max(degerler[:2]), 3),
        "adim": len(degerler),
        "esik": esik,
        "gecti": ortalama >= esik and en_dusuk >= 0.02,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--adet", type=int, default=8, help="kontak sayfasındaki kare sayısı (varsayılan 8)")
    ap.add_argument("--cikti", help="çıktı klasörü")
    ap.add_argument("--kanca-esik", type=float, default=0.5,
                    help="kanca testi için en düşük ortalama hareket (varsayılan 0.5; sakin açılış için 0.1)")
    a = ap.parse_args()

    araclari_kontrol_et()
    video = Path(a.video).expanduser().resolve()
    if not video.is_file():
        hata(f"Video bulunamadı: {video}")
    bilgi = medya_bilgisi(video)
    if bilgi["sure"] <= 0 or bilgi["genislik"] == 0:
        hata(f"Video okunamadı ya da boş: {video}")

    cikti = Path(a.cikti) if a.cikti else video.parent / "_kareler" / video.stem
    cikti.mkdir(parents=True, exist_ok=True)

    son_t = max(0.0, bilgi["sure"] - 0.1)
    kare_al(video, 0.0, cikti / "ilk.png")
    kare_al(video, bilgi["sure"] / 2, cikti / "orta.png")
    kare_al(video, son_t, cikti / "son.png")
    kontak_sayfasi(video, bilgi, max(1, a.adet), cikti / "kontak.png")

    ses = lufs_olc(video) if bilgi["ses_var"] else None
    ozet = {
        "video": str(video),
        "sure_sn": round(bilgi["sure"], 3),
        "boyut": f"{bilgi['genislik']}x{bilgi['yukseklik']}",
        "en_boy": round(bilgi["genislik"] / bilgi["yukseklik"], 4) if bilgi["yukseklik"] else None,
        "fps": bilgi["fps"],
        "ses_var": bilgi["ses_var"],
        "lufs": ses["lufs"] if ses else None,
        "tepe_dbtp": ses["tepe_dbtp"] if ses else None,
        "kanca": kanca_olc(video, a.kanca_esik),
        "kareler": {k: str(cikti / f"{k}.png") for k in ("ilk", "orta", "son", "kontak")},
    }
    print(json.dumps(ozet, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
