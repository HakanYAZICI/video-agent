# Hakan Yazıcı Video Agent

Claude ile sohbet ederek marka videoları üreten çalışma klasörü. Planı Claude yazar, sahneleri kodla çizer, müziği ve efektleri kodla besteler, kurgular ve kontrol eder; sen sadece ne istediğini söyler ve onay verirsin. Yanında yerel bir panel ve kısa bir eğitim gelir.

![Panel](docs/gorseller/panel.jpg)

## Hızlı başlangıç

1. **Code → Download ZIP** ile indir ve bir klasöre aç (ya da `git clone https://github.com/HakanYAZICI/video-agent.git`).
2. Claude masaüstü uygulamasında **Code** sekmesini aç, bu klasörü seç.
3. `başlayalım` yaz. Türkçe kurulum sihirbazı araçları kontrol eder, markanı kurar.
4. İstediğin videoyu kendi cümlelerinle yaz: "Markamı tanıtan 15 saniyelik bir Reels videosu yap."

Ayrıntılı kullanıcı rehberi: **[BAŞLA.md](BAŞLA.md)**. Claude için kurallar: [CLAUDE.md](CLAUDE.md). Gerekenler: Python 3, ffmpeg, Node.js ve Chrome ya da Edge (sihirbaz eksikleri senin onayınla kurar).

| Eğitim | Oynatıcı ve notlar | Müzik ve efektler |
|---|---|---|
| ![Eğitim](docs/gorseller/egitim.jpg) | ![Oynatıcı](docs/gorseller/oynatici.jpg) | ![Ses](docs/gorseller/ses.jpg) |

## Ne yapar

- **Sohbetle video:** "Kampanya videosu yap" yazılır; Claude planı çıkarır, onaylatır, sahneleri hazırlar, kurgular ve `ciktilar/` altına bırakır.
- **Ücretsiz kod hattı:** Yazı, ürün kartı, fiyat ve kampanya kartı, ikon, uygulama ekranı, kinetik yazı ve stilize animasyon sahneleri Claude tarafından kodla çizilir ve bilgisayarda MP4'e çevrilir. Kredi harcamaz.
- **İsteğe bağlı Higgsfield:** Gerçekçi insan, yüz ve mekân çekimleri için. Bağlayıcı varsa Claude kullanıcının onayıyla üretir, yoksa kopyala-yapıştır üretim listesi verir; hiç kullanılmasa da sistem çalışır.
- **Marka kitleri:** Renk, yazı tipi, logo, ses tonu, iletişim. Siteden otomatik çıkarılır ya da sorularla kurulur. Ajanslar birden çok müşteriyi aynı klasörde yönetir.
- **Kod müziği:** müzik dosyası yoksa fon müziği kodla bestelenir (6 tarz: sıcak, enerjik, kurumsal, sakin, kampanya, anma), videonun süresine ve kesmelerine oturur. Kredisiz, lisanssız.
- **Hazır tarifler:** tanıtım, ürün özelliği, kampanya, özel gün (Türkiye takvimi ve anma günü kurallarıyla).
- **Türkçe ilk açılış sihirbazı:** araç kontrolü ve kurulum, marka kiti, Higgsfield tercihi.
- **Ses:** kodla üretilen 16 tür efekt (kredisiz, lisanssız), sesi görüntüden ayrı hazırlayan montaj ve her montajdan sonra otomatik ses kontrolü (`docs/ses.md`).
- **Kalite:** sıradan görünmeme listesi (`docs/anti-generic.md`), yaşanmış hatalardan çıkan kurallar (`docs/dersler.md`), kullanıcının notlarını kelimesi kelimesine tutan `geri-bildirim.md` ve sade dilli `KARARLAR.md`, markaya özel "kural videosu".
- **Hakan Yazıcı Video Agent paneli:** `python3 scripts/arayuz.py` ile açılan yerel arayüz. Projeleri, sahneleri, videoları, eleştirileri ve kararları gösterir; videoyu izlerken saniyesiyle not alır, efekt listesini düzenler ve Claude'a yapıştırılacak mesajı hazırlar. Video üretmez.
- **Eğitim:** 10 kısa ders (ilk video, iyi istek, not verme, ses, aylık içerik planı, özel gün takvimi, tek işten çok içerik, çoklu marka, sonradan özellik ekleme), 40'tan fazla hazır mesaj, içerik planı ve haftalık rutin şablonları. Panelde **Eğitim** sayfası, ya da `egitim/` klasörü.

## Klasörler

| Klasör | İçerik |
|---|---|
| `BAŞLA.md` | Kullanıcı rehberi (Claude masaüstü, terminal yok) |
| `CLAUDE.md`, `ayarlar.json` | Claude'un kuralları ve kurulum durumu |
| `.claude/skills/` | `baslangic` (sihirbaz), `video-uret` (üretim akışı), `marka` (çoklu marka) |
| `.claude/agents/` | senarist, storyboard, elestirmen, kod-animator, kurgucu, higgsfield-uzmani |
| `tarifler/` | Hazır video tarifleri |
| `brands/` | Marka kitleri; `ornek-kumru-kahve/` hayali örnek |
| `projects/` | `_sablon/` ve `<marka>/<proje>/` çalışma klasörleri |
| `ornekler/` | Örnek çıktı: `ornek-tanitim.mp4` |
| `ciktilar/` | Bitmiş videolar |
| `egitim/` | Dersler, hazır mesajlar (`promptlar.md`), şablonlar |
| `planlar/` | Aylık içerik planları (`planlar/<marka>/<yyyy-aa>.md`) |
| `arayuz/` | Yerel panelin dosyaları (`scripts/arayuz.py` sunar) |
| `docs/`, `scripts/`, `vendor/` | Rehberler, betikler, açık lisanslı yazı tipleri ve ilham verisi |

## Onay noktaları

| Kapı | Kullanıcı ne görür | Kredi |
|---|---|---|
| 1. Plan | Sahne sahne sade akış | yok |
| 2. Kareler | Bütün sahnelerin ilk ve son kareleri | Higgsfield varsa az |
| 3. Kaba kurgu | Birleştirilmiş taslak | Higgsfield varsa orta |
| 4. Final | 1080x1920 video ve kısa özet | Higgsfield varsa asıl harcama |

Kod hattıyla yapılan bir videoda 2. ve 3. kapı tek adımda birleşebilir ve hiç kredi harcanmaz.

## Gereken araçlar

Python 3.9+, ffmpeg; kod hattı için Node.js 18+, klasörde bir kez `npm install` (sadece `playwright-core`) ve Google Chrome ya da Microsoft Edge. `python3 scripts/arac_kontrol.py` durumu ve eksiklerin kurulumunu işletim sistemine göre söyler; sihirbaz bunu kullanıcı adına yürütür.

## Lisanslar ve kaynaklar

Yazı tipleri SIL OFL 1.1, ilham verisi MIT (ayrıntı `vendor/README.md` ve `docs/kaynaklar.md`). Ses efektleri, ses kontrolü, sıradan görünmeme listesi ve dersler Burak'ın Claude Code video skill paketinden uyarlandı (`docs/kaynaklar.md`).

---

Hakan Yazıcı · [hakanyazici.com](https://hakanyazici.com)
