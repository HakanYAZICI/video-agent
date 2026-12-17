#!/usr/bin/env python3
"""Klasördeki marka kitlerini ve her markanın projelerini listeler; aktif markayı değiştirir.

Kullanım:
  python3 scripts/markalar.py                     markalar, aktif marka, proje sayıları ve son durumları
  python3 scripts/markalar.py --aktif <slug>      aktif markayı değiştirir (ayarlar.json)
  python3 scripts/markalar.py --json              Claude için makine çıktısı

Ajanslar için: her müşteri brands/<slug>/ altında bir marka kitidir, projeleri projects/<slug>/ altında durur.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
AYARLAR = KOK / "ayarlar.json"


def ayarlari_oku():
    if AYARLAR.exists():
        return json.loads(AYARLAR.read_text(encoding="utf-8"))
    return {}


def ayarlari_yaz(d):
    AYARLAR.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def proje_durumu(p):
    yol = p / "shots.csv"
    if not yol.exists():
        return "?"
    with open(yol, newline="", encoding="utf-8-sig") as f:
        satirlar = list(csv.DictReader(f))
    if any((p / "edit").glob("*.mp4")):
        return "kurgu var"
    if not satirlar:
        return "plan aşamasında"
    durumlar = {s.get("durum", "") for s in satirlar}
    return ", ".join(sorted(d for d in durumlar if d)) or "taslak"


def markalar():
    sonuc = []
    gizle = bool(ayarlari_oku().get("ornegi_gizle"))
    for d in sorted((KOK / "brands").iterdir()):
        if not d.is_dir() or d.name.startswith("_") or not (d / "marka.json").exists():
            continue
        if gizle and d.name.startswith("ornek-"):
            continue
        try:
            j = json.loads((d / "marka.json").read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            j = {}
        projeler = []
        pk = KOK / "projects" / d.name
        if pk.exists():
            for p in sorted(pk.iterdir()):
                if p.is_dir() and (p / "shots.csv").exists():
                    projeler.append({"ad": p.name, "durum": proje_durumu(p)})
        sonuc.append({"slug": d.name, "ad": j.get("ad", d.name), "site": j.get("site", ""),
                      "ornek": bool(j.get("ornek")), "projeler": projeler})
    genel = KOK / "projects" / "genel"
    if genel.exists():
        sonuc.append({"slug": "genel", "ad": "(markasız projeler)", "site": "", "ornek": False,
                      "projeler": [{"ad": p.name, "durum": proje_durumu(p)} for p in sorted(genel.iterdir())
                                   if p.is_dir() and (p / "shots.csv").exists()]})
    return sonuc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aktif")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    ayar = ayarlari_oku()
    if a.aktif is not None:
        if a.aktif and not (KOK / "brands" / a.aktif / "marka.json").exists():
            sys.exit(f"Marka bulunamadı: brands/{a.aktif}/")
        ayar["aktif_marka"] = a.aktif
        ayarlari_yaz(ayar)
        print(f"Aktif marka: {a.aktif or '(yok)'}")
        return

    liste = markalar()
    if a.json:
        print(json.dumps({"aktif_marka": ayar.get("aktif_marka", ""), "markalar": liste}, ensure_ascii=False, indent=2))
        return
    aktif = ayar.get("aktif_marka", "")
    if not liste:
        print("Henüz marka yok. \"Yeni marka ekle\" yazarak başlayabilirsin.")
        return
    for m in liste:
        isaret = "*" if m["slug"] == aktif else " "
        ek = " (örnek)" if m["ornek"] else ""
        print(f"{isaret} {m['ad']}{ek}  [brands/{m['slug']}]  {m['site']}")
        for p in m["projeler"]:
            print(f"     - {p['ad']}: {p['durum']}")
    print("\n* aktif marka (yeni projeler bu markayla açılır)")


if __name__ == "__main__":
    main()
