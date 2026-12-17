#!/usr/bin/env python3
"""Proje klasörünü doğrular: shots.csv yapısı, süreler, dosyalar, giriş-çıkış değerleri.

Kullanım:
  python3 scripts/kontrol.py projects/ornek-kumru-kahve/tanitim            # genel kontrol + her sahnenin durumuna göre kontrol
  python3 scripts/kontrol.py projects/ornek-kumru-kahve/tanitim --asama kurgu   # her sahnenin seçilmiş çekimi hazır mı

Çıkış kodu: hata varsa 1, yoksa 0. Uyarılar çıkış kodunu etkilemez.
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import (DURUMLAR, GECISLER, SHOTS_KOLONLARI, brief_hedefleri, csv_oku,  # noqa: E402
                   medya_bilgisi, metin_uyarilari, proje_yolu, sayi)

ASAMALAR = ["storyboard", "kareler", "uretim", "kurgu"]


def durum_sirasi(durum):
    return DURUMLAR.index(durum) if durum in DURUMLAR else -1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proje")
    ap.add_argument("--asama", choices=ASAMALAR, help="bu aşamanın şartlarını tüm sahneler için zorunlu tut")
    a = ap.parse_args()

    proje = proje_yolu(a.proje)
    hatalar, uyarilar = [], []

    for dosya in ("brief.md", "story.md", "shots.csv", "log.csv", "budget.md"):
        if not (proje / dosya).exists():
            hatalar.append(f"{dosya} eksik")

    kolonlar, satirlar = csv_oku(proje / "shots.csv")
    eksik = [k for k in SHOTS_KOLONLARI if k not in kolonlar]
    fazla = [k for k in kolonlar if k not in SHOTS_KOLONLARI]
    if eksik:
        hatalar.append(f"shots.csv eksik kolonlar: {', '.join(eksik)}")
    if fazla:
        uyarilar.append(f"shots.csv tanımsız kolonlar (betikler yok sayar): {', '.join(fazla)}")
    if not satirlar:
        (hatalar if a.asama else uyarilar).append("shots.csv'de hiç sahne yok")

    hedef = brief_hedefleri(proje)
    hedef_en_boy = None
    m = re.match(r"(\d+)x(\d+)", hedef["boyut"])
    if m:
        hedef_en_boy = int(m.group(1)) / int(m.group(2))

    gorulen, toplam = set(), 0.0
    sayac = {d: 0 for d in DURUMLAR}
    unlem = 0
    for i, s in enumerate(satirlar, start=2):  # 1. satır başlık
        sid = s.get("shot_id", "")
        yer = f"shots.csv satır {i} ({sid or 'kimliksiz'})"
        if not re.fullmatch(r"S\d{2,3}[a-z]?", sid):
            hatalar.append(f"{yer}: shot_id 'S01' biçiminde olmalı")
        if sid in gorulen:
            hatalar.append(f"{yer}: shot_id tekrar ediyor")
        gorulen.add(sid)

        sure = sayi(s.get("sure_sn"))
        if sure is None or sure <= 0:
            hatalar.append(f"{yer}: sure_sn pozitif sayı olmalı")
        else:
            toplam += sure
        if not s.get("aksiyon"):
            uyarilar.append(f"{yer}: aksiyon boş")
        if s.get("gecis", "") not in GECISLER:
            hatalar.append(f"{yer}: gecis '{s.get('gecis')}' geçersiz (kesme ya da kararma)")

        # Ekrandaki metin: tire, klişe, okuma süresi (en az 0,6 sn + kelime başına 0,25 sn)
        altyazi = s.get("altyazi", "")
        for u in metin_uyarilari(altyazi):
            uyarilar.append(f"{yer}: altyazi: {u}")
        unlem += altyazi.count("!")
        kelime = len(altyazi.replace("|", " ").split())
        if kelime and sure and sure < 0.6 + 0.25 * kelime:
            uyarilar.append(f"{yer}: altyazi {kelime} kelime, okumak için en az {0.6 + 0.25 * kelime:.1f} sn gerekir "
                            f"(sahne {sure} sn)")

        durum = s.get("durum", "")
        if durum not in DURUMLAR:
            hatalar.append(f"{yer}: durum '{durum}' geçersiz ({', '.join(DURUMLAR)})")
        else:
            sayac[durum] += 1
        sira = durum_sirasi(durum)

        # Kareler
        kare_zorunlu = a.asama in ("kareler", "uretim") or sira >= durum_sirasi("kare-hazir")
        for kolon in ("ilk_kare", "son_kare"):
            ad = s.get(kolon, "")
            if ad:
                yol = proje / "frames" / ad
                if not yol.exists():
                    (hatalar if kare_zorunlu else uyarilar).append(f"{yer}: {kolon} dosyası yok: frames/{ad}")
                elif hedef_en_boy:
                    b = medya_bilgisi(yol)
                    if b["yukseklik"] and abs(b["genislik"] / b["yukseklik"] - hedef_en_boy) > 0.02:
                        uyarilar.append(f"{yer}: {kolon} en-boy oranı hedeften farklı "
                                        f"({b['genislik']}x{b['yukseklik']}, hedef {hedef['boyut']})")

        # Model ve prompt: üretimden önce zorunlu, üretimden sonra eksikse sadece kayıt eksiği.
        # Kod sahnelerinde (model = kod) prompt yerine kod/<sahne>_vN.html aranır.
        kod_sahnesi = s.get("model", "").strip().lower() == "kod"
        if a.asama == "uretim" or sira >= durum_sirasi("prompt-hazir"):
            liste = hatalar if (a.asama == "uretim" or durum == "prompt-hazir") else uyarilar
            if not s.get("model"):
                liste.append(f"{yer}: model boş")
            if kod_sahnesi:
                if not list((proje / "kod").glob(f"{sid}_v*.html")):
                    liste.append(f"{yer}: kod/{sid}_vN.html yok")
            elif not list((proje / "prompts").glob(f"{sid}_v*.md")):
                liste.append(f"{yer}: prompts/{sid}_vN.md yok")

        # Seçilen çekim ve giriş-çıkış
        cekim_zorunlu = a.asama == "kurgu" or sira >= durum_sirasi("secildi")
        cekim = s.get("secilen_cekim", "")
        if not cekim:
            if cekim_zorunlu:
                hatalar.append(f"{yer}: secilen_cekim boş")
            continue
        yol = proje / "renders" / cekim
        if not yol.exists():
            (hatalar if cekim_zorunlu else uyarilar).append(f"{yer}: seçilen çekim yok: renders/{cekim}")
            continue
        b = medya_bilgisi(yol)
        giris = sayi(s.get("giris_sn"), 0.0)
        cikis = sayi(s.get("cikis_sn"))
        if cikis is None:
            cikis = min(b["sure"], giris + sure) if sure else b["sure"]
        if giris < 0 or cikis <= giris:
            hatalar.append(f"{yer}: giris_sn ({giris}) < cikis_sn ({cikis}) olmalı")
        if cikis > b["sure"] + 0.05:
            hatalar.append(f"{yer}: cikis_sn ({cikis}) çekim süresini ({b['sure']:.2f} sn) aşıyor")
        if sure and abs((cikis - giris) - sure) > 0.5:
            uyarilar.append(f"{yer}: kurguya girecek süre {cikis - giris:.2f} sn, planlanan {sure} sn")
        if hedef_en_boy and b["yukseklik"] and abs(b["genislik"] / b["yukseklik"] - hedef_en_boy) > 0.02:
            uyarilar.append(f"{yer}: çekim en-boy oranı hedeften farklı ({b['genislik']}x{b['yukseklik']}); "
                            "montaj kırparak dolduracak (--sigdir ile boşluklu sığdırılır)")

    if hedef["sure"] and satirlar and abs(toplam - hedef["sure"]) > 1.0:
        uyarilar.append(f"Toplam süre {toplam:.1f} sn, brief hedefi {hedef['sure']:.0f} sn")
    if unlem > 2:
        uyarilar.append(f"Altyazılarda {unlem} ünlem var; bir videoda en çok 2")

    print(f"Proje: {proje.name}")
    print(f"Sahne: {len(satirlar)} · planlanan toplam: {toplam:.1f} sn"
          + (f" (hedef {hedef['sure']:.0f} sn)" if hedef["sure"] else ""))
    print("Durumlar: " + ", ".join(f"{d}={n}" for d, n in sayac.items() if n))
    for u in uyarilar:
        print(f"UYARI: {u}")
    for h in hatalar:
        print(f"HATA: {h}")
    print("Sonuç: " + ("HATA VAR" if hatalar else "temiz"))
    sys.exit(1 if hatalar else 0)


if __name__ == "__main__":
    main()
