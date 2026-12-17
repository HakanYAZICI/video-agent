#!/usr/bin/env python3
"""Kodla yapılmış video prompt kütüphanesinde (awesome-opus5-5-videos, 703 kayıt) arama yapar.

Kod hattında bir sahne, başlık kartı ya da açıklayıcı animasyon tasarlarken yapı ve fikir örneği bulmak için.

Örnekler:
  python3 scripts/ilham.py kahve tarif
  python3 scripts/ilham.py "kinetic type" --kategori motion --adet 5
  python3 scripts/ilham.py harita --teknik svg
  python3 scripts/ilham.py --tam ror-fly-880547     # bir kaydın tam promptu
  python3 scripts/ilham.py --ozet                   # kategori ve teknik dağılımı

Kategoriler: motion, explainer, 3d, interactive
Teknikler: canvas, svg, threejs, shader, gsap, css, audio, playable, particles, pixel, webgl, physics
"""

import argparse
import collections
import json
import sys
import textwrap
from pathlib import Path

VERI = Path(__file__).resolve().parent.parent / "vendor" / "awesome-opus5-5-videos" / "videos.json"
TR = str.maketrans({"İ": "i", "I": "ı"})


def kucuk(s):
    return (s or "").translate(TR).lower()


def yukle():
    if not VERI.exists():
        sys.exit(f"Veri bulunamadı: {VERI}")
    return json.loads(VERI.read_text(encoding="utf-8"))


def satir(k, uzunluk):
    etiketler = ",".join(k.get("tech_tags", []))
    kismi = " (prompt kısmi)" if k.get("prompt_partial") else ""
    ornek = " · örnek video var" if k.get("has_remake") else ""
    ozet = textwrap.shorten((k.get("prompt") or "").replace("\n", " "), uzunluk, placeholder=" …")
    return (f"- {k['slug']} [{k['category']}; {etiketler}]{kismi}{ornek}\n"
            f"  yaratıcı: {k['author']} · {k['post_url']}\n"
            f"  {ozet}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kelimeler", nargs="*", help="aranacak kelimeler (herhangi biri eşleşirse sayılır)")
    ap.add_argument("--kategori", choices=["motion", "explainer", "3d", "interactive"])
    ap.add_argument("--teknik", help="teknik etiketi, ör. threejs, svg, canvas")
    ap.add_argument("--adet", type=int, default=8)
    ap.add_argument("--uzunluk", type=int, default=260, help="özet karakter sayısı")
    ap.add_argument("--ornekli", action="store_true", help="sadece örnek (remake) videosu olanlar")
    ap.add_argument("--tam", metavar="SLUG", help="bir kaydın tam promptunu yazdır")
    ap.add_argument("--ozet", action="store_true", help="kategori ve teknik dağılımı")
    a = ap.parse_args()

    veri = yukle()

    if a.tam:
        k = next((x for x in veri if x["slug"] == a.tam), None)
        if not k:
            sys.exit(f"Bulunamadı: {a.tam}")
        print(f"{k['slug']} · {k['category']} · {', '.join(k.get('tech_tags', []))}")
        print(f"Yaratıcı: {k['author']} ({k['author_url']})\nGönderi: {k['post_url']}")
        if k.get("skillry_url"):
            print(f"Örnek: {k['skillry_url']}")
        if k.get("prompt_partial"):
            print("Not: yaratıcı promptun sadece bir kısmını paylaşmış.")
        print("\n" + (k.get("prompt") or ""))
        return

    if a.ozet:
        print("Toplam:", len(veri))
        print("Kategori:", dict(collections.Counter(k["category"] for k in veri).most_common()))
        print("Teknik:", dict(collections.Counter(t for k in veri for t in k.get("tech_tags", [])).most_common()))
        return

    adaylar = veri
    if a.kategori:
        adaylar = [k for k in adaylar if k["category"] == a.kategori]
    if a.teknik:
        adaylar = [k for k in adaylar if a.teknik.lower() in k.get("tech_tags", [])]
    if a.ornekli:
        adaylar = [k for k in adaylar if k.get("has_remake")]

    kelimeler = [kucuk(w) for w in a.kelimeler]
    if kelimeler:
        puanli = []
        for k in adaylar:
            metin = kucuk(k.get("prompt"))
            puan = sum(metin.count(w) for w in kelimeler)
            kapsam = sum(1 for w in kelimeler if w in metin)
            if puan:
                puanli.append((kapsam, puan, not k.get("prompt_partial"), k))
        puanli.sort(key=lambda x: (x[0], x[2], x[1]), reverse=True)
        adaylar = [x[3] for x in puanli]
    else:
        adaylar = sorted(adaylar, key=lambda k: (k.get("has_remake", False), not k.get("prompt_partial")), reverse=True)

    if not adaylar:
        print("Eşleşme yok. Kelimeleri İngilizce de dene (kayıtların çoğu İngilizce).")
        return
    print(f"{len(adaylar)} eşleşme, ilk {min(a.adet, len(adaylar))}:\n")
    for k in adaylar[: a.adet]:
        print(satir(k, a.uzunluk) + "\n")
    print("Tam prompt için: python3 scripts/ilham.py --tam <slug>")


if __name__ == "__main__":
    main()
