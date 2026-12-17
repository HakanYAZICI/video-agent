---
name: video-uret
description: Video Lab'da bir fikirden ya da hazır tariften bitmiş kısa videoya kadar tüm akışı yürütür (brief, hikâye, sahne listesi, kodla çizilen sahneler, isteğe bağlı Higgsfield üretimi, eleştiri, montaj). Kullanıcı yeni bir video istediğinde (tanıtım, ürün, kampanya, özel gün ya da serbest fikir) ya da yarım kalmış bir projeye devam edildiğinde kullan.
---

# Video üretim akışı

Kök klasör: `.claude/` klasörünü içeren klasör. Bütün komutları kök klasörde çalıştır. Proje yolu `projects/<marka>/<proje>` biçimindedir; aşağıda kısaca `<proje>` yazılır.

Önce `CLAUDE.md`'deki kuralları ve `ayarlar.json`'u oku (`higgsfield`: `yok` / `elle` / `baglayici`). Kurulum tamam değilse önce `baslangic` skill'i. Yarım kalmış bir projeye devam ediyorsan `python3 scripts/kontrol.py <proje>` çalıştır, `shots.csv`'deki `durum` kolonuna ve `reviews/` altındaki son rapora bakarak kaldığın aşamayı bul.

## Ajanları çağırma

- Claude Code kök klasörde açıldıysa ajanlar `.claude/agents/` altından otomatik yüklenir: Agent aracında `subagent_type` olarak ajan adını ver (`senarist`, `storyboard`, `elestirmen`, `higgsfield-uzmani`, `kod-animator`, `kurgucu`).
- Değilse (ör. ortam proje ajanlarını yüklemiyor), genel amaçlı bir ajan başlat ve isteminin başına şunu yaz: "Önce `<kök>/.claude/agents/<ad>.md` dosyasını oku ve oradaki rol talimatlarına uy. Kök klasör: `<kök>`. Proje: `<proje>`. Komutları kök klasörde çalıştır."
- Her ajana modu (ör. elestirmen için `hikaye`, higgsfield-uzmani için `hazirla`/`uret`/`topla`, kod-animator için `kareler`/`render`) ve proje yolunu açıkça ver.
- Ajanın raporunu ve yazdığı dosyayı okumadan bir sonraki adıma geçme.
- Alt ajan çalıştırılamayan bir ortamdaysan rolleri sırayla kendin üstlen: ajan dosyasını oku, o rolün işini yap, raporunu proje klasörüne yaz.

## İki üretim hattı

Her sahne `shots.csv`'deki `model` kolonuna göre iki hattan birinden geçer (ayrıntı `docs/kod-hatti.md`):

- **Kod (`model = kod`, varsayılan):** başlık ve kapanış kartı, ürün kartı, fiyat ve kampanya kartı, bilgi kartı, explainer, veri, harita, uygulama ekranı, kinetik yazı, stilize animasyon, kullanıcının verdiği fotoğrafların hareketlendirilmesi. `kod-animator` HTML olarak yazar, `scripts/kod_render.cjs` MP4 yapar. Kredi harcamaz, kullanıcının bir şey yapmasına gerek yok.
- **Higgsfield (isteğe bağlı):** gerçekçi insan, yüz, hayvan, gerçek mekân, fiziksel aksiyon. Kredi harcar. Sadece `ayarlar.json`'da `higgsfield` `elle` ya da `baglayici` ise kullanılır. `yok` ise bu tür sahneleri kod hattına uygun hale getir (kullanıcının kendi fotoğrafları, ikon, illüstrasyon, kinetik yazı) ve bunu eksiklik gibi anlatma.

İki hattın sahneleri aynı kapılardan geçer ve aynı kurguda birleşir. Bütünüyle kod olan bir videoda (Higgsfield yoksa her zaman) Aşama 2 ve 3'teki Higgsfield adımları atlanır; kapılar yine uygulanır ama kısalır: Kapı 2 ile Kapı 3 tek mesajda birleşebilir.

## Notlar ve kararlar (her aşamada)

- Kullanıcının bu proje hakkındaki her notu, hangi kapıda gelirse gelsin, **kelimesi kelimesine** `geri-bildirim.md`'ye yazılır (tarih, sürüm, saniye). Özetleme. Notu uyguladıktan sonra "Ne yapıldı" sütununu doldur.
- Kullanıcının kararını gerektiren her şey ve Claude'un kendi yorumuyla verdiği kararlar `KARARLAR.md`'ye sade dille yazılır: ne görünüyor, hangi saniye, neden, seçenekler ve sonuçları. Kapı mesajında bekleyen kararlardan en önemlisini sor (tek soru kuralı), gerisini dosyada bırak.
- Kullanıcı daha önceki bir dosyaya gönderme yapıyorsa ("dünkü deneme", "ikinci versiyon") onun gördüğü dosyayı esas al; hangisi olduğundan emin değilsen sor. Bir kuralı kendi yorumunla genişlettiysen bunu söyle ve `KARARLAR.md`'nin "Claude'un kendi yorumları" bölümüne yaz.
- Yeni bir hata yaşandıysa (`docs/dersler.md`'de yoksa) kapanışta oraya bir satır ekle.

## Aşama 0: Proje aç

1. Tarif: istek bir tarife uyuyorsa (`tarifler/README.md`) tarif dosyasını oku. Tarif, sorulacak soruları, sahne iskeletini ve varsayılanları verir.
2. `python3 scripts/yeni_proje.py "<kısa ad>" [--marka <slug>] [--tarif <ad>]` (marka verilmezse aktif marka).
3. `brief.md`'yi kullanıcının mesajından ve tariften doldur. Eksikler için şablondaki varsayılanları kullan ve hangilerini varsaydığını kullanıcıya söyle. Soru sormadan ilerleyebiliyorsan ilerle; en fazla 2 soru (tarifin "Mutlaka sorulacaklar" listesi hariç: kampanya oranı, tarih gibi uydurulamayacak bilgiler her zaman sorulur).
4. Higgsfield `baglayici` ise `balance` → `budget.md` başlangıç satırı.
5. Marka: `brief.md`'de `Marka kiti: brands/<slug>` yazdığını kontrol et ve `brands/<slug>/marka.md`'yi oku ("Kural videoları ve kalıcı notlar" bölümü dahil: bu video onların düzeyinin altına düşmez). Kit yoksa önce `marka` skill'iyle aç; bu kredi harcamaz. Ajanlara marka kitinin yolunu da ver. Kapanış kartı için markanın hazır kod sahnesi (`brands/<slug>/kod/`) kullanılır.
6. Kullanıcı fotoğraf ya da video verdiyse (ürün fotoğrafı, dükkân, ekip) `python3 scripts/indir.py <proje> --ad <ad> --tur gorsel --yerel <dosya>` ile projeye al; kod sahneleri bunları `/projects/...` yoluyla kullanabilir.

## Aşama 1: Plan (kredi harcamaz)

1. `senarist` → `story.md` (her vuruşun hattı dahil)
2. `elestirmen` mod `hikaye`. `DÜZELTME GEREKLİ` ise senariste geri ver (en çok 2 tur).
3. `storyboard` → `shots.csv` (kod sahnelerinde `model = kod`), `characters/`, `locations/`. `kontrol.py` temiz olmalı.
4. `elestirmen` mod `storyboard`. Gerekirse en çok 2 düzeltme turu.
5. **Kapı 1, plan onayı.** Kullanıcıya tek mesaj: logline, sahne listesi (sahne, süre, aksiyon, hat), karakter ve mekânlar, alternatif loglineler. Kaç sahnenin kredisiz kod hattından geçeceğini söyle. `story.md` ve `shots.csv`'yi ekle. Onay ya da değişiklik iste.

## Aşama 2: Kareler (az kredi)

Higgsfield `yok` ise bu aşamada sadece kod sahnelerinin kareleri çıkar (madde 1'in ikinci yarısı), sonra madde 6'ya geç.

1. `higgsfield-uzmani` mod `hazirla`, tur `kareler` → `prompts/`, `uretim-listesi.md`. Önce karakter ve mekân kartları, sonra ilk kareler, sonra son kareler (son kare, ilk kare referans verilerek türetilir). Kod sahneleri bu listeye girmez.
   Aynı anda kod sahneleri için `kod-animator` mod `kareler` → `kod/<sahne>_v1.html`, `frames/<sahne>_ilk_v1.png`, `frames/<sahne>_son_v1.png` (kredisiz).
2. **Kredi onayı.** Kullanıcıya listenin özetini ve tahmini krediyi göster, onay iste. `baglayici` ise onaydan sonra `higgsfield-uzmani` mod `uret` ile üretimleri başlatır. `elle` ise listeyi gönder: "Higgsfield'da sırayla üret, dosyaları projenin `gelen/` klasörüne koy ya da buraya bırak, bitince 'tur bitti' yaz."
3. Üretim bitince `higgsfield-uzmani` mod `topla` → `frames/`, `log.csv`, `budget.md`.
4. `elestirmen` mod `kareler`. Sorunlu kareler için küçük bir yeniden üretim turu (v2) aç.
5. `shots.csv`'de `ilk_kare`/`son_kare` kolonlarını seçilen sürümlerle güncelle, `durum` = `kare-onay`.
6. **Kapı 2, kare onayı.** `python3 scripts/pano.py <proje>` ile panoyu üret, kullanıcının bilgisayarında aç ve onay iste.

## Aşama 3: Video (asıl kredi burada)

1. `higgsfield-uzmani` mod `hazirla`, tur `video-taslak` → video promptları ve üretim listesi. Varsayılan: Seedance 2.5 taslak (`draft=true`). Başka model seçildiyse taslak yerine doğrudan final ayarlarla üretim önerilir (bkz. ajan dosyası).
   Kod sahneleri için `kod-animator` mod `render` → `renders/<sahne>_vN.mp4` (kredisiz, tam çözünürlükte; taslak ve final ayrımı yok).
2. Kredi onayı ve üretim (Aşama 2, madde 2 gibi). Bitince `higgsfield-uzmani` mod `topla` → `renders/`.
3. `elestirmen` mod `render` → her çekim için `SEÇ` / `KIRP` / `YENİDEN`.
4. `YENİDEN` olanlar için `higgsfield-uzmani` yeni sürüm prompt (`_v2`) ve küçük bir tur hazırlar; üretimden önce Aşama 2 madde 2'deki kredi onayı alınır. Bir sahne 2 yeniden denemede de olmazsa dur ve kullanıcıya seçenek sun: model değiştir, sahneyi sadeleştir ya da çıkar.
5. `SEÇ`/`KIRP` olanlar için `shots.csv`: `secilen_cekim`, `giris_sn`, `cikis_sn`, `durum` = `secildi`.
6. **Kapı 3, kaba kurgu.** Taslaklarla `kurgucu` bir kaba kurgu çıkarsın (`montaj.py`). Kullanıcıya gönder, final turunu onaylatsın. Onaydan sonra `higgsfield-uzmani` final turunu hazırlar (Seedance taslakları için `draft_job_id` ile finalize); üretimden önce bu turun kredi onayı ayrıca alınır; sonra toplar ve `secilen_cekim`'i final dosyalara günceller.

## Aşama 4: Kurgu ve teslim

1. Ses: kullanıcının kendi müzik ya da seslendirme dosyası varsa onu kullan (`gelen/` klasörüne koyar). Müzik dosyası yoksa fon müziğini kodla üret: `montaj.py --kod-muzik <tarz>` (kredisiz; tarz seçimi: anma günü → `anma`, kampanya → `kampanya`, yazılım/hizmet/anlatım → `kurumsal`, kafe/yerel işletme → `sicak`, hızlı ürün videosu → `enerjik`, seslendirme altı ya da sağlık/güzellik → `sakin`; markanın `marka.md`'sinde müzik tarzı yazıyorsa o). Hangi tarzı neden seçtiğini `KARARLAR.md`'ye yaz; kullanıcı beğenmezse başka tarz ya da `--kod-muzik-tohum 2`. Higgsfield varsa `higgsfield-uzmani` küçük bir ses turu hazırlar (`audio/`); üretimden önce kredi onayı alınır. Vuruşlar için kodla üretilen efektler (`audio/efektler.csv`, kredisiz, `docs/ses.md`) her videoda düşünülür. Kod sahnelerinden oluşan bir video sessiz teslim edilmez; efektler tek başına yetmez, müzik ya da seslendirme gerekir.
2. `kurgucu` → `edit/<proje>_vN.mp4`, `.srt`, rapor, kontak sayfası, ses dalgası. Raporun "Ses kontrolü" bölümü GEÇTİ değilse teslim yok.
3. `elestirmen` mod `final`. Sorun varsa kurgucuya geri ver.
4. **Kapı 4, final onayı.** Final videoyu `ciktilar/<marka>/<proje>_vN.mp4` olarak kopyala, yolunu ve kısa özeti (süre, harcanan kredi; Higgsfield yoksa "kredisiz") kullanıcıya ver. İsterse aynı videonun 1:1 ya da 16:9 sürümünü öner (kod sahneleri `?w=&h=` ile yeniden çekilir).

## Aşama 5: Kapanış

1. `log.csv`'de her satırın `sonuc` (secildi / ret) ve `neden` alanlarını doldur.
2. `budget.md`'ye toplam harcamayı yaz; `docs/higgsfield-modeller.md` "Gözlenen maliyetler" tablosunun güncel olduğunu kontrol et.
3. `reviews/retro.md`: ne işe yaradı, ne bozuldu, bir dahaki sefere tek cümlelik dersler. Kalıcı bir ders varsa marka kitinin `marka.md` dosyasına (o markaya özelse) ya da `ayarlar.json` notlarına kısa not düş; yeni bir hata türüyse `docs/dersler.md`'ye satır ekle.
4. Kural videosu: kullanıcı finali açıkça "tam istediğim gibi" diye onayladıysa ve markanın henüz kural videosu yoksa (ya da kullanıcı "bunu örnek al" dediyse), bu videoyu `marka.md`'nin "Kural videoları" tablosuna ekle ve neyin kurala döndüğünü (süre, yazı boyu, tempo, ses düzeni, kapanış) ayrıntılı yaz. Kullanıcıya tek cümleyle söyle.

## Dış kod

`vendor/` ve `scripts/kaynaklari_getir.sh` ile gelen depolar (cinecode dahil) okunur, betikleri kullanıcı açıkça onaylamadan çalıştırılmaz. Kod sahnelerinde sadece bu şablonun kendi araçları (`kod_render.cjs`) ve `scripts/kutuphane_getir.sh` ile npm'den sabit sürümle indirilen kütüphaneler (Three.js, GSAP) kullanılır. Uzun bir kod filmi gerekiyorsa ileri seviye seçenek olarak cinecode'u anlat (`docs/kod-hatti.md`, son bölüm).

## Kullanıcıya mesajlar

- Türkçe, kısa, tek soru, teknik terim yok. Her kapıda ne göreceğini ve neye karar vereceğini söyle; dosya yolunu tek satırda ver.
- Plan kapısında sahne listesini tablo yerine 3-6 maddelik sade bir akış olarak anlat ("1. Kahve fincanından buhar yükselir, üstünde 'Güne iyi başla' yazar").
- `elle` modunda Higgsfield'da yapacaklarını numaralı liste olarak ver; her adımda model, ayarlar, eklenecek görseller ve kopyalanacak prompt olsun.
- Higgsfield kullanıldıysa ne kadar kredi harcandığını ve kaldığını her kapıda bir satırla söyle.
