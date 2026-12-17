---
name: marka
description: Video Lab'da marka kitlerini yönetir: yeni marka ya da müşteri ekler, markalar arasında geçiş yapar, markaları ve projelerini listeler, bir markanın rengini, logosunu ya da ses tonunu günceller. Ajanslar birden fazla müşteriyi aynı klasörde bu skill'le yönetir.
---

# Marka yönetimi

Her marka `brands/<slug>/` altında bir marka kitidir; o markanın projeleri `projects/<slug>/` altında durur. Ajans kullanıcıları için her müşteri bir markadır. Aktif marka `ayarlar.json`'daki `aktif_marka`'dır: yeni projeler bu markayla açılır.

## Markaları listele

`python3 scripts/markalar.py` çalıştır ve kullanıcıya sade bir liste ver: marka adı, kaç proje, yarım kalan var mı, aktif olan hangisi. Örnek markayı (`ornek: true`) ayrıca belirt.

## Markaya geç

Kullanıcı "X markasına geç", "X müşterisi için video" derse:

1. `python3 scripts/markalar.py --json` ile slug'ı bul (ad benzerliğiyle; emin değilsen iki seçenek sun).
2. `python3 scripts/markalar.py --aktif <slug>`.
3. Tek cümle: "Artık <Ad> için çalışıyoruz."

Kullanıcı bir video isteğinde marka adı geçiriyorsa (ör. "Kumru Kahve için kampanya videosu"), aktif markayı değiştirmeden o projeyi `--marka <slug>` ile aç.

## Yeni marka

1. Markanın adını al. Web sitesi varsa: `python3 scripts/yeni_marka.py "<Ad>" --site <adres>`. Yoksa: `python3 scripts/yeni_marka.py "<Ad>"`.
2. Site çekildiyse `referans/` altındaki ekran görüntülerine ve `referans/cikarim.json`'a bak: asıl logo hangisi, ana renkler hangileri, yazı tipi ne. Bulduklarını kullanıcıya tek mesajda göster ve "doğru mu?" diye sor.
3. Eksikleri tek tek sor (her mesajda bir soru, kullanıcı "bilmiyorum" derse makul bir varsayılan seç ve söyle):
   - Logo: `brands/<slug>/logo/` klasörünü kullanıcı için aç (macOS `open`, Windows `start`) ve dosyayı oraya koymasını iste. SVG ya da şeffaf PNG en iyisi. Logo yoksa markanın adını markanın yazı tipiyle yazan bir yazı logosu yap.
   - Renkler: ana renk ve vurgu rengi (hex bilmiyorsa "lacivert ve turuncu" gibi tarif yeterli; sen hex seç ve göster).
   - Ne satıyor, kime satıyor (2-3 ürün ya da hizmet adı).
   - Hitap: siz mi sen mi; ses tonu (samimi, kurumsal, eğlenceli, lüks ...).
   - Videonun sonundaki çağrı ve iletişim bilgisi (telefon, Instagram, site, adres). Bunlar sadece kullanıcının verdiği haliyle yazılır.
4. `marka.json`'u doldur: `renk` (ink, accent, paper, warm, muted, line; kontrast oranını hesapla, yazı-zemin en az 4.5:1), `yazi_tipi` (`vendor/fonts/` içinden; markanın yazı tipi açık lisanslıysa npm'den `@fontsource-variable/<ad>` ile `vendor/fonts/` altına indir ve lisansını koy), `logo` (dosya, oran), `ses_tonu`, `urunler`, `kitleler`, `iletisim`.
5. `marka.md`'yi şablondaki başlıklarla doldur. "Higgsfield için stil bloğu"nu İngilizce yaz (Higgsfield kullanılmıyorsa da dursun).
6. Açılış ve kapanış sahnesi: `brands/ornek-kumru-kahve/kod/acilis.html` ve `kumru.js`'i `brands/<slug>/kod/` altına kopyala (`kumru.js`'in adını ör. `<slug>.js` yap); HTML'deki script yolunu `/brands/<slug>/kod/<slug>.js` ve `kumruKur('ornek-kumru-kahve')` çağrısını `kumruKur('<slug>')` olarak değiştir (yoksa sahne örnek markanın kitiyle çizilir). Yazı logosu ve ikinci yazı tipi yoksa `yaziLogo` ve `font2` çağrılarını markaya göre uyarla, metinleri markaya göre değiştir; `node scripts/kod_render.cjs brands/<slug>/kod/acilis.html --cikti brands/<slug>/ornek/acilis.mp4` ile çek, `python3 scripts/kare_cek.py` ile karelerine bak, sonra kullanıcıya göster.
7. Kullanıcı isterse aktif marka yap.

## Marka güncelle

Renk, logo, slogan ya da iletişim değişirse `marka.json` ve `marka.md`'yi birlikte güncelle, `ornek/acilis.mp4`'ü yeniden çek. Devam eden projeler bir sonraki render'da yeni değerleri kullanır; bitmiş videolar değişmez (yeniden çekmek isterse sor).

## Kurallar

- Bir markanın projesinde başka bir markanın rengi, logosu ya da iletişim bilgisi kullanılmaz. Ajans kullanıcısında her projeye başlamadan `brief.md`'deki marka kitinin doğru olduğunu kontrol et.
- Marka kitinde olmayan fiyat, indirim ya da iddia videoya yazılmaz.
- Örnek marka (`brands/ornek-kumru-kahve/`) silinmez, değiştirilmez; yeni markalar için başlangıç noktasıdır. Kullanıcı isterse `ayarlar.json`'da `ornegi_gizle` true yap; `markalar.py` örneği listelemez.
