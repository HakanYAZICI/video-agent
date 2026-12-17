# Sisteme sonradan özellik eklemek

**Bu derste:** Video Agent'ı kendi işine göre genişletmeyi öğreneceksin: yeni tarif, yeni efekt, yeni kural, panelde yeni bir görünüm. Kod bilmen gerekmez; Claude yazar, sen istersin ve onaylarsın.

## Güvenli geliştirme kuralları

Her özellik isteğinde bu beş adımı iste. Hazır mesajların hepsi bunu içerir.

1. **Önce plan:** hangi dosyalar değişecek, ne eklenecek. Onaylamadan dosyaya dokunulmaz.
2. **Yedek:** değişecek dosyaların kopyası alınır.
3. **Küçük adım:** bir seferde tek özellik.
4. **Deneme:** örnek proje üzerinde çalıştırılır, sonuç gösterilir.
5. **Kayıt:** ne değiştiği `CLAUDE.md` ve ilgili belgeye yazılır; sonraki sohbetler de bilir.

Dışarıdan bir kod ya da depo eklenmesi gerekirse Claude önce sorar; onaysız çalıştırılmaz.

## Ne eklenebilir, nereye

| İstek | Nereye eklenir | Zorluk |
|---|---|---|
| Yeni video türü (emlak ilanı, menü tanıtımı) | `tarifler/` | Kolay |
| Marka için kalıcı kural | `brands/<marka>/marka.md` | Kolay |
| Yeni ses efekti türü | `scripts/efekt.py` | Orta |
| Eleştirmene yeni kontrol | `.claude/agents/elestirmen.md` | Kolay |
| Yeni sahne kalıbı (fiyat kartı, yorum kartı) | `brands/<marka>/kod/` | Orta |
| Panelde yeni sayfa ya da düğme | `arayuz/` ve `scripts/arayuz.py` | Orta |
| Yeni ders ya da hazır mesaj | `egitim/` | Kolay |

## Hazır mesajlar

### Yeni tarif

```
Yeni bir tarif ekle: "Emlak ilanı". 20 saniye, 9:16. Sorulacaklar: konum, metrekare, oda sayısı, fiyat, iletişim. Sahne iskeleti: dış görünüm, öne çıkan 3 özellik, fiyat ve iletişim. Önce tarif dosyasının taslağını göster, onaylarsam tarifler klasörüne ekle ve tarif listesini güncelle. Örnek proje üzerinde planını dene.
```

### Yeni sahne kalıbı

```
Markam için tekrar kullanılabilir bir "müşteri yorumu kartı" sahnesi ekle: yıldızlar, yorum metni, isim. Marka renkleri ve yazı tipiyle. Önce nasıl görüneceğini tek kare olarak göster, onaylarsam markanın kod klasörüne ekle ve marka.md'ye nasıl kullanılacağını yaz.
```

### Yeni ses efekti

```
Ses efektlerine "kasa sesi" ekle (kısa, hafif bir para çekmecesi). Kod ile üret, dış dosya kullanma. Önce panelde dinleyebileceğim şekilde ekle, beğenirsem efekt listesine ve ses belgesine yaz.
```

### Eleştirmene yeni kontrol

```
Eleştirmen bundan sonra şunu da kontrol etsin: ekrandaki her yazı en az 1.5 saniye kalmalı. Kuralı eleştirmenin dosyasına ekle, örnek projede dene ve sonucu göster.
```

### Panelde yeni özellik

```
Panele yeni bir özellik ekle: projeler sayfasında "onay bekleyenler" filtresi. Panel üretim yapmamalı, sadece göstermeli. Önce hangi dosyaları değiştireceğini söyle, yedek al, ekle, paneli aç ve ekran görüntüsüyle göster.
```

### Yeni ders

```
Eğitime yeni bir ders ekle: "Ürün fotoğrafı nasıl çekilir". 6 dakikalık, adım adım, 3 hazır mesajla. Diğer derslerin yapısını kopyala ve ders listesine ekle.
```

### Geri almak

```
Son eklediğin özelliği geri al. Yedekten eski hâline döndür ve neyin geri alındığını söyle.
```

## İyi bir özellik isteği

- **Ne** istediğini ve **neden** istediğini yaz ("müşteriler fiyatı göremiyor, fiyat kartı büyük olsun").
- Bir örnek ver ("şu videodaki gibi").
- "Önce göster" de.
- Sadece bu marka için mi, hepsi için mi, söyle.

## Kontrol listesi

- Her özellikten önce planı gördüm ve onayladım.
- Özellik örnek proje üzerinde denendi.
- Değişiklik belgelere yazıldı.
