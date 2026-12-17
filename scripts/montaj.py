#!/usr/bin/env python3
"""shots.csv'ye göre seçilen çekimleri kırpar, birleştirir, sesi dengeler, altyazı ekler.

Her sahne için: renders/<secilen_cekim> dosyasının [giris_sn, cikis_sn] aralığı alınır
(cikis_sn boşsa giris_sn + sure_sn, o da yoksa çekimin sonu). Çekimler hedef boyuta
kırpılarak doldurulur (--sigdir ile kenar boşluklu sığdırılır), sesi olmayan çekime sessiz
ses eklenir. gecis=kararma olan sahne kararak biter, sonraki sahne aydınlanarak başlar.

Kullanım:
  python3 scripts/montaj.py projects/ornek-kumru-kahve/tanitim
  python3 scripts/montaj.py projects/ornek-kumru-kahve/tanitim --muzik audio/muzik_v1.mp3 --muzik-seviye 0.2
  python3 scripts/montaj.py projects/ornek-kumru-kahve/tanitim --seslendirme audio/seslendirme_v1.wav --altyazi ayri
  python3 scripts/montaj.py projects/ornek-kumru-kahve/tanitim --kod-muzik sicak --kod-muzik-tohum 2

Kod müziği (--kod-muzik TARZ): müzik dosyası yoksa fon müziği kodla bestelenir (scripts/muzik.py), videonun tam
süresine ve sahne kesmelerine oturtulur, audio/kod_muzik_vN.wav olarak saklanır. Tarzlar: python3 scripts/muzik.py liste.

Ses efektleri: projede audio/efektler.csv varsa (kolonlar: zaman,tur,seviye_db,tohum,not) her satırdaki efekt
kodla üretilip o saniyeye yerleştirilir. zaman: saniye (3.5), sahne başı (S02), sahneye göre (S02-0.25, S03+1.2)
ya da videonun sonuna göre (son-1.5). Türler: python3 scripts/efekt.py liste. --efektsiz ile kapatılır.

Ses iki ayrı adımda hazırlanır: önce müzik + seslendirme + efekt + klip sesi karıştırılıp iki geçişli loudnorm ile
-14 LUFS'a getirilir ve tam video süresine kesilir, sonra görüntüyle birleştirilir. (Loudnorm görüntüyle aynı
ffmpeg grafiğinde çalışınca sesin sonu kesilebiliyor.) Bitince ses_kontrol.py çalışır, sonucu rapora yazılır.

Çıktılar (N otomatik artar):
  edit/<proje>_vN.mp4, edit/<proje>_vN.srt, edit/<proje>_vN_rapor.md, edit/<proje>_vN_kontak.png, edit/<proje>_vN_dalga.png
"""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from efekt import efekt_uret, tur_adi  # noqa: E402
from muzik import TARZLAR, muzik_uret, tarz_adi  # noqa: E402
from kare_cek import kontak_sayfasi  # noqa: E402
from ortak import (araclari_kontrol_et, brief_hedefleri, csv_oku, ffmpeg, hata,  # noqa: E402
                   medya_bilgisi, proje_yolu, sayi, sonraki_surum, zaman_damgasi)
from ses_dsp import wav_yaz  # noqa: E402
from ses_kontrol import denetle, yukseklik_olc  # noqa: E402

KARARMA_SN = 0.25
EFEKT_SEVIYE_DB = -12.0  # efektler hissedilir, bağırmaz
EFEKT_ARALIK_SN = 0.25   # iki efekt arasında en az bu kadar


def yazi_tipi_adi():
    if Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf").exists():
        return "DejaVu Sans"
    if platform.system() == "Darwin":
        return "Arial"
    return "Sans"


def segmentleri_topla(proje, satirlar, uyarilar):
    segler = []
    for s in satirlar:
        sid = s.get("shot_id", "?")
        cekim = s.get("secilen_cekim", "")
        if not cekim:
            uyarilar.append(f"{sid}: seçilmiş çekim yok, atlandı")
            continue
        yol = proje / "renders" / cekim
        if not yol.exists():
            hata(f"{sid}: çekim dosyası yok: renders/{cekim}")
        bilgi = medya_bilgisi(yol)
        giris = sayi(s.get("giris_sn"), 0.0)
        plan = sayi(s.get("sure_sn"))
        cikis = sayi(s.get("cikis_sn"))
        if cikis is None:
            cikis = min(bilgi["sure"], giris + plan) if plan else bilgi["sure"]
        if cikis > bilgi["sure"]:
            uyarilar.append(f"{sid}: cikis_sn {cikis} çekim süresini aşıyor, {bilgi['sure']:.2f} sn'ye çekildi")
            cikis = bilgi["sure"]
        if cikis - giris < 0.2:
            hata(f"{sid}: kurguya girecek süre çok kısa ({cikis - giris:.2f} sn); giris_sn/cikis_sn'yi kontrol et")
        segler.append({
            "shot": sid, "yol": yol, "cekim": cekim, "giris": giris, "cikis": cikis,
            "uzunluk": cikis - giris, "bilgi": bilgi, "gecis": s.get("gecis") or "kesme",
            "altyazi": s.get("altyazi", ""),
        })
    if not segler:
        hata("Kurguya girecek hiç sahne yok (shots.csv'de secilen_cekim dolu satır yok).")
    return segler


def segment_hazirla(seg, cikti, gen, yuk, fps, sigdir, klip_ses, kararak_basla, kararak_bit):
    L = seg["uzunluk"]
    vf = ([f"scale={gen}:{yuk}:force_original_aspect_ratio=decrease",
           f"pad={gen}:{yuk}:(ow-iw)/2:(oh-ih)/2:color=black"] if sigdir else
          [f"scale={gen}:{yuk}:force_original_aspect_ratio=increase", f"crop={gen}:{yuk}"])
    vf += ["setsar=1", f"fps={fps}", "format=yuv420p"]
    af = ["aresample=48000", "aformat=sample_fmts=fltp:channel_layouts=stereo", f"volume={klip_ses}"]
    if kararak_basla:
        vf.append(f"fade=t=in:st=0:d={KARARMA_SN}")
        af.append(f"afade=t=in:st=0:d={KARARMA_SN}")
    if kararak_bit:
        vf.append(f"fade=t=out:st={max(0.0, L - KARARMA_SN):.3f}:d={KARARMA_SN}")
        af.append(f"afade=t=out:st={max(0.0, L - KARARMA_SN):.3f}:d={KARARMA_SN}")

    arg = ["-ss", f"{seg['giris']:.3f}", "-t", f"{L:.3f}", "-i", str(seg["yol"])]
    if seg["bilgi"]["ses_var"]:
        ses_haritasi = "0:a:0"
    else:
        arg += ["-f", "lavfi", "-t", f"{L:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        ses_haritasi = "1:a:0"
    arg += ["-map", "0:v:0", "-map", ses_haritasi, "-vf", ",".join(vf), "-af", ",".join(af),
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", f"{L:.3f}", str(cikti)]
    ffmpeg(arg)


def efekt_zamani(deger, segler, toplam):
    """'3.5', 'S02', 'S02-0.25', 'S03+1.2', 'son', 'son-1.5' → saniye (bulunamazsa None)."""
    d = str(deger or "").strip().replace(",", ".").replace(" ", "")
    if not d:
        return None
    m = re.fullmatch(r"([A-Za-z][\w-]*?)([+-]\d+(?:\.\d+)?)?", d)
    if m and not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", d):
        ad, fark = m.group(1), float(m.group(2) or 0)
        if ad.lower() == "son":
            return toplam + fark
        for seg in segler:
            if seg["shot"].lower() == ad.lower():
                return seg["baslangic"] + fark
        return None
    try:
        return float(d)
    except ValueError:
        return None


def efektleri_oku(yol, segler, toplam, uyarilar):
    if not yol or not yol.exists():
        return []
    _, satirlar = csv_oku(yol)
    efektler = []
    for no, s in enumerate(satirlar, start=2):
        if not any((v or "").strip() for v in s.values()):
            continue
        tur = tur_adi(s.get("tur"))
        if tur is None:
            hata(f"{yol.name} satır {no}: bilinmeyen efekt türü '{s.get('tur')}' (liste: python3 scripts/efekt.py liste)")
        zaman = efekt_zamani(s.get("zaman"), segler, toplam)
        if zaman is None:
            hata(f"{yol.name} satır {no}: zaman anlaşılamadı '{s.get('zaman')}' (ör. 3.5, S02, S02-0.25, son-1)")
        if zaman < 0:
            uyarilar.append(f"efekt satır {no} ({tur}) videodan önce başlıyordu, 0 sn'ye alındı")
            zaman = 0.0
        if zaman >= toplam - 0.05:
            uyarilar.append(f"efekt satır {no} ({tur}) video bittikten sonra, atlandı")
            continue
        tohum = int(sayi(s.get("tohum"), no))
        efektler.append({"satir": no, "tur": tur, "zaman": zaman, "seviye": sayi(s.get("seviye_db"), EFEKT_SEVIYE_DB),
                         "tohum": tohum, "not": s.get("not", "")})
    efektler.sort(key=lambda e: e["zaman"])
    for onceki, sonraki in zip(efektler, efektler[1:]):
        if sonraki["zaman"] - onceki["zaman"] < EFEKT_ARALIK_SN:
            uyarilar.append(f"{onceki['zaman']:.2f} ve {sonraki['zaman']:.2f} sn'deki efektler çok yakın "
                            f"({EFEKT_ARALIK_SN} sn'den az): üst üste binip kalabalık duyulur")
    tekrar = {}
    for e in efektler:
        anahtar = (e["tur"], e["tohum"])
        tekrar[anahtar] = tekrar.get(anahtar, 0) + 1
    for (tur, tohum), adet in tekrar.items():
        if adet > 1:
            uyarilar.append(f"'{tur}' efekti {adet} kez aynı tohumla ({tohum}) çalıyor: tekrar eden ses aynı duyulmasın, "
                            "tohumu değiştir")
    return efektler


def altyazi_metni(metin):
    # " | " satır sonu demektir; ASS'de süslü parantez komut başlatır, onları yumuşat
    return metin.replace("{", "(").replace("}", ")").strip()


def ass_zaman(sn):
    cs = int(round(max(0.0, sn) * 100))
    return f"{cs // 360000}:{(cs // 6000) % 60:02d}:{(cs // 100) % 60:02d}.{cs % 100:02d}"


def altyazilari_yaz(olaylar, srt_yolu, ass_yolu, gen, yuk):
    srt = []
    for i, (bas, son, metin) in enumerate(olaylar, start=1):
        satirlar = [p.strip() for p in altyazi_metni(metin).split("|")]
        srt.append(f"{i}\n{zaman_damgasi(bas)} --> {zaman_damgasi(son)}\n" + "\n".join(satirlar) + "\n")
    srt_yolu.write_text("\n".join(srt), encoding="utf-8")

    fs = round(yuk * 0.042)
    stil = (f"Style: Default,{yazi_tipi_adi()},{fs},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,"
            f"-1,0,0,0,100,100,0,0,1,{max(2, round(yuk * 0.0026))},{max(1, round(yuk * 0.001))},2,"
            f"{round(gen * 0.08)},{round(gen * 0.08)},{round(yuk * 0.18)},1")
    ass = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {gen}", f"PlayResY: {yuk}",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        stil, "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for bas, son, metin in olaylar:
        satir = "\\N".join(p.strip() for p in altyazi_metni(metin).split("|"))
        ass.append(f"Dialogue: 0,{ass_zaman(bas)},{ass_zaman(son)},Default,,0,0,0,,{satir}")
    ass_yolu.write_text("\n".join(ass) + "\n", encoding="utf-8")


def ses_filtresi(girisler, toplam, muzik_seviye, loudnorm, efektler=()):
    """Klip sesi + (müzik) + (seslendirme) + (efektler) karışımı için filter_complex üretir.

    Çıkış [aout]: 48 kHz stereo, tam olarak `toplam` saniye (eksikse sessizlikle doldurulur, fazlası kesilir).
    """
    parcalar = ["[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[k]"]
    etiketler = ["[k]"]
    if "muzik" in girisler:
        i = girisler["muzik"]
        bitis = max(0.0, toplam - 1.0)
        parcalar.append(
            f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"atrim=0:{toplam:.3f},asetpts=PTS-STARTPTS,volume={muzik_seviye},"
            f"afade=t=in:st=0:d=0.5,afade=t=out:st={bitis:.3f}:d=1[m]")
        etiketler.append("[m]")
    if "seslendirme" in girisler:
        i = girisler["seslendirme"]
        parcalar.append(
            f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"apad,atrim=0:{toplam:.3f},asetpts=PTS-STARTPTS[s]")
        etiketler.append("[s]")
    for k, e in enumerate(efektler):
        ms = int(round(e["zaman"] * 1000))
        parcalar.append(
            f"[{e['giris']}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"volume={e['seviye']:g}dB,adelay={ms}:all=1[e{k}]")
        etiketler.append(f"[e{k}]")
    if len(etiketler) > 1:
        parcalar.append("".join(etiketler) + f"amix=inputs={len(etiketler)}:normalize=0:duration=first[karisim]")
    else:
        parcalar.append("[k]anull[karisim]")
    son = f"{loudnorm}," if loudnorm else ""
    parcalar.append(f"[karisim]{son}aresample=48000,apad,atrim=0:{toplam:.3f},asetpts=PTS-STARTPTS[aout]")
    return ";".join(parcalar)


def loudnorm_olc(giris_argumanlari, girisler, toplam, muzik_seviye, lufs, efektler=()):
    filtre = ses_filtresi(girisler, toplam, muzik_seviye,
                          f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json", efektler)
    komut = ["ffmpeg", "-hide_banner", "-nostats"] + giris_argumanlari + [
        "-filter_complex", filtre, "-map", "[aout]", "-f", "null", "-"]
    sonuc = subprocess.run(komut, capture_output=True, text=True)
    if sonuc.returncode != 0:
        hata("Ses ölçümü başarısız:\n" + sonuc.stderr[-3000:])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", sonuc.stderr, re.S)
    if not m:
        return None
    veri = json.loads(m.group(0))
    try:
        if float(veri["input_i"]) < -70:
            return None  # neredeyse sessiz: normalize etme
    except ValueError:
        return None  # -inf
    return (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={veri['input_i']}:"
            f"measured_TP={veri['input_tp']}:measured_LRA={veri['input_lra']}:"
            f"measured_thresh={veri['input_thresh']}:offset={veri['target_offset']}:linear=true")


def ses_hedefe_getir(wav, lufs, uyarilar, tur_sayisi=3):
    """loudnorm hedefi tutturamadıysa (ör. tepe sınırı yüzünden): ölç, kazanç ekle, sınırla, yeniden ölç."""
    for _ in range(tur_sayisi):
        olculen, _tepe, _ = yukseklik_olc(wav)
        if olculen is None or abs(olculen - lufs) <= 0.5:
            return
        gecici = wav.with_name("ses_duzeltme.wav")
        ffmpeg(["-i", str(wav), "-af", f"volume={lufs - olculen:.2f}dB,alimiter=limit=0.79:level=false:attack=5:release=60",
                "-c:a", "pcm_s16le", "-ar", "48000", str(gecici)])
        gecici.replace(wav)
    olculen, _tepe, _ = yukseklik_olc(wav)
    if olculen is not None and abs(olculen - lufs) > 1.0:
        uyarilar.append(f"Ses {olculen:.1f} LUFS'ta kaldı (hedef {lufs:g}): sınırlayıcı daha fazla yükseltmeye izin vermedi")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proje")
    ap.add_argument("--boyut", help="GENxYÜK, ör. 1080x1920 (varsayılan: brief.md)")
    ap.add_argument("--fps", type=int, help="kare hızı (varsayılan: brief.md, yoksa 30)")
    ap.add_argument("--sigdir", action="store_true", help="kırpmak yerine kenar boşluğuyla sığdır")
    ap.add_argument("--altyazi", choices=["yak", "ayri", "yok"], default="yak")
    ap.add_argument("--muzik", help="müzik dosyası (proje klasörüne göre ya da mutlak yol)")
    ap.add_argument("--kod-muzik", metavar="TARZ", help="müzik dosyası yerine kodla fon müziği üret: " + ", ".join(TARZLAR))
    ap.add_argument("--kod-muzik-tohum", type=int, default=1, help="aynı tarzda farklı müzik için 1, 2, 3 ...")
    ap.add_argument("--muzik-seviye", type=float, help="müzik seviyesi (varsayılan 0.2, seslendirmeyle 0.12)")
    ap.add_argument("--seslendirme", help="seslendirme dosyası (videonun başından itibaren çalar)")
    ap.add_argument("--klip-ses", type=float, help="çekimlerin kendi ses seviyesi (varsayılan 1.0, seslendirmeyle 0.4)")
    ap.add_argument("--lufs", type=float, default=-14.0, help="hedef ses yüksekliği (varsayılan -14)")
    ap.add_argument("--efektler", help="efekt listesi (varsayılan: audio/efektler.csv, varsa)")
    ap.add_argument("--efektsiz", action="store_true", help="efekt listesini yok say")
    a = ap.parse_args()

    araclari_kontrol_et()
    proje = proje_yolu(a.proje)
    hedef = brief_hedefleri(proje)
    boyut = a.boyut or hedef["boyut"]
    m = re.fullmatch(r"(\d+)x(\d+)", boyut)
    if not m:
        hata(f"--boyut GENxYÜK biçiminde olmalı (gelen: {boyut})")
    gen, yuk = int(m.group(1)), int(m.group(2))
    fps = a.fps or hedef["fps"] or 30

    def dosya(yol):
        if not yol:
            return None
        p = Path(yol).expanduser()
        p = p if p.is_absolute() else proje / p
        if not p.exists():
            hata(f"Dosya bulunamadı: {p}")
        return p

    muzik, seslendirme = dosya(a.muzik), dosya(a.seslendirme)
    kod_tarz = None
    if a.kod_muzik:
        if muzik:
            hata("--muzik ile --kod-muzik birlikte kullanılamaz")
        kod_tarz = tarz_adi(a.kod_muzik)
        if not kod_tarz:
            hata(f"Bilinmeyen müzik tarzı: {a.kod_muzik} (liste: {', '.join(TARZLAR)})")
    klip_ses = a.klip_ses if a.klip_ses is not None else (0.4 if seslendirme else 1.0)
    muzik_seviye = a.muzik_seviye if a.muzik_seviye is not None else (0.12 if seslendirme else 0.2)

    uyarilar = []
    _, satirlar = csv_oku(proje / "shots.csv")
    segler = segmentleri_topla(proje, satirlar, uyarilar)

    edit = proje / "edit"
    edit.mkdir(exist_ok=True)
    surum = sonraki_surum(edit, proje.name)
    temel = edit / f"{proje.name}_v{surum}"
    cikti = temel.with_suffix(".mp4")

    gecici = Path(tempfile.mkdtemp(prefix="montaj_"))
    try:
        # 1) Her sahneyi aynı biçime getir
        liste, olaylar, zaman = [], [], 0.0
        for k, seg in enumerate(segler):
            kararak_basla = k > 0 and segler[k - 1]["gecis"] == "kararma"
            kararak_bit = seg["gecis"] == "kararma"
            parca = gecici / f"seg_{k:03d}.mp4"
            segment_hazirla(seg, parca, gen, yuk, fps, a.sigdir, klip_ses, kararak_basla, kararak_bit)
            gercek = medya_bilgisi(parca)["sure"]
            seg["baslangic"], seg["gercek"] = zaman, gercek
            if seg["altyazi"]:
                olaylar.append((zaman + 0.1, zaman + gercek - 0.1, seg["altyazi"]))
            zaman += gercek
            liste.append(f"file '{parca.name}'")
        toplam = zaman

        # 1b) Kod müziği: tam süreye ve sahne kesmelerine kilitli
        kod_muzik_plan = None
        if kod_tarz:
            sinyal, kod_muzik_plan = muzik_uret(kod_tarz, toplam, [sg["baslangic"] for sg in segler[1:]],
                                                a.kod_muzik_tohum, logo=True)
            muzik = proje / "audio" / f"kod_muzik_v{surum}.wav"
            wav_yaz(muzik, sinyal)
        (gecici / "liste.txt").write_text("\n".join(liste) + "\n", encoding="utf-8")

        # 2) Altyazılar
        srt_yolu = temel.with_suffix(".srt")
        if olaylar and a.altyazi != "yok":
            altyazilari_yaz(olaylar, srt_yolu, gecici / "altyazi.ass", gen, yuk)
        elif a.altyazi != "yok":
            uyarilar.append("shots.csv'de altyazı metni yok, altyazı eklenmedi")

        # 3) Efektler (audio/efektler.csv): kodla üret, saniyesine yerleştir
        efekt_yolu = None if a.efektsiz else (dosya(a.efektler) if a.efektler else proje / "audio" / "efektler.csv")
        efektler = efektleri_oku(efekt_yolu, segler, toplam, uyarilar)

        # 4) Ses: karışım + iki geçişli loudnorm, tam video süresinde ayrı bir WAV'a (görüntüden bağımsız)
        giris_arg = ["-f", "concat", "-safe", "0", "-i", "liste.txt"]
        girisler = {}
        if muzik:
            giris_arg += ["-stream_loop", "-1", "-i", str(muzik)]
            girisler["muzik"] = len(girisler) + 1
        if seslendirme:
            giris_arg += ["-i", str(seslendirme)]
            girisler["seslendirme"] = len(girisler) + 1
        for k, e in enumerate(efektler):
            wav = gecici / f"efekt_{k:03d}.wav"
            wav_yaz(wav, efekt_uret(e["tur"], tohum=e["tohum"]))
            giris_arg += ["-i", wav.name]
            e["giris"] = len(girisler) + 1 + k
        sadece_efekt = (efektler and not muzik and not seslendirme
                        and not any(sg["bilgi"]["ses_var"] for sg in segler))

        eski_dizin = Path.cwd()
        os.chdir(gecici)  # concat listesi, efektler ve altyazı dosyası göreli yolla okunur
        try:
            if sadece_efekt:
                loudnorm = "alimiter=limit=0.84:level=false"
                uyarilar.append("Videoda müzik ya da seslendirme yok, sadece efektler var: efektler yükseltilmedi. "
                                "Müzik ya da seslendirme ekle (sessiz arka plan izleyiciyi kaybettirir).")
            else:
                loudnorm = loudnorm_olc(giris_arg, girisler, toplam, muzik_seviye, a.lufs, efektler)
                if loudnorm is None:
                    uyarilar.append("Ses neredeyse sessiz; ses yüksekliği normalize edilmedi")
            ffmpeg(giris_arg + ["-filter_complex", ses_filtresi(girisler, toplam, muzik_seviye, loudnorm, efektler),
                                "-map", "[aout]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", "ses.wav"])
            if loudnorm and not sadece_efekt:
                ses_hedefe_getir(Path("ses.wav"), a.lufs, uyarilar)

            # 5) Görüntü (+ yakılmış altyazı) ve hazır sesi birleştir
            yak = a.altyazi == "yak" and olaylar
            video_giris = ["-f", "concat", "-safe", "0", "-i", "liste.txt", "-i", "ses.wav"]
            if yak:
                video_arg = ["-filter_complex", "[0:v]subtitles=altyazi.ass[vout]", "-map", "[vout]",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"]
            else:
                video_arg = ["-map", "0:v:0", "-c:v", "copy"]
            ffmpeg(video_giris + video_arg + ["-map", "1:a:0", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                                              "-t", f"{toplam:.3f}", "-movflags", "+faststart", str(cikti)])
        finally:
            os.chdir(eski_dizin)
    finally:
        shutil.rmtree(gecici, ignore_errors=True)

    # 6) Ölçüm, ses kontrolü, kontak sayfası ve rapor
    son = medya_bilgisi(cikti)
    kontrol = denetle(cikti, a.lufs, -1.0, dalga=True)
    ses = {"lufs": kontrol["olcum"]["lufs"], "tepe_dbtp": kontrol["olcum"]["tepe_dbtp"]}
    kontak = temel.parent / f"{temel.name}_kontak.png"
    kontak_sayfasi(cikti, son, 8, kontak)
    if hedef["sure"] and abs(son["sure"] - hedef["sure"]) > 1.0:
        uyarilar.append(f"Toplam süre {son['sure']:.2f} sn, brief hedefi {hedef['sure']:.0f} sn")

    altyazi_durumu = {"yak": "videoya yakıldı + ayrı .srt", "ayri": "ayrı .srt dosyası", "yok": "yok"}[a.altyazi]
    if not olaylar:
        altyazi_durumu = "yok (metin yok)"
    rapor = [
        f"# Montaj raporu: {proje.name} v{surum}", "",
        f"- Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- Çıktı: edit/{cikti.name}",
        f"- Süre: {son['sure']:.2f} sn" + (f" (hedef {hedef['sure']:.0f} sn)" if hedef["sure"] else ""),
        f"- Boyut: {son['genislik']}x{son['yukseklik']} · {son['fps']:g} fps · "
        + ("kenar boşluklu sığdırma" if a.sigdir else "kırparak doldurma"),
        f"- Ses: {ses['lufs'] if ses and ses['lufs'] is not None else '?'} LUFS, "
        f"tepe {ses['tepe_dbtp'] if ses and ses['tepe_dbtp'] is not None else '?'} dBTP (hedef {a.lufs:g} LUFS)",
        f"- Klip sesi: {klip_ses:g} · Müzik: {muzik.name + f' ({muzik_seviye:g})' if muzik else 'yok'} · "
        f"Seslendirme: {seslendirme.name if seslendirme else 'yok'} · Efekt: {len(efektler)}",
        *([f"- Kod müziği: {kod_muzik_plan['tarz']} · tohum {kod_muzik_plan['tohum']} · {kod_muzik_plan['bpm']:g} bpm · "
           f"{len(kod_muzik_plan['vuruslar'])} kesme vuruşu · ses logosu {'var' if kod_muzik_plan['logo'] else 'yok'}"]
          if kod_muzik_plan else []),
        f"- Altyazı: {altyazi_durumu}",
        f"- Kontak sayfası: edit/{kontak.name}", "",
        "## Zaman çizelgesi", "",
        "| # | Sahne | Çekim | Giriş | Çıkış | Süre | Başlangıç | Geçiş | Altyazı |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for k, s in enumerate(segler, start=1):
        rapor.append(f"| {k} | {s['shot']} | {s['cekim']} | {s['giris']:.2f} | {s['cikis']:.2f} | "
                     f"{s['gercek']:.2f} | {s['baslangic']:.2f} | {s['gecis']} | {s['altyazi'].replace('|', '/') or '-'} |")
    if efektler:
        rapor += ["", "## Efektler", "", "| Zaman | Tür | Seviye (dB) | Tohum | Not |", "|---|---|---|---|---|"]
        rapor += [f"| {e['zaman']:.2f} | {e['tur']} | {e['seviye']:g} | {e['tohum']} | {e['not'] or '-'} |" for e in efektler]
    rapor += ["", "## Ses kontrolü", "",
              f"- Sonuç: {'GEÇTİ' if kontrol['gecti'] else 'GEÇMEDİ (teslim etme)'}",
              f"- Ses {kontrol['olcum'].get('ses_sn') or 0:.2f} sn, görüntü {kontrol['olcum'].get('video_sn') or 0:.2f} sn"]
    rapor += [f"- HATA: {h}" for h in kontrol["hatalar"]] + [f"- Uyarı: {u}" for u in kontrol["uyarilar"]]
    if kontrol["olcum"].get("dalga"):
        rapor.append(f"- Ses dalgası: edit/{Path(kontrol['olcum']['dalga']).name}")
    rapor += ["", "## Uyarılar", ""] + ([f"- {u}" for u in uyarilar] or ["- yok"])
    (temel.parent / f"{temel.name}_rapor.md").write_text("\n".join(rapor) + "\n", encoding="utf-8")

    print(json.dumps({
        "cikti": str(cikti), "sure_sn": round(son["sure"], 3),
        "boyut": f"{son['genislik']}x{son['yukseklik']}", "fps": son["fps"],
        "lufs": ses["lufs"] if ses else None, "tepe_dbtp": ses["tepe_dbtp"] if ses else None,
        "altyazi": str(srt_yolu) if olaylar and a.altyazi != "yok" else None,
        "rapor": str(temel.parent / f"{temel.name}_rapor.md"), "kontak": str(kontak),
        "efekt_sayisi": len(efektler),
        "kod_muzik": kod_muzik_plan,
        "ses_kontrol": {"gecti": kontrol["gecti"], "hatalar": kontrol["hatalar"], "uyarilar": kontrol["uyarilar"]},
        "uyarilar": uyarilar,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
