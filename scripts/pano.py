#!/usr/bin/env python3
"""shots.csv sırasıyla her sahnenin ilk ve son karesini etiketli tek bir panoda toplar.

Kullanıcıya kareleri tek bakışta onaylatmak ve eleştirmenin sahneler arası sürekliliği
görmesi için kullanılır. Karesi olmayan sahne için gri bir yer tutucu konur.

Kullanım:
  python3 scripts/pano.py projects/ornek-kumru-kahve/tanitim
Çıktı: edit/pano_vN.png
"""

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kare_cek import yazi_tipi  # noqa: E402
from ortak import araclari_kontrol_et, csv_oku, ffmpeg, hata, proje_yolu, sonraki_surum  # noqa: E402

KARE_GEN, KARE_YUK = 270, 480


def etiketli_kare(kaynak, etiket, cikti):
    font = yazi_tipi()
    yazi = (f",drawtext=fontfile='{font}':text='{etiket}':x=10:y=10:fontsize=24:"
            "fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=6") if font else ""
    if kaynak:
        ffmpeg(["-i", str(kaynak), "-frames:v", "1", "-vf",
                f"scale={KARE_GEN}:{KARE_YUK}:force_original_aspect_ratio=decrease,"
                f"pad={KARE_GEN}:{KARE_YUK}:(ow-iw)/2:(oh-ih)/2:color=black{yazi}", str(cikti)])
    else:
        ffmpeg(["-f", "lavfi", "-i", f"color=c=0x444444:size={KARE_GEN}x{KARE_YUK}", "-frames:v", "1",
                "-vf", (yazi.lstrip(",") or "null"), str(cikti)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proje")
    a = ap.parse_args()

    araclari_kontrol_et()
    proje = proje_yolu(a.proje)
    _, satirlar = csv_oku(proje / "shots.csv")
    if not satirlar:
        hata("shots.csv'de sahne yok")

    gecici = Path(tempfile.mkdtemp(prefix="pano_"))
    try:
        sira = 0
        for s in satirlar:
            for kolon, ad in (("ilk_kare", "ilk"), ("son_kare", "son")):
                dosya = s.get(kolon, "")
                yol = proje / "frames" / dosya if dosya else None
                if yol and not yol.exists():
                    yol = None
                etiket = f"{s.get('shot_id', '?')} {ad}" + ("" if yol else " (yok)")
                etiketli_kare(yol, etiket, gecici / f"p{sira:03d}.png")
                sira += 1
        sutun = 6 if sira > 6 else sira
        satir = -(-sira // sutun)
        edit = proje / "edit"
        edit.mkdir(exist_ok=True)
        cikti = edit / f"pano_v{sonraki_surum(edit, 'pano')}.png"
        ffmpeg(["-i", str(gecici / "p%03d.png"), "-vf",
                f"tile={sutun}x{satir}:padding=8:margin=8:color=white", "-frames:v", "1", str(cikti)])
    finally:
        shutil.rmtree(gecici, ignore_errors=True)
    print(cikti)


if __name__ == "__main__":
    main()
