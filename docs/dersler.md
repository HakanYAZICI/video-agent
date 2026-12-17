# Yaşanmış hatalar ve kuralları

Her satır gerçekten yaşanmış bir hatadan çıktı. Claude bunları baştan uygular. Yeni bir hata yaşandığında buraya bir satır eklenir (ne oldu, kural) ve gerekiyorsa bir betik onu otomatik yakalar hâle getirilir.

İlk satırlar Burak'ın iki YouTube kanalındaki 26 dersten bu çalışma alanına uyanlardır (2026-12-16).

| # | Ne oldu | Kural | Nerede uygulanıyor |
|---|---|---|---|
| 1 | Loudnorm görüntüyle aynı ffmpeg grafiğindeydi, sesin son ~3 sn'si kayboldu | Ses ayrı adımda hazırlanır, tam süreye kesilir, sonra görüntüyle birleşir | `montaj.py`, `ses_kontrol.py` (uzunluk farkı) |
| 2 | Sınırlayıcı ortalama sesi hedefin altına düşürdü | Ölç → kazanç ekle → sınırla, en çok 3 tur | `montaj.py` |
| 3 | Logo bindirmesi videoyu 28 sn uzattı | Çıkış süresi sabit (`-t`), ses ve görüntü uzunluğu ölçülür | `montaj.py`, `ses_kontrol.py` |
| 4 | Kapanış kartından önce 2-3 sn sessizlik kaldı | Son ses kartla birlikte biter; sondaki sessizlik uyarısı | `ses_kontrol.py` |
| 5 | Kısık bir konuşma bütün kontrollerden geçti | 5 sn+ kısık bölüm uyarısı | `ses_kontrol.py` |
| 6 | Efekt (bip) çok kısıktı, duyulmadı | Efekt seviyesi müziğin 10-16 dB altında, ölçülür; kontrol dalga görseline bakar | `docs/ses.md` |
| 7 | Düz gri zeminde kartlar "çok amatör" bulundu | Yazı kartı mümkünse akan görüntünün ya da marka zemininin üstünde | `docs/anti-generic.md` |
| 8 | Okunsun diye bütün ekran karartıldı, beğenilmedi | Tam ekran karartma ya da bulanıklık yok; yazı sakin bölgeye ya da düz bloğa | `docs/anti-generic.md` |
| 9 | Görseller arası geçişler "çok keskin" bulundu | Geçiş markanın hareket diline uyar; aynı sert geçiş art arda gelmez | `kod-animator`, `kurgucu` |
| 10 | Referans "karakterli karanlık sahneler"di, kolay diye karaktersiz bir sahne yapıldı ("ne alakası var?") | Referansın neyi taşıdığı (karakter mi, mekân mı, ışık mı) önce yazılır; emin değilsen tek cümleyle sor | `senarist`, `storyboard` |
| 11 | "Dünkü deneme" denince başka metin ve müzikle yeniden yapıldı | Kullanıcı bir dosyaya gönderme yapıyorsa onun gördüğü dosya esas alınır; emin değilsen sor | `video-uret` |
| 12 | Teknik "kontrol listesi" kullanıcıya anlaşılmadı | Kararlar `KARARLAR.md`'de sade dille: ne, hangi saniye, neden, seçenekler, sonuçları | `projects/_sablon/KARARLAR.md` |
| 13 | Kullanıcının notları özetlenip ayrıntı kayboldu | Notlar kelimesi kelimesine `geri-bildirim.md`'ye | `projects/_sablon/geri-bildirim.md` |
| 14 | Videonun sonu süreyi doldurmak için uzatıldı, istenmeyen bölüm göründü | Sahne amaçlandığı yerde biter; boşluk dolgu görüntüyle şişirilmez | `kurgucu` |
