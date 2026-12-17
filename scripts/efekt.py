#!/usr/bin/env python3
"""Kodla üretilen ses efektleri: hazır ses dosyası yok, lisans yok, kredi yok.

Kullanım:
  python3 scripts/efekt.py liste                                  # efekt türlerini ve ne işe yaradıklarını yazar
  python3 scripts/efekt.py vus projects/<marka>/<proje>/audio/vus.wav [--tohum 3] [--sure 0.5] [--perde 900]
  python3 scripts/efekt.py kit audio/efekt-kiti [--cesit 3]       # bütün türleri birkaç çeşitle üretir (dinleyip seçmek için)

Montajda efektler genelde elle üretilmez: projenin audio/efektler.csv dosyasına yazılır, montaj.py onları
üretip doğru saniyeye yerleştirir (ayrıntı docs/ses.md).

Aynı tür + aynı tohum her zaman aynı sesi verir. Tekrar eden bir harekette tohumu değiştir ki ses aynı çıkmasın.
Kaynak: Burak'ın sound-design skill'indeki sd_sfx.py'den uyarlandı (2026-12-16).
"""

import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ses_dsp import (SR, biquad, gurultu, karistir, normalize, sessizlik, sinus, tik_temizle,  # noqa: E402
                     uygula, wav_yaz, zarf_adsr, zarf_ustel)


def dokunus(tohum=1, perde=1800, parlaklik=0.6, **_):
    r = random.Random(tohum)
    n = gurultu(0.05, tohum)
    govde = uygula(biquad(n, "bp", perde * (0.9 + 0.2 * r.random()), q=6), zarf_ustel(len(n), 0.008))
    tik = uygula(sinus(perde * 2.2, 0.03), zarf_ustel(int(0.03 * SR), 0.004))
    return normalize(karistir(govde, tik, kazanclar=[1, 0.35 * parlaklik]), 0.8)


def tik(tohum=1, perde=3200, **_):
    n = gurultu(0.02, tohum)
    return normalize(uygula(biquad(n, "hp", perde), zarf_ustel(len(n), 0.003)), 0.7)


def pop(tohum=1, perde=520, **_):
    s = sinus(perde * 1.6, 0.09, bitis_frekansi=perde * 0.7)
    return normalize(uygula(s, zarf_ustel(len(s), 0.025)), 0.8)


def cikartma(tohum=1, perde=700, **_):
    p = pop(tohum, perde)
    sap = uygula(biquad(gurultu(0.06, tohum + 9), "bp", 2400, q=1.2), zarf_ustel(int(0.06 * SR), 0.012))
    return normalize(karistir(p, sap, kazanclar=[1, 0.6]), 0.85)


def vus(tohum=1, sure=0.45, parlaklik=0.6, **_):
    n = gurultu(sure, tohum, "pembe")
    alt, ust = 300 + 400 * parlaklik, 2500 + 4000 * parlaklik
    yari = len(n) // 2
    yukari = biquad(n[:yari], "bp", alt, q=0.9, bitis_f=ust)
    asagi = biquad(n[yari:], "bp", ust, q=0.9, bitis_f=alt * 1.4)
    z = zarf_adsr(len(n), a=sure * 0.45, d=0.02, s=0.9, r=sure * 0.45)
    return normalize(uygula(yukari + asagi, z), 0.75)


def kisa_vus(tohum=1, sure=0.22, **_):
    return vus(tohum, sure, parlaklik=0.9)


def kagit_kayma(tohum=1, sure=0.5, **_):
    r = random.Random(tohum)
    f = biquad(biquad(gurultu(sure, tohum), "hp", 900), "lp", 7000)
    seviye, cikti = 0.8, []
    for i, x in enumerate(f):
        if i % 240 == 0:
            seviye = 0.6 + 0.4 * r.random()
        cikti.append(x * seviye)
    z = zarf_adsr(len(cikti), a=sure * 0.15, d=0.05, s=0.8, r=sure * 0.35)
    return normalize(uygula(cikti, z), 0.6)


def kagit_hisirti(tohum=1, sure=0.6, **_):
    r = random.Random(tohum)
    cikti = sessizlik(sure)
    for _ in range(int(sure * 22)):
        bas = int(r.random() * max(1, len(cikti) - 2400))
        b = uygula(biquad(gurultu(0.04, r.randint(1, 9999)), "bp", r.uniform(1800, 6000), q=2),
                   zarf_ustel(int(0.04 * SR), 0.006))
        g = r.uniform(0.2, 1)
        for i, x in enumerate(b):
            if bas + i < len(cikti):
                cikti[bas + i] += x * g
    return normalize(cikti, 0.55)


def zil(tohum=1, perde=1318.5, sure=1.2, **_):
    kismi = [(1, 1, 0.5), (2.0, 0.5, 0.35), (2.76, 0.35, 0.22), (5.4, 0.15, 0.1)]
    s = karistir(*[uygula(sinus(perde * m, sure), zarf_ustel(int(sure * SR), t)) for m, _, t in kismi],
                 kazanclar=[a for _, a, _ in kismi])
    return normalize(tik_temizle(s, cikis=0.05), 0.7)


def cift_zil(tohum=1, perde=1046.5, **_):
    a = tik_temizle(zil(tohum, perde, 0.9), cikis=0.03)
    b = tik_temizle(zil(tohum, perde * 1.5, 1.1), cikis=0.03)
    cikti = sessizlik(1.25)
    for i, x in enumerate(a):
        cikti[i] += x
    o = int(0.11 * SR)
    for i, x in enumerate(b):
        if o + i < len(cikti):
            cikti[o + i] += x * 0.8
    return normalize(tik_temizle(cikti, cikis=0.04), 0.7)


def yukselen(tohum=1, sure=1.2, **_):
    n = biquad(gurultu(sure, tohum, "pembe"), "bp", 400, q=1.2, bitis_f=6000)
    t = sinus(220, sure, bitis_frekansi=880)
    z = [(i / len(n)) ** 2 for i in range(len(n))]
    return normalize(uygula(karistir(n, t, kazanclar=[1, 0.25]), z), 0.7)


def darbe(tohum=1, **_):
    gum_ = uygula(sinus(110, 0.6, bitis_frekansi=42), zarf_ustel(int(0.6 * SR), 0.12))
    catirti = uygula(biquad(gurultu(0.25, tohum), "lp", 3000), zarf_ustel(int(0.25 * SR), 0.03))
    return normalize(karistir(gum_, catirti, kazanclar=[1, 0.5]), 0.9)


def gum(tohum=1, **_):
    return normalize(uygula(sinus(90, 0.25, bitis_frekansi=50), zarf_ustel(int(0.25 * SR), 0.06)), 0.9)


def klavye(tohum=1, **_):
    r = random.Random(tohum)
    k = uygula(biquad(gurultu(0.025, tohum), "bp", r.uniform(2500, 3800), q=4), zarf_ustel(int(0.025 * SR), 0.004))
    return normalize(k, 0.5)


def saat_tik(tohum=1, **_):
    return tik(tohum, 5200)


def bip(tohum=1, sure=0.5, perde=1000, **_):
    s = sinus(perde, sure)
    return normalize(uygula(s, zarf_adsr(len(s), a=0.004, d=0.0, s=1, r=0.006)), 0.5)


# tür adı → (fonksiyon, ne zaman kullanılır)
TURLER = {
    "dokunus": (dokunus, "ekrana dokunma, düğmeye basma, küçük bir öğenin yerine oturması"),
    "tik": (tik, "kısa ve kuru tık: imleç, seçim, sayaç"),
    "pop": (pop, "ikon, rozet ya da balon belirmesi"),
    "cikartma": (cikartma, "etiket, çıkartma, rozetin yapışması"),
    "vus": (vus, "geçiş, kart ya da yazının hızla kayarak girmesi (kesmeden 0.25 sn önce başlat)"),
    "kisa-vus": (kisa_vus, "küçük ve hızlı kayma: tek kelime, ok, alt bant"),
    "kagit-kayma": (kagit_kayma, "kağıt dokulu geçiş, kartın sürtünerek kayması"),
    "kagit-hisirti": (kagit_hisirti, "kağıt, ambalaj, sayfa çevirme hissi"),
    "zil": (zil, "bildirim, doğru cevap, fiyatın ortaya çıkması"),
    "cift-zil": (cift_zil, "tamamlandı, başarı, kapanış kartı"),
    "yukselen": (yukselen, "büyük ana doğru gerilim (açılıştan ya da logodan önce)"),
    "darbe": (darbe, "güçlü vurgu: büyük başlık, logo, rakamın çakılması"),
    "gum": (gum, "yumuşak ve tok vurgu: kartın oturması, kesme"),
    "klavye": (klavye, "yazı yazılıyor efekti (her harf için tohumu değiştir)"),
    "saat-tik": (saat_tik, "geri sayım, saat, zaman geçiyor"),
    "bip": (bip, "sansür ya da uyarı sesi"),
}
# İngilizce adlar da kabul edilir (Burak'ın skill'iyle uyum için)
TAKMA_ADLAR = {
    "tap": "dokunus", "click": "tik", "sticker": "cikartma", "whoosh": "vus", "swish": "kisa-vus",
    "paper-slide": "kagit-kayma", "paper-rustle": "kagit-hisirti", "ding": "zil", "chime": "cift-zil",
    "riser": "yukselen", "impact": "darbe", "thump": "gum", "type": "klavye", "tick": "saat-tik", "bleep": "bip",
}


def tur_adi(ad):
    ad = (ad or "").strip().lower().replace("_", "-")
    ad = TAKMA_ADLAR.get(ad, ad)
    return ad if ad in TURLER else None


def efekt_uret(tur, tohum=1, sure=None, perde=None, parlaklik=None):
    """Efekt sinyalini (float listesi, 48 kHz mono) döndürür. Bilinmeyen türde ValueError."""
    ad = tur_adi(tur)
    if ad is None:
        raise ValueError(f"bilinmeyen efekt türü: {tur} (liste: {', '.join(TURLER)})")
    kw = {k: v for k, v in dict(tohum=tohum, sure=sure, perde=perde, parlaklik=parlaklik).items() if v is not None}
    return tik_temizle(TURLER[ad][0](**kw))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tur", help="efekt türü, 'liste' ya da 'kit'")
    ap.add_argument("cikti", nargs="?", help="çıktı .wav dosyası (kit için klasör)")
    ap.add_argument("--tohum", type=int, default=1)
    ap.add_argument("--sure", type=float)
    ap.add_argument("--perde", type=float, help="ana frekans (Hz)")
    ap.add_argument("--parlaklik", type=float, help="0..1")
    ap.add_argument("--cesit", type=int, default=3, help="kit modunda her türden kaç çeşit")
    a = ap.parse_args()

    if a.tur == "liste":
        for ad, (_, ne) in TURLER.items():
            print(f"{ad:14} {ne}")
        return
    if not a.cikti:
        sys.exit("Çıktı dosyası (ya da kit için klasör) gerekli.")
    if a.tur == "kit":
        klasor = Path(a.cikti)
        for ad in TURLER:
            for c in range(1, a.cesit + 1):
                wav_yaz(klasor / f"{ad}-{c:02d}.wav", efekt_uret(ad, tohum=c * 101))
        print(f"{len(TURLER) * a.cesit} efekt: {klasor}")
        return
    try:
        sinyal = efekt_uret(a.tur, a.tohum, a.sure, a.perde, a.parlaklik)
    except ValueError as e:
        sys.exit(str(e))
    print(wav_yaz(a.cikti, sinyal))


if __name__ == "__main__":
    main()
