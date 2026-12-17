# Video Agent nasıl çalışır

**Bu derste:** sistemin parçalarını, bir videonun hangi aşamalardan geçtiğini ve senin nerede karar verdiğini öğreneceksin.

## Üç parça

| Parça | Ne yapar | Sen ne yaparsın |
|---|---|---|
| Claude (sohbet) | Planlar, yazar, sahneleri çizer, kurgular, eleştirir | İstediğini kendi cümlelerinle yazarsın, onay verirsin |
| Klasör (video-lab) | Markaların, projelerin, videoların ve kuralların durduğu yer | Logo, fotoğraf gibi dosyaları ilgili klasöre koyarsın |
| Panel (Video Agent) | Projeleri, videoları, notları ve eleştirileri gösterir | İzler, saniyesine not yazar, mesaj hazırlarsın |

Panel video üretmez. Üretim her zaman sohbette olur; panel senin masan, Claude ise ekibin.

## Bir videonun yolculuğu

1. **Plan:** hikâye ve sahne listesi. Ücretsizdir. İlk onay burada.
2. **Kareler:** her sahnenin ilk ve son karesi. Kod hattında ücretsiz, Higgsfield'da az kredi.
3. **Video:** sahne videoları. Kod hattı ücretsiz; Higgsfield kullanılıyorsa asıl kredi burada harcanır ve her tur senin onayınla başlar.
4. **Kurgu:** sahneler birleşir, müzik, seslendirme, efekt ve altyazı eklenir, ses kontrolü yapılır.
5. **Teslim:** eleştirmen son kez bakar, video `ciktilar/<marka>/` klasörüne kopyalanır.

Kural basit: hata en ucuz aşamada yakalanır. Plan aşamasında "bu sahne olmasın" demek bedavadır; kurgudan sonra söylemek bir tur daha demektir.

## İki üretim hattı

- **Kod hattı (varsayılan, ücretsiz):** kinetik yazı, ürün kartı, fiyat, ikon, grafik, logo animasyonu. Claude sahneyi kodla çizer, bilgisayarında videoya çevirir.
- **Higgsfield (isteğe bağlı, kredili):** gerçekçi insan, yüz, mekân ve ürün çekimi. Bağlı değilse sistem bunu eksiklik saymaz; sahneyi kod hattına uygun kurgular.

## Ekip: altı ajan

Senarist hikâyeyi yazar, storyboard kareleri planlar, kod-animator sahneleri çizer, higgsfield-uzmanı prompt hazırlar, kurgucu birleştirir, eleştirmen her onaydan önce kontrol eder. Sen hepsiyle tek sohbetten konuşursun; kimin çalıştığını bilmen gerekmez.

## Hazır mesajlar

```
Bana bu klasörde neler yapabileceğimi 5 maddede anlat. Teknik terim kullanma.
```

```
Örnek videoyu aç ve hangi aşamalardan geçerek hazırlandığını kısaca göster.
```

## Alıştırma

Panelde **Projeler** sayfasından örnek projeyi aç. Üstteki beş aşamalı çizgiye bak, sonra **Kurgu ve notlar** sekmesinde videoyu izle. Zaman çizelgesindeki her renkli kutu bir sahnedir.

## Kontrol listesi

- Planın ücretsiz olduğunu biliyorum.
- Kredi harcayan her adımın benden onay alacağını biliyorum.
- Panelin üretmediğini, sadece gösterdiğini ve not aldığını biliyorum.
