#!/usr/bin/env python3
"""Yeni marka kiti açar: brands/_sablon'u brands/<slug> olarak kopyalar.

Kullanım:
  python3 scripts/yeni_marka.py "Kumru Kahve" --site https://ornek.com/   siteden renk, yazı tipi, logo ve ekran görüntüsü çeker
  python3 scripts/yeni_marka.py "Kumru Kahve"                             site yoksa: boş kit, Claude sorularla doldurur

Sonra Claude marka.json ve marka.md'yi doldurur (brands/README.md). Site çekimi Node + playwright-core ister.
Çıktı: son satırda açılan klasörün yolu.
"""

import argparse
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yeni_proje import sadelestir  # noqa: E402

KOK = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description="Yeni marka kiti açar.")
    ap.add_argument("ad", help="markanın görünen adı, ör. \"Kumru Kahve\"")
    ap.add_argument("--site", default="", help="markanın web sitesi (isteğe bağlı)")
    ap.add_argument("--slug", help="klasör adı (verilmezse addan üretilir)")
    a = ap.parse_args()

    slug = a.slug or sadelestir(a.ad)
    if not slug or not all(c.isalnum() or c == "-" for c in slug) or slug.startswith("_"):
        sys.exit(f"Geçersiz klasör adı: {slug} (küçük harf, rakam ve tire)")
    hedef = KOK / "brands" / slug
    if hedef.exists():
        sys.exit(f"Bu marka zaten var: {hedef}")

    shutil.copytree(KOK / "brands" / "_sablon", hedef)
    tarih = date.today().isoformat()
    for f in ("marka.md", "marka.json"):
        yol = hedef / f
        metin = (yol.read_text(encoding="utf-8").replace("{{AD}}", a.ad).replace("{{SLUG}}", slug)
                 .replace("{{SITE}}", a.site or "(site yok)").replace("{{TARIH}}", tarih))
        yol.write_text(metin, encoding="utf-8")

    if a.site:
        try:
            r = subprocess.run(["node", str(KOK / "scripts" / "marka_cek.cjs"), a.site, slug], cwd=str(KOK))
            if r.returncode != 0:
                print("Siteden çekilemedi. Logo dosyası ve renkler elle eklenebilir (brands/README.md).", file=sys.stderr)
        except FileNotFoundError:
            print("Node bulunamadı, siteden çekim atlandı. python3 scripts/arac_kontrol.py ile kontrol et.",
                  file=sys.stderr)
    print(hedef)


if __name__ == "__main__":
    main()
