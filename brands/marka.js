// video-lab MARKA YÜKLEYİCİ (bütün markalar için ortak)
// Kod sahnesinde:
//   <script src="/brands/marka.js"></script>
//   const MARKA = markaYukle('ornek-kumru-kahve');            // Promise
//   window.HAZIR = MARKA.then((m) => { M = m; });       // render, yazı tipi ve logolar yüklenince başlar
// Sonra kare(t) içinde: M.renk.ink, M.font(600, 90), M.logo.tam (Image), M.logoCiz(...)
// marka.json'da yazi_tipi.ikinci varsa (ör. başlık için serif): M.font2(700, M.punto2(90))
//
// Marka verisi brands/<slug>/marka.json dosyasındadır. Renk ve yazı tipini sahneye elle yazma; buradan oku.
// Sayfa kod_render.cjs tarafından http://kod.yerel/ altından açılır, kök video-lab klasörüdür; /brands/... yolları çalışır.
(function () {
  function resimYukle(yol) {
    return new Promise((coz, reddet) => {
      const im = new Image();
      im.onload = () => coz(im);
      im.onerror = () => reddet(new Error('Logo yüklenemedi: ' + yol));
      im.src = yol;
    });
  }

  // SVG'ye büyük bir kendi boyutu verilir (viewBox oranıyla, uzun kenar 2400 px); böylece büyük çizimde bulanıklaşmaz
  async function svgYukle(yol) {
    const metin = await (await fetch(yol)).text();
    const vb = /viewBox="([\d.\s-]+)"/.exec(metin);
    let duzelt = metin;
    if (vb && !/<svg[^>]*\swidth=/.test(metin)) {
      const [, , vw, vh] = vb[1].trim().split(/\s+/).map(Number);
      const k = 2400 / Math.max(vw, vh);
      duzelt = metin.replace('<svg', `<svg width="${(vw * k).toFixed(1)}" height="${(vh * k).toFixed(1)}"`);
    }
    const url = URL.createObjectURL(new Blob([duzelt], { type: 'image/svg+xml' }));
    return resimYukle(url);
  }

  async function markaYukle(slug) {
    const kok = `/brands/${slug}/`;
    const yanit = await fetch(kok + 'marka.json');
    if (!yanit.ok) throw new Error(`Marka bulunamadı: brands/${slug}/marka.json`);
    const j = await yanit.json();

    // Yazı tipleri yerel dosyalardan yüklenir (vendor/fonts/); render her bilgisayarda aynı çıkar
    async function aileYukle(yt) {
      for (const d of yt.dosyalar || []) {
        const ff = new FontFace(yt.aile, `url(${d.yol})`, {
          weight: d.agirlik || '400', style: 'normal', unicodeRange: d.unicode || 'U+0-10FFFF',
        });
        document.fonts.add(ff);
        await ff.load();
      }
      const yedek = yt.yedek || 'Inter, "Helvetica Neue", Arial, "DejaVu Sans", sans-serif';
      const aile = yt.aile ? `"${yt.aile}", ${yedek}` : yedek;
      // Türkçe işaretli harflerin de yüklendiğinden emin ol
      await document.fonts.load(`600 100px ${aile}`, 'İĞÜŞÖÇ ığüşöç');
      return aile;
    }
    const yt = j.yazi_tipi || {};
    const aile = await aileYukle(yt);
    const yt2 = yt.ikinci || null;
    const aile2 = yt2 ? await aileYukle(yt2) : aile;

    // Logolar: marka.json'daki logo alanındaki her dosya Image olarak yüklenir
    const logo = {};
    for (const [ad, bilgi] of Object.entries(j.logo || {})) {
      const yol = typeof bilgi === 'string' ? bilgi : bilgi.dosya;
      if (yol && /\.(svg|png|jpe?g|webp)$/i.test(yol)) {
        logo[ad] = /\.svg$/i.test(yol) ? await svgYukle(kok + yol) : await resimYukle(kok + yol);
        // SVG'nin kendi boyutu yoksa tarayıcı 300x150 varsayar; en-boy oranı marka.json'daki "oran"dan gelir
        logo[ad].oran = (bilgi && bilgi.oran) || logo[ad].naturalWidth / logo[ad].naturalHeight;
      }
    }

    const buyukHarfOrani = yt.buyuk_harf_orani || 0.727;
    const buyukHarfOrani2 = (yt2 && yt2.buyuk_harf_orani) || buyukHarfOrani;
    return {
      ...j,
      aile,
      aile2,
      font2: (agirlik, px) => `${agirlik} ${px}px ${aile2}`,
      punto2: (buyukHarfPx) => buyukHarfPx / buyukHarfOrani2,
      logo,
      buyukHarfOrani,
      // Canvas font dizgisi: M.font(600, punto)
      font: (agirlik, px) => `${agirlik} ${px}px ${aile}`,
      // İstenen büyük harf yüksekliğinden punto (telefon: 1080 genişlikte en az 28 px)
      punto: (buyukHarfPx) => buyukHarfPx / buyukHarfOrani,
      // Logoyu (x, y) sol üst köşesine, h yüksekliğinde çizer. k: 0..1 açılma (soldan sağa, imza yazılır gibi).
      // Kalem ucu: açılma sürerken açılan kenarda küçük bir nokta (renk verilirse).
      logoCiz(g, im, x, y, h, k = 1, kalemRengi = null) {
        if (!im || k <= 0) return;
        const w = h * (im.oran || im.naturalWidth / im.naturalHeight);
        g.save();
        if (k < 1) {
          g.beginPath();
          g.rect(x, y - h * 0.1, w * k, h * 1.2);
          g.clip();
        }
        g.drawImage(im, x, y, w, h);
        g.restore();
        if (kalemRengi && k > 0 && k < 1) {
          g.fillStyle = kalemRengi;
          g.beginPath();
          g.arc(x + w * k, y + h * 0.55, Math.max(3, h * 0.035), 0, Math.PI * 2);
          g.fill();
        }
        return { w, h };
      },
    };
  }

  window.markaYukle = markaYukle;
})();
