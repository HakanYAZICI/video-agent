#!/usr/bin/env python3
"""Bitmiş videonun sesini denetler. Hata varsa çıkış kodu 1.

Kullanım:
  python3 scripts/ses_kontrol.py projects/<marka>/<proje>/edit/<proje>_v3.mp4 [--lufs -14] [--tepe -1.0] [--dalga]

Hatalar (teslim edilmez):
  - ses akışı yok ya da video tamamen sessiz
  - ses ve görüntü uzunluğu 0.1 sn'den fazla farklı (ses sonda kesilmiş ya da fazla uzamış)
  - ses yüksekliği hedefin ±1 LUFS dışında, gerçek tepe hedefin üstünde
  - dosya hatasız çözülemiyor
Uyarılar (bakılır, gerekçesi rapora yazılır):
  - videonun içinde 1.5 sn'den uzun sessizlik (kasıtlı değilse doldur ya da kısalt)
  - videonun sonunda 1 sn'den uzun sessizlik (kapanış kartı sessiz kalmasın)
  - 5 sn ya da daha uzun süre ortalamadan 10 LU'dan fazla kısık kalan bölüm (kısık konuşma, kaybolan müzik)
--dalga: dosyanın yanına <ad>_dalga.png (ses dalgası) yazar.

Kaynak: Burak'ın sound-design skill'indeki sd_qa.py ve kendi kalite kontrol kurallarından uyarlandı (2026-12-16).
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import araclari_kontrol_et, hata  # noqa: E402


def _calistir(komut):
    return subprocess.run(komut, capture_output=True, text=True)


def akis_sureleri(yol):
    r = _calistir(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration:format=duration",
                   "-of", "json", str(yol)])
    veri = json.loads(r.stdout or "{}")
    sureler = {"video": None, "ses": None, "dosya": None}
    for s in veri.get("streams", []):
        tur = {"video": "video", "audio": "ses"}.get(s.get("codec_type"))
        if tur and sureler[tur] is None and s.get("duration") not in (None, "N/A"):
            sureler[tur] = float(s["duration"])
    try:
        sureler["dosya"] = float(veri.get("format", {}).get("duration"))
    except (TypeError, ValueError):
        pass
    return sureler


def yukseklik_olc(yol):
    """Entegre LUFS, gerçek tepe (dBTP) ve 0.1 sn aralıklı kısa dönem (S) değerleri."""
    r = _calistir(["ffmpeg", "-hide_banner", "-nostats", "-i", str(yol), "-map", "0:a:0",
                   "-af", "ebur128=peak=true", "-f", "null", "-"])
    metin = r.stderr
    kisa = [(float(t), float(s)) for t, s in re.findall(r"t:\s*([\d.]+)\s+TARGET.*?S:\s*(-?[\d.]+|-inf)", metin)
            if s != "-inf"]
    ozet = metin[metin.rfind("Summary:"):] if "Summary:" in metin else ""
    i = re.search(r"I:\s*(-?[\d.]+|-inf)\s*LUFS", ozet)
    tp = re.search(r"Peak:\s*(-?[\d.]+|-inf)\s*dBFS", ozet)
    lufs = float(i.group(1)) if i and i.group(1) != "-inf" else None
    tepe = float(tp.group(1)) if tp and tp.group(1) != "-inf" else None
    return lufs, tepe, kisa


def sessizlikler(yol, esik_db=-50, en_az_sn=1.0):
    r = _calistir(["ffmpeg", "-hide_banner", "-nostats", "-i", str(yol), "-map", "0:a:0",
                   "-af", f"silencedetect=noise={esik_db}dB:d={en_az_sn}", "-f", "null", "-"])
    baslar = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", r.stderr)]
    bitisler = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", r.stderr)]
    return [(b, bitisler[k] if k < len(bitisler) else None) for k, b in enumerate(baslar)]


def kisik_bolumler(kisa, lufs, fark_lu=10.0, en_az_sn=5.0):
    """Kısa dönem yüksekliği (3 sn pencere) entegre değerden fark_lu kadar aşağıda kalan uzun bölümler."""
    if lufs is None:
        return []
    esik = lufs - fark_lu
    bolumler, bas = [], None
    for t, s in kisa:
        if t < 3.0:  # kısa dönem penceresi dolmadan değerler güvenilmez
            continue
        if s < esik:
            bas = t if bas is None else bas
        else:
            if bas is not None and t - bas >= en_az_sn:
                bolumler.append((bas - 3.0, t))
            bas = None
    if bas is not None and kisa and kisa[-1][0] - bas >= en_az_sn:
        bolumler.append((bas - 3.0, kisa[-1][0]))
    return [(max(0.0, a), b) for a, b in bolumler]


def denetle(yol, hedef_lufs=-14.0, hedef_tepe=-1.0, dalga=False):
    """Sonuç sözlüğü: hatalar, uyarilar, olcum. Montaj raporu da bunu kullanır."""
    yol = Path(yol)
    hatalar, uyarilar = [], []
    sureler = akis_sureleri(yol)
    olcum = {"dosya": str(yol), "video_sn": sureler["video"], "ses_sn": sureler["ses"],
             "lufs": None, "tepe_dbtp": None}
    if sureler["ses"] is None:
        hatalar.append("ses akışı yok: video sessiz teslim edilemez (müzik, seslendirme ya da efekt ekle)")
        return {"hatalar": hatalar, "uyarilar": uyarilar, "olcum": olcum, "gecti": False}

    if sureler["video"] is not None:
        fark = sureler["ses"] - sureler["video"]
        olcum["ses_video_farki_sn"] = round(fark, 3)
        if abs(fark) > 0.1:
            neden = "ses sonda kesilmiş" if fark < 0 else "ses görüntüden uzun"
            hatalar.append(f"ses {sureler['ses']:.2f} sn, görüntü {sureler['video']:.2f} sn: {neden} (fark en çok 0.1 sn olmalı)")

    lufs, tepe, kisa = yukseklik_olc(yol)
    olcum["lufs"], olcum["tepe_dbtp"] = lufs, tepe
    if lufs is None or lufs < -60:
        hatalar.append("video neredeyse tamamen sessiz (müzik, seslendirme ya da efekt ekle)")
    else:
        if abs(lufs - hedef_lufs) > 1.0:
            hatalar.append(f"ses yüksekliği {lufs:.1f} LUFS, hedef {hedef_lufs:g} ±1")
        if tepe is not None and tepe > hedef_tepe + 0.05:
            hatalar.append(f"gerçek tepe {tepe:.1f} dBTP, en çok {hedef_tepe:g} olmalı (bozulma riski)")

        sure = sureler["ses"]
        for bas, bit in sessizlikler(yol, -50, 1.0):
            bit_ = sure if bit is None else bit
            uzunluk = bit_ - bas
            if bit_ >= sure - 0.05:
                if bas > 0.3:
                    uyarilar.append(f"son {uzunluk:.1f} sn sessiz ({bas:.1f} sn'den itibaren): kapanış kartı sessiz kalmasın, "
                                    "son ses kartla birlikte bitsin")
            elif bas > 0.3 and uzunluk >= 1.5:
                uyarilar.append(f"{bas:.1f}-{bit_:.1f} sn arası sessiz ({uzunluk:.1f} sn): kasıtlı değilse efekt, müzik "
                                "ya da seslendirmeyle doldur")
        for a, b in kisik_bolumler(kisa, lufs):
            uyarilar.append(f"{a:.1f}-{b:.1f} sn arası ortalamadan 10 LU'dan fazla kısık: konuşma ya da müzik kayboluyor olabilir")

    r = _calistir(["ffmpeg", "-v", "error", "-i", str(yol), "-f", "null", "-"])
    if r.stderr.strip():
        hatalar.append("dosya çözülürken hata: " + r.stderr.strip().splitlines()[0][:200])

    if dalga:
        png = yol.with_name(yol.stem + "_dalga.png")
        _calistir(["ffmpeg", "-v", "error", "-y", "-i", str(yol), "-filter_complex",
                   "[0:a:0]showwavespic=s=1600x240:colors=0x1F4E9C", "-frames:v", "1", str(png)])
        if png.exists():
            olcum["dalga"] = str(png)

    return {"hatalar": hatalar, "uyarilar": uyarilar, "olcum": olcum, "gecti": not hatalar}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--lufs", type=float, default=-14.0, help="hedef ses yüksekliği (varsayılan -14)")
    ap.add_argument("--tepe", type=float, default=-1.0, help="izin verilen en yüksek gerçek tepe, dBTP (varsayılan -1)")
    ap.add_argument("--dalga", action="store_true", help="ses dalgası görselini de yaz")
    a = ap.parse_args()
    araclari_kontrol_et()
    if not Path(a.video).exists():
        hata(f"Dosya yok: {a.video}")
    sonuc = denetle(a.video, a.lufs, a.tepe, a.dalga)
    print(json.dumps(sonuc, ensure_ascii=False, indent=2))
    sys.exit(0 if sonuc["gecti"] else 1)


if __name__ == "__main__":
    main()
