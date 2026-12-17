# Sıradan görünmeme listesi (anti-generic)

Yapay zekâ ile yapılan videoların "hazır şablon" gibi durmasının sebebi hep aynı varsayılanlardır. Bu liste onları yakalar. `kod-animator` sahneyi yazarken, `elestirmen` kareler, render ve final modlarında satır satır uygular. Her bulgu ya düzeltilir ya da raporda tek cümleyle gerekçelendirilir ("marka kiti böyle istiyor" gibi). Gerekçesiz bulgu bırakılmaz.

Marka kiti bu listeden önce gelir: kit bir şeyi açıkça istiyorsa (ör. degrade zemin) o kalır.

| # | Sıradan görünen | Yerine |
|---|---|---|
| 1 | Degrade zeminde ortalanmış beyaz yazı | Yazı ızgaranın sol ya da üst çizgisinde, marka zemininde ya da görüntünün sakin bölgesinde. Degrade sadece kit tanımlıyorsa |
| 2 | Her öğe aynı 0.5 sn'lik yumuşak belirmeyle gelir | Öğe türüne göre farklı eğri, girişler çıkışlardan farklı, öğeler sırayla (stagger) |
| 3 | Her yerde tek yazı tipi, tek kalınlık | Kitin yazı sistemi: başlık + metin (+ etiket). Ana başlık gövde yazısının en az 2.5 katı |
| 4 | Her yazı "sığsın diye" orta boy | Net hiyerarşi: bir ana boy, bir destek boy, bir etiket boyu. Arada boy yok |
| 5 | Tek kap olarak gölgeli, köşesi yuvarlak kart | Stilin kendi kabı: çizgi, kağıt, ızgara bloğu ya da hiç kap yok |
| 6 | Sahneler arası çapraz erime | Vuruşta kesme; markanın geçiş seti |
| 7 | Her şey her an hareket ediyor | Her anda tek bir ana hareket; okunacak yerde bekleme |
| 8 | Süs olarak emoji, ✨ parıltı, jenerik ikon | Hiçbir şey ya da stilden gelen çizim izi (alt çizgi, halka, ok) |
| 9 | Ortaya yerleşmiş, stok fotoğraf gibi ürün | Izgarada asimetrik yerleşim, bilinçli kırpma, ölçek zıtlığı |
| 10 | Sonda alt alta ortalanmış logo + slogan + "Hemen indir" | Markanın kapanış kartı düzeni; tek satır çağrı |
| 11 | Saf beyaz #FFFFFF ve saf siyah #000000 | Kitin kağıt ve mürekkep renkleri |
| 12 | Altyazı: siyah konturlu beyaz yazı | Seri boyunca aynı kalan, kitten gelen altyazı stili (kutu, kalınlık, konum) |
| 13 | Rastgele açılar, her öğeye rastgele renk | Açı ve renk kuraldan gelir (ör. en çok ±3°, sabit listeden) |
| 14 | Birimsiz, kaynaksız büyük rakam | Rakam + birim + neye göre ölçüldüğü, ya da hiç rakam yok (uydurma yok kuralı) |
| 15 | Parlama, bloom, lens flare, "sinematik" siyah bantlar | Stilin dokusu (gren, kağıt) en çok %6 opaklıkta |
| 16 | Her kelimesi zıplayan kinetik yazı | Satırda tek vurgulu kelime, gerisi yerine oturur |
| 17 | Her sahnede aynı düzen | Düzenler sırayla değişir: tam kadraj, ikiye bölünmüş, iç görsel |
| 18 | Gölgeli, eğik duran ekran görüntüsü | Gerçek cihaz çerçevesi, dik; ya da ızgara içinde kırpılmış ekran |
| 19 | Kalabalık görüntünün üstünde karartma bindirmeli yazı | Yazıyı görüntünün sakin yerine koy ya da paletten düz bir bloğa |
| 20 | Ürünü anlatan açılış kartı | İzleyicinin durumunu söyleyen açılış (özelliği değil sorunu göster) |

## İki hızlı test

- **Kısma testi:** Kareyi bulanıklaştır ya da %10 boyutta bak. Hâlâ şunlar görünmeli: tek baskın şekil, tek baskın yazı bloğu, marka rengi. Gri bir lapa görüyorsan hiyerarşi çökmüş demektir.
- **Takas testi:** Logoyu bir rakibinkiyle değiştir. Kare onlar için de hiç değişmeden çalışıyorsa henüz markaya ait değildir: markaya özgü bir hareket, doku, yazı işlemi ya da yerleşim kuralı ekle.

## Ses tarafı (aynı mantık)

- Her efektin bir sebebi olur: bir kesme, dokunma, belirme ya da yazı girişi. Sebepsiz efekt yok. İki efekt arasında en az 0.25 sn.
- Efekt hissedilir, bağırmaz: müzik ve seslendirmenin 10-16 dB altında (montajda varsayılan -12 dB). Vuş sesi geçişten yaklaşık 0.25 sn önce başlar.
- Tekrar eden harekette (üç kartın sırayla gelmesi) aynı tür ama farklı tohum: aynı ses üç kez birebir çalmasın.
- Kapanış sesi (çift zil, müziğin son akoru) kapanış kartının üstüne düşer, kesilmez.

Kaynak: Burak'ın motion-design ve sound-design skill'lerindeki anti-generic ve ses varsayılanları listesinden uyarlandı (2026-12-16).
