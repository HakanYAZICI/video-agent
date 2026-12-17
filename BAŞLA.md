# Video Lab'a hoş geldin

Video Lab, Claude ile sohbet ederek markan için kısa videolar hazırladığın bir klasördür. Tanıtım, ürün, kampanya ve özel gün videoları için hazır tarifler var. Videoların çoğu ücretsiz hazırlanır; arayüz, terminal ya da kod bilgisi gerekmez.

## 1. Gerekenler

- **Claude masaüstü uygulaması** (Mac ya da Windows): https://claude.ai/download
- Ücretli bir Claude planı (Pro, Max, Team ya da Enterprise)
- Bu klasör, bilgisayarında kalıcı bir yerde (ör. Belgeler içinde). Zip olarak geldiyse önce çıkart.
- Windows'ta Code sekmesi ilk açılışta Git for Windows isteyebilir; uygulama söylerse https://git-scm.com adresinden kur.

Gerisini (ffmpeg, Node.js gibi araçlar) ilk açılışta Claude kontrol eder ve eksik varsa adım adım birlikte kurarsınız.

## 2. Klasörü Claude'a ekle

1. Claude uygulamasını aç ve üstteki **Code** sekmesine geç.
2. Klasör seçme düğmesine bas ve bu klasörü (`video-lab`) seç.
3. Sohbet kutusuna şunu yaz:

```
başlayalım
```

Claude seni karşılar, bilgisayarını kontrol eder, markanı birkaç soruyla tanır ve ilk videoyu önerir. Kurulum yaklaşık 5-10 dakika sürer.

Claude bir komut çalıştırmak ya da bir dosya yazmak için izin isterse, ne yapacağını söylediği sürece **İzin ver**'e basabilirsin. Kredi harcayan ya da bir şey satın alan hiçbir adım sana sorulmadan yapılmaz. Higgsfield bağlarsan, Higgsfield araçları için "Her zaman izin ver"i seçme; her üretimde onay penceresi görmek iyidir.

Logo, ürün fotoğrafı gibi dosyalar gerektiğinde Claude ilgili klasörü senin için açar; dosyayı o klasöre sürüklemen yeterli.

## 3. Video iste

Kurulumdan sonra istediğini kendi cümlelerinle yaz. Örnekler:

- "Markamı tanıtan 15 saniyelik bir video yap."
- "Yeni ürünümüzü anlatan bir video yap, fotoğrafını ekledim."
- "Bu hafta sonu tüm ürünlerde %20 indirim var, pazar akşamına kadar. Kampanya videosu yap."
- "29 Ekim için bir kutlama videosu hazırla."

Claude önce planı (hangi sahnede ne olacağını) gösterir, sen onaylarsın; sonra videoyu hazırlar. Bitmiş videolar `ciktilar/` klasörüne düşer. Beğenmediğin yeri söylemen yeterli: "ikinci sahne daha hızlı olsun", "logo daha büyük".

Örnek bir sonucu görmek için: `ornekler/ornek-tanitim.mp4` (hayali "Kumru Kahve" markası için, tamamen ücretsiz hazırlandı).

## 4. Birden fazla marka (ajanslar için)

Her müşterin ayrı bir marka kitidir; hepsi aynı klasörde durur.

- "Yeni marka ekle" ya da "Yeni müşteri: Ayşe Pastanesi, sitesi ..." yaz.
- "Markalarım" yaz: bütün markaları ve projelerini görürsün.
- "Ayşe Pastanesi'ne geç" ya da doğrudan "Ayşe Pastanesi için bayram videosu yap" yaz.

## 5. Higgsfield (isteğe bağlı)

Gerçekçi insan, mekân ya da ürün çekimi gibi yapay zekâ görüntüleri istersen Higgsfield hesabını bağlayabilirsin. Kurulumda Claude bunu sorar. Bağlamazsan videolar ücretsiz yolla (yazı, ürün kartı, ikon, animasyon, kendi fotoğrafların) hazırlanmaya devam eder. Higgsfield kredisi harcayan her üretimden önce Claude listeyi ve tahmini krediyi gösterip onayını alır.

## 6. Panel: Hakan Yazıcı Video Agent (isteğe bağlı)

Projelerini tarayıcıda görmek istersen Claude'a **"arayüzü aç"** yaz. Tarayıcında bir panel açılır (sadece senin bilgisayarında çalışır):

- Bütün markalar, projeler ve hangi aşamada oldukları
- Sahneler, kareler, sahne videoları, eleştirmen raporları, kararlar ve harcamalar
- Bitmiş videoyu izlerken "şu an" düğmesiyle saniyesini seçip notunu yazabilirsin; not projenin notlar dosyasına kelimesi kelimesine kaydedilir
- Ses efektlerini dinleyip videonun hangi anına konacağını düzenleyebilirsin
- "Claude'a yaz" sayfası, yeni video, düzeltme ya da onay için Claude'a yapıştıracağın mesajı hazırlar

Panel video üretmez; üretim her zaman Claude ile sohbette olur. Notunu ya da efekt listesini değiştirdikten sonra Claude'a "notlarımı uygula" ya da "montajı yenile" yaz.

## 7. Eğitim ve hazır mesajlar

Panelde **Eğitim** sayfasında 10 kısa ders var: ilk video, iyi istek yazmak, not verme, ses, aylık içerik planı, özel gün takvimi, tek işten çok içerik, çoklu marka ve sisteme sonradan özellik eklemek. Her derste kopyalayıp Claude'a yapıştıracağın hazır mesajlar var; bütün mesajlar **Hazır mesajlar** kütüphanesinde de toplu durur. Dersler panel olmadan da okunur: `egitim/` klasörü.

## Sık sorulanlar

**Bir şey ters gitti, ne yapayım?** Claude'a ne gördüğünü yaz ("video açılmıyor", "hata verdi"). Araçlarla ilgili bir sorun varsa "araçları kontrol et" yazman yeterli.

**Kaldığım yerden nasıl devam ederim?** Klasörü yeniden aç ve "nerede kalmıştık" yaz.

**Videolarım nerede?** `ciktilar/<marka>/` altında. Bütün çalışma dosyaları `projects/<marka>/<proje>/` altında durur; silmene gerek yok.

**Code sekmesi yerine Cowork'te kullanabilir miyim?** Cowork'te de klasörü seçip "başlayalım" yazabilirsin; araçlar Claude'un kendi sanal ortamında kurulmaya çalışılır. En sorunsuz deneyim Code sekmesindedir.

**Terminalden kullanmak istiyorum.** Klasörde `claude` komutunu çalıştır ve "başlayalım" yaz; her şey aynı şekilde çalışır.

---

Hakan Yazıcı · [hakanyazici.com](https://hakanyazici.com)
