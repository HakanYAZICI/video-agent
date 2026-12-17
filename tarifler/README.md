# Hazır video tarifleri

Tarif, sık istenen bir video türü için hazır bir başlangıçtır: hangi bilgilerin sorulacağı, kaç saniye, hangi sahneler, nelerden kaçınılacağı. Kullanıcı "kampanya videosu yap" demekle yetinir; Claude tarifi açar, eksik bilgiyi sorar ve markanın kitine göre doldurur.

| Tarif | Dosya | Kullanıcı ne der | Varsayılan |
|---|---|---|---|
| Marka tanıtımı | `tanitim.md` | "markamı tanıtan bir video", "biz kimiz videosu" | 15 sn, 9:16, kod hattı |
| Ürün ya da hizmet özelliği | `urun-ozelligi.md` | "şu ürünümüzü anlatan video", "yeni menümüz", "hizmetimizi anlat" | 15-20 sn, 9:16, kod hattı |
| Kampanya ve indirim | `kampanya.md` | "indirim videosu", "kampanya duyurusu", "Efsane Cuma" | 10-15 sn, 9:16, kod hattı |
| Özel gün | `ozel-gun.md` | "bayram videosu", "Anneler Günü", "yılbaşı tebriği", "29 Ekim" | 8-12 sn, 9:16, kod hattı |

Hepsi Higgsfield olmadan, kredisiz çalışır. Higgsfield bağlıysa her tarifin "Higgsfield varsa" bölümü hangi sahnenin gerçekçi görüntüyle zenginleşebileceğini söyler.

## Tarif dosyasının yapısı

- **Ne zaman:** hangi istekte kullanılır
- **Mutlaka sorulacaklar:** uydurulamayacak bilgiler (oran, tarih, fiyat, ürün adı). Marka kitinde varsa sorma.
- **Varsayılanlar:** süre, en-boy, ses, ton
- **Sahne iskeleti:** zaman çizelgesiyle vuruşlar
- **Kod hattı için:** sahnelerin nasıl çizileceği
- **Higgsfield varsa:** isteğe bağlı zenginleştirme
- **Yapma:** sık yapılan hatalar
- **Aynı işten çıkanlar:** tek üretimden türetilebilecek ek formatlar

## Yeni tarif eklemek

Bu dosyalardan birini kopyala, başlıkları koru. Ajanslar kendi sık işleri için tarif ekleyebilir (ör. `emlak-ilan.md`, `menu-tanitim.md`). Tabloya bir satır ekle.
