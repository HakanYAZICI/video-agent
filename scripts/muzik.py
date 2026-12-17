#!/usr/bin/env python3
"""Kodla fon müziği: videonun süresine ve kesmelerine kilitli, kredisiz, lisans derdi olmayan müzik.

Hazır ses dosyası (sample) ya da dış servis kullanılmaz; notalar bu dosyada bestelenir, sesler ses_dsp.py ile
sentezlenir (Python standart kütüphanesi). Sonuç 48 kHz mono WAV'dır; montaj.py onu müzik gibi karıştırır.

Kullanım:
  python3 scripts/muzik.py liste
  python3 scripts/muzik.py sicak audio/kod_muzik.wav --sure 15
  python3 scripts/muzik.py kampanya audio/kod_muzik.wav --sure 12 --vuruslar 4,8.5 --tohum 3
  python3 scripts/montaj.py projects/<marka>/<proje> --kod-muzik sicak      (montaj kendisi üretir)

Nasıl çalışır:
  - Ölçüler videonun sonundan geriye sayılır: son akor tam bitişe oturur, ilk ölçü gerekirse 0'dan önce başlar.
  - --vuruslar (saniye) sahne kesmeleridir: en yakın sekizlik vuruşa oturtulur, orada hafif bir zil/vurgu çalar.
  - Son ölçüde markanın "ses logosu" (3 notalık motif) çalar; --logosuz ile kapatılır. Anma tarzında hiç yoktur.
  - Aynı tarz + aynı tohum her zaman aynı müziği verir; tohumu değiştirmek ritim ve melodi ayrıntısını değiştirir.

Kaynak: yöntem Burak'ın sound-design skill'indeki sd_music.py'den uyarlandı (ölçüyü sondan sayma, kesmeye vuruş,
ses logosu). Kod bu projede yeniden yazıldı; MIDI ve SoundFont kullanılmaz.
"""

import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ses_dsp import SR, biquad, gurultu, wav_yaz  # noqa: E402

TAU = 2 * math.pi
NOTA = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7,
        "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
DIZI = {"majör": [0, 2, 4, 5, 7, 9, 11], "minör": [0, 2, 3, 5, 7, 8, 10], "dorian": [0, 2, 3, 5, 7, 9, 10]}
ROMA = {"I": 0, "II": 1, "III": 2, "IV": 3, "V": 4, "VI": 5, "VII": 6}

# Tarzlar. roller: desen (pad, akor, arp, bas, davul), oktav, seviye (0-1), bolumler (giris, govde, yukselis)
TARZLAR = {
    "sicak": {
        "ad": "Sıcak", "ne_zaman": "kafe, pastane, yerel işletme, aile, tanıtım; samimi ve yumuşak",
        "bpm": 96, "ton": "F", "dizi": "majör", "akorlar": ["I", "vi", "IV", "V"],
        "roller": {
            "akor": {"desen": "akor", "tini": "piyano", "oktav": 4, "seviye": 0.55, "vuruslar": [0, 1.5, 2.5]},
            "arp": {"desen": "arp", "tini": "gitar", "oktav": 5, "seviye": 0.42, "adim": 0.5, "bolumler": ["govde", "yukselis"]},
            "bas": {"desen": "bas", "tini": "bas", "oktav": 2, "seviye": 0.7},
            "davul": {"desen": "davul", "kit": "yumusak", "seviye": 0.55, "bolumler": ["govde", "yukselis"]},
        },
    },
    "enerjik": {
        "ad": "Enerjik", "ne_zaman": "ürün tanıtımı, hızlı kesmeler, Reels kancası; parlak ve hareketli",
        "bpm": 118, "ton": "A", "dizi": "majör", "akorlar": ["I", "V", "vi", "IV"],
        "roller": {
            "akor": {"desen": "akor", "tini": "piyano", "oktav": 4, "seviye": 0.5, "vuruslar": [0.5, 1.5, 2.5, 3.5]},
            "arp": {"desen": "arp", "tini": "gitar", "oktav": 5, "seviye": 0.38, "adim": 0.25, "bolumler": ["yukselis"]},
            "bas": {"desen": "bas", "tini": "bas", "oktav": 2, "seviye": 0.75, "sekizlik": True},
            "davul": {"desen": "davul", "kit": "tam", "seviye": 0.7},
        },
    },
    "kurumsal": {
        "ad": "Kurumsal", "ne_zaman": "yazılım, hizmet, B2B, anlatımlı tanıtım; temiz, güven veren",
        "bpm": 108, "ton": "C", "dizi": "majör", "akorlar": ["IV", "I", "V", "vi"],
        "roller": {
            "pad": {"desen": "pad", "tini": "pad", "oktav": 3, "seviye": 0.45},
            "arp": {"desen": "arp", "tini": "gitar", "oktav": 5, "seviye": 0.4, "adim": 0.5},
            "bas": {"desen": "bas", "tini": "bas", "oktav": 2, "seviye": 0.6, "bolumler": ["govde", "yukselis"]},
            "davul": {"desen": "davul", "kit": "hafif", "seviye": 0.5, "bolumler": ["govde", "yukselis"]},
        },
    },
    "sakin": {
        "ad": "Sakin", "ne_zaman": "sağlık, güzellik, butik, seslendirme altı; yumuşak ve geniş",
        "bpm": 76, "ton": "D", "dizi": "majör", "akorlar": ["I", "IV", "vi", "V"],
        "roller": {
            "pad": {"desen": "pad", "tini": "pad", "oktav": 3, "seviye": 0.55},
            "arp": {"desen": "arp", "tini": "can", "oktav": 5, "seviye": 0.3, "adim": 1.0, "bosluk": 0.3},
            "bas": {"desen": "bas", "tini": "bas", "oktav": 2, "seviye": 0.45, "uzun": True},
        },
    },
    "kampanya": {
        "ad": "Kampanya", "ne_zaman": "indirim, Efsane Cuma, son gün; vurucu, dört dörtlük",
        "bpm": 124, "ton": "E", "dizi": "minör", "akorlar": ["i", "VI", "III", "VII"],
        "roller": {
            "akor": {"desen": "akor", "tini": "piyano", "oktav": 4, "seviye": 0.45, "vuruslar": [0.5, 1.5, 2.5, 3.5]},
            "bas": {"desen": "bas", "tini": "bas", "oktav": 2, "seviye": 0.8, "sekizlik": True},
            "arp": {"desen": "arp", "tini": "gitar", "oktav": 5, "seviye": 0.32, "adim": 0.25, "bolumler": ["yukselis"]},
            "davul": {"desen": "davul", "kit": "dort", "seviye": 0.75},
        },
    },
    "anma": {
        "ad": "Anma", "ne_zaman": "10 Kasım, 18 Mart, 15 Temmuz; ağır, sade, davulsuz, ses logosu yok",
        "bpm": 58, "ton": "D", "dizi": "minör", "akorlar": ["i", "VI", "III", "VII"], "logo": False, "vurus": False,
        "roller": {
            "pad": {"desen": "pad", "tini": "pad", "oktav": 3, "seviye": 0.6},
            "bas": {"desen": "bas", "tini": "bas", "oktav": 2, "seviye": 0.4, "uzun": True},
            "arp": {"desen": "arp", "tini": "piyano", "oktav": 4, "seviye": 0.28, "adim": 2.0, "bosluk": 0.25},
        },
    },
}
TAKMA = {"warm": "sicak", "bright": "enerjik", "corporate": "kurumsal", "calm": "sakin", "sale": "kampanya",
         "memorial": "anma", "sıcak": "sicak", "sakın": "sakin"}


def tarz_adi(ad):
    ad = (ad or "").strip().lower()
    ad = TAKMA.get(ad, ad)
    return ad if ad in TARZLAR else None


# ---------------- armoni ----------------

def akor(ton, dizi, roma, oktav=4, yedili=False):
    derece = ROMA[roma.strip("0123456789").upper()]
    d = DIZI[dizi]
    sira = [derece, derece + 2, derece + 4] + ([derece + 6] if yedili else [])
    notalar = []
    for i in sira:
        o, k = divmod(i, 7)
        notalar.append(12 * (oktav + 1 + o) + ton + d[k])
    return notalar


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


# ---------------- sesler (her biri float listesi) ----------------

_onbellek = {}


def _ton(f, n, kismi):
    """Toplamalı sentez: kismi = [(çarpan, genlik, sönme_sn)]"""
    cikti = [0.0] * n
    for carpan, genlik, sonme in kismi:
        w = TAU * f * carpan / SR
        if f * carpan > SR / 2.2:
            continue
        k = -1.0 / (sonme * SR) if sonme else 0.0
        for i in range(n):
            cikti[i] += genlik * math.sin(w * i) * (math.exp(k * i) if k else 1.0)
    return cikti


def _kenar(s, giris_sn=0.004, cikis_sn=0.03):
    a, b = max(1, int(giris_sn * SR)), max(1, int(cikis_sn * SR))
    for i in range(min(a, len(s))):
        s[i] *= i / a
    for i in range(min(b, len(s))):
        s[-1 - i] *= i / b
    return s


def ses(tini, midi, sure_sn, tohum=0):
    anahtar = (tini, midi, round(sure_sn, 3), tohum)
    if anahtar in _onbellek:
        return _onbellek[anahtar]
    f = hz(midi)
    if tini == "piyano":
        n = int(min(sure_sn + 0.6, 2.5) * SR)
        s = _ton(f, n, [(1, 1.0, 0.9), (2, 0.38, 0.45), (3, 0.14, 0.25), (4.02, 0.06, 0.12)])
        s = _kenar(s, 0.002, 0.08)
    elif tini == "gitar":  # Karplus-Strong telli çalgı
        r = random.Random(midi * 31 + tohum)
        p = max(2, int(SR / f))
        tampon = [r.uniform(-1, 1) for _ in range(p)]
        n = int(min(sure_sn + 0.5, 1.8) * SR)
        s = [0.0] * n
        onceki = 0.0
        sonum = 0.996
        for i in range(n):
            j = i % p
            x = tampon[j]
            s[i] = x
            tampon[j] = sonum * 0.5 * (x + onceki)
            onceki = x
        s = _kenar(s, 0.001, 0.06)
    elif tini == "bas":
        n = int((sure_sn + 0.08) * SR)
        s = _ton(f, n, [(1, 1.0, 0), (2, 0.28, 0), (3, 0.08, 0)])
        s = [math.tanh(1.6 * x) / math.tanh(1.6) for x in s]
        a, d = int(0.006 * SR), int(0.12 * SR)
        for i in range(n):
            s[i] *= (i / a) if i < a else (0.75 + 0.25 * math.exp(-(i - a) / max(1, d)))
        s = _kenar(s, 0.001, 0.06)
    elif tini == "pad":
        n = int((sure_sn + 0.8) * SR)
        s = _ton(f, n, [(1, 0.6, 0), (1.004, 0.4, 0), (0.996, 0.4, 0), (2, 0.16, 0), (3.003, 0.06, 0)])
        a, rr = int(0.45 * SR), int(0.8 * SR)
        for i in range(n):
            g = min(1.0, i / a) * min(1.0, (n - i) / rr)
            s[i] *= g * (0.9 + 0.1 * math.sin(TAU * 0.25 * i / SR))
    elif tini == "can":
        n = int(min(sure_sn + 1.2, 3.0) * SR)
        s = _ton(f, n, [(1, 1.0, 1.2), (2.0, 0.45, 0.6), (2.76, 0.25, 0.35), (5.4, 0.1, 0.15)])
        s = _kenar(s, 0.002, 0.1)
    else:
        raise ValueError(tini)
    _onbellek[anahtar] = s
    return s


def davul(tur, tohum=0):
    anahtar = ("davul", tur, tohum)
    if anahtar in _onbellek:
        return _onbellek[anahtar]
    if tur == "kick":
        n = int(0.32 * SR)
        s, faz = [0.0] * n, 0.0
        for i in range(n):
            f = 45 + 85 * math.exp(-i / (0.035 * SR))
            faz += TAU * f / SR
            s[i] = math.sin(faz) * math.exp(-i / (0.11 * SR))
    elif tur == "snare":
        n = int(0.22 * SR)
        g = biquad(gurultu(0.22, 7 + tohum), "bp", 1900, q=0.8)
        s = [0.55 * g[i] * math.exp(-i / (0.05 * SR)) + 0.45 * math.sin(TAU * 185 * i / SR) * math.exp(-i / (0.03 * SR))
             for i in range(n)]
    elif tur == "clap":
        n = int(0.25 * SR)
        g = biquad(gurultu(0.25, 11 + tohum), "bp", 1300, q=1.2)
        s = [0.0] * n
        for gec in (0, 0.011, 0.022):
            o = int(gec * SR)
            for i in range(n - o):
                s[o + i] += g[i] * math.exp(-i / (0.03 * SR if gec < 0.02 else 0.07 * SR)) * 0.5
    elif tur == "hat":
        n = int(0.06 * SR)
        g = biquad(gurultu(0.06, 3 + tohum), "hp", 7500)
        s = [g[i] * math.exp(-i / (0.012 * SR)) for i in range(n)]
    elif tur == "rim":
        n = int(0.05 * SR)
        g = biquad(gurultu(0.05, 5 + tohum), "bp", 2400, q=5)
        s = [g[i] * math.exp(-i / (0.008 * SR)) + 0.4 * math.sin(TAU * 820 * i / SR) * math.exp(-i / (0.01 * SR))
             for i in range(n)]
    elif tur == "zil":
        n = int(0.9 * SR)
        g = biquad(biquad(gurultu(0.9, 13 + tohum, "pembe"), "hp", 3000), "lp", 9000)
        s = [g[i] * math.exp(-i / (0.22 * SR)) for i in range(n)]
    else:
        raise ValueError(tur)
    m = max(abs(x) for x in s) or 1.0
    s = [x / m for x in s]
    _onbellek[anahtar] = s
    return s


KITLER = {
    # her sekizlik (0-7) için çalınacaklar: (vuruş, ses, seviye)
    "yumusak": lambda sek, yuk: [("kick", 0.8)] * (sek in (0, 5)) + [("rim", 0.35)] * (sek in (2, 6)) + [("hat", 0.18)] * (sek % 2 == 1),
    "hafif": lambda sek, yuk: [("kick", 0.75)] * (sek in (0, 4)) + [("hat", 0.16 + 0.06 * (sek % 2))] + [("rim", 0.25)] * (yuk and sek == 6),
    "tam": lambda sek, yuk: [("kick", 0.9)] * (sek in (0, 3, 4) if yuk else sek in (0, 4)) + [("snare", 0.6)] * (sek in (2, 6)) + [("hat", 0.22 if sek % 2 else 0.12)],
    "dort": lambda sek, yuk: [("kick", 0.95)] * (sek % 2 == 0) + [("clap", 0.55)] * (sek in (2, 6)) + [("hat", 0.28)] * (sek % 2 == 1),
}


# ---------------- beste ----------------

def beste(tarz, sure, vuruslar=(), tohum=1, logo=True, bpm=None):
    """Nota listesi döndürür: [(rol, tini, baslangic_sn, sure_sn, midi, hiz)] ve plan."""
    t = TARZLAR[tarz]
    r = random.Random(tohum * 7919 + len(tarz))
    bpm = bpm or t["bpm"]
    vurus = 60.0 / bpm
    olcu = vurus * 4
    kuyruk = min(2.0, max(1.0, olcu * 0.6))
    olcu_sayisi = max(2, math.ceil((sure - kuyruk) / olcu))
    baslangic = (sure - kuyruk) - olcu_sayisi * olcu  # negatif: müzik 0'dan önce başlar (kırpılır)
    ton, dizi, akorlar = NOTA[t["ton"]], t["dizi"], t["akorlar"]
    # tohum akor sırasını döndürür: aynı tarzda farklı müzikler
    kay = r.randrange(len(akorlar)) if tohum > 1 else 0
    akorlar = akorlar[kay:] + akorlar[:kay]

    def bolum(b):
        if b == 0 and olcu_sayisi > 3:
            return "giris"
        return "yukselis" if b / max(1, olcu_sayisi - 1) > 0.62 else "govde"

    notalar = []
    zaman = lambda b, v: baslangic + b * olcu + v * vurus  # noqa: E731
    for b in range(olcu_sayisi):
        rm = akorlar[b % len(akorlar)]
        bl = bolum(b)
        for rol, c in t["roller"].items():
            if bl not in c.get("bolumler", ["giris", "govde", "yukselis"]):
                continue
            hiz = c["seviye"] * (1.12 if bl == "yukselis" else 1.0)
            d = c["desen"]
            if d == "pad":
                for m in akor(ton, dizi, rm, c["oktav"], yedili=True):
                    notalar.append((rol, c["tini"], zaman(b, 0), olcu, m, hiz * 0.55))
            elif d == "akor":
                for v in c.get("vuruslar", [0, 1.5, 2.5]):
                    for m in akor(ton, dizi, rm, c["oktav"]):
                        notalar.append((rol, c["tini"], zaman(b, v), vurus * 0.45, m, hiz * r.uniform(0.82, 1.0) * 0.6))
            elif d == "arp":
                adim, havuz = c.get("adim", 0.5), akor(ton, dizi, rm, c["oktav"], yedili=True)
                sira = [0, 1, 2, 3, 2, 1] if r.random() < 0.5 else [0, 2, 1, 3]
                v, i = 0.0, 0
                while v < 4 - 1e-6:
                    if r.random() > c.get("bosluk", 0.12):
                        notalar.append((rol, c["tini"], zaman(b, v), adim * vurus * 0.95, havuz[sira[i % len(sira)]],
                                        hiz * r.uniform(0.7, 1.0)))
                    v += adim
                    i += 1
            elif d == "bas":
                kok = akor(ton, dizi, rm, c["oktav"])[0]
                if c.get("uzun"):
                    desen = [(0, 4, kok)]
                elif c.get("sekizlik"):
                    desen = [(v * 0.5, 0.45, kok + (12 if (v == 7 and bl == "yukselis") else 0)) for v in range(8)]
                else:
                    desen = [(0, 1.4, kok), (1.5, 0.45, kok), (2, 1.4, kok + 7), (3.5, 0.45, kok + (12 if bl == "yukselis" else 0))]
                for v, s, m in desen:
                    notalar.append((rol, c["tini"], zaman(b, v), s * vurus, m, hiz))
            elif d == "davul":
                kit = KITLER[c["kit"]]
                son_olcu = b == olcu_sayisi - 1
                for sek in range(8):
                    for parca, sv in kit(sek, bl == "yukselis"):
                        if son_olcu and sek >= 6 and parca != "kick":
                            continue
                        notalar.append((rol, parca, zaman(b, sek * 0.5), 0.0, 0, hiz * sv * r.uniform(0.85, 1.0)))
    # kesme vuruşları: en yakın sekizliğe oturt, zil + kick
    oturan = []
    if t.get("vurus", True):
        for v in vuruslar:
            if 0.4 < v < sure - kuyruk - 0.2:
                sekiz = round((v - baslangic) / (vurus / 2))
                vt = baslangic + sekiz * vurus / 2
                oturan.append(round(vt, 3))
                notalar.append(("vurgu", "zil", vt, 0.0, 0, 0.14))
                if "davul" in t["roller"]:
                    notalar.append(("vurgu", "kick", vt, 0.0, 0, 0.5))
    # son akor (kuyruk) ve ses logosu
    son = baslangic + olcu_sayisi * olcu
    ilk = akorlar[0] if t["dizi"] == "majör" else t["akorlar"][0]
    for rol, c in t["roller"].items():
        if c["desen"] in ("pad", "akor", "arp"):
            tini = "pad" if c["desen"] == "pad" else ("piyano" if c["tini"] != "can" else "can")
            for m in akor(ton, dizi, ilk, c["oktav"] if c["desen"] != "arp" else 4):
                notalar.append((rol, tini, son, kuyruk + 0.6, m, c["seviye"] * 0.5))
        if c["desen"] == "bas":
            notalar.append((rol, "bas", son, kuyruk, akor(ton, dizi, ilk, 2)[0], c["seviye"] * 0.8))
    if "davul" in t["roller"]:
        notalar.append(("vurgu", "zil", son, 0.0, 0, 0.14))
        notalar.append(("vurgu", "kick", son, 0.0, 0, 0.7))
    if logo and t.get("logo", True):
        motif = [7, 4, 12] if dizi == "majör" else [7, 3, 12]
        for i, yari in enumerate(motif):
            notalar.append(("logo", "can", son - 1.5 * vurus + i * 0.5 * vurus, 0.6 if i == 2 else 0.25, 72 + ton + yari, 0.42))
    # müzik ilk çeyrek saniyede duyulsun: kanca saniyesinde sessiz fon olmaz
    if not any(0 <= n_[2] < 0.25 for n_ in notalar):
        rol, c = next(((k, v) for k, v in t["roller"].items() if v["desen"] in ("akor", "pad", "arp")), (None, None))
        if rol:
            tini = "pad" if c["desen"] == "pad" else ("piyano" if c["tini"] != "can" else "can")
            for m in akor(ton, dizi, akorlar[0], c["oktav"] if c["desen"] != "arp" else 4):
                notalar.append((rol, tini, 0.0, vurus * (2 if tini == "pad" else 0.9), m, c["seviye"] * 0.55))
    plan = {"tarz": tarz, "bpm": bpm, "olcu": olcu_sayisi, "baslangic": round(baslangic, 3), "son_akor": round(son, 3),
            "vuruslar": oturan, "tohum": tohum, "logo": bool(logo and t.get("logo", True))}
    return notalar, plan


ROL_KAZANC = {"pad": 0.30, "akor": 0.32, "arp": 0.30, "bas": 0.42, "davul": 0.5, "vurgu": 0.45, "logo": 0.5}


def seslendir(notalar, sure, tohum=1):
    n = int(sure * SR)
    kuru, yanki = [0.0] * n, [0.0] * n
    for rol, tini, bas, uzun, midi, hiz in notalar:
        if tini in ("kick", "snare", "clap", "hat", "rim", "zil"):
            s = davul(tini, tohum % 3)
        else:
            s = ses(tini, midi, uzun, tohum % 3)
        g = hiz * ROL_KAZANC.get(rol, 0.4)
        o = int(round(bas * SR))
        bas_i = max(0, -o)
        son_i = min(len(s), n - o)
        if son_i <= bas_i:
            continue
        hedef = kuru
        kat = 0.35 if rol in ("pad", "akor", "arp", "logo") or tini in ("snare", "clap", "zil") else 0.0
        a, b = o + bas_i, o + son_i
        kuru[a:b] = [x + y * g for x, y in zip(kuru[a:b], s[bas_i:son_i])]
        if kat:
            yanki[a:b] = [x + y * g * kat for x, y in zip(yanki[a:b], s[bas_i:son_i])]
    # küçük oda yankısı (Schroeder: 3 tarak + 1 tüm geçiren), sadece yankı kanalında
    if any(yanki):
        islenmis = [0.0] * n
        for gecikme_ms, geri in ((29.7, 0.74), (37.1, 0.71), (41.1, 0.69)):
            d = int(gecikme_ms * SR / 1000)
            tampon = yanki[:]
            for i in range(d, n):
                tampon[i] += geri * tampon[i - d]
            islenmis = [x + y for x, y in zip(islenmis, tampon)]
        d, g = int(5.0 * SR / 1000), 0.6
        cikti = [0.0] * n
        for i in range(n):
            gx = islenmis[i - d] if i >= d else 0.0
            gy = cikti[i - d] if i >= d else 0.0
            cikti[i] = -g * islenmis[i] + gx + g * gy
        islenmis = biquad(cikti, "lp", 5000)
        kuru = [x + 0.16 * y for x, y in zip(kuru, islenmis)]
    # yumuşak sınırlayıcı + giriş/çıkış
    tepe = max((abs(x) for x in kuru), default=0.0) or 1.0
    olcek = 0.85 / tepe
    kuru = [math.tanh(1.2 * x * olcek) / math.tanh(1.2) for x in kuru]
    gir, cik = int(0.02 * SR), int(0.35 * SR)
    for i in range(min(gir, n)):
        kuru[i] *= i / gir
    for i in range(min(cik, n)):
        kuru[n - 1 - i] *= i / cik
    return kuru


def muzik_uret(tarz, sure, vuruslar=(), tohum=1, logo=True, bpm=None):
    ad = tarz_adi(tarz)
    if ad is None:
        raise ValueError(f"bilinmeyen müzik tarzı: {tarz} (liste: {', '.join(TARZLAR)})")
    if sure < 2:
        raise ValueError("süre en az 2 saniye olmalı")
    notalar, plan = beste(ad, float(sure), vuruslar, tohum, logo, bpm)
    return seslendir(notalar, float(sure), tohum), plan


def main():
    ap = argparse.ArgumentParser(description="Kodla fon müziği üretir (kredisiz, dış dosyasız).")
    ap.add_argument("tarz", help="müzik tarzı ya da 'liste'")
    ap.add_argument("cikis", nargs="?", help="çıkış WAV dosyası")
    ap.add_argument("--sure", type=float, default=15.0, help="saniye (videonun tam süresi)")
    ap.add_argument("--vuruslar", default="", help="kesme saniyeleri, virgülle (ör. 4,8.5,12)")
    ap.add_argument("--tohum", type=int, default=1, help="aynı tarzda farklı müzik için 1, 2, 3 ...")
    ap.add_argument("--bpm", type=float, help="tempoyu değiştir (varsayılan: tarzınki)")
    ap.add_argument("--logosuz", action="store_true", help="sondaki ses logosunu çalma")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.tarz == "liste":
        if a.json:
            print(json.dumps({k: {"ad": v["ad"], "ne_zaman": v["ne_zaman"], "bpm": v["bpm"]} for k, v in TARZLAR.items()},
                             ensure_ascii=False))
        else:
            for k, v in TARZLAR.items():
                print(f"{k:10s} {v['bpm']:>3} bpm  {v['ne_zaman']}")
        return
    if not a.cikis:
        ap.error("çıkış dosyası gerekli")
    vuruslar = [float(x) for x in a.vuruslar.replace(" ", "").split(",") if x]
    t0 = time.time()
    try:
        sinyal, plan = muzik_uret(a.tarz, a.sure, vuruslar, a.tohum, not a.logosuz, a.bpm)
    except ValueError as e:
        sys.exit(f"Hata: {e}")
    wav_yaz(a.cikis, sinyal)
    plan.update({"cikis": str(a.cikis), "sure": a.sure, "saniye": round(time.time() - t0, 1)})
    print(json.dumps(plan, ensure_ascii=False) if a.json else
          f"{a.cikis}: {plan['tarz']}, {plan['bpm']:g} bpm, {plan['olcu']} ölçü, {len(plan['vuruslar'])} vuruş, {plan['saniye']} sn'de üretildi")


if __name__ == "__main__":
    main()
