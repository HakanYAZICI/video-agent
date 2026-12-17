# Higgsfield model rehberi

Kaynak: Higgsfield kataloğu, 6 Kasım 2026 (`models_list`). Katalog değişir. Bu tablo başlangıç noktasıdır; higgsfield-uzmani her projede seçtiği modeli `models_get` ile yeniden doğrular.

Bu dosya sadece Higgsfield hesabı olan kullanıcılar içindir. Higgsfield kullanmıyorsan videolar ücretsiz kod hattıyla yapılır (`docs/kod-hatti.md`).

## Hızlı seçim

| İhtiyaç | İlk tercih | Alternatif |
|---|---|---|
| Hikâye sahnesi, ilk ve son kareyle | `seedance_2_5` | `kling3_0`, `kling4_0`, `wan3_0` |
| Ucuz taslak | `seedance_2_5` + `draft=true` (480p) | `kling_4_0_flash`, `veo3_1_lite`, `seedance_2_0_mini` |
| Çok gerçekçi kısa tek plan | `veo3_1` | `cinematic_studio_video_4_0` |
| Sinematik görünüm (kamera, lens, ışık kontrolü) | `cinematic_studio_video_4_0` | `cinematic_studio_video_v2` |
| Birden çok referans görselle tutarlı karakter | `kling4_0` (reference-to-video) | `seedance_2_5` (omni_reference), `kling_o3_image_reference` |
| Tek üretimde birkaç plan (multi-shot) | `kling_o3_image_reference` (`multi_shots` + `multi_prompt`) | `cinematic_studio_video_3_5` |
| Yüz ifadesi, duygu yakın planı | `minimax_hailuo` (2.3) | `veo3_1` |
| Konuşan kişi, dudak senkronu | `intone` (ses kaydı + karakter görseli) | `sync_so` (var olan videoya dudak senkronu) |
| Karakter kartı (ön, yan) | `nano_banana_2` | `soul_2` (Soul ID ile), `soul_cast` |
| Mekân kartı | `soul_location` | `nano_banana_2`, `cinematic_studio_2_5` |
| İlk kareden son kareyi türetmek (aynı set, aynı ışık) | `nano_banana_2` (ilk kare referans) | `seedream_v5_pro`, `flux_kontext` |
| Sinematik ilk kare | `cinematic_studio_2_5` | `soul_cinematic` |
| Görselde okunur yazı | `nano_banana_pro` | `gpt_image_2_5`, `ideogram_4_5` |
| Türkçe seslendirme | `elevenlabs_v4` | `text2speech_v2` |
| Fon müziği | `elevenlabs_music_v2_5` (`force_instrumental`) | |
| Videoyu Türkçeye dublaj | `dubbing` (`target_language=tur`) | |

## Video modelleri

| Model id | Süre (sn) | Kare ve referans girişleri | Öne çıkan ayarlar |
|---|---|---|---|
| `seedance_2_5` | 4-30 | start_image, end_image, image/video/audio referansları | `mode`: t2v, omni_reference, video_edit, video_extension · `draft` (480p taslak, 7 gün içinde `draft_job_id` ile 1080p'ye finalize; finalde taslağın tüm süresi faturalanır) · 480p/720p/1080p · ses |
| `seedance_2_0` | 4-15 | start/end, image/video/audio referansları | `mode`: std (1080p/4k) ya da fast (480p/720p) · ses |
| `seedance_2_0_mini` | 4-15 | start/end, referanslar | ucuz ve hızlı, 480p/720p |
| `kling3_0` | 3-15 | start_image, end_image | `mode`: std, pro, 4k · `sound` on/off (kapalı ses daha az kredi) · 16:9, 9:16, 1:1 |
| `kling3_0_turbo` | 3-15 | start_image | hızlı, 720p/1080p |
| `kling4_0` | 3-30 | start/end, image/video referansları, 7'ye kadar Kling element | `mode`: text/image/reference-to-video, video-edit · 720p/1080p |
| `kling_4_0_flash` | 3-20 | start_image, referanslar | hızlı 720p |
| `kling_o3_image_reference` | 3-15 | 7'ye kadar referans görsel | `multi_shots` + `multi_prompt` ({prompt, duration} listesi) · std/pro/4k |
| `kling_o3_flf` | 3-15 | start/end | multi-shot destekli |
| `cinematic_studio_video_4_0` | 4-30 | start/end, image/video/audio referansları | kamera gövdesi, lens, diyafram, ışık, renk paleti, dönem, tempo, tür · 480p/720p/1080p |
| `cinematic_studio_video_3_5` | 4+ | start/end, referanslar | `multi_prompt` (en çok 6 plan), `camera_style`, `light_scheme`, `color_grading` |
| `veo3_1` | 4, 6, 8 | start_image | `quality`: basic/high/ultra · `variant`: preview (en iyi) ya da fast · sadece 16:9 ve 9:16 |
| `veo3_1_lite` | 4, 6, 8 | start/end | ucuz, toplu klip · ses isteğe bağlı |
| `wan3_0` / `wan3_0_prime` | 2-30 | start/end, image/video/audio referansları | ses · `enable_thinking` (prompta daha sadık, daha yavaş) |
| `minimax_hailuo` | 6, 10 | start/end | `variant` 2.3 · 768/1080 |
| `minimax_h3` | 4-15 | start/end, image/video/audio referansları | 2K · `batch_size` 1-4 |
| `grok_video_v15` | 2-15 | start_image, image/audio referansları | 480p-1080p |
| `intone` | 4-30 | karakter görselleri (1-2), mekân görseli, ses kayıtları | konuşan kafa, en çok 5 plan |

Kurgu sonrası araçlar: `reframe` (en-boy değiştirme), `bytedance_video_upscale` ve `topaz_video` (çözünürlük artırma), `fps_boost` (kare hızı), `video_deflicker`, `video_background_remover`, `sync_so` (dudak senkronu), `dubbing` (18 dil, Türkçe dahil), `voice_change`.

## Görsel modelleri

| Model id | Öne çıkan |
|---|---|
| `nano_banana_2` | Hızlı, referanslı düzenleme, maske ile inpaint, 1k-4k, geniş en-boy seçenekleri |
| `nano_banana_pro` | En iyi kalite, okunur metin, 1k-4k |
| `nano_banana_2_1` | Görsel ve video referansı, `seed` ile tekrarlanabilirlik |
| `soul_2` | Gerçekçi karakter ve moda; `soul_id` ile kişisel karakter |
| `soul_cast` | Tutarlı sinematik karakter kimliği (16:9) |
| `soul_location` | Mekân ve arka plan |
| `cinematic_studio_2_5` | Sinematik kareler, 4K'ya kadar |
| `seedream_v5_pro` | Talimatla düzenleme ("aynı sahne, şemsiye kapalı"), 2K |
| `flux_3_image` | 10'a kadar referans görsel, 4K |
| `flux_kontext` | Bağlama duyarlı düzenleme, stil aktarımı |
| `gpt_image_2_5` / `gpt_image_2_6` | Düzenleme ve metin |
| `bytedance_image_upscale`, `topaz_image` | Çözünürlük artırma |
| `flux_2_pro_outpaint`, `outpaint` | Kareyi kenarlardan genişletme (ör. 16:9'dan 9:16'ya) |

## Ses modelleri

| Model id | Öne çıkan |
|---|---|
| `elevenlabs_v4` | Diyalog, 10 sese kadar; Türkçe kalitesini ilk projede test et (bazı seslerde Türkçe telaffuz zayıf; önce kısa bir deneme yap) |
| `elevenlabs_v4_turbo` | Tek sesli, hızlı |
| `elevenlabs_music_v2_5` | Müzik, 3-600 sn, enstrümantal seçeneği |
| `text2speech_v2` | Motor seçimi: elevenlabs, minimax, seed_speech, vibe_voice, cozy_voice |
| `seed_audio` | TTS, ses referansıyla |

## Notlar

- Katalogda "unlim" etiketi taşıyan modeller var (ör. `nano_banana_2`, `kling3_0`, `seedance_2_0`, `soul_2`). Plana göre sınırsız üretim anlamına gelebilir; Higgsfield arayüzünde doğrulanmadan buna güvenme.
- Kredi fiyatı katalogda yok. Aşağıdaki tablo bakiye farklarından dolar.

## Gözlenen maliyetler

higgsfield-uzmani her turdan sonra satır ekler. Başlangıç için yaklaşık değerler (Kasım 2026, plana göre değişir): Nano Banana 2 görsel ~2 kredi, Seedance 2.5 480p 6 sn taslak ~18 kredi, Türkçe seslendirme parçası ~0.5 kredi.

| Tarih | Model | Ayarlar | Süre | Kredi (tane başı) | Proje |
|---|---|---|---|---|---|

Arayüz notu (2026-11-08, higgsfield.ai/audio): model listesi Seed Audio 1.0, ElevenLabs v4, ElevenLabs v4 Turbo, ElevenLabs v3, Qwen Audio 3.0 TTS, MiniMax Speech 2.8 HD, Seed Speech. Bağlayıcıdaki `text2speech_v2` bunların motor seçimli karşılığı. Bütün modeller aynı ses kütüphanesini kullanır; sesler yalnız cinsiyet ve yaşla etiketli, dil etiketi yok. Batch 1 ile ElevenLabs v3 ve MiniMax Speech 2.8 HD parça başı 0.45 kredi (Eleven v4 0.69).
