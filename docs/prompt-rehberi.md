# Prompt rehberi

Promptlar İngilizce yazılır (modeller İngilizceye daha sadık). Diyalog ve ekran metni Türkçe olabilir.

## Altın kurallar

1. Görüneni yaz. "She feels lonely" değil, "she sits alone at the window table, turning an empty cup".
2. Bir sahnede tek ana aksiyon. İkinci aksiyon gerekiyorsa sahneyi böl.
3. Karakter ve mekân kartlarındaki "Sabit tanım" bloklarını kelimesi kelimesine kopyala. Eş anlamlı kelime kullanma ("mustard coat" bir sahnede "yellow jacket" olursa kimlik kayar).
4. Referans görsel varsa onu tekrar tarif etme, hareketi tarif et. İlk ve son kare verildiğinde prompt, iki kare arasındaki yolculuktur.
5. Yön ve konum açık olsun: "enters from frame left", "her right hand", "camera stays on the café side".
6. Süreyi vuruşlara böl: "0-2s: ..., 2-4s: ...". Model süreyi daha iyi dağıtır, kurguda kırpmak kolaylaşır.
7. Ekranda yazı isteme. Metin kurguda altyazı olarak eklenir.

## Video promptu yapısı

```text
[SHOT] Vertical 9:16, medium close-up, 35mm lens, eye level, shallow depth of field.
[SUBJECT] <karakter kartındaki sabit tanım, birebir>.
[ACTION] 0-2s: her hand reaches into frame from the left and grips the umbrella handle.
2-4s: she lifts the umbrella and opens it in one smooth motion.
[CAMERA] Locked-off camera, no movement.
[SCENE] <mekân kartındaki sabit tanım, birebir>. Warm shop light from frame left, blue hour outside.
[AUDIO] Steady rain on the awning, distant traffic. No music. No dialogue.
[KEEP] Same face, hair, outfit and props as the reference image. No on-screen text, no logos,
no extra people, natural hand anatomy, realistic physics.
```

Diyalog gerekiyorsa: `[AUDIO] She says in Turkish, softly: "Al, ıslanma."` Video modellerinin Türkçe konuşması zayıf olabilir. Daha güvenli yollar: (1) sessiz ya da ortam sesli video + ayrı seslendirme (`elevenlabs_v4`), (2) konuşan kişi için `intone`, (3) var olan videoya `sync_so` ile dudak senkronu, (4) `dubbing` ile Türkçe dublaj.

## Kare promptları

Karakter kartı (ön görünüş):

```text
Character reference, full body, front view, standing neutral pose, arms relaxed,
plain light grey studio background, soft even lighting, 9:16.
<sabit tanım>
```

Aynısını "side view" ve gerekiyorsa "back view" için tekrarla. Sonra yüz yakın planı.

İlk kare: sahnenin hareket başlamadan önceki donmuş anı. Kadraj, lens ve ışık shots.csv'deki kadrajla uyumlu olsun.

Son kare: ilk kareyi referans vererek düzenleme yap (ör. `nano_banana_2` ya da `seedream_v5_pro`):

```text
Same scene, same camera angle, same lens and lighting as the reference image.
Change only: the umbrella is now open above her head and she has taken one step toward the door.
Keep her face, outfit and every background object exactly the same.
```

Bir sonraki sahnenin ilk karesi, bu sahnenin son karesinden türetilirse süreklilik en kolay böyle sağlanır.

## Modele özel notlar

- Seedance 2.5: ilk ve son kare için `start_image` / `end_image`. Çok referanslı (karakter, mekân, ses) iş için `mode=omni_reference`. Taslak turunda `draft=true`; seçilen taslağı `draft_job_id` ile 1080p'ye finalize et.
- Kling 3.0: `start_image` + `end_image`. Ses sonradan eklenecekse `sound=off` (daha az kredi). Final için `mode=pro`.
- Kling 3.0 Omni ve Cinema Studio 3.5: tek üretimde birden çok plan için `multi_prompt` listesi (`{prompt, duration}`).
- Veo 3.1: sadece `start_image`; süre 4, 6 ya da 8 sn.
- Cinema Studio 4.0: kamera, lens, ışık ve renk kontrollerini prompta yazmak yerine parametreyle ver.

## Süreklilik kontrol listesi

- Kıyafet, saç, aksesuar sahneden sahneye aynı mı?
- Prop'lar (şemsiye, fincan, çanta) aynı elde ve aynı konumda mı?
- Işık yönü ve günün saati tutarlı mı?
- Ekran yönü (soldan sağa hareket) ve 180° çizgisi korunuyor mu?
- Sn'nin son karesi Sn+1'in ilk karesine bağlanıyor mu?
- Hava durumu (yağmur, ıslak zemin) tüm sahnelerde aynı mı?

## Riskli öğeler

Bunlar sık bozulur. Ya kaçın ya da bilerek kullan ve eleştirmene işaretle:

- Ekranda okunması gereken yazı, tabela, ekran içeriği (yazı gerekiyorsa ayrı bir kod sahnesi ya da kart olarak yap: kredisiz ve harfi harfine doğru, bkz. `docs/kod-hatti.md`)
- Kalabalıklar, aynı karede çok sayıda yüz
- Karmaşık el ve parmak işleri (düğme ilikleme, piyano, kart karıştırma)
- Hızlı dövüş, akrobasi, nesne fırlatıp yakalama
- Ayna ve cam yansımaları
- Aynı karede iki kişinin konuşması
- Çok uzun tek aksiyon (bir sahneye birden çok olay sıkıştırmak)
