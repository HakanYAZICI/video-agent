#!/usr/bin/env python3
"""Video Lab'ın ihtiyaç duyduğu araçları kontrol eder ve eksikleri Türkçe, işletim sistemine göre anlatır.

Kullanım:
  python3 scripts/arac_kontrol.py          insan için rapor
  python3 scripts/arac_kontrol.py --json   Claude için makine çıktısı

Gerekenler:
  Python 3.9+        bütün betikler (zaten çalışıyorsa var)
  ffmpeg + ffprobe   kurgu, kare çekme, ses
  Node.js 18+        kod hattı (kredisiz animasyon sahneleri)
  playwright-core    kod hattı (klasörde bir kez "npm install")
  Chrome ya da Edge  kod hattı (sahneyi kare kare çeken tarayıcı)
"""

import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
SISTEM = platform.system()  # Darwin, Windows, Linux

KURULUM = {
    "ffmpeg": {
        "Darwin": "Terminal'e: brew install ffmpeg  (Homebrew yoksa önce https://brew.sh adresindeki tek satırlık komut)",
        "Windows": "PowerShell'e: winget install Gyan.FFmpeg  (sonra Claude'u kapatıp yeniden aç)",
        "Linux": "sudo apt install ffmpeg",
    },
    "node": {
        "Darwin": "https://nodejs.org adresinden LTS sürümünü indirip kur ya da: brew install node",
        "Windows": "https://nodejs.org adresinden LTS sürümünü indirip kur ya da PowerShell'e: winget install OpenJS.NodeJS.LTS",
        "Linux": "https://nodejs.org (LTS) ya da paket yöneticin",
    },
    "playwright": {
        "hepsi": "Bu klasörde bir kez: npm install  (Claude senin onayınla kendisi çalıştırabilir)",
    },
    "tarayici": {
        "Darwin": "Google Chrome'u https://www.google.com/chrome adresinden kur",
        "Windows": "Microsoft Edge zaten kurulu olmalı; değilse Google Chrome'u kur",
        "Linux": "Google Chrome ya da: npx playwright install chromium",
    },
}

CHROME_YOLLARI = {
    "Darwin": ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
               "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
               "/Applications/Chromium.app/Contents/MacOS/Chromium"],
    "Windows": [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"],
    "Linux": ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium",
              "/usr/bin/chromium-browser", "/usr/bin/microsoft-edge"],
}


def calistir(komut):
    try:
        r = subprocess.run(komut, capture_output=True, text=True, timeout=20,
                           shell=(SISTEM == "Windows"))
        return r.returncode, (r.stdout or r.stderr).strip()
    except Exception as e:  # noqa: BLE001
        return 1, str(e)


def surum_al(arac, bayrak="-version"):
    if shutil.which(arac) is None:
        return None
    kod, cikti = calistir([arac, bayrak])
    return cikti.splitlines()[0] if kod == 0 and cikti else "(sürüm okunamadı)"


def node_kontrol():
    if shutil.which("node") is None:
        return False, "yok"
    kod, cikti = calistir(["node", "-v"])
    try:
        ana = int(cikti.strip().lstrip("v").split(".")[0])
    except ValueError:
        return False, cikti
    return ana >= 18, cikti.strip() + ("" if ana >= 18 else " (18 ya da üstü gerekir)")


def playwright_kontrol():
    if shutil.which("node") is None:
        return False, "Node olmadan kontrol edilemez"
    betik = ("for (const a of ['playwright','playwright-core']) { try { require.resolve(a, {paths:[process.cwd()]});"
             " console.log(a); process.exit(0);} catch(e){} } process.exit(1)")
    try:
        r = subprocess.run(["node", "-e", betik], capture_output=True, text=True, timeout=20, cwd=str(KOK),
                           shell=False)
        if r.returncode == 0:
            return True, r.stdout.strip() + " (klasörde)"
    except Exception:  # noqa: BLE001
        pass
    kod, kok = calistir(["npm", "root", "-g"])
    if kod == 0:
        for ad in ("playwright", "playwright-core"):
            if (Path(kok) / ad).exists():
                return True, f"{ad} (genel kurulum)"
    return False, "kurulu değil"


def tarayici_kontrol():
    if os.environ.get("CHROME_YOLU") and Path(os.environ["CHROME_YOLU"]).exists():
        return True, os.environ["CHROME_YOLU"]
    for yol in CHROME_YOLLARI.get(SISTEM, []):
        if Path(yol).exists():
            return True, yol
    for ad in ("google-chrome", "chromium", "chrome", "msedge"):
        if shutil.which(ad):
            return True, shutil.which(ad)
    # Playwright'ın kendi indirdiği Chromium
    for onbellek in (Path.home() / "Library/Caches/ms-playwright", Path.home() / ".cache/ms-playwright",
                     Path(os.environ.get("LOCALAPPDATA", "_yok")) / "ms-playwright"):
        if onbellek.exists() and any(onbellek.glob("chromium*")):
            return True, f"Playwright Chromium ({onbellek})"
    return False, "bulunamadı"


def kurulum_metni(anahtar):
    k = KURULUM[anahtar]
    return k.get("hepsi") or k.get(SISTEM) or k.get("Linux")


def main():
    sonuc = {"sistem": SISTEM, "python": sys.version.split()[0], "araclar": {}}
    ff = surum_al("ffmpeg")
    fp = surum_al("ffprobe")
    sonuc["araclar"]["ffmpeg"] = {"tamam": bool(ff and fp), "bilgi": ff or "yok",
                                  "kurulum": kurulum_metni("ffmpeg")}
    ok, bilgi = node_kontrol()
    sonuc["araclar"]["node"] = {"tamam": ok, "bilgi": bilgi, "kurulum": kurulum_metni("node")}
    ok, bilgi = playwright_kontrol()
    sonuc["araclar"]["playwright"] = {"tamam": ok, "bilgi": bilgi, "kurulum": kurulum_metni("playwright")}
    ok, bilgi = tarayici_kontrol()
    sonuc["araclar"]["tarayici"] = {"tamam": ok, "bilgi": bilgi, "kurulum": kurulum_metni("tarayici")}

    a = sonuc["araclar"]
    sonuc["kurgu_hazir"] = a["ffmpeg"]["tamam"]
    sonuc["kod_hatti_hazir"] = all(a[k]["tamam"] for k in ("ffmpeg", "node", "playwright", "tarayici"))

    if "--json" in sys.argv:
        print(json.dumps(sonuc, ensure_ascii=False, indent=2))
        return

    adlar = {"ffmpeg": "ffmpeg (kurgu ve ses)", "node": "Node.js (kod hattı)",
             "playwright": "playwright-core (kod hattı)", "tarayici": "Chrome ya da Edge (kod hattı)"}
    print(f"Sistem: {SISTEM}, Python {sonuc['python']}")
    for k, ad in adlar.items():
        d = a[k]
        print(f"  [{'tamam' if d['tamam'] else 'EKSİK'}] {ad}: {d['bilgi']}")
    eksik = [k for k in adlar if not a[k]["tamam"]]
    if not eksik:
        print("\nHer şey hazır. Video üretebilirsin.")
        return
    print("\nEksikler ve kurulumu:")
    for i, k in enumerate(eksik, 1):
        print(f"  {i}. {adlar[k]}: {a[k]['kurulum']}")
    if not sonuc["kurgu_hazir"]:
        print("\nffmpeg olmadan video birleştirilemez; önce onu kur.")
    elif not sonuc["kod_hatti_hazir"]:
        print("\nKurgu çalışır ama kredisiz kod sahneleri için yukarıdakiler de gerekir.")


if __name__ == "__main__":
    main()
