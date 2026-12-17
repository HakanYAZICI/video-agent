#!/usr/bin/env python3
"""Yeni video projesi açar: projects/_sablon'u projects/<marka>/<proje> olarak kopyalar.

Kullanım:
  python3 scripts/yeni_proje.py "Bayram kampanyası" --marka ornek-kumru-kahve [--tarif kampanya]
  python3 scripts/yeni_proje.py "Deneme"            (marka verilmezse ayarlar.json'daki aktif marka, o da yoksa "genel")

--tarif verilirse brief.md'nin sonuna tarifler/<tarif>.md'nin adı yazılır; senarist tarifi oradan okur.
Çıktı: açılan klasörün yolu.
"""

import argparse
import json
import re
import shutil
import sys
import unicodedata
from datetime import date
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent


def sadelestir(s):
    tablo = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
                           "ç": "c", "Ç": "c", "ö": "o", "Ö": "o", "ü": "u", "Ü": "u"})
    s = unicodedata.normalize("NFKD", s.translate(tablo)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def aktif_marka():
    yol = KOK / "ayarlar.json"
    if yol.exists():
        try:
            return json.loads(yol.read_text(encoding="utf-8")).get("aktif_marka") or ""
        except json.JSONDecodeError:
            return ""
    return ""


def main():
    ap = argparse.ArgumentParser(description="Yeni video projesi açar.")
    ap.add_argument("ad", help="proje adı, ör. \"Bayram kampanyası\"")
    ap.add_argument("--marka", help="brands/ altındaki marka klasörünün adı (slug)")
    ap.add_argument("--tarif", help="tarifler/ altındaki tarif adı: tanitim, urun-ozelligi, kampanya, ozel-gun ...")
    a = ap.parse_args()

    ad = sadelestir(a.ad)
    if not ad:
        sys.exit(f"Geçerli bir proje adı üretilemedi: {a.ad}")

    marka = a.marka if a.marka is not None else aktif_marka()
    if marka and not (KOK / "brands" / marka / "marka.json").exists():
        sys.exit(f"Marka kiti bulunamadı: brands/{marka}/ (python3 scripts/markalar.py ile listele)")
    if a.tarif and not (KOK / "tarifler" / f"{a.tarif}.md").exists():
        sys.exit(f"Tarif bulunamadı: tarifler/{a.tarif}.md")

    klasor = marka or "genel"
    hedef = KOK / "projects" / klasor / ad
    if hedef.exists():
        sys.exit(f"Bu adla bir proje zaten var: {hedef}")
    hedef.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(KOK / "projects" / "_sablon", hedef)

    tarih = date.today().isoformat()
    for f in ("brief.md", "story.md", "budget.md", "uretim-listesi.md", "geri-bildirim.md", "KARARLAR.md"):
        yol = hedef / f
        metin = yol.read_text(encoding="utf-8").replace("{{PROJE}}", ad).replace("{{TARIH}}", tarih)
        if f == "brief.md":
            if marka:
                metin = metin.replace("- Marka kiti: (yok | brands/<slug>)", f"- Marka kiti: brands/{marka}")
            if a.tarif:
                metin = metin.replace("- Tarif: (yok | tarifler/<ad>.md)", f"- Tarif: tarifler/{a.tarif}.md")
        yol.write_text(metin, encoding="utf-8")

    print(hedef)


if __name__ == "__main__":
    main()
