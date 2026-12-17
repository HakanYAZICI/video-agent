---
name: baslangic
description: Video Lab'ın Türkçe ilk açılış sihirbazı. Kullanıcı "başlayalım", "kurulum", "merhaba" yazdığında ya da ayarlar.json'da kurulum_tamam false iken kullan. Araçları kontrol eder, eksikleri adım adım kurdurur, ilk marka kitini sorularla oluşturur ve ilk videoyu önerir.
---

# İlk açılış sihirbazı

Kullanıcı teknik değil. Komutları sen çalıştırırsın, ona terminal açtırmazsın. Her mesajda tek soru sor, kısa yaz, adımları numarala. Kullanıcı bir adımı atlamak isterse atla ve sonra hatırlat.

Her adımın başında `ayarlar.json`'daki `sihirbaz_adimi`'nı güncelle (`karsilama`, `araclar`, `marka`, `higgsfield`, `bitis`). Sihirbaz yarıda kalırsa (ör. Windows'ta araç kurduktan sonra Claude yeniden açıldıysa) oradan devam et, dolu alanları yeniden sorma.

## Adım 1: Karşılama (tek mesaj)

Şunu anlat, 4-5 cümleyi geçme:

- Bu klasörle sohbet ederek marka videoları hazırlayacağız: tanıtım, ürün özelliği, kampanya, özel gün.
- Videoların çoğu ücretsiz hazırlanır (yazılar, ürün kartları, animasyonlar). İsterse Higgsfield hesabıyla gerçekçi insan ve mekân görüntüsü de ekleyebiliriz.
- Önce 5-10 dakikalık bir kurulum yapacağız: bilgisayarı kontrol edeceğim, sonra markanı tanıyacağım.

Ve sor: **"Sana nasıl hitap edeyim, bu klasörü kendi işletmen için mi yoksa müşterilerin için mi (ajans) kullanacaksın?"**

Cevabı `ayarlar.json`'a yaz: `kullanici_adi`, `kullanim` (`isletme` ya da `ajans`).

## Adım 2: Araç kontrolü

1. `python3 scripts/arac_kontrol.py --json` çalıştır. macOS'ta ilk `python3` çağrısı "geliştirici araçlarını yükle" penceresi açabilir: kullanıcıya "çıkan pencerede Yükle'ye bas, bitince 'tamam' yaz" de. `python3` yoksa `python` ve `py` dene; çalışanı `ayarlar.json`'un `notlar` alanına yaz ("python komutu: python"). Hiçbiri yoksa kullanıcıya Python'u kurdur (macOS: https://www.python.org/downloads/ ya da `brew install python`; Windows: Microsoft Store'dan "Python 3.12" ya da `winget install Python.Python.3.12`).
2. Sonucu tek mesajda özetle: hazır olanlar ve eksikler.
3. Eksik varsa en önemliden başlayarak çöz:
   - **ffmpeg** (zorunlu): kurulum komutunu sen çalıştırmayı teklif et (macOS `brew install ffmpeg`; Windows `winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements`). Onay alırsan çalıştır. macOS'ta Homebrew yoksa: Homebrew kurulumu parola istediği için kullanıcının kendisi yapmalı. Ona Terminal'i (Spotlight'ta "Terminal") açıp https://brew.sh adresindeki tek satırı yapıştırmasını, parolasını girmesini ve bitince "tamam" yazmasını adım adım anlat; bu, kurulumdaki tek terminal adımıdır.
   - **Node.js** (kod hattı): aynı şekilde (`brew install node` ya da `winget install --id OpenJS.NodeJS.LTS -e --accept-source-agreements --accept-package-agreements`); olmazsa https://nodejs.org adresinden LTS indirip kurmasını anlat.
   - **playwright-core**: onayla klasörün kökünde `npm install` çalıştır (tarayıcı indirmez, sadece küçük bir paket).
   - **Chrome ya da Edge**: Windows'ta Edge hazırdır. macOS'ta Chrome yoksa https://www.google.com/chrome adresinden kurmasını iste.
   - Windows'ta yeni kurulan bir aracı görmek için Claude'un yeniden başlatılması gerekebilir; bunu söyle ve sihirbazın kaldığı yerden devam edeceğini belirt.
4. Tekrar `arac_kontrol.py` çalıştır. `kod_hatti_hazir` true olunca küçük bir deneme yap: `node scripts/kod_render.cjs brands/ornek-kumru-kahve/kod/acilis.html --cikti ciktilar/_deneme/acilis.mp4`. Video çıkıyorsa kullanıcının bilgisayarında aç ve "bilgisayarın hazır, bu da örnek bir kapanış kartı" de.
5. Kullanıcı bazı araçları kuramıyorsa (ör. şirket bilgisayarı) dürüst ol: hazır tariflerin hepsi kod hattına dayanır; ffmpeg, Node ve Chrome/Edge olmadan video üretilemez. Marka kitini yine de kurabilirsiniz; eksik aracı `ayarlar.json` notlarına yaz ve araçlar hazır olana kadar `kurulum_tamam`'ı true yapma.

## Adım 3: Marka kiti

`marka` skill'indeki "Yeni marka" akışını kullan. Ajans ise "İlk müşterinle başlayalım, diğerlerini sonra istediğin zaman eklersin" de. Kısaca:

1. **"Markanın bir web sitesi var mı?"** Varsa adresi al ve `python3 scripts/yeni_marka.py "<Ad>" --site <adres>` çalıştır; siteden renk, yazı tipi, logo ve ekran görüntüsü gelir. Yoksa `python3 scripts/yeni_marka.py "<Ad>"`.
2. Siteden gelmeyenleri tek tek sor (her mesajda bir soru): logo dosyası (`brands/<slug>/logo/` klasörünü onun için aç, dosyayı oraya koysun), ana renk(ler), ne sattığı ve kime sattığı, hitap (siz/sen), sloganı ya da sık kullandığı bir cümle, videoların sonunda görünecek çağrı (ör. "Hemen sipariş verin", "Randevu alın") ve iletişim (telefon, Instagram, site).
3. `marka.json` ve `marka.md`'yi doldur (`brands/README.md`). Kontrast ölç; yazı tipi açık lisanslı değilse `vendor/fonts/` içindeki en yakın yazı tipini kullan ve söyle.
4. Markanın açılış ve kapanış sahnesini hazırla (`marka` skill'i, madde 6: `acilis.html` ile `kumru.js` birlikte kopyalanır ve `kumruKur('<slug>')` yapılır), markaya uyarla ve `node scripts/kod_render.cjs brands/<slug>/kod/acilis.html --cikti brands/<slug>/ornek/acilis.mp4` ile çek. Kullanıcıya göster: "Markan videoda böyle görünecek. Renk ya da logo değişsin mi?"
5. `python3 scripts/markalar.py --aktif <slug>`.

## Adım 4: Higgsfield (isteğe bağlı)

Sor: **"Gerçekçi insan, mekân ya da ürün çekimi gibi görüntüler için Higgsfield hesabın var mı? Yoksa sorun değil, videoların çoğunu ücretsiz hazırlarız."**

- **Yok / istemiyorum:** `ayarlar.json` → `"higgsfield": "yok"`. Bir daha sorma; kullanıcı kendisi isterse aç.
- **Var:** Higgsfield bağlayıcısının Claude'a eklenip eklenmediğine bak (araç listende `balance`, `generate_image`, `generate_video` gibi Higgsfield araçları var mı). Varsa `balance` ile bakiyeyi oku ve `"higgsfield": "baglayici"` yaz. Yoksa iki yol sun:
  1. Bağlayıcıyı ekle: https://higgsfield.ai/mcp adresindeki adımlar (Claude ayarlarında Bağlayıcılar / Connectors bölümünden). Bağlayıcı genellikle yeni bir sohbette görünür; o zamana kadar `"higgsfield": "elle"` yaz, araçları göründüğünde `baglayici` yap. Eklenince Claude üretimleri kullanıcının onayıyla kendisi başlatır ve sonuçları toplar. Kullanıcıya şunu da söyle: "Higgsfield araçları için izin penceresinde 'Her zaman izin ver'i seçme."
  2. Elle: Claude her turda kopyala-yapıştır üretim listesi hazırlar, kullanıcı Higgsfield sitesinde üretip dosyaları projenin `gelen/` klasörüne koyar ya da sohbete bırakır. `"higgsfield": "elle"`.
- Her iki durumda da kuralı söyle: "Kredi harcayan her üretimden önce listeyi ve tahmini krediyi gösterip onayını alacağım."

## Adım 5: Bitiş ve ilk video

1. `ayarlar.json` → `"kurulum_tamam": true`.
2. Kısa özet: kimin için, aktif marka, hazır olan hat(lar).
3. İlk videoyu öner, 4 tarifi tek satırla say (`tarifler/README.md`):
   - "Markanı tanıtan 15 saniyelik bir video"
   - "Bir ürününü ya da hizmetini öne çıkaran video"
   - "Kampanya ya da indirim duyurusu"
   - "Yaklaşan özel gün için kutlama videosu" (bugünün tarihine en yakın özel günü `tarifler/ozel-gun.md` takviminden bul ve adını ver)
   Ve: "Ya da aklındaki fikri kendi cümlelerinle yaz."
4. Örnek videoyu göstermek istersen kullanıcının bilgisayarında aç: `ornekler/ornek-tanitim.mp4` (hayali Kumru Kahve için hazırlanmış, tamamen kodla, kredisiz).
5. Tek cümleyle ekle: "Adım adım öğrenmek istersen panelde Eğitim bölümünde 10 kısa ders ve hazır mesajlar var ("arayüzü aç" yazman yeterli), panelsiz okumak için `egitim/` klasörü."
