# Müzik, seslendirme ve efektler

**Bu derste:** videonun sesini kurmayı öğreneceksin. Sosyal medyada çoğu video sessiz başlar ama sesi açan izleyici kalır; sessiz ya da bozuk sesli video teslim edilmez.

## Ses katmanları

| Katman | Nereden gelir | Ne zaman |
|---|---|---|
| Müzik | Senin lisanslı müziğin (`audio/` klasörüne koyarsın) ya da kodla bestelenen fon müziği (ücretsiz) | Neredeyse her videoda |
| Seslendirme | Higgsfield (kredili) ya da kendi kaydın | Anlatım, ürün özelliği, uzun videolar |
| Efektler | Klasördeki efekt üreticisi, ücretsiz | Yazı girişi, geçiş, logo, fiyat kartı |
| Altyazı | Claude yazar, videoya basılır | Seslendirme varsa her zaman |

Müziksiz bir kod videosu ses kontrolünden geçmez. Müzik dosyan yoksa Claude fon müziğini kodla besteler: altı tarz var (sıcak, enerjik, kurumsal, sakin, kampanya, anma). Müzik videonun süresine ve sahne kesmelerine oturur, sonda kısa bir ses logosu çalar. Panelde **Ses** sayfasında hepsini dinleyebilirsin.

## Kod müziği, adım adım

1. Panelde **Ses** sayfasını aç, tarzları ve çeşitlerini dinle.
2. Beğendiğinin **Mesajı kopyala** düğmesine bas, Claude'a yapıştır. Ya da:

```
Bu projenin müziğini kodla üret: sıcak tarzı. Montajı yenile ve ses kontrolünün geçtiğini göster.
```

3. Beğenmezsen başka çeşit iste:

```
Müzik biraz sıradan oldu. Aynı tarzın 2. çeşidini dene, iki sürümü Karşılaştır sekmesinde göster.
```

## Kendi müziğinle, adım adım

1. Müziğini `projects/<marka>/<proje>/audio/` klasörüne koy (mp3, wav, m4a).
2. Claude'a söyle:

```
Müziği audio klasörüne koydum. Montaja ekle, efektleri de yerleştir. Seslendirme yok.
```

3. Panelde **Ses ve efektler** sekmesini aç. Efektleri dinle, saniyelerini ve seviyelerini düzenle, kaydet.
4. Sohbete:

```
montajı yenile
```

## Efekt kuralları

- Her yazı girişine efekt koyma; vuruşlara koy (logo, fiyat, son çağrı).
- İki efekt arasında en az çeyrek saniye olsun.
- Aynı efekti üst üste kullanma; panel aynı tohumu tekrarlarsan uyarır.
- Efekt müziğin altında kalmalı: varsayılan seviye -12 dB.

## Ses kontrolü ne bakar

Montajdan sonra otomatik çalışır: ses yüksekliği (-14 LUFS), tepe seviyesi, ses ile görüntü süresinin eşitliği, video içindeki uzun sessizlikler ve sonda kalan sessizlik. Sonuç panelde **Ses ve efektler** sekmesinde, dalga görüntüsüyle birlikte görünür.

## Hazır mesajlar

```
Bu videoya 25 saniyelik Türkçe seslendirme yaz. Önce metni göster, onaylarsam seslendirme için kredi tahminini söyle.
```

```
Ses kontrolü neden geçmedi? Sade dille anlat ve düzeltmek için ne yapmam gerektiğini söyle.
```

```
Efektleri daha az kullan: sadece logo, fiyat kartı ve son çağrıda olsun.
```

## Kontrol listesi

- Müziğim ya kod müziği ya da kullanım hakkı bende olan bir müzik.
- Efektleri panelde dinleyip düzenledim.
- Ses kontrolü "geçti" diyor.
