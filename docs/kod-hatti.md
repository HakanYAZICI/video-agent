# Kod hattı: Claude'un kodla çizdiği sahneler

Claude bir sahneyi HTML animasyonu olarak yazar (Canvas, SVG, CSS ya da Three.js), `scripts/kod_render.cjs` onu kare kare çekip MP4 yapar. Higgsfield kredisi harcamaz, aynı dosya her seferinde aynı videoyu verir ve ekrandaki yazılar harfi harfine doğru çıkar (Türkçe karakterler dahil).

Fikir iki açık kaynaktan geliyor: kodla yapılmış 703 videonun promptlarını toplayan **awesome-opus5-5-videos** ve kodla film yapan Claude Code skill'i **cinecode**. Ne aldığımız ve atıflar: `docs/kaynaklar.md`.

## Hangi sahne hangi hatta

| Sahnede ne var | Hat | Neden |
|---|---|---|
| Gerçekçi insan, yüz, el, hayvan, gerçek mekân, fiziksel aksiyon | Higgsfield | Kod bunları kaba çizer; görüntü modelinin işi |
| Başlık, kapanış kartı, logo, fiyat, çağrı, bilgi kartı | Kod | Yazı hatası olmaz, marka renkleri birebir, kredi yok |
| Veri, grafik, harita, süreç, adım adım anlatım (explainer) | Kod | Rakamlar ve oranlar tam istenen gibi |
| Uygulama ekranı, bildirim, arayüz animasyonu | Kod | Piksel hassasiyetinde |
| Soyut ya da stilize dünya: geometri, parçacık, ışık, illüstrasyon | Kod | Sınırsız deneme, sıfır kredi |
| Müziğe oturan görsel (ritim, vuruş) | Kod | Kesmeler kare hassasiyetinde vuruşa düşer |
| Gerçekçi çekim ve üstüne bilgi | Hibrit | Higgsfield çekimi ile kod kartı aynı kurguda art arda |

**Hibrit:** iki hattın çekimleri aynı `shots.csv`'de yan yana durur, `montaj.py` hepsini aynı şekilde birleştirir. Bir kod animatiği, Higgsfield'da hareket ya da kompozisyon referansı olarak da kullanılabilir: dosyayı kullanıcı Higgsfield arayüzünden yükler; hangi modelin video referansı kabul ettiği `models_get` ile doğrulanır. Higgsfield bağlantısındaki `import-claude-motion-from-url` aracı sadece Claude Motion'ın verdiği adresleri alır, bizim render'larımızı aktaramaz.

## Akış

`shots.csv`'de `model` kolonu `kod` olan sahneler bu hattan geçer:

1. **storyboard** sahneyi `model = kod` olarak işaretler.
2. **kod-animator** şablonu kopyalar (`projects/_sablon/kod/_kod-sablonu.html` → `projects/<marka>/<proje>/kod/S03_v1.html`) ve sahneyi yazar.
3. İnceleme kareleri: `node scripts/kod_render.cjs projects/<marka>/<proje>/kod/S03_v1.html --kareler 0,orta,son` → `renders/_kareler/S03_v1/`. Kareler Read ile açılıp bakılır.
4. Kapı 2 panosu için: `--ilk-son` → `frames/S03_ilk_vN.png` ve `frames/S03_son_vN.png` (log'a kredi 0 yazılır). `pano.py` bunları Higgsfield kareleriyle aynı panoda gösterir.
5. Video: `node scripts/kod_render.cjs projects/<marka>/<proje>/kod/S03_v1.html` → `renders/S03_vN.mp4` ve `log.csv` satırı (`model = kod`, `kredi = 0`).
6. Denetim: `python3 scripts/kare_cek.py renders/S03_vN.mp4` → kareler, kontak sayfası ve kanca ölçümü.
7. Düzeltme yeni sürümle yapılır (`kod/S03_v2.html`); eski sürümler silinmez.

Bütünüyle kodla yapılan bir videoda Higgsfield turu hiç açılmaz: plan (Kapı 1) → kod-animator → kareler panosu (Kapı 2) → render ve kaba kurgu (Kapı 3) → final (Kapı 4). Kod render'ları sessizdir; müzik ya da seslendirme Higgsfield'ın ses modellerinden ya da kullanıcının verdiği dosyadan gelir.

Süre ölçüsü: 1080x1920'de 30 fps'lik 4,5 saniyelik bir sahne sıradan bir bilgisayarda yaklaşık 15-30 saniyede render olur.

## Sayfa sözleşmesi

```js
window.SURE = 4.5;                        // saniye: shots.csv sure_sn + 0,5 sn kırpma payı
window.kare = (t) => { /* t anını çiz */ }; // saf fonksiyon: aynı t her zaman aynı kare
window.HAZIR = document.fonts.ready;      // isteğe bağlı: yazı tipi ve görseller yüklenince çözülen Promise
```

- Sayfa boyutu `?w=1080&h=1920` parametresinden okunur. Render sırasında `window.KOD_RENDER = true` olur; sayfa kendi önizleme döngüsünü başlatmaz.
- Kareler arasında durum taşınmaz. Rastgelelik için tohumlu `rng(tohum)` kullanılır; tohumlu veri (yıldız alanı, yerleşim) bir kez kurulur. Render sırasında `Math.random` tohumludur, `Date.now` ve `performance.now` kare zamanını döndürür, ama bunlara güvenilmez.
- CSS animasyonları da çalışır: her karede o zamana sarılır. GSAP kullanılıyorsa zaman çizelgesi durdurulur ve `kare(t)` içinde `tl.seek(t)` çağrılır. Three.js'te `kare(t)` sahneyi t'ye göre kurar ve `renderer.render()` çağırır (`preserveDrawingBuffer: true`).
- Sayfa `http://kod.yerel/` sanal adresinden açılır; kök `video-lab/` klasörüdür. Bu sayede ES modülleri, `fetch()` ile okunan JSON ve `/vendor/js/` altındaki kütüphaneler çalışır.
- Kütüphaneler sabit sürümle npm'den indirilir: `bash scripts/kutuphane_getir.sh three@0.170.0` → `/vendor/js/three@0.170.0/build/three.module.js` (import map ile). CDN adresleri (cdnjs, jsdelivr, unpkg) kullanılmaz, render'ın her ortamda aynı çıkması için kütüphane yerelde durur; npm erişimi açıktır.
- Yazı tipi: yerel olanlar (`Inter`, `Helvetica Neue`, `Arial`, `DejaVu Sans`) ya da projeye konmuş açık lisanslı bir dosya (`@font-face`, `/vendor/fonts/...` yolu). Google Fonts adresi kullanılmaz; yazı tipi dosyası `vendor/fonts/` altına konur.
- Marka: brief'te marka kiti varsa sahne `<script src="/brands/marka.js"></script>` ile `markaYukle('<slug>')` çağırır; renk (`M.renk.ink.hex`), yazı tipi (`M.font(600, M.punto(100))`) ve logo (`M.logoCiz(...)`, imza gibi yazılarak açılır) oradan gelir. Örnek: `brands/ornek-kumru-kahve/kod/acilis.html`. Ayrıntı: `brands/README.md`.
- Hata olursa render durur ve hatanın hangi karede olduğunu söyler. Yarım video bırakmaz.

## Kurallar

cinecode'un sert kurallarından ve yazım rehberinden uyarlandı:

1. **Kanca.** İlk 2 saniye ilk kareden itibaren hareket eder ve bir aksiyonla açılır. Durgun başlık, siyahtan açılış, boş ilk kare yok. `kare_cek.py` kanca testinden geçmeli (ortalama hareket en az 0.5). Hareketi ilk kareden önce başlatmak için zaman çizelgesinde eksi başlangıç kullan (şablondaki `VURUS`).
2. **Bir vuruş, bir aksiyon.** Her vuruş, görülen ya da duyulan bir şeyi değiştirir. Tek başına kamera hareketi vuruş sayılmaz.
3. **Canlı hareket.** Her an tek bir öncü hareket; sebep sonuçtan önce gelir; canlı hiçbir şey doğrusal hareket etmez (yumuşatma eğrisi); birden belirip kaybolma yok; iniş vuruşa oturur.
4. **Çeşit tempodan gelir.** Komşu sahnelerde aynı kamera hareketi ya da kadraj tekrarlanmaz; aynı süslü geçiş art arda kullanılmaz (düz kesme varsayılan).
5. **Şablondan kısa yol yok.** Şablondaki örnek yazılar ve hareketler silinir; her sahne bu hikâyenin nesnesi, mekânı ve ışığıyla kurulur. Her inceleme karesine sor: bu kare başka bir filme ait olabilir mi? Evetse yeniden yap.
6. **Telefon tipografisi.** 1080 genişlikte büyük harf yüksekliği en az 28 px (yasal satırda 22 px). Kontrast metinde en az 4.5:1, büyük başlıkta 3:1. Kart başına en çok 6 kelime; her kart ekranda en az 0,6 sn + kelime başına 0,25 sn kalır. Punto = büyük harf yüksekliği / yazı tipinin büyük harf oranı (Inter 0,727).
7. **Türkçe.** Büyük harf `toLocaleUpperCase('tr-TR')` ile (i → İ, ı → I). Maskeler ve kutular İ, Ğ, Ü'nün üstü ve Ş, Ç'nin altı için pay bırakır. Her yazı kutusunu `İĞÜŞÖÇ ığüşöç` ile dene.
8. **Yazılmış gibi okunan kelimeler.** Ekrandaki metinde tire yok (—, –, --). Klişe ve yapay kalıplar ("X değil, Y", "adeta", "peki ya", satış cümleleri) yeniden yazılır ya da gerekçesiyle tutulur. `kontrol.py` altyazılar için uyarır.
9. **Güvenli alan (9:16).** Üstte yaklaşık %12, altta %20 platform arayüzüne kalır. Önemli yazı ve özne ortadaki bantta durur.
10. **İnsan ve hayvan.** Gerçekçi çizilmez. Gerekirse stilize (düz renk, sade form) ya da yaptıkları şey üzerinden gösterilir: el, gölge, iz, nesne. Gerçekçi gerekiyorsa sahne Higgsfield'a gider.

## İlham kütüphanesi

`python3 scripts/ilham.py <kelimeler>` kodla yapılmış 703 videonun promptunda arar (çoğu İngilizce, İngilizce kelimeler daha çok sonuç verir):

```bash
python3 scripts/ilham.py recipe explainer --adet 5          # tarif anlatımı örnekleri
python3 scripts/ilham.py "kinetic" typography --ornekli     # örnek videosu olan kinetik yazı işleri
python3 scripts/ilham.py map --teknik svg                   # SVG harita animasyonları
python3 scripts/ilham.py --tam ror-fly-880547               # bir kaydın tam promptu ve bağlantıları
python3 scripts/ilham.py --ozet                             # kategori ve teknik dağılımı
```

Promptlardan yapı ve hareket fikri alınır, kopyalanmaz. Bir işe birebir uyarlanırsa yaratıcısına atıf yapılır (her kayıtta gönderi bağlantısı var).

## Daha büyük kod filmleri: cinecode

Bizim şablonumuz kısa sahneler için (başlık, bilgi kartı, explainer, hareketli grafik). cinecode ise kodla film yapmak için eksiksiz bir set:

- Quick modu: tek HTML dosyasında görüntü ve ses (Web Audio ile müzik, efekt, ortam sesi), yaklaşık 3 dakikaya kadar.
- Film modu: 10 dakika ve üstü belgesel, explainer ve video denemeleri, onaylanan adımlarla (yol haritası, stil karesi, animatik).
- 2.5D kamera ve hareket kütüphanesi, stilize karakter sistemi, 50'den fazla hazır görsel stil (risograph, art deco, blueprint, gölge oyunu, piksel RPG ...), Türkçe denetimli yazı tipi eşleştirmeleri, otomatik kalite kontrolleri (kanca, telefon okunurluğu, ses seviyesi), varsa ekran kartıyla render.

**Kurulum (isteğe bağlı, ileri seviye):** Claude Code'da "Install the cinecode skill from https://github.com/sarpstar/cinecode" yaz ya da elle:

```bash
git clone https://github.com/sarpstar/cinecode.git ~/.claude/skills/cinecode
```

Gereken: Node 22+, Python 3, ffmpeg, Chrome. Boş bir klasörde Claude Code'u açıp "Kısa film yapmak istiyorum" demek yeterli.

Bilinmesi gereken: cinecode kurulduğunda Claude Code'a hook ekler; her mesajda, her araç çağrısında ve dururken çalışan bir koruma betiği (`guard.py`) kendi akışını zorlar. Bu tasarım gereği; kurmadan önce bilmek iyi.

Anlatıcı sesi için cinecode varsayılan olarak başka bir yapay zekâ servisi kullanır; bu klasörde seslendirme Higgsfield'dan ya da kullanıcının verdiği ses dosyasından gelir ve cinecode'a hazır dosya olarak verilir.

**Bu klasörde:** cinecode'un betikleri kullanıcı açıkça onaylamadan çalıştırılmaz. Kendi render aracımız (`kod_render.cjs`) bu şablonun parçası olduğu için serbest. cinecode'da yapılmış bir film ya da sahne projeye `indir.py --yerel` ile alınır ve `shots.csv`'de `model = kod` olarak kurguya girer.
