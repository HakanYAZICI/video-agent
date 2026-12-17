# Marka kitleri

Her markanın görsel dili burada bir klasörde durur: renkler, yazı tipi, logo, ses tonu, iletişim bilgisi, Higgsfield stil bloğu ve kod sahneleri için hazır parçalar. Bir projenin `brief.md` dosyasında `Marka kiti: brands/<slug>` yazınca bütün ajanlar o markaya göre üretir. Ajanslar her müşteri için bir marka kiti açar; o markanın projeleri `projects/<slug>/` altında toplanır.

Markaları listelemek ve aktif markayı değiştirmek: `python3 scripts/markalar.py [--aktif <slug>]`. Akışın tamamı `.claude/skills/marka/SKILL.md` içinde.

| Klasör | Ne |
|---|---|
| `_sablon/` | Yeni markaların kopyalandığı boş kit (elle değiştirme) |
| `ornek-kumru-kahve/` | Hayali örnek marka; kod sahneleri için başlangıç noktası |
| `marka.js` | Kod sahnelerinin marka yükleyicisi (bütün markalar için ortak) |

## Bir marka klasörü

| Dosya | İçerik | Kim kullanır |
|---|---|---|
| `marka.md` | İnsan ve ajan için rehber: renk rolleri, tipografi, logo kuralları, görsel ve hareket dili, ses tonu, ürünler, Higgsfield stil bloğu, eleştirmen kontrol listesi | bütün ajanlar |
| `marka.json` | Makinenin okuduğu değerler: renkler, yazı tipi dosyaları, logo dosyaları ve oranları, slogan, çağrılar, iletişim, ürünler | `marka.js`, kod sahneleri |
| `logo/` | Logo dosyaları (SVG tercih, yoksa şeffaf PNG) | kod sahneleri |
| `referans/` | Site ekran görüntüleri, `cikarim.json` (siteden ham çıkarım) | Claude, eleştirmen |
| `kod/` | Markaya ait hazır kod sahneleri (açılış ve kapanış kartı) ve yardımcıları | kod-animator |
| `ornek/` | Bu sahnelerin render'ları | kullanıcı |

Yazı tipleri ortak kullanım için `vendor/fonts/` altındadır (lisanslarıyla). Markanın yazı tipi açık lisanslı değilse en yakın açık lisanslı yazı tipi kullanılır ve kullanıcıya söylenir.

## Kod sahnesinde marka

```html
<script src="/brands/marka.js"></script>
<script>
  let M;
  window.HAZIR = markaYukle('<slug>').then((m) => { M = m; });
  function kare(t) {
    g.fillStyle = M.renk.warm.hex;                 // renkler marka.json'dan, hex elle yazılmaz
    g.font = M.font(600, M.punto(100));            // ana yazı tipi, büyük harf yüksekliği 100 px
    g.font = M.font2(700, M.punto2(100));          // marka.json'da yazi_tipi.ikinci varsa (başlık yazı tipi)
    M.logoCiz(g, M.logo.tam, x, y, 200, k);        // logo soldan sağa açılır (k: 0..1)
  }
</script>
```

Tam örnek: `ornek-kumru-kahve/kod/acilis.html` (yardımcılar `ornek-kumru-kahve/kod/kumru.js`).

## Yeni marka eklemek

1. `python3 scripts/yeni_marka.py "<Ad>" [--site <adres>]`: `_sablon/`'u kopyalar; site verilirse `marka_cek.cjs` ile CSS değişkenlerini, kullanılan renkleri, yazı tiplerini, başlıkları, düğme metinlerini, logoları ve ekran görüntülerini çeker.
2. Claude `referans/` altındakilere bakarak (site yoksa kullanıcıya sorarak) `marka.json` ve `marka.md`'yi doldurur: renk rolleri, kontrast ölçümü, yazı tipi, ses tonu, ürünler, iletişim, Higgsfield stil bloğu.
3. `ornek-kumru-kahve/kod/acilis.html` ve `kumru.js` markanın `kod/` klasörüne kopyalanıp uyarlanır, `node scripts/kod_render.cjs brands/<slug>/kod/acilis.html --cikti brands/<slug>/ornek/acilis.mp4` ile denenir.

`marka_cek.cjs` başlıktaki satır içi SVG logoları da `logo/satir-ici-logo-N.svg` olarak kaydeder; partner ve teknoloji logolarını atlar. Hangisinin asıl logo olduğuna Claude ekran görüntüsüne bakarak karar verir. Logo siteden gelmiyorsa kullanıcı dosyayı sohbete bırakır ya da `logo/` klasörüne koyar.
