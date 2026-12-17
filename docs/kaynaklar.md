# Dış kaynaklar: ne anlatıyorlar, biz ne aldık

İncelenme tarihi: 6 Kasım 2026. İki depo da MIT lisanslı. Kodlarını kopyalamadık; bilgilerini kendi sözlerimizle şablona işledik, bir veri dosyasını atıfla aldık.

## 1. awesome-opus5-5-videos

https://github.com/yihui-dev/awesome-opus5-5-videos (incelenen sürüm `92aee2f`, 13 Ekim 2026)

**Ne anlatıyor.** İnsanların Claude Opus 5.5'e kodla yaptırdığı viral videoların listesi. Her video bir animasyonun kod olarak yazılmasıyla yapılmış: HTML, Canvas, SVG, Three.js, GSAP, shader. Video modeli yok; Claude çizimi yapan programı yazıyor, sayfa kaydedilip videoya çevriliyor. 703 prompt var (418'inin Skillry'de canlı yeniden yapımı var), her kayıt yaratıcının orijinal gönderisine bağlı.

- Kategoriler: hareketli grafik 369, 3D sahne 117, explainer 116, oyun ve etkileşimli 101.
- En çok kullanılan teknikler: Canvas 267, SVG 183, Three.js 131, shader 92, GSAP 86.
- Öne çıkan kullanımlar: ürün ve marka tanıtım filmleri, logo açılışları, tarif ve süreç anlatımları, bilim ve tarih explainer'ları, veri görselleştirme, kinetik yazı, müzik makineleri, 3D dünyalar.
- Kullanım önerisi: promptu kopyala, Opus 5.5'e ver, sonucu tek HTML dosyası olarak iste, video istiyorsan sayfayı kaydet.
- Öne çıkan bir yöntem (0xKarmi'nin promptu): sabit tuval, `draw(kare)` fonksiyonunu kare numarasıyla çağıran pencere açmayan bir motor, ffmpeg ile H.264 ve her derlemeden sonra kontroller. Bizim render aracımız da bu ilkeyle çalışıyor.

**Aldığımız.** `data/videos.json` dosyası (`vendor/awesome-opus5-5-videos/`, lisansıyla birlikte). `scripts/ilham.py` bu dosyada arama yapar: kategori, teknik, kelime, örnek videosu olanlar.

**Almadığımız.** Videolar ve önizlemeler (Skillry'de barınıyor, gerekirse bağlantıdan izlenir), `prompts/` klasörü (aynı içerik JSON'da var).

## 2. cinecode

https://github.com/sarpstar/cinecode (incelenen sürüm `67f9807`, 3 Kasım 2026), yazarı Sarp Yıldız

**Ne anlatıyor.** Claude Code (ve Cursor) için kodla film yapan bir skill. Kullanıcı fikrini söyler, ajan onunla birlikte senaryo, görünüm, kamera, ses ve kurguyu kodla kurar, kare kare render eder.

- **İki mod.** Quick: tek HTML dosyasında görüntü ve ses, yaklaşık 3 dakikaya kadar, tek oturumda. Film: 10 dakika ve üstü belgesel, explainer ve video denemeleri; yol haritası, stil karesi ve animatik onaylarıyla.
- **İki amaç.** Sinematik (hikâye, his) ya da reklam (marka, ürün, çağrı). Reklamda ürün ilk 2-3 saniyede görünür, sonunda ne yapılacağı söylenir.
- **Neler yapabiliyor.** Kısa filmler, YouTube belgeselleri (kaynaklı senaryo, Türkçe anlatıcı, arşiv görüntüleri), ürün ve marka filmleri, sosyal medya explainer'ları, müzik videoları (vuruş ızgarası ölçülür, kesmeler ölçülere oturur), kendi çekimlerinin kelime zamanlı kurgusu, sevilen bir videonun biçimini ölçüp yeni bir film, bir formatı seri olarak tekrar kullanma.
- **Fikir üretme yöntemi.** Önce 10 açı yaz, ilk akla gelen 3'ünü at, en şaşırtıcı ama doğru 3'ünü tut, birini seç. Bağımsız bir yardımcı sadece kullanıcının mesajını okuyup beklenen 5 filmi tahmin eder; seçilen fikir bunlarla örtüşürse değiştirilir. Kullanıcının eski filmleriyle tekrar kontrolü yapılır.
- **Yazım kuralları.** Tek dönüş (önce / sonra), sonu önce yaz, anlatım ekranda görüneni tarif etmez, kelime bütçesi (15 sn için en çok 20 kelime), satır başına en çok 9 kelime, ekrandaki kartta en çok 6 kelime. Türkçe ve İngilizce klişe listesi; "yazılmış değil üretilmiş" gibi okunan kalıplar (tire, "X değil, Y", "adeta", satış cümleleri). Ürün filmlerinde özgüllük testi: rakibin adını koyunca konsept hâlâ çalışıyorsa fikir markaya değil türe aittir. Soğuk izleyici kontrolü: her "o, bu, onlar" tek bir şeyi göstermeli, ses kapalıyken olan tek cümleyle anlatılabilmeli.
- **Sert kurallar.** İlk 2 saniye ilk kareden hareket eder (durgun başlık, siyahtan açılış yok). Bir vuruş, bir aksiyon. Şablondan kısa yol yok, her kare bu filme ait olmalı. İlk sürümden itibaren ses. Ekrandaki yazı telefonda okunur, Türkçe işaretleri korunur, lisansı açıktır.
- **Yönlendirme.** Kodun en pahalıya patlattığı şey gerçekçi insan, hayvan ve beden; öneri stilize oyuncu kadrosu ya da kişiyi yaptığı şeyle göstermek. Diğer tuzaklar: durgunluk, eşit vuruşlar, fikrin taşıyamayacağı uzunluk.
- **Teknik.** Deterministik zaman çizelgesi (her kare zamanın saf fonksiyonu, tohumlu rastgelelik), 2.5D kamera (pan, dolly, orbit, vertigo, el kamerası ...), geçişler, Web Audio ile sentezlenen müzik ve efektler, 87 kayıtlı enstrüman örneği (CC0), 50'den fazla görsel stil, Türkçe denetimli yazı tipi eşleştirmeleri, otomatik kalite kontrolleri (`qc.py`: kanca, telefon okunurluğu, ses), -14 LUFS ses. Gereken: Node 22+, Python 3, ffmpeg, Chrome.
- **Koruma.** Kurulunca Claude Code'a hook ekler (her mesajda, her araç çağrısında, dururken çalışan `guard.py`); akışın adımlarını atlamayı engeller.
- **Anlatıcı sesi.** Varsayılan Gemini TTS; ElevenLabs (kendi anahtarınla) ve kurulursa çevrimdışı Türkçe EMA seçenekleri var. Bizim kuralımızla başka yapay zekâ servisi kullanılmaz: seslendirme Higgsfield'ın ses modellerinden (ör. `elevenlabs_v4`) dosya olarak gelir.

**Aldığımız (kendi sözlerimizle, kodu kopyalamadan):**

| Ne | Nereye |
|---|---|
| 10 açı, ilk 3'ü at, şaşırtıcı ama doğru olanı seç; tek dönüş; sonu önce yaz; kelime bütçesi | `.claude/agents/senarist.md` |
| Tahmin testi, soğuk izleyici kontrolü, özgüllük testi, "başka filme ait olabilir mi" sorusu | `.claude/agents/elestirmen.md` |
| Bir vuruş bir aksiyon, komşu sahnede tekrar yok | `.claude/agents/storyboard.md` |
| Kanca, hareket, telefon tipografisi, Türkçe büyük harf ve işaret payı, güvenli alan, insan/hayvan yönlendirmesi | `docs/kod-hatti.md`, `.claude/agents/kod-animator.md` |
| Deterministik kare sözleşmesi (zamanın saf fonksiyonu, tohumlu rastgelelik) | `scripts/kod_render.cjs`, şablon |
| Kanca ölçümü (ilk 2 sn'deki kareler arası fark) | `scripts/kare_cek.py` (`kanca` alanı) |
| Klişe ve tire denetimi | `scripts/ortak.py` (`metin_uyarilari`), `scripts/kontrol.py` |

**Almadığımız.** Betikleri (`make.py`, `capture.mjs`, `qc.py` ...), film şablonu (`film.html` motoru), stiller, ses motoru ve hook'lar. Bunların hepsi cinecode kurulunca kendi yerinde çalışır; çalıştırılması kullanıcının açık onayını ister. Tam set gerektiğinde önerilen yol, kullanıcının bilgisayarına skill olarak kurmak (`docs/kod-hatti.md`, son bölüm). Sabit sürümün okunabilir bir kopyası gerekirse: `bash scripts/kaynaklari_getir.sh cinecode`.

## Bize kattıkları

1. **İkinci bir üretim hattı, kredisiz.** Başlık ve kapanış kartları, bilgi kartları, explainer'lar, veri ve harita animasyonları, ürün arayüzü, müzikle senkron görseller artık Higgsfield kredisi harcamadan Claude tarafından üretilebiliyor. Higgsfield gerçekçi insan, yüz ve mekân için kalıyor.
2. **Hibrit videolar.** Gerçekçi Higgsfield çekimleri ile kodla çizilen kartlar aynı kurguda.
3. **Daha keskin senaryo ve eleştiri.** Tahmin testi, klişe denetimi, özgüllük testi ve kanca ölçümü; hepsi kredi harcanmadan önce çalışıyor.
4. **İlham kütüphanesi.** 703 örnek promptta arama.
5. **Daha büyük kod filmleri için hazır bir yol:** cinecode'u kullanıcının bilgisayarına kurmak.

## Burak'ın Claude Code video skill paketi (2026-12-16)

Bir arkadaşın iki YouTube kanalında kullandığı Claude Code düzeninin taşınabilir kopyası (motion-design, sound-design skill'leri, kanal kuralları ve yaşanmış hatalar). Paketin kendisi bu klasörde yok; şu parçalar Türkçeleştirilip uyarlandı:

- `scripts/efekt.py`, `scripts/ses_dsp.py`: sound-design skill'indeki kodla efekt üreticisi (sd_sfx.py, sdlib.py)
- `scripts/ses_kontrol.py`: sd_qa.py ve kanal kalite kontrol kuralları (süre farkı, sessiz ve kısık bölüm)
- `montaj.py`: sesi görüntüden ayrı hazırlama, ölç-kazanç-sınırla düzeltme turu
- `docs/anti-generic.md`: motion-design skill'indeki anti-generic listesi ve ses varsayılanları
- `docs/dersler.md`: kanalın 26 dersinden bu çalışma alanına uyanlar
- `geri-bildirim.md`, `KARARLAR.md`, "kural videosu": kanalın sahiple çalışma yöntemi

Pakette ElevenLabs API, ChatGPT ve Remotion kullanan kısımlar alınmadı (bu çalışma alanında üretim Higgsfield ve kod hattıyla yapılır).
