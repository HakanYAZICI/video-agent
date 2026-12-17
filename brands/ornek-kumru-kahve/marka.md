# Marka kiti: Kumru Kahve (hayali örnek)

> Bu marka gerçek değildir. Video Lab'ın nasıl çalıştığını göstermek için hazırlandı. Kendi markanı eklemek için Claude'a "yeni marka ekle" yaz; bu kit başlangıç noktası olarak kopyalanabilir.

Değerler: `marka.json`. Açılış ve kapanış sahnesi: `kod/acilis.html`, örnek render `ornek/acilis.mp4`.

## Bir cümlede

Mahalle kahvecisinin sıcaklığı: süt köpüğü zemin, espresso yazı, kiremit vurgu, yavaş yükselen buhar.

## Renkler

| Ad | Hex | Rol | Kontrast |
|---|---|---|---|
| ink | #2A1810 | ana yazı (espresso) | warm üstünde 14.1:1 |
| accent | #B5482A | vurgu, işaret, düğme (kiremit) | paper yazı bunun üstünde 5.2:1; warm üstünde 4.5:1 |
| paper | #FFFBF5 | kart zemini | |
| warm | #F3E9DA | sahne zemini | |
| muted | #6E5A4B | ikincil yazı | warm üstünde 5.4:1 |
| line | #E0D2BE | kart kenarı, çizgi | dekoratif |

## Tipografi

- Başlıklar ve yazı logosu: Playfair Display 700-800 (`vendor/fonts/playfair-display@5.2.8/`, SIL OFL), kodda `M.font2(...)`, `M.punto2(...)`.
- Etiket ve gövde: Manrope 500-800 (`vendor/fonts/manrope@5.3.0/`), `M.font(...)`, `M.punto(...)`.
- Etiketler büyük harf, harf aralığı 0.18 em; başlıklar normal yazım.

## Logo

- İşaret: `logo/kumru-isaret.svg`, yuvarlak kiremit rozet içinde fincan. Açılışta ölçeklenerek girer, buhar çizgileri yukarı süzülür.
- Yazı logosu: "Kumru Kahve", Playfair Display 700, ink rengi. Dosya değil, kodda yazılır.

## Görsel dil

Sıcak krem zemin, yuvarlak köşeli kâğıt kartlar (1.5 px line kenar), bol boşluk. Fotoğraf varsa sıcak tonlu, gün ışığı.

## Hareket dili

Yumuşak ve sakin: yazılar aşağıdan maskeyle yükselir, kartlar hafif taşmayla oturur, buhar sürekli süzülür. Hızlı titreme ve patlama efekti yok (kampanya videosu hariç).

## Ses tonu (metin)

- Hitap: siz. Sakin, sıcak, abartısız.
- Slogan: "Güne bir fincan iyilik."
- Çağrılar: "Bugün bir kahveye bekleriz", "Sıcak bir mola için uğrayın".
- Kaçın: "en iyi", "eşsiz lezzet", "kaliteli hizmet".

## Ürünler ve kitleler

- Filtre kahve: her sabah taze demlenir
- Türk kahvesi: közde, bakır cezvede
- Soğuk demleme: 18 saat bekler, yumuşak içim
- Kitle: işe giderken kahve alan mahalle sakinleri, hafta sonu oturup kitap okuyanlar

## Higgsfield için stil bloğu

```text
[BRAND LOOK] Warm neighbourhood coffee shop, soft morning daylight, cream and espresso brown tones with terracotta accents, shallow depth of field, gentle steam, natural textures (wood, ceramic, linen), calm and unhurried.
No on-screen text, no logos, no watermarks, no UI text.
```

## Kontrol listesi (eleştirmen için)

- Zemin warm, yazı ink; vurgu sadece kiremit.
- Başlıklar Playfair, etiketler Manrope büyük harf.
- Fiyat ve iddia yok.
- Son karede işaret ve yazı logosu birlikte, en az 1.5 sn.
