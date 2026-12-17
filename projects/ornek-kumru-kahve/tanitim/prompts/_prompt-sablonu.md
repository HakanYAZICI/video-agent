# Prompt: (S01 / S01_ilk / char_ece_on) · sürüm v1

Dosya adı kuralı: video için `prompts/S01_v1.md`, kare için `prompts/S01_ilk_v1.md`, karakter için `prompts/char_<ad>_on_v1.md`. Yeni sürüm yeni dosyadır; eski dosya silinmez.

## Model ve ayarlar

| Alan | Değer |
|---|---|
| Model id | (ör. seedance_2_5) |
| Mod | (ör. omni_reference / t2v / std / pro) |
| En-boy | 9:16 |
| Süre | (kurgu süresi + 1-2 sn kırpma payı) |
| Çözünürlük | (taslak: 480p, final: 1080p) |
| Ses | (açık / kapalı) |
| Taslak | (Seedance 2.5: draft=true; final için draft_job_id) |

## Eklenecek medyalar

| Rol | Dosya | Higgsfield üretim id'si |
|---|---|---|
| start_image | frames/S01_ilk_v1.png | |
| end_image | frames/S01_son_v1.png | |

## Higgsfield'a yapıştırılacak prompt

```text
(Yapı: SHOT / SUBJECT / ACTION / CAMERA / SCENE / AUDIO / KEEP; ayrıntılar docs/prompt-rehberi.md)
```

## Değişiklik notu

(v2 ve sonrası: önceki sürümde ne yanlış gitti, bu sürümde ne değişti)
