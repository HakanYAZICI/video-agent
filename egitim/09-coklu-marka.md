# Birden fazla müşteriyle çalışmak

**Bu derste:** ajans olarak birden fazla markayı aynı klasörde yönetmeyi, müşteri notlarını ayırmayı ve teslim düzenini öğreneceksin.

## Yapı

Her müşteri bir marka kitidir: `brands/<marka>/`. Projeler `projects/<marka>/<proje>/`, bitmiş videolar `ciktilar/<marka>/` altında durur. Bir markanın kuralı diğerine geçmez.

## Yeni müşteri eklemek

```
Yeni müşteri: Ayşe Pastanesi, sitesi aysepastanesi.com. Marka kitini çıkar, bana renkleri, yazı tipini ve ses tonunu tek paragrafta özetle, onaylarsam kaydet.
```

Kitin özetini mutlaka oku: yanlış bir renk ya da ton bütün videolara taşınır.

## Markalar arasında geçmek

```
markalarım
```

```
Ayşe Pastanesi'ne geç ve yarım kalan projeleri göster.
```

Ya da doğrudan: "Ayşe Pastanesi için Anneler Günü videosu yap." Claude markayı kendisi seçer.

## Müşteri onayı

Müşteri notlarını kendi notlarından ayır. Müşterinin cümlesini aynen yapıştır:

```
Müşteriden gelen not, aynen yazıyorum: "Logo daha büyük olsun, kırmızıyı sevmedik." Bunu müşteri notu olarak kaydet ve uygula.
```

Müşteri "bundan sonra hep" diyorsa marka kuralı yapılır. Her markanın kendi kural videosu olur.

## Haftalık düzen

| Gün | İş |
|---|---|
| Pazartesi | Bütün markaların haftalık planına bak, eksik bilgileri müşterilerden iste |
| Salı-Çarşamba | Markaları tek tek üret (marka değiştirmek yerine bir markayı bitir) |
| Perşembe | Müşteri notlarını uygulat, karşılaştırmalı gönder |
| Cuma | Teslim, gelecek haftanın özel günleri |

Şablon: `egitim/sablonlar/haftalik-rutin.md`.

## Hazır mesajlar

```
Bütün markaların bu haftaki durumunu tablo yap: marka, proje, aşama, bekleyen onay, sıradaki adım.
```

```
Ayşe Pastanesi'nin bu ay bitmiş videolarını listele ve müşteriye gönderilecek kısa bir teslim notu yaz.
```

## Kontrol listesi

- Her müşterinin ayrı marka kiti var.
- Müşteri notlarını aynen kaydettiriyorum.
- Teslimden önce Karşılaştır sekmesinde son iki sürüme bakıyorum.
