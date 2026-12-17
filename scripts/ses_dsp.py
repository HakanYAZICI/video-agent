"""Ses efektleri için küçük sinyal işleme kütüphanesi (sadece Python standart kütüphanesi).

Sinyaller 48 kHz'de [-1, 1] aralığında float listeleridir. Osilatör, gürültü, zarf, biquad filtre,
karıştırma ve WAV yazma burada. Hazır ses dosyası (sample) yok, lisans takibi gerekmez.

Kaynak: Burak'ın sound-design skill'indeki sdlib.py'den uyarlandı (2026-12-16).
"""

import math
import random
import struct
import wave
from pathlib import Path

SR = 48000
TAU = 2 * math.pi


def wav_yaz(yol, sinyal, sr=SR):
    """Mono 16 bit WAV yazar (yol ya da yazılabilir dosya nesnesi); tepe 0.98'i aşarsa ölçekler."""
    if not hasattr(yol, "write"):
        Path(yol).parent.mkdir(parents=True, exist_ok=True)
        yol = str(yol)
    tepe = max((abs(x) for x in sinyal), default=0.0)
    g = 0.98 / tepe if tepe > 0.98 else 1.0
    with wave.open(yol, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, x * g)) * 32767)) for x in sinyal))
    return yol


def sessizlik(sn):
    return [0.0] * int(sn * SR)


def sinus(frekans, sn, bitis_frekansi=None):
    n = int(sn * SR)
    cikti, faz = [], 0.0
    for i in range(n):
        f = frekans if bitis_frekansi is None else frekans + (bitis_frekansi - frekans) * i / max(1, n - 1)
        faz += TAU * f / SR
        cikti.append(math.sin(faz))
    return cikti


def gurultu(sn, tohum=1, renk="beyaz"):
    r = random.Random(tohum)
    n = int(sn * SR)
    if renk == "beyaz":
        return [r.uniform(-1, 1) for _ in range(n)]
    # pembe gürültüye yakın: üç sızdıran integratörün karışımı
    cikti, b = [], [0.0, 0.0, 0.0]
    for _ in range(n):
        w = r.uniform(-1, 1)
        b[0] = 0.997 * b[0] + 0.029591 * w
        b[1] = 0.985 * b[1] + 0.032534 * w
        b[2] = 0.950 * b[2] + 0.048056 * w
        cikti.append((b[0] + b[1] + b[2] + 0.1848 * w) * 2.2)
    return cikti


def zarf_adsr(n, a=0.005, d=0.05, s=0.6, r=0.1):
    a, d, r = int(a * SR), int(d * SR), int(r * SR)
    surek = max(0, n - a - d - r)
    z = [i / max(1, a) for i in range(a)]
    z += [1 - (1 - s) * i / max(1, d) for i in range(d)]
    z += [s] * surek
    z += [s * (1 - i / max(1, r)) for i in range(r)]
    return (z + [0.0] * n)[:n]


def zarf_ustel(n, tau_sn=0.1, atak=0.002):
    a = int(atak * SR)
    return [(i / max(1, a)) if i < a else math.exp(-(i - a) / (tau_sn * SR)) for i in range(n)]


def uygula(sinyal, zarf):
    return [x * e for x, e in zip(sinyal, zarf)]


def _katsayilar(tur, f, q):
    f = max(20.0, min(SR / 2 - 100, f))
    w0 = TAU * f / SR
    c, s = math.cos(w0), math.sin(w0)
    al = s / (2 * q)
    if tur == "lp":
        b0, b1, b2 = (1 - c) / 2, 1 - c, (1 - c) / 2
    elif tur == "hp":
        b0, b1, b2 = (1 + c) / 2, -(1 + c), (1 + c) / 2
    else:  # bant geçiren
        b0, b1, b2 = al, 0.0, -al
    a0, a1, a2 = 1 + al, -2 * c, 1 - al
    return b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0


def biquad(sinyal, tur, f, q=0.707, bitis_f=None):
    """RBJ biquad filtre: tur 'lp', 'hp' ya da 'bp'. bitis_f verilirse kesim frekansı üstel kayar."""
    cikti = []
    x1 = x2 = y1 = y2 = 0.0
    n = len(sinyal)
    k = _katsayilar(tur, f, q)
    for i, x in enumerate(sinyal):
        if bitis_f is not None and i % 64 == 0:
            k = _katsayilar(tur, f * (bitis_f / f) ** (i / max(1, n - 1)), q)
        b0, b1, b2, a1, a2 = k
        y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, x, y1, y
        cikti.append(y)
    return cikti


def karistir(*izler, kazanclar=None):
    n = max(len(t) for t in izler)
    kazanclar = kazanclar or [1.0] * len(izler)
    cikti = [0.0] * n
    for iz, g in zip(izler, kazanclar):
        for i, x in enumerate(iz):
            cikti[i] += x * g
    return cikti


def normalize(sinyal, tepe=0.9):
    m = max((abs(x) for x in sinyal), default=0.0)
    if m < 1e-9:
        return list(sinyal)
    return [x * tepe / m for x in sinyal]


def tik_temizle(sinyal, giris=0.001, cikis=0.008):
    """Başta ve sonda çok kısa yumuşatma: sesin 'tık' diye başlayıp bitmesini önler."""
    a, b = int(giris * SR), int(cikis * SR)
    sinyal = list(sinyal)
    for i in range(min(a, len(sinyal))):
        sinyal[i] *= i / a
    for i in range(min(b, len(sinyal))):
        sinyal[-1 - i] *= i / b
    return sinyal
