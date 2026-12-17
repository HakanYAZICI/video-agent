# İlk videon, adım adım

**Bu derste:** kurulumdan teslime kadar ilk videonu çıkaracaksın. Yaklaşık 12 dakika sürer; çoğu Claude'un çalışma süresidir.

## Adım 1: Kurulum

Klasörü Claude'a ekle (Claude Desktop, Code sekmesi) ve yaz:

```
başlayalım
```

Sihirbaz adını, nasıl kullanacağını (kendi işletmen mi, ajans mı) ve markanı sorar, gereken araçları kontrol eder. Bir şey kurması gerekiyorsa önce sorar.

## Adım 2: Markanı ekle

Siten varsa adresini ver; renkleri, yazı tipini ve logoyu oradan çıkarır.

```
Yeni marka ekle: Kumru Kahve, sitesi kumrukahve.com. Logoyu siteden al, renkleri ve yazı tipini çıkar, bana marka kitini özetle.
```

Siten yoksa logonu `brands/<marka>/logo/` klasörüne koy ve renklerini söyle:

```
Yeni marka ekle: Ayşe Pastanesi. Sitemiz yok. Logoyu klasöre koydum. Renklerimiz bordo ve krem, yazımız zarif olsun.
```

## Adım 3: Videoyu iste

Bir tarifle başlamak en kolayıdır:

```
Markamı tanıtan 15 saniyelik bir Instagram Reels videosu yap. Ana mesaj: her sabah taze kavrulmuş kahve. Sonunda "Bugün uğra" yazsın.
```

## Adım 4: Planı onayla

Claude hikâyeyi ve sahne listesini gösterir. Okurken üç şeye bak:

1. İlk 2 saniye durdurucu mu (kanca)?
2. Ekrandaki yazılar doğru mu, uydurma bir bilgi var mı?
3. Son sahne ne yapılmasını istiyor (ara, uğra, sipariş ver)?

Değişiklik varsa söyle, yoksa:

```
Planı onaylıyorum, karelere geç.
```

## Adım 5: Kareleri ve kaba kurguyu gör

Kareler ve ilk montaj açılır. Panelde **Kurgu ve notlar** sekmesinde izle; beğenmediğin anı durdur, **şu an** düğmesine bas ve notunu yaz. Sonra sohbete:

```
notlarımı uygula
```

## Adım 6: Teslim

Eleştirmen son kontrolü yapar, ses kontrolü geçer, video `ciktilar/<marka>/` klasörüne düşer. Beğendiysen:

```
Bu video tam istediğim gibi. Markanın kural videosu yap.
```

Bundan sonraki videolar bu videonun düzeyinin altına düşmez.

## Sık takılan yerler

- **"Müzik dosyam yok":** sorun değil, Claude fon müziğini kodla besteler. Panelde **Ses** sayfasında tarzları dinleyip seçebilirsin. Kendi müziğin varsa `projects/<marka>/<proje>/audio/` klasörüne koy, o kullanılır.
- **"Logo bulanık":** SVG ya da büyük PNG ver.
- **"Fiyat yazmadı":** Claude fiyat uydurmaz. Fiyatı mesajında yaz.

## Kontrol listesi

- Markam eklendi ve kitin özetini gördüm.
- Planı okuyup onayladım.
- Panelden bir not yazıp uygulattım.
- Bitmiş video `ciktilar/` altında.
