#!/usr/bin/env node
/*
 * Bir sitenin görsel dilini çıkarır ve marka kitinin ham malzemesini brands/<slug>/ altına koyar.
 *
 * Kullanım:  node scripts/marka_cek.cjs https://ornek.com/ ornek-marka
 *
 * Yazdıkları:
 *   brands/<slug>/referans/site-masaustu.png   tam sayfa, 1440 genişlik (çerez kutusu varsa kapatılmaya çalışılmaz)
 *   brands/<slug>/referans/site-mobil.png      ilk ekran, 390x844
 *   brands/<slug>/referans/cikarim.json        CSS değişkenleri, kullanılan renkler (sıklığa göre), yazı tipleri,
 *                                              @font-face kaynakları, başlıklar, düğme metinleri, logo adayları
 *   brands/<slug>/logo/<dosya>                 logo adayı SVG/PNG dosyaları (sitenin kendi sunucusundan)
 *
 * Bu ham malzemedir. marka.json ve marka.md'yi Claude bundan yazar: renk rolleri, kontrast, ses tonu, görsel dil.
 * Site açılmazsa (ağ engeli, giriş sayfası) logo ve ekran görüntüleri elle eklenir (brands/README.md).
 * Yazı tipi dosyalarını siteden kopyalamaz: lisansı açık olanlar npm'den (@fontsource) vendor/fonts/ altına alınır.
 */
'use strict';
const fs = require('fs');
const path = require('path');

const LAB = path.resolve(__dirname, '..');
const [adres, slug] = process.argv.slice(2);
if (!adres || !slug || !/^[a-z0-9-]+$/.test(slug)) {
  console.error('Kullanım: node scripts/marka_cek.cjs <site adresi> <slug: küçük harf, rakam, tire>');
  process.exit(1);
}

function playwright_yukle() {
  for (const ad of ['playwright', 'playwright-core']) {
    try { return require(ad); } catch (e) { /* sıradakini dene */ }
  }
  const { execSync } = require('child_process');
  const kok = execSync('npm root -g', { encoding: 'utf8' }).trim();
  for (const ad of ['playwright', 'playwright-core']) {
    try { return require(path.join(kok, ad)); } catch (e) { /* sıradakini dene */ }
  }
  console.error('Playwright bulunamadı. Klasörün kökünde bir kez "npm install" çalıştır.');
  process.exit(1);
}

async function tarayici_ac(chromium) {
  let sonHata;
  for (const secenek of [{}, { channel: 'chrome' }, { channel: 'msedge' }]) {
    try { return await chromium.launch(secenek); } catch (e) { sonHata = e; }
  }
  throw sonHata;
}

(async () => {
  const hedef = path.join(LAB, 'brands', slug);
  const ref = path.join(hedef, 'referans');
  const logoKlasor = path.join(hedef, 'logo');
  fs.mkdirSync(ref, { recursive: true });
  fs.mkdirSync(logoKlasor, { recursive: true });

  const { chromium } = playwright_yukle();
  const tarayici = await tarayici_ac(chromium);
  try {
    const sayfa = await tarayici.newPage({ viewport: { width: 1440, height: 900 } });
    await sayfa.goto(adres, { waitUntil: 'networkidle', timeout: 60000 });
    await sayfa.waitForTimeout(1200);
    // Kaydırınca beliren bölümler (lazy yükleme, scroll animasyonu) görünsün diye sayfa yavaşça sonuna kadar kaydırılır
    await sayfa.evaluate(async () => {
      for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((c) => setTimeout(c, 120)); }
      window.scrollTo(0, 0);
    });
    await sayfa.waitForTimeout(800);
    await sayfa.screenshot({ path: path.join(ref, 'site-masaustu.png'), fullPage: true });

    const veri = await sayfa.evaluate(() => {
      const sonuc = { css_degiskenleri: {}, renkler: {}, yazi_tipleri: {}, font_face: [], basliklar: [], dugmeler: [], logo_adaylari: [] };
      // :root ve html üzerindeki CSS değişkenleri
      for (const sayfaStil of Array.from(document.styleSheets)) {
        let kurallar;
        try { kurallar = sayfaStil.cssRules; } catch (e) { continue; }
        for (const k of Array.from(kurallar || [])) {
          if (k.selectorText && /(^|,)\s*(:root|html)\s*(,|$)/.test(k.selectorText)) {
            for (const ad of Array.from(k.style)) if (ad.startsWith('--')) sonuc.css_degiskenleri[ad] = k.style.getPropertyValue(ad).trim();
          }
          if (k.constructor.name === 'CSSFontFaceRule') {
            sonuc.font_face.push({ aile: k.style.getPropertyValue('font-family'), agirlik: k.style.getPropertyValue('font-weight'), kaynak: k.style.getPropertyValue('src').slice(0, 200) });
          }
        }
      }
      // Görünen öğelerde kullanılan renkler ve yazı tipleri (alanla ağırlıklı)
      const ekle = (tablo, anahtar, agirlik) => { if (anahtar) tablo[anahtar] = (tablo[anahtar] || 0) + agirlik; };
      for (const el of Array.from(document.querySelectorAll('body *'))) {
        const r = el.getBoundingClientRect();
        if (r.width < 2 || r.height < 2) continue;
        const s = getComputedStyle(el);
        if (s.visibility === 'hidden' || s.display === 'none' || Number(s.opacity) === 0) continue;
        const alan = Math.min(r.width * r.height, 1440 * 900);
        if (s.backgroundColor && !/rgba\(0, 0, 0, 0\)|transparent/.test(s.backgroundColor)) ekle(sonuc.renkler, 'zemin ' + s.backgroundColor, alan);
        const metin = Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim());
        if (metin) {
          ekle(sonuc.renkler, 'yazi ' + s.color, r.width * r.height);
          ekle(sonuc.yazi_tipleri, `${s.fontFamily.split(',')[0].trim()} ${s.fontWeight}`, r.width * r.height);
        }
      }
      sonuc.basliklar = Array.from(document.querySelectorAll('h1, h2, h3')).map((h) => {
        const s = getComputedStyle(h);
        return { etiket: h.tagName, metin: h.innerText.trim().replace(/\s+/g, ' '), punto: s.fontSize, agirlik: s.fontWeight, harf_araligi: s.letterSpacing, renk: s.color };
      }).filter((h) => h.metin).slice(0, 30);
      sonuc.dugmeler = Array.from(new Set(Array.from(document.querySelectorAll('a, button'))
        .filter((a) => /button|btn|cta/i.test(a.className) || a.tagName === 'BUTTON')
        .map((a) => a.innerText.trim().replace(/\s+/g, ' ')).filter(Boolean))).slice(0, 30);
      const logolar = Array.from(document.querySelectorAll('img, link[rel*="icon"], meta[property="og:image"]'))
        .map((e) => ({ yol: e.currentSrc || e.src || e.href || e.content, alt: e.alt || e.rel || e.getAttribute('property') || '' }))
        .filter((l) => l.yol && /logo|brand|mark|icon|og:image/i.test(l.yol + ' ' + l.alt));
      // Partner, müşteri ve teknoloji logoları marka logosu değildir
      sonuc.logo_adaylari = logolar.filter((l) => !/partner|client|musteri|referans|sponsor/i.test(l.yol));
      // Başlıktaki (header, nav, .logo) satır içi SVG logolar: currentColor gerçek renge çevrilerek saklanır
      sonuc.satir_ici_logolar = Array.from(document.querySelectorAll('header svg, nav svg, [class*="logo"] svg, svg[aria-label*="ogo" i]'))
        .filter((el) => { const r = el.getBoundingClientRect(); return r.width >= 16 && r.height >= 16 && el.querySelectorAll('path').length; })
        .slice(0, 4)
        .map((el) => {
          const kopya = el.cloneNode(true);
          const renk = getComputedStyle(el).color;
          kopya.removeAttribute('style'); kopya.removeAttribute('class');
          let metin = kopya.outerHTML.replace(/currentColor/g, renk);
          if (!/xmlns=/.test(metin)) metin = metin.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"');
          return { etiket: el.getAttribute('aria-label') || '', renk, svg: metin };
        });
      sonuc.tema_rengi = (document.querySelector('meta[name="theme-color"]') || {}).content || null;
      sonuc.aciklama = (document.querySelector('meta[name="description"]') || {}).content || null;
      sonuc.baslik = document.title;
      return sonuc;
    });

    const sirala = (t) => Object.entries(t).sort((a, b) => b[1] - a[1]).slice(0, 25).map(([k, v]) => ({ deger: k, pay: v }));
    const toplamRenk = Object.values(veri.renkler).reduce((a, b) => a + b, 0) || 1;
    veri.renkler = sirala(veri.renkler).map((r) => ({ ...r, pay: Number((r.pay / toplamRenk).toFixed(4)) }));
    const toplamYazi = Object.values(veri.yazi_tipleri).reduce((a, b) => a + b, 0) || 1;
    veri.yazi_tipleri = sirala(veri.yazi_tipleri).map((r) => ({ ...r, pay: Number((r.pay / toplamYazi).toFixed(4)) }));

    // Logo adaylarını indir (sadece aynı site)
    const site = new URL(adres);
    const indirilen = [];
    for (const l of veri.logo_adaylari) {
      try {
        const u = new URL(l.yol, adres);
        if (u.hostname !== site.hostname || !/\.(svg|png|webp|jpe?g)$/i.test(u.pathname)) continue;
        const ad = path.basename(u.pathname);
        if (indirilen.includes(ad)) continue;
        // Tarayıcının içinden indirilir (sayfayla aynı ağ yolu ve vekil sunucu)
        const b64 = await sayfa.evaluate(async (href) => {
          const y = await fetch(href);
          if (!y.ok) return null;
          const bayt = new Uint8Array(await y.arrayBuffer());
          let s = '';
          for (let i = 0; i < bayt.length; i += 0x8000) s += String.fromCharCode.apply(null, bayt.subarray(i, i + 0x8000));
          return btoa(s);
        }, u.href);
        if (!b64) continue;
        fs.writeFileSync(path.join(logoKlasor, ad), Buffer.from(b64, 'base64'));
        indirilen.push(ad);
      } catch (e) { console.error(`logo atlandı: ${l.yol} (${e.message})`); }
    }
    // Aynı logo (aynı yol verisi, aynı renk) birden çok yerde olabilir; bir kez saklanır
    const gorulen = new Set();
    veri.satir_ici_logolar = veri.satir_ici_logolar.filter((l) => !gorulen.has(l.svg) && gorulen.add(l.svg));
    veri.satir_ici_logolar.forEach((l, i) => {
      const ad = `satir-ici-logo-${i + 1}.svg`;
      fs.writeFileSync(path.join(logoKlasor, ad), '<?xml version="1.0" encoding="UTF-8"?>\n' + l.svg + '\n');
      indirilen.push(ad);
      delete l.svg;
    });
    veri.indirilen_logolar = indirilen;
    veri.adres = adres;
    veri.tarih = new Date().toISOString().slice(0, 10);

    const mobil = await tarayici.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
    await mobil.goto(adres, { waitUntil: 'networkidle', timeout: 60000 });
    await mobil.waitForTimeout(1200);
    await mobil.screenshot({ path: path.join(ref, 'site-mobil.png') });

    fs.writeFileSync(path.join(ref, 'cikarim.json'), JSON.stringify(veri, null, 2));
    console.log(JSON.stringify({
      klasor: path.relative(LAB, hedef),
      css_degiskeni: Object.keys(veri.css_degiskenleri).length,
      ilk_renkler: veri.renkler.slice(0, 8).map((r) => r.deger),
      yazi_tipleri: veri.yazi_tipleri.slice(0, 4).map((r) => r.deger),
      logolar: indirilen,
    }, null, 2));
  } finally {
    await tarayici.close();
  }
})().catch((e) => {
  console.error('HATA: ' + e.message);
  if (/ERR_TUNNEL|ERR_CONNECTION|403/.test(e.message)) console.error('Siteye ulaşılamadı. Ağ bağlantısını kontrol et ya da logo ve ekran görüntülerini elle ekle.');
  process.exit(1);
});
