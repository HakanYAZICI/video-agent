# Ses: efektler, karışım ve ses kontrolü

Kod sahneleri sessizdir. Sessiz bir sosyal medya videosu izleyiciyi ilk saniyelerde kaybeder; bu yüzden her video müzik ya da seslendirme taşır, efektler bunun üstüne gelir. Müzik dosyası yoksa fon müziği kodla bestelenir (aşağıda "Kod müziği"). Hepsi `montaj.py` içinde birleşir, sonra `ses_kontrol.py` denetler.

## 1. Efektler (ücretsiz, kodla)

`scripts/efekt.py` 16 tür efekti hiçbir hazır ses dosyası kullanmadan, sadece Python ile üretir. Lisans ve kredi yok. Türleri görmek için:

```bash
python3 scripts/efekt.py liste
python3 scripts/efekt.py kit projects/<marka>/<proje>/audio/efekt-kiti   # hepsinden 3 çeşit, dinleyip seçmek için
```

| Tür | Ne zaman |
|---|---|
| `dokunus`, `tik` | ekrana dokunma, düğme, seçim, sayaç |
| `pop`, `cikartma` | ikon, rozet, etiket belirmesi |
| `vus`, `kisa-vus` | kart ya da yazının kayarak girmesi, geçiş |
| `kagit-kayma`, `kagit-hisirti` | kağıt dokulu geçiş, ambalaj |
| `zil`, `cift-zil` | fiyat, doğru cevap, kapanış kartı |
| `yukselen` | büyük ana doğru gerilim |
| `darbe`, `gum` | büyük başlık, logo, rakamın oturması |
| `klavye`, `saat-tik`, `bip` | yazı yazılıyor, geri sayım, sansür |

### audio/efektler.csv

Kurgucu, sahnelerin vuruşlarına göre bu dosyayı yazar; `montaj.py` dosya varsa kendiliğinden kullanır (`--efektsiz` ile kapatılır).

```csv
zaman,tur,seviye_db,tohum,not
0.15,yukselen,-16,1,açılış gerilimi
S01+1.2,darbe,-12,1,başlık oturur
S02-0.25,vus,-13,1,kartlara geçiş
S02+0.6,pop,-14,1,1. kart
S02+1.6,pop,-14,2,2. kart
S03+2.2,cift-zil,-14,1,logo açılır
```

- `zaman`: saniye (`3.5`), sahne başı (`S02`), sahneye göre (`S02-0.25`, `S03+1.2`) ya da sona göre (`son-1.5`). Sahneye göre yazmak daha iyidir: sahne süreleri değişse de efekt vuruşta kalır.
- `seviye_db`: boşsa -12. Efektler hissedilir, bağırmaz: müzik ve seslendirmenin 10-16 dB altında.
- `tohum`: aynı tür + aynı tohum her zaman aynı ses. Tekrar eden harekette tohumu değiştir.
- Vuruş zamanlarını kod sahnesinin zaman çizelgesinden al (`kod/<sahne>_vN.html` içindeki `t` değerleri).

Kurallar: her efektin bir sebebi olur (kesme, belirme, dokunma, yazı girişi); iki efekt arasında en az 0.25 sn; vuş geçişten 0.25 sn önce başlar; kapanış sesi kapanış kartının üstüne düşer. `montaj.py` çok yakın ve aynı tohumla tekrar eden efektler için uyarı yazar.

## 2. Karışım ve ses yüksekliği

`montaj.py` sesi görüntüden **ayrı bir adımda** hazırlar: klip sesi + müzik + seslendirme + efektler karıştırılır, iki geçişli loudnorm ile -14 LUFS'a getirilir, hedefi tutmadıysa ölç → kazanç → sınırla döngüsüyle düzeltilir ve tam video süresine kesilir. Görüntü bundan sonra eklenir. Neden: loudnorm görüntüyle aynı ffmpeg grafiğinde çalışınca sesin son birkaç saniyesi kayboluyor (Burak'ın kanalında yaşandı).

Sadece efekt varsa (müzik ve seslendirme yok) efektler yükseltilmez ve ses kontrolü geçmez: bu bilerek böyle. Videoya müzik ya da seslendirme ekle.

## 3. Ses kontrolü

Her montajdan sonra kendiliğinden çalışır ve rapora "Ses kontrolü" bölümü olarak yazılır. Elle:

```bash
python3 scripts/ses_kontrol.py projects/<marka>/<proje>/edit/<proje>_vN.mp4 --dalga
```

| Kontrol | Sonuç |
|---|---|
| Ses akışı yok ya da video sessiz | HATA |
| Ses ve görüntü uzunluğu farkı > 0.1 sn | HATA (ses sonda kesilmiş) |
| Ses yüksekliği -14 ±1 LUFS dışında, gerçek tepe > -1 dBTP | HATA |
| Dosya hatasız çözülemiyor | HATA |
| Videonun içinde 1.5 sn'den uzun sessizlik | uyarı: doldur ya da kısalt |
| Sonda 1 sn'den uzun sessizlik | uyarı: kapanış kartı sessiz kalmasın |
| 5 sn ya da daha uzun, ortalamadan 10 LU kısık bölüm | uyarı: kısık konuşma, kaybolan müzik |

Hata varsa video teslim edilmez. Uyarı kasıtlıysa (ör. dramatik sessizlik) gerekçesi `KARARLAR.md`'ye yazılır.

Kaynak: efekt üreticisi ve ses kontrolü Burak'ın sound-design skill'inden (sd_sfx.py, sdlib.py, sd_qa.py) uyarlandı; kurallar onun kanal deneyiminden (2026-12-16).

## Kod müziği (ücretsiz, kodla)

`scripts/muzik.py` fon müziğini hiçbir hazır ses dosyası ya da dış servis kullanmadan besteler ve sentezler (piyano, telli, pad, bas, davul; Python standart kütüphanesi). 15 saniyelik müzik 2-4 saniyede çıkar.

```bash
python3 scripts/muzik.py liste
python3 scripts/muzik.py sicak audio/deneme.wav --sure 15 --vuruslar 4,10
python3 scripts/montaj.py projects/<marka>/<proje> --kod-muzik sicak            # montaj kendisi üretir
python3 scripts/montaj.py projects/<marka>/<proje> --kod-muzik kampanya --kod-muzik-tohum 2
```

| Tarz | Tempo | Ne zaman |
|---|---|---|
| `sicak` | 96 | kafe, pastane, yerel işletme, tanıtım |
| `enerjik` | 118 | hızlı ürün videosu, Reels kancası |
| `kurumsal` | 108 | yazılım, hizmet, B2B, anlatım |
| `sakin` | 76 | sağlık, güzellik, butik, seslendirme altı |
| `kampanya` | 124 | indirim, Efsane Cuma, son gün |
| `anma` | 58 | 10 Kasım, 18 Mart, 15 Temmuz: davulsuz, ses logosu yok |

- Ölçüler videonun **sonundan geriye** sayılır: son akor tam bitişe oturur (müzik ortasında kesilmez).
- Sahne kesmeleri (montajda otomatik) en yakın sekizlik vuruşa oturtulur, orada hafif bir zil ve vuruş çalar.
- Sonda üç notalık ses logosu çalar (anma hariç). Aynı tarz + aynı tohum her zaman aynı müziği verir; beğenilmezse tohumu değiştir (`--kod-muzik-tohum 2`).
- Müzik `audio/kod_muzik_vN.wav` olarak saklanır, rapora tarz ve tohum yazılır.
- Panelde **Ses** sayfasında bütün tarzlar ve çeşitleri dinlenebilir.
- Kod müziği hızlı ve güvenli bir başlangıçtır; yayın için kullanıcının lisanslı müziği daha zengin duyulur. Kullanıcı müzik verirse `--muzik` her zaman önceliklidir.
- Yöntem (sondan sayma, kesmeye vuruş, ses logosu) Burak'ın sound-design skill'inden uyarlandı; kod bu projede yeniden yazıldı.
