# Dış kaynaklar

Bu klasörde başkalarının açık lisanslı çalışmalarından aldığımız parçalar durur. Hepsi sabitlenmiş bir sürümdendir.

## awesome-opus5-5-videos

- Kaynak: https://github.com/yihui-dev/awesome-opus5-5-videos (commit `92aee2f`, 13 Ekim 2026)
- Lisans: MIT (`awesome-opus5-5-videos/LICENSE`). Her video ve prompt kendi yaratıcısına aittir; her kayıtta yaratıcının gönderisi bağlantılıdır.
- Aldığımız: sadece `data/videos.json` (703 prompt; kategori, teknik etiketler, yaratıcı, gönderi bağlantısı).
- Kullanım: `python3 scripts/ilham.py "<anahtar kelime>"`. Promptlar ilham ve yapı örneği içindir; birebir yayınlanacak bir işte kullanılacaksa yaratıcısına atıf yapılır.

## cinecode

- Kaynak: https://github.com/sarpstar/cinecode (commit `67f9807`, 3 Kasım 2026), Sarp Yıldız
- Lisans: MIT
- Buraya kopyalanmadı (170 dosya). Gerektiğinde `bash scripts/kaynaklari_getir.sh` sabit sürümü `~/.cache/video-lab/` altına indirir.
- Bilgi olarak aldığımız kurallar kendi sözlerimizle ajan dosyalarına ve `docs/` altına yazıldı; ayrıntı ve atıf `docs/kaynaklar.md` içinde.
- Kodunu çalıştırmak (Chrome ile kare yakalama, guard hook'ları) kullanıcının onayına bağlıdır. Tam deneyim için önerilen yol kullanıcının kendi bilgisayarında Claude Code'a skill olarak kurmaktır.

## js/ (gerektiğinde)

- `bash scripts/kutuphane_getir.sh paket@sürüm` ile npm'den indirilen kütüphaneler (ör. `three@0.170.0`, MIT). Sadece `build/`, `dist/`, lisans ve `package.json` alınır.
- Kod sahneleri bunları `/vendor/js/<paket>@<sürüm>/...` yoluyla kullanır. Klasör silinirse aynı komutla yeniden indirilir.

## fonts/

- `manrope@5.3.0/`: Manrope değişken yazı tipi (ağırlık 200-800), npm `@fontsource-variable/manrope@5.3.0` paketinden. Sadece `latin` ve `latin-ext` dosyaları (Türkçe karakterler `latin-ext` içinde).
- Lisans: SIL Open Font License 1.1 (`manrope@5.3.0/LICENSE`), The Manrope Project Authors.
- Kullanan marka: `brands/ornek-kumru-kahve` (gövde ve etiket).
- `urbanist@5.3.0/`: Urbanist değişken yazı tipi (100-900), npm `@fontsource-variable/urbanist@5.3.0`, SIL OFL 1.1 (`urbanist@5.3.0/LICENSE`), The Urbanist Project Authors.
- `playfair-display@5.2.8/`: Playfair Display değişken yazı tipi (400-900), npm `@fontsource-variable/playfair-display@5.2.8`, SIL OFL 1.1 (`playfair-display@5.2.8/LICENSE`). Kullanan marka: `brands/ornek-kumru-kahve` (başlık).

Yeni bir yazı tipi gerektiğinde aynı şekilde npm'den (`@fontsource-variable/<ad>` ya da `@fontsource/<ad>`) sabit sürümle alınır, buraya lisansıyla konur.
