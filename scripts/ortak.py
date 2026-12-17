"""Video lab betiklerinin ortak yardımcıları (sadece Python standart kütüphanesi + ffmpeg/ffprobe)."""

import csv
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SHOTS_KOLONLARI = [
    "shot_id", "sure_sn", "kadraj", "kamera", "aksiyon", "ses", "altyazi",
    "ilk_kare", "son_kare", "gecis", "model", "secilen_cekim", "giris_sn",
    "cikis_sn", "durum",
]
LOG_KOLONLARI = [
    "tarih", "shot_id", "tur", "dosya", "surum", "model", "higgsfield_id",
    "prompt_dosyasi", "url", "kredi", "sonuc", "neden",
]
DURUMLAR = ["taslak", "kare-hazir", "kare-onay", "prompt-hazir", "uretildi", "secildi"]
GECISLER = ["", "kesme", "kararma"]
TUR_KLASORU = {"video": "renders", "gorsel": "frames", "ses": "audio"}

# Ekrandaki metinde "yazılmış değil üretilmiş" gibi okunan kalıplar. Yasak değil soru işaretidir: bir karakterin
# kendi sözü ya da bir alıntıysa kalabilir. Kaynak: cinecode references/writing.md §6 (MIT), Türkçe sütunu.
METIN_KLISELERI = [
    "bir dünyada", "yolculuğ", "yolculuk", "habersizdi", "her an değerli",
    "tüm zorluklara rağmen", "aslında mesele", "asıl mesele", "eskisi gibi olmayacak", "gerisi tarih",
    "buluştuğu yer", "sihir", "peşinden git", "kilidini aç", "derinlerine dal", "zamanın ötesinde", "zamansız",
    "unutulmaz bir deneyim", "her şey değişti", "kesin olan bir şey", "özünde", "adeta", "büyüleyici", "eşsiz",
    "nefes kesici", "fısıldıyor", "dans ediyor", "kalbinde", "meydan okuyan", "işte tam da bu noktada",
    "gelin birlikte", "peki ya", "hayal edin", "kaçırma", "hemen keşfet", "fark yarat", "bir adım önde",
]


def metin_uyarilari(metin):
    """Ekranda okunacak bir metin için uyarı listesi döndürür: tire, klişe, 'X değil, Y' kalıbı."""
    uyarilar = []
    if not metin:
        return uyarilar
    kucuk = metin.replace("İ", "i").replace("I", "ı").lower()
    if "—" in metin or "–" in metin or "--" in metin or re.search(r"\s-\s", metin):
        uyarilar.append("tire var (—, –, -- ya da boşluklu -); virgül, nokta, iki nokta ya da satır sonu kullan")
    bulunan = sorted({k for k in METIN_KLISELERI if k in kucuk})
    if bulunan:
        uyarilar.append("klişe ya da yapay kalıp: " + ", ".join(bulunan))
    if re.search(r"\bdeğil\s*,", kucuk) or re.search(r"sadece bir\b.*\bdeğil", kucuk):
        uyarilar.append("'X değil, Y' kalıbı: kimsenin iddia etmediği şeyi inkâr ediyor, sadece Y'yi söyle")
    if re.search(r"\bya\b.*olsaydı\s*\?", kucuk):
        uyarilar.append("'ya ... olsaydı?' açılışı: izleyiciye soru sorma, olanı göster")
    return uyarilar


def hata(mesaj, kod=1):
    print(f"HATA: {mesaj}", file=sys.stderr)
    sys.exit(kod)


def araclari_kontrol_et():
    for arac in ("ffmpeg", "ffprobe"):
        if shutil.which(arac) is None:
            hata(f"{arac} bulunamadı. Kurulum: macOS'ta 'brew install ffmpeg', Windows'ta 'winget install Gyan.FFmpeg', Linux'ta 'apt install ffmpeg'. Ayrıntı: python3 scripts/arac_kontrol.py")


def proje_yolu(yol):
    p = Path(yol).expanduser().resolve()
    if not (p / "shots.csv").exists():
        hata(f"{p} bir video lab projesi değil (shots.csv yok).")
    return p


def sayi(deger, varsayilan=None):
    if deger is None:
        return varsayilan
    deger = str(deger).strip().replace(",", ".")
    if deger == "":
        return varsayilan
    try:
        return float(deger)
    except ValueError:
        return varsayilan


def csv_oku(yol):
    with open(yol, newline="", encoding="utf-8-sig") as f:
        okuyucu = csv.DictReader(f)
        satirlar = [{(k or "").strip(): (v or "").strip() for k, v in s.items()} for s in okuyucu]
        return okuyucu.fieldnames or [], satirlar


def csv_satir_ekle(yol, kolonlar, satir):
    yeni = not Path(yol).exists() or Path(yol).stat().st_size == 0
    with open(yol, "a", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=kolonlar)
        if yeni:
            yazici.writeheader()
        yazici.writerow({k: satir.get(k, "") for k in kolonlar})


def medya_bilgisi(yol):
    """ffprobe ile süre, boyut, fps ve ses var mı bilgisini döndürür."""
    komut = ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(yol)]
    sonuc = subprocess.run(komut, capture_output=True, text=True)
    if sonuc.returncode != 0:
        hata(f"ffprobe okuyamadı: {yol}\n{sonuc.stderr.strip()}")
    veri = json.loads(sonuc.stdout)
    video = next((s for s in veri.get("streams", []) if s.get("codec_type") == "video"), None)
    ses = next((s for s in veri.get("streams", []) if s.get("codec_type") == "audio"), None)
    sure = sayi(veri.get("format", {}).get("duration"), 0.0)
    fps = 0.0
    if video and video.get("avg_frame_rate", "0/0") not in ("0/0", ""):
        pay, payda = video["avg_frame_rate"].split("/")
        fps = float(pay) / float(payda) if float(payda) else 0.0
    return {
        "sure": sure,
        "genislik": int(video["width"]) if video else 0,
        "yukseklik": int(video["height"]) if video else 0,
        "fps": round(fps, 3),
        "ses_var": ses is not None,
    }


def ffmpeg(argumanlar, sessiz=True):
    komut = ["ffmpeg", "-hide_banner", "-y"] + (["-loglevel", "error"] if sessiz else []) + argumanlar
    sonuc = subprocess.run(komut, capture_output=True, text=True)
    if sonuc.returncode != 0:
        hata("ffmpeg başarısız oldu:\n" + " ".join(komut) + "\n" + sonuc.stderr[-3000:])
    return sonuc


def lufs_olc(yol):
    """Entegre ses yüksekliğini (LUFS) ve gerçek tepe değerini ölçer. Ses yoksa None döner."""
    if not medya_bilgisi(yol)["ses_var"]:
        return None
    komut = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(yol),
             "-af", "ebur128=peak=true", "-f", "null", "-"]
    sonuc = subprocess.run(komut, capture_output=True, text=True)
    metin = sonuc.stderr
    ozet = metin[metin.rfind("Summary:"):] if "Summary:" in metin else metin
    i = re.search(r"I:\s*(-?[\d.]+|-inf)\s*LUFS", ozet)
    tp = re.search(r"Peak:\s*(-?[\d.]+|-inf)\s*dBFS", ozet)
    return {
        "lufs": float(i.group(1)) if i and i.group(1) != "-inf" else None,
        "tepe_dbtp": float(tp.group(1)) if tp and tp.group(1) != "-inf" else None,
    }


def brief_hedefleri(proje):
    """brief.md içinden süre ve çözünürlük hedeflerini okur (bulamazsa varsayılanlar)."""
    hedef = {"sure": None, "boyut": "1080x1920", "fps": 30}
    yol = Path(proje) / "brief.md"
    if not yol.exists():
        return hedef
    metin = yol.read_text(encoding="utf-8")
    m = re.search(r"Süre\s*\(sn\)\s*:\s*([\d.,]+)", metin)
    if m:
        hedef["sure"] = sayi(m.group(1))
    m = re.search(r"Çıkış çözünürlüğü\s*:\s*(\d{3,4})\s*[xX×]\s*(\d{3,4})", metin)
    if m:
        hedef["boyut"] = f"{m.group(1)}x{m.group(2)}"
    m = re.search(r"Kare hızı\s*:\s*(\d+)", metin)
    if m:
        hedef["fps"] = int(m.group(1))
    return hedef


def sonraki_surum(klasor, ad):
    """klasor içinde ad_vN.* dosyalarına bakıp bir sonraki N'yi döndürür."""
    en_buyuk = 0
    desen = re.compile(rf"^{re.escape(ad)}_v(\d+)\.[A-Za-z0-9]+$")
    for p in Path(klasor).glob(f"{ad}_v*.*"):
        m = desen.match(p.name)
        if m:
            en_buyuk = max(en_buyuk, int(m.group(1)))
    return en_buyuk + 1


def zaman_damgasi(sn):
    """Saniyeyi SRT zaman damgasına çevirir: 00:00:05,250"""
    ms = int(round(max(0.0, sn) * 1000))
    return f"{ms // 3600000:02d}:{(ms // 60000) % 60:02d}:{(ms // 1000) % 60:02d},{ms % 1000:03d}"
