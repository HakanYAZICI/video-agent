# Aylık içerik planı

**Bu derste:** bir markanın bir aylık video planını kurmayı öğreneceksin: içerik sütunları, sıklık, seriler, takvim ve üretim sırası. Plan bir kere kurulur, her ay Claude'a yeniletilir.

## Neden plan

Plansız hesap "bugün ne paylaşsak" sorusuyla yaşar; videolar birbirine benzemez, kampanya günleri kaçar. Plan ile bir oturumda bir haftanın, hatta ayın videoları hazırlanır.

## Adım 1: İçerik sütunları

Sütun, hesabın düzenli konuştuğu konudur. Çoğu işletme için 3 ya da 4 sütun yeter.

| Sütun | Amacı | Kahve dükkânı örneği | Payı |
|---|---|---|---|
| Ürün | Ne sattığını göstermek | Yeni soğuk kahve, haftanın çekirdeği | %35 |
| Güven | Neden sen | Kavurma süreci, tedarikçi, yorumlar | %25 |
| Fayda ve bilgi | İşe yarar bir şey öğretmek | Evde filtre kahve için 3 ipucu | %25 |
| Kampanya ve gün | Satış ve takvim | Hafta sonu indirimi, Anneler Günü | %15 |

Kural: kampanya payı toplamın beşte birini geçmesin; hesap reklam panosuna döner.

## Adım 2: Sıklık

Gerçekçi ol. Her hafta iki iyi video, beş vasat videodan iyidir.

| Seviye | Haftalık | Aylık |
|---|---|---|
| Başlangıç | 2 | 8 |
| Düzenli | 3 | 12 |
| Yoğun | 5 | 20 |

## Adım 3: Seriler

Seri, aynı kalıbın her hafta tekrar etmesidir. İzleyici tanır, üretim hızlanır: kalıp bir kez kurulur, her bölümde sadece içerik değişir.

- "Haftanın çekirdeği" (her pazartesi, 10 sn, ürün sütunu)
- "60 saniyede ipucu" (her çarşamba, fayda sütunu)
- "Mutfaktan" (ayda iki, güven sütunu)

Bir serinin ilk bölümünü kural videosu yaparsan sonraki bölümler aynı düzeyde çıkar.

## Adım 4: Takvim

Önce sabit günleri yerleştir (özel günler, kampanyalar, açılışlar), sonra serileri, en son boşlukları sütun paylarına göre doldur. Özel günlerin listesi panelde **Panel** sayfasının altında, kuralları bir sonraki derste.

## Adım 5: Her video için tek satır

Plandaki her video tek satırdır: tarih, sütun, seri, fikir, kanca (ilk 2 saniye), çağrı (izleyen ne yapsın), tarif, süre, durum. Şablon: `egitim/sablonlar/icerik-plani.md`.

## Adım 6: Üretim sırası

1. Planı onayla.
2. Haftanın videolarını tek oturumda iste; aynı serinin videoları aynı kalıptan çıkar.
3. Panelden notlarını yaz, tek seferde uygulat.
4. Yayınladıktan sonra planda durumu "yayında" yap; bir sonraki ayın planında hangi videonun iyi gittiğini söyle.

## Hazır mesajlar

```
Kumru Kahve için Ocak ayı içerik planı hazırla. Haftada 3 video, Instagram Reels. Sütunlar: ürün, güven, fayda, kampanya. İçinde iki seri olsun. Özel günleri takvimden ekle ama anma günlerinde kampanya yapma. Planı planlar klasörüne yaz, bana tablo olarak göster.
```

```
Ocak planındaki ilk haftanın üç videosunu sırayla hazırla. Her birinde planı göster, onayımla devam et.
```

```
Geçen ay en çok izlenen video "evde filtre kahve" oldu, en az izlenen kampanya videosu. Şubat planını buna göre ayarla.
```

```
Bu planı bir sonraki ay için kopyala: serileri koru, fikirleri yenile, tarihleri güncelle.
```

## Claude bu derste ne yapar

Plan istendiğinde Claude markanın `marka.md` dosyasını, kural videolarını, `tarifler/ozel-gun.md` takvimini ve varsa önceki ayın planını okur. Fiyat, kampanya oranı ya da tarih uydurmaz; bilmediğini "sorulacak" diye işaretler. Plan `planlar/<marka>/<yyyy-aa>.md` dosyasına yazılır ve panelde **Rehberler** sayfasında görünür.

## Alıştırma

Kendi markan için sütun tablosunu doldur (dört satır yeter), sonra ilk hazır mesajı kendi bilgilerinle gönder.

## Kontrol listesi

- Üç ya da dört sütunum ve payları belli.
- Haftalık sıklığım gerçekçi.
- En az bir serim var.
- Plan dosyası `planlar/` altında.
