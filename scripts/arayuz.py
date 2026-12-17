#!/usr/bin/env python3
"""Hakan Yazıcı Video Agent: Video Lab'ın yerel arayüzü (sadece Python standart kütüphanesi).

Kullanım:
  python3 scripts/arayuz.py                 # http://127.0.0.1:8765 adresini açar ve tarayıcıyı başlatır
  python3 scripts/arayuz.py --port 9000 --tarayicisiz

Arayüz video ÜRETMEZ: üretim, kurgu ve eleştiri Claude ile sohbette yapılır. Arayüz şunları yapar:
  - markaları, projeleri, sahne listelerini, eleştirileri, kararları, maliyet ve üretim kayıtlarını gösterir
  - videoları, kareleri, kontak sayfalarını ve ses dalgalarını oynatır / gösterir
  - kullanıcının notunu saniyesiyle projenin geri-bildirim.md dosyasına kelimesi kelimesine yazar
  - audio/efektler.csv'yi düzenler, efektleri ve kod müziği tarzlarını tarayıcıda dinletir (dosyaya kaydetmeden)
  - proje kontrolünü (kontrol.py) ve ses kontrolünü (ses_kontrol.py) çalıştırır
  - Claude'a yapıştırılacak hazır mesajları hazırlar

Güvenlik: sadece bu bilgisayardan (127.0.0.1) erişilir. Yalnızca klasörün kendi içindeki dosyaları okur ve sadece
geri-bildirim.md ile audio/efektler.csv dosyalarına yazar.
"""

import argparse
import csv
import io
import json
import mimetypes
import re
import subprocess
import sys
import threading
import time
import webbrowser
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

KOK = Path(__file__).resolve().parent.parent
SCRIPTS = KOK / "scripts"
ARAYUZ = KOK / "arayuz"
sys.path.insert(0, str(SCRIPTS))

from efekt import TURLER, efekt_uret  # noqa: E402
from muzik import TARZLAR, muzik_uret  # noqa: E402
from ses_dsp import wav_yaz  # noqa: E402

OKUNABILIR = ["projects", "brands", "ciktilar", "ornekler", "vendor/fonts", "arayuz", "docs", "tarifler", "egitim", "planlar"]
MEDYA = {".mp4", ".mov", ".webm", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".wav", ".mp3", ".m4a"}
METIN = {".md", ".csv", ".json", ".srt", ".html", ".txt"}
EFEKT_KOLONLARI = ["zaman", "tur", "seviye_db", "tohum", "not"]
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("text/javascript", ".js")

_arac_onbellek = {"zaman": 0, "veri": None}


# ---------- yardımcılar ----------

def oku(yol, varsayilan=""):
    try:
        return Path(yol).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return varsayilan


def json_oku(yol, varsayilan=None):
    try:
        return json.loads(oku(yol))
    except (json.JSONDecodeError, ValueError):
        return varsayilan


def csv_satirlari(yol):
    metin = oku(yol)
    if not metin.strip():
        return [], []
    r = csv.DictReader(io.StringIO(metin))
    return list(r.fieldnames or []), [dict(s) for s in r]


def goreli(yol):
    return Path(yol).resolve().relative_to(KOK).as_posix()


_muzik_onbellek = {}


def guvenli_yol(goreli_yol, yazma=False):
    """Kök klasörün izinli alt klasörlerinde kalan bir yol döndürür, değilse None."""
    if not goreli_yol or "\x00" in goreli_yol:
        return None
    hedef = (KOK / goreli_yol.lstrip("/")).resolve()
    try:
        rel = hedef.relative_to(KOK).as_posix()
    except ValueError:
        return None
    if not any(rel == d or rel.startswith(d + "/") for d in OKUNABILIR):
        return None
    if yazma:
        return None
    return hedef


def ayarlar():
    return json_oku(KOK / "ayarlar.json", {}) or {}


def surum_no(ad):
    m = re.search(r"_v(\d+)", ad)
    return int(m.group(1)) if m else 0


def dosya_bilgisi(p):
    st = p.stat()
    return {"ad": p.name, "yol": goreli(p), "boyut": st.st_size,
            "degisti": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")}


def listele(klasor, uzantilar=None):
    if not klasor.is_dir():
        return []
    dosyalar = [p for p in klasor.iterdir() if p.is_file() and not p.name.startswith(".")
                and (uzantilar is None or p.suffix.lower() in uzantilar)]
    dosyalar.sort(key=lambda p: (p.stem.split("_v")[0], surum_no(p.name), p.name))
    return [dosya_bilgisi(p) for p in dosyalar]


def brief_alanlari(metin):
    alan = {}
    for anahtar, desen in {
        "platform": r"Platform:\s*(.+)", "sure": r"Süre\s*\(sn\)\s*:\s*(.+)", "oran": r"En-boy oranı:\s*(.+)",
        "cozunurluk": r"Çıkış çözünürlüğü:\s*(.+)", "marka_kiti": r"Marka kiti:\s*(.+)", "tarif": r"Tarif:\s*(.+)",
        "hat": r"Üretim hattı:\s*(.+)", "kredi": r"Kredi üst sınırı:\s*(.+)", "cagri": r"Çağrı:\s*(.+)",
    }.items():
        m = re.search(desen, metin)
        if m:
            alan[anahtar] = m.group(1).strip()
    m = re.search(r"## Fikir\s*\n+(.+?)(\n## |\Z)", metin, re.S)
    if m:
        fikir = m.group(1).strip()
        alan["fikir"] = "" if fikir.startswith("(") else fikir
    return alan


# ---------- veri ----------

def markalar_listesi():
    sonuc = []
    klasor = KOK / "brands"
    for d in sorted(klasor.iterdir()) if klasor.is_dir() else []:
        if not d.is_dir() or d.name.startswith("_"):
            continue
        mj = json_oku(d / "marka.json", {}) or {}
        logolar = listele(d / "logo", {".svg", ".png", ".jpg", ".webp"})
        projeler = [p for p in (KOK / "projects" / d.name).iterdir() if p.is_dir()] if (KOK / "projects" / d.name).is_dir() else []
        sonuc.append({
            "slug": d.name, "ad": mj.get("ad", d.name), "ornek": bool(mj.get("ornek")), "site": mj.get("site", ""),
            "renkler": {k: v.get("hex") for k, v in (mj.get("renk") or {}).items() if isinstance(v, dict)},
            "logo": logolar[0]["yol"] if logolar else None, "proje_sayisi": len(projeler),
        })
    return sonuc


def marka_detay(slug):
    d = KOK / "brands" / slug
    if not re.fullmatch(r"[a-z0-9-]+", slug or "") or not d.is_dir():
        return None
    return {
        "slug": slug, "json": json_oku(d / "marka.json", {}), "md": oku(d / "marka.md"),
        "logolar": listele(d / "logo"), "kod": listele(d / "kod", {".html"}),
        "ornekler": listele(d / "ornek"), "referans": listele(d / "referans", MEDYA),
        "projeler": [p for p in projeler_listesi() if p["marka"] == slug],
    }


def proje_ozeti(p):
    _, shots = csv_satirlari(p / "shots.csv")
    durumlar = {}
    for s in shots:
        durumlar[s.get("durum") or "taslak"] = durumlar.get(s.get("durum") or "taslak", 0) + 1
    edits = [f for f in listele(p / "edit", {".mp4"})]
    son = max(edits, key=lambda f: (surum_no(f["ad"]), f["degisti"])) if edits else None
    brief = brief_alanlari(oku(p / "brief.md"))
    sure = sum(float((s.get("sure_sn") or "0").replace(",", ".") or 0) for s in shots
               if re.fullmatch(r"[\d.,]+", (s.get("sure_sn") or "0").strip() or "0"))
    asama = "plan"
    if shots and all(s.get("durum") == "secildi" for s in shots):
        asama = "kurgu"
    elif any(s.get("durum") in ("uretildi", "secildi") for s in shots):
        asama = "video"
    elif any(s.get("durum") in ("kare-hazir", "kare-onay", "prompt-hazir") for s in shots):
        asama = "kareler"
    if son:
        asama = "teslim" if (p / "reviews").is_dir() and any(f.name.startswith("final_") for f in (p / "reviews").iterdir()) else "kurgu"
    degisti = max((f.stat().st_mtime for f in p.rglob("*") if f.is_file()), default=p.stat().st_mtime)
    return {
        "marka": p.parent.name, "proje": p.name, "yol": goreli(p), "sahne": len(shots), "durumlar": durumlar,
        "plan_sure": round(sure, 1), "son_video": son, "asama": asama, "fikir": brief.get("fikir", ""),
        "tarif": brief.get("tarif", ""), "platform": brief.get("platform", ""),
        "degisti": datetime.fromtimestamp(degisti).strftime("%Y-%m-%d %H:%M"), "_zaman": degisti,
    }


def projeler_listesi():
    sonuc = []
    kok = KOK / "projects"
    for m in kok.iterdir() if kok.is_dir() else []:
        if not m.is_dir() or m.name.startswith("_"):
            continue
        for p in m.iterdir():
            if p.is_dir() and (p / "shots.csv").exists():
                sonuc.append(proje_ozeti(p))
    sonuc.sort(key=lambda x: -x["_zaman"])
    return sonuc


def proje_klasoru(marka, proje):
    if not re.fullmatch(r"[a-z0-9-]+", marka or "") or not re.fullmatch(r"[a-z0-9-]+", proje or ""):
        return None
    p = KOK / "projects" / marka / proje
    return p if (p / "shots.csv").exists() else None


def proje_detay(marka, proje):
    p = proje_klasoru(marka, proje)
    if not p:
        return None
    _, shots = csv_satirlari(p / "shots.csv")
    _, log = csv_satirlari(p / "log.csv")
    _, efektler = csv_satirlari(p / "audio" / "efektler.csv")
    reviews = []
    for f in sorted((p / "reviews").glob("*.md"), reverse=True) if (p / "reviews").is_dir() else []:
        metin = oku(f)
        m = re.search(r"Karar:\s*(\S+(?:\s+GEREKLİ)?)", metin)
        reviews.append({"ad": f.name, "yol": goreli(f), "karar": m.group(1) if m else "", "metin": metin})
    edit = listele(p / "edit")
    videolar = []
    for v in [f for f in edit if f["ad"].endswith(".mp4")]:
        kok = v["ad"][:-4]
        ek = {f["ad"]: f["yol"] for f in edit}
        videolar.append({**v, "surum": surum_no(v["ad"]),
                         "rapor": ek.get(kok + "_rapor.md"), "kontak": ek.get(kok + "_kontak.png"),
                         "dalga": ek.get(kok + "_dalga.png"), "srt": ek.get(kok + ".srt"),
                         "rapor_metni": oku(KOK / ek[kok + "_rapor.md"]) if kok + "_rapor.md" in ek else ""})
    videolar.sort(key=lambda v: -v["surum"])
    return {
        "ozet": {k: v for k, v in proje_ozeti(p).items() if not k.startswith("_")},
        "brief": oku(p / "brief.md"), "brief_alanlari": brief_alanlari(oku(p / "brief.md")),
        "story": oku(p / "story.md"), "budget": oku(p / "budget.md"), "uretim_listesi": oku(p / "uretim-listesi.md"),
        "geri_bildirim": oku(p / "geri-bildirim.md"), "kararlar": oku(p / "KARARLAR.md"),
        "shots": shots, "log": log, "efektler": efektler, "reviews": reviews, "videolar": videolar,
        "renders": listele(p / "renders"), "frames": listele(p / "frames"), "kod": listele(p / "kod", {".html"}),
        "audio": listele(p / "audio"), "gelen": listele(p / "gelen"), "prompts": listele(p / "prompts", {".md"}),
        "karakterler": listele(p / "characters", {".md"}), "mekanlar": listele(p / "locations", {".md"}),
    }


def ciktilar_listesi():
    sonuc = []
    for kok in (KOK / "ciktilar", KOK / "ornekler"):
        for f in sorted(kok.rglob("*.mp4")) if kok.is_dir() else []:
            b = dosya_bilgisi(f)
            b["grup"] = f.parent.name if f.parent != kok else kok.name
            sonuc.append(b)
    sonuc.sort(key=lambda b: b["degisti"], reverse=True)
    return sonuc


def belgeler():
    liste = [{"yol": "BAŞLA.md", "ad": "Başlangıç rehberi"}, {"yol": "README.md", "ad": "README"},
             {"yol": "CLAUDE.md", "ad": "Claude'un çalışma kuralları"}]
    for f in sorted((KOK / "docs").glob("*.md")):
        baslik = next((l.lstrip("# ").strip() for l in oku(f).splitlines() if l.startswith("# ")), f.stem)
        liste.append({"yol": goreli(f), "ad": baslik})
    for f in sorted((KOK / "tarifler").glob("*.md")):
        baslik = next((l.lstrip("# ").strip() for l in oku(f).splitlines() if l.startswith("# ")), f.stem)
        baslik = baslik.removeprefix("Tarif:").strip()
        liste.append({"yol": goreli(f), "ad": "Tarif: " + baslik, "tarif": True, "slug": f.stem})
    for f in sorted((KOK / "planlar").glob("*/*.md"), reverse=True):
        liste.append({"yol": goreli(f), "ad": f"Plan: {f.parent.name} · {f.stem}", "plan": True})
    return liste


def belge_oku(yol):
    if yol in ("BAŞLA.md", "README.md", "CLAUDE.md"):
        return oku(KOK / yol)
    p = guvenli_yol(yol)
    if p and p.suffix in (".md", ".txt", ".csv", ".json") and p.is_file():
        return oku(p)
    return None


def araclar(tazele=False):
    if tazele or not _arac_onbellek["veri"] or time.time() - _arac_onbellek["zaman"] > 300:
        r = subprocess.run([sys.executable, str(SCRIPTS / "arac_kontrol.py"), "--json"],
                           capture_output=True, text=True, cwd=KOK)
        _arac_onbellek["veri"] = json_oku_metin(r.stdout) or {"hata": r.stderr[-500:]}
        _arac_onbellek["zaman"] = time.time()
    return _arac_onbellek["veri"]


def json_oku_metin(metin):
    try:
        return json.loads(metin)
    except (json.JSONDecodeError, ValueError):
        return None


def betik(adi, *arg):
    r = subprocess.run([sys.executable, str(SCRIPTS / adi), *arg], capture_output=True, text=True, cwd=KOK,
                       timeout=300)
    return {"kod": r.returncode, "cikti": r.stdout, "hata": r.stderr}


# ---------- yazma (sadece iki dosya) ----------

def not_ekle(marka, proje, veri):
    p = proje_klasoru(marka, proje)
    if not p:
        return None, "Proje bulunamadı"
    metin = str(veri.get("metin", "")).strip()
    if not metin:
        return None, "Not boş"
    if len(metin) > 5000:
        return None, "Not çok uzun (en çok 5000 karakter)"

    def hucre(s):
        return str(s or "").replace("|", "/").replace("\r", " ").replace("\n", " <br> ").strip()

    yol = p / "geri-bildirim.md"
    if not yol.exists():
        sablon = oku(KOK / "projects" / "_sablon" / "geri-bildirim.md").replace("{{PROJE}}", proje)
        yol.write_text(sablon or "# Kullanıcının notları\n\n| Tarih | Hangi video / sürüm | Hangi saniye | "
                       "Kullanıcının sözü (kelimesi kelimesine) | Ne yapıldı |\n|---|---|---|---|---|\n",
                       encoding="utf-8")
    mevcut = oku(yol)
    satir = (f"| {datetime.now().strftime('%Y-%m-%d %H:%M')} | {hucre(veri.get('video')) or '-'} | "
             f"{hucre(veri.get('saniye')) or '-'} | {hucre(metin)} | (bekliyor: arayüzden eklendi) |")
    yol.write_text(mevcut.rstrip("\n") + "\n" + satir + "\n", encoding="utf-8")
    return oku(yol), None


def efektleri_kaydet(marka, proje, veri):
    p = proje_klasoru(marka, proje)
    if not p:
        return None, "Proje bulunamadı"
    satirlar = veri.get("satirlar")
    if not isinstance(satirlar, list) or len(satirlar) > 300:
        return None, "Geçersiz liste"
    sahneler = {(x.get("shot_id") or "").lower() for x in csv_satirlari(p / "shots.csv")[1]}
    temiz = []
    for i, s in enumerate(satirlar, start=1):
        if not isinstance(s, dict):
            return None, f"{i}. satır geçersiz"
        r = {k: str(s.get(k, "")).strip()[:200] for k in EFEKT_KOLONLARI}
        if not r["zaman"] and not r["tur"]:
            continue
        if r["tur"] not in TURLER:
            return None, f"{i}. satır: bilinmeyen tür '{r['tur']}'"
        z = r["zaman"].replace(" ", "")
        m = re.fullmatch(r"(\d+(?:[.,]\d+)?)|([A-Za-z][\w-]*?)([+-]\d+(?:[.,]\d+)?)?", z)
        if not m or (m.group(2) and m.group(2).lower() != "son" and m.group(2).lower() not in sahneler):
            return None, f"{i}. satır: zaman anlaşılamadı '{r['zaman']}' (ör. 3.5, S02, S02-0.25, son-1)"
        if r["seviye_db"] and not re.fullmatch(r"-?\d+([.,]\d+)?", r["seviye_db"]):
            return None, f"{i}. satır: seviye sayı olmalı (ör. -12)"
        if r["tohum"] and not re.fullmatch(r"\d+", r["tohum"]):
            return None, f"{i}. satır: tohum tam sayı olmalı"
        temiz.append(r)
    (p / "audio").mkdir(exist_ok=True)
    tampon = io.StringIO()
    w = csv.DictWriter(tampon, fieldnames=EFEKT_KOLONLARI, lineterminator="\n")
    w.writeheader()
    w.writerows(temiz)
    (p / "audio" / "efektler.csv").write_text(tampon.getvalue(), encoding="utf-8")
    return temiz, None


# ---------- HTTP ----------

class Isleyici(BaseHTTPRequestHandler):
    server_version = "HakanYaziciVideoAgent/1.0"

    def log_message(self, fmt, *args):  # sessiz
        pass

    def _yerel_mi(self):
        host = (self.headers.get("Host") or "").split(":")[0].strip("[]").lower()
        return host in ("127.0.0.1", "localhost", "::1")

    def _json(self, veri, durum=200):
        govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
        self.send_response(durum)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(govde)

    def _hata(self, durum, mesaj):
        self._json({"hata": mesaj}, durum)

    def _dosya(self, p, indir=False):
        if not p.is_file():
            return self._hata(404, "Dosya yok")
        boyut = p.stat().st_size
        tur = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        if p.suffix.lower() in METIN | {".css", ".js"}:
            tur += "; charset=utf-8"
        bas, son, durum = 0, boyut - 1, 200
        aralik = self.headers.get("Range")
        if aralik:
            m = re.fullmatch(r"bytes=(\d*)-(\d*)", aralik.strip())
            if m and (m.group(1) or m.group(2)):
                if m.group(1):
                    bas = int(m.group(1))
                    son = int(m.group(2)) if m.group(2) else boyut - 1
                else:
                    bas = max(0, boyut - int(m.group(2)))
                son = min(son, boyut - 1)
                if bas > son:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{boyut}")
                    self.end_headers()
                    return
                durum = 206
        self.send_response(durum)
        self.send_header("Content-Type", tur)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(son - bas + 1))
        self.send_header("Cache-Control", "no-cache")
        if durum == 206:
            self.send_header("Content-Range", f"bytes {bas}-{son}/{boyut}")
        if indir:
            self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{p.name}")
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(p, "rb") as f:
            f.seek(bas)
            kalan = son - bas + 1
            try:
                while kalan > 0:
                    parca = f.read(min(1 << 16, kalan))
                    if not parca:
                        break
                    self.wfile.write(parca)
                    kalan -= len(parca)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        if not self._yerel_mi():
            return self._hata(403, "Sadece bu bilgisayardan erişilebilir")
        url = urlparse(self.path)
        yol = unquote(url.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        try:
            if yol in ("/", "/index.html"):
                return self._dosya(ARAYUZ / "index.html")
            if yol.startswith("/dosya/"):
                p = guvenli_yol(yol[len("/dosya/"):])
                return self._dosya(p, indir=q.get("indir") == "1") if p else self._hata(403, "İzin yok")
            if yol.startswith("/arayuz/") or yol.startswith("/vendor/fonts/"):
                p = guvenli_yol(yol[1:])
                return self._dosya(p) if p else self._hata(403, "İzin yok")
            if yol == "/api/durum":
                pr = projeler_listesi()
                return self._json({"ayarlar": ayarlar(), "araclar": araclar(q.get("tazele") == "1"),
                                   "marka_sayisi": len(markalar_listesi()), "proje_sayisi": len(pr),
                                   "son_projeler": [{k: v for k, v in x.items() if not k.startswith("_")} for x in pr[:6]],
                                   "cikti_sayisi": len(ciktilar_listesi()), "kok": str(KOK)})
            if yol == "/api/markalar":
                return self._json(markalar_listesi())
            m = re.fullmatch(r"/api/marka/([a-z0-9-]+)", yol)
            if m:
                d = marka_detay(m.group(1))
                if d:
                    d["projeler"] = [{k: v for k, v in x.items() if not k.startswith("_")} for x in d["projeler"]]
                return self._json(d) if d else self._hata(404, "Marka yok")
            if yol == "/api/projeler":
                return self._json([{k: v for k, v in x.items() if not k.startswith("_")} for x in projeler_listesi()])
            m = re.fullmatch(r"/api/proje/([a-z0-9-]+)/([a-z0-9-]+)", yol)
            if m:
                d = proje_detay(*m.groups())
                return self._json(d) if d else self._hata(404, "Proje yok")
            m = re.fullmatch(r"/api/kontrol/([a-z0-9-]+)/([a-z0-9-]+)", yol)
            if m:
                p = proje_klasoru(*m.groups())
                if not p:
                    return self._hata(404, "Proje yok")
                arg = [goreli(p)] + (["--asama", q["asama"]] if q.get("asama") in ("storyboard", "kareler", "uretim", "kurgu") else [])
                return self._json(betik("kontrol.py", *arg))
            if yol == "/api/ses-kontrol":
                p = guvenli_yol(q.get("yol", ""))
                if not p or p.suffix.lower() not in (".mp4", ".mov", ".wav", ".mp3", ".m4a") or not p.is_file():
                    return self._hata(400, "Geçersiz video")
                r = betik("ses_kontrol.py", goreli(p))
                return self._json({"kod": r["kod"], "sonuc": json_oku_metin(r["cikti"]), "hata": r["hata"][-800:]})
            if yol == "/api/efektler":
                return self._json([{"tur": k, "ne": v[1]} for k, v in TURLER.items()])
            if yol == "/api/muzik-tarzlari":
                return self._json([{"tarz": k, "ad": v["ad"], "ne": v["ne_zaman"], "bpm": v["bpm"]} for k, v in TARZLAR.items()])
            if yol == "/api/muzik.wav":
                tarz = q.get("tarz", "")
                if tarz not in TARZLAR:
                    return self._hata(400, "Bilinmeyen tarz")
                tohum = int(q["tohum"]) if q.get("tohum", "").isdigit() else 1
                sure = int(q["sure"]) if q.get("sure", "").isdigit() else 12
                anahtar = (tarz, min(tohum, 999), max(4, min(sure, 30)))
                govde = _muzik_onbellek.get(anahtar)
                if govde is None:
                    tampon = io.BytesIO()
                    wav_yaz(tampon, muzik_uret(anahtar[0], anahtar[2], (), anahtar[1])[0])
                    govde = tampon.getvalue()
                    if len(_muzik_onbellek) > 12:
                        _muzik_onbellek.pop(next(iter(_muzik_onbellek)))
                    _muzik_onbellek[anahtar] = govde
                self.send_response(200)
                self.send_header("Content-Type", "audio/wav")
                self.send_header("Content-Length", str(len(govde)))
                self.send_header("Cache-Control", "max-age=3600")
                self.end_headers()
                self.wfile.write(govde)
                return
            if yol == "/api/efekt.wav":
                tur = q.get("tur", "")
                if tur not in TURLER:
                    return self._hata(400, "Bilinmeyen tür")
                tohum = int(q["tohum"]) if q.get("tohum", "").isdigit() else 1
                tampon = io.BytesIO()
                wav_yaz(tampon, efekt_uret(tur, tohum=tohum))
                govde = tampon.getvalue()
                self.send_response(200)
                self.send_header("Content-Type", "audio/wav")
                self.send_header("Content-Length", str(len(govde)))
                self.send_header("Cache-Control", "max-age=3600")
                self.end_headers()
                self.wfile.write(govde)
                return
            if yol == "/api/ciktilar":
                return self._json(ciktilar_listesi())
            if yol == "/api/belgeler":
                return self._json(belgeler())
            if yol == "/api/belge":
                metin = belge_oku(q.get("yol", ""))
                return self._json({"yol": q.get("yol"), "metin": metin}) if metin is not None else self._hata(404, "Belge yok")
            return self._hata(404, "Bulunamadı")
        except Exception as e:  # arayüz çökmesin, hatayı göstersin
            return self._hata(500, f"{type(e).__name__}: {e}")

    def do_POST(self):
        if not self._yerel_mi():
            return self._hata(403, "Sadece bu bilgisayardan erişilebilir")
        koken = self.headers.get("Origin")
        if koken and not re.fullmatch(r"https?://(127\.0\.0\.1|localhost|\[::1\])(:\d+)?", koken):
            return self._hata(403, "Başka siteden istek kabul edilmez")
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            return self._hata(415, "JSON bekleniyor")
        uzunluk = int(self.headers.get("Content-Length") or 0)
        if uzunluk > 200_000:
            return self._hata(413, "İstek çok büyük")
        try:
            veri = json.loads(self.rfile.read(uzunluk).decode("utf-8") or "{}")
        except (json.JSONDecodeError, UnicodeDecodeError):
            return self._hata(400, "Geçersiz JSON")
        yol = urlparse(self.path).path
        m = re.fullmatch(r"/api/not/([a-z0-9-]+)/([a-z0-9-]+)", yol)
        if m:
            metin, hata = not_ekle(*m.groups(), veri)
            return self._json({"geri_bildirim": metin}) if not hata else self._hata(400, hata)
        m = re.fullmatch(r"/api/efektler/([a-z0-9-]+)/([a-z0-9-]+)", yol)
        if m:
            satirlar, hata = efektleri_kaydet(*m.groups(), veri)
            return self._json({"efektler": satirlar}) if not hata else self._hata(400, hata)
        return self._hata(404, "Bulunamadı")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--tarayicisiz", action="store_true", help="tarayıcıyı otomatik açma")
    a = ap.parse_args()
    try:
        sunucu = ThreadingHTTPServer(("127.0.0.1", a.port), Isleyici)
    except OSError:
        sys.exit(f"{a.port} numaralı kapı kullanımda. Arayüz zaten açık olabilir: http://127.0.0.1:{a.port} "
                 f"ya da başka bir kapı dene: --port {a.port + 1}")
    adres = f"http://127.0.0.1:{a.port}"
    print(f"Hakan Yazıcı Video Agent açık: {adres}  (kapatmak için Ctrl+C)", flush=True)
    if not a.tarayicisiz:
        threading.Timer(0.6, lambda: webbrowser.open(adres)).start()
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        print("\nArayüz kapatıldı.")


if __name__ == "__main__":
    main()
