#!/usr/bin/env node
/*
 * Kod sahnesini (HTML, Canvas, SVG ya da Three.js animasyonu) kare kare çekip MP4'e çevirir. Kredi harcamaz.
 *
 * Sayfa sözleşmesi (ayrıntı: docs/kod-hatti.md):
 *   window.SURE      sahnenin süresi (saniye)
 *   window.kare(t)   t saniyesindeki kareyi çizer; saf zaman fonksiyonu, kareler arasında durum taşımaz
 *   window.HAZIR     (isteğe bağlı) yazı tipleri ve görseller yüklenince çözülen Promise
 *   Sayfa ?w=1080&h=1920 parametrelerini okur. Çekim sırasında window.KOD_RENDER = true olur; sayfa kendi
 *   önizleme döngüsünü başlatmaz. CSS animasyonları da desteklenir: her karede o zamana sarılırlar.
 *
 * Kullanım:
 *   node scripts/kod_render.cjs projects/<marka>/<proje>/kod/S03_v1.html             video: renders/S03_vN.mp4 + log.csv (kredi 0)
 *   node scripts/kod_render.cjs projects/<marka>/<proje>/kod/S03_v1.html --ilk-son   kareler: frames/S03_ilk_vN.png, S03_son_vN.png
 *   node scripts/kod_render.cjs <html> --kareler 0,1.5,orta,son              sadece inceleme kareleri (PNG)
 *   node scripts/kod_render.cjs <html> --cikti /yol/deneme.mp4 [--boyut 1080x1920] [--fps 30] [--sure 4]
 *
 * Sayfa file:// yerine sanal bir yerel adresten açılır (http://kod.yerel/...): kök, video-lab klasörüdür. Böylece ES
 * modülleri, fetch() ile okunan JSON ve /vendor/js/ altındaki kütüphaneler (scripts/kutuphane_getir.sh) çalışır.
 *
 * Boyut ve fps varsayılanı projenin brief.md dosyasından okunur (proje dışında 1080x1920, 30 fps).
 * Gereken: Node 18+, ffmpeg, python3, Google Chrome (ya da Edge) ve playwright-core. Klasörün kökünde bir kez:
 *   npm install          (package.json'daki playwright-core'u kurar; tarayıcı olarak bilgisayardaki Chrome kullanılır)
 * Durum kontrolü: python3 scripts/arac_kontrol.py
 * Sistemdeki Chrome'u kullanmak için: CHROME_YOLU="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
 */
'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawn, spawnSync } = require('child_process');

const BETIKLER = __dirname;
const LAB_KOKU = path.resolve(__dirname, '..');
const SANAL_KOK = 'http://kod.yerel';
const SAHNE_ADI = /^(S\d{2,3}[a-z]?)_v\d+\.html?$/i;

class KodHatasi extends Error {}

// Hata fırlatır; en dıştaki yakalayıcı mesajı yazar ve tarayıcıyla ffmpeg'i kapattıktan sonra 1 koduyla çıkar.
function hata(mesaj) {
  throw new KodHatasi(mesaj);
}

function yardim() {
  const metin = fs.readFileSync(__filename, 'utf8');
  const bas = metin.indexOf('/*') + 2;
  const son = metin.indexOf('*/');
  console.log(metin.slice(bas, son).replace(/^ \* ?/gm, '').trim());
}

function argumanlari_oku(argv) {
  const a = { html: null, cikti: null, boyut: null, fps: null, sure: null, kareler: null, ilkSon: false, ad: null };
  for (let i = 0; i < argv.length; i++) {
    const x = argv[i];
    const deger = () => {
      if (i + 1 >= argv.length) hata(`${x} bir değer ister`);
      return argv[++i];
    };
    if (x === '--cikti') a.cikti = deger();
    else if (x === '--boyut') a.boyut = deger();
    else if (x === '--fps') a.fps = Number(deger());
    else if (x === '--sure') a.sure = Number(String(deger()).replace(',', '.'));
    else if (x === '--kareler') a.kareler = deger();
    else if (x === '--ilk-son') a.ilkSon = true;
    else if (x === '--ad') a.ad = deger();
    else if (x === '-h' || x === '--help') { yardim(); process.exit(0); }
    else if (x.startsWith('--')) hata(`bilinmeyen seçenek: ${x} (yardım için --help)`);
    else if (!a.html) a.html = x;
    else hata(`fazla argüman: ${x}`);
  }
  if (!a.html) { yardim(); process.exit(1); }
  return a;
}

// projects/<marka>/<proje>/kod/<dosya>.html ise <proje> klasörünü döndürür (alt çizgiyle başlayan şablon klasörü hariç)
function proje_bul(html) {
  const kod = path.dirname(html);
  if (path.basename(kod) !== 'kod') return null;
  const proje = path.dirname(kod);
  if (path.basename(proje).startsWith('_')) return null;
  return fs.existsSync(path.join(proje, 'shots.csv')) ? proje : null;
}

function brief_oku(proje) {
  const hedef = { boyut: '1080x1920', fps: 30 };
  const yol = proje && path.join(proje, 'brief.md');
  if (!yol || !fs.existsSync(yol)) return hedef;
  const metin = fs.readFileSync(yol, 'utf8').normalize('NFC');
  let m = metin.match(/Çıkış çözünürlüğü\s*:\s*(\d{3,4})\s*[xX×]\s*(\d{3,4})/);
  if (m) hedef.boyut = `${m[1]}x${m[2]}`;
  m = metin.match(/Kare hızı\s*:\s*(\d+)/);
  if (m) hedef.fps = Number(m[1]);
  return hedef;
}

function playwright_yukle() {
  const adaylar = ['playwright', 'playwright-core'];
  for (const ad of adaylar) {
    try { return require(ad); } catch (e) { /* sıradakini dene */ }
  }
  const npm = spawnSync('npm', ['root', '-g'], { encoding: 'utf8', shell: process.platform === 'win32' });
  const kok = (npm.stdout || '').trim();
  for (const ad of adaylar) {
    try { if (kok) return require(path.join(kok, ad)); } catch (e) { /* sıradakini dene */ }
  }
  hata('Playwright bulunamadı. Klasörün kökünde bir kez "npm install" çalıştır (python3 scripts/arac_kontrol.py ne yapılacağını söyler).');
}

async function tarayici_ac(pw) {
  // --enable-unsafe-swiftshader: ekran kartı olmayan ortamda WebGL (Three.js) yazılımla çalışsın. Sadece kendi sayfalarımızı açarız.
  const args = ['--force-color-profile=srgb', '--hide-scrollbars', '--font-render-hinting=none', '--enable-unsafe-swiftshader'];
  const denemeler = [];
  if (process.env.CHROME_YOLU) denemeler.push({ executablePath: process.env.CHROME_YOLU });
  // Sırayla: Playwright'ın kendi Chromium'u, bilgisayardaki Chrome, Windows'ta her zaman olan Edge
  denemeler.push({}, { channel: 'chrome' }, { channel: 'msedge' });
  let sonHata;
  for (const secenek of denemeler) {
    try { return await pw.chromium.launch({ ...secenek, args }); } catch (e) { sonHata = e; }
  }
  hata(`Chromium açılamadı: ${String(sonHata && sonHata.message).split('\n')[0]}\n` +
    'Google Chrome kurulu olmalı (ya da "npx playwright install chromium"). Başka bir yerdeyse CHROME_YOLU ile göster.');
}

// Sayfa yüklenmeden önce çalışır: rastgelelik ve saat kare zamanına bağlanır, böylece aynı t her seferinde aynı kareyi verir.
function baslangic_betigi() {
  window.KOD_RENDER = true;
  let s = 0x2f6b9a3d;
  Math.random = function () {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  window.__kodZaman = 0;
  const bas = Date.UTC(2026, 0, 1);
  Date.now = () => bas + window.__kodZaman * 1000;
  try { performance.now = () => window.__kodZaman * 1000; } catch (e) { /* salt okunursa geç */ }
}

// Sayfanın dosyalarını diskten sunar; sunulan kökün dışına çıkan istekleri reddeder.
async function sanal_sunucu_kur(baglam, kok) {
  await baglam.route(`${SANAL_KOK}/**`, async (rota) => {
    const adres = new URL(rota.request().url());
    const yol = path.resolve(kok, `.${decodeURIComponent(adres.pathname)}`);
    if ((yol !== kok && !yol.startsWith(kok + path.sep)) || !fs.existsSync(yol) || !fs.statSync(yol).isFile()) {
      await rota.fulfill({ status: 404, body: 'yok' });
      return;
    }
    await rota.fulfill({ path: yol });
  });
}

function sanal_adres(kok, html) {
  const goreli = path.relative(kok, html).split(path.sep).map(encodeURIComponent).join('/');
  return `${SANAL_KOK}/${goreli}`;
}

async function kareye_git(sayfa, t) {
  try {
    await sayfa.evaluate(async (t) => {
      window.__kodZaman = t;
      if (typeof window.kare === 'function') await window.kare(t);
      for (const a of document.getAnimations()) { a.pause(); a.currentTime = t * 1000; }
    }, t);
  } catch (e) {
    const ilkSatir = String(e && e.message).replace(/^page\.evaluate:\s*/, '').split('\n')[0];
    hata(`kare(${t.toFixed(3)}) çalışırken sayfada JavaScript hatası: ${ilkSatir}`);
  }
}

function sure_bekle(vaat, ms, mesaj) {
  let zamanlayici;
  const zaman = new Promise((_, red) => { zamanlayici = setTimeout(() => red(new Error(mesaj)), ms); });
  return Promise.race([vaat, zaman]).finally(() => clearTimeout(zamanlayici));
}

function kodlayici_ac(cikti, fps) {
  const args = ['-hide_banner', '-loglevel', 'error', '-y',
    '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-r', String(fps),
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
    '-movflags', '+faststart', cikti];
  const p = spawn('ffmpeg', args, { stdio: ['pipe', 'ignore', 'pipe'] });
  let hataMetni = '';
  p.stderr.on('data', (d) => { hataMetni += d; });
  p.stdin.on('error', () => { /* ffmpeg kapanırsa hata aşağıda raporlanır */ });
  const bitti = new Promise((coz, red) => {
    p.on('error', (e) => red(new Error(`ffmpeg başlatılamadı: ${e.message}`)));
    p.on('close', (kod) => (kod === 0 ? coz() : red(new Error(`ffmpeg hata verdi (kod ${kod}):\n${hataMetni.slice(-2000)}`))));
  });
  return { p, bitti };
}

async function yaz(akis, veri) {
  if (!akis.write(veri)) await new Promise((coz) => akis.once('drain', coz));
}

function zamanlari_coz(metin, sure, fps, kareSayisi) {
  const son = (kareSayisi - 1) / fps;
  return metin.split(',').map((x) => x.trim()).filter(Boolean).map((x) => {
    if (x === 'son') return son;
    if (x === 'orta') return sure / 2;
    if (x === 'ilk') return 0;
    const t = Number(x);
    if (!Number.isFinite(t) || t < 0) hata(`--kareler değeri anlaşılmadı: ${x} (ondalık için nokta kullan: 1.5)`);
    return Math.min(t, son);
  });
}

function projeye_kaydet(proje, oge) {
  const args = [path.join(BETIKLER, 'indir.py'), proje, '--ad', oge.ad, '--tur', oge.tur, '--yerel', oge.dosya,
    '--shot', oge.shot, '--model', 'kod', '--prompt', oge.kaynak, '--kredi', '0', '--not', oge.not];
  // Windows'ta python3 komutu çoğu zaman yoktur; python ya da py denenir
  let r;
  for (const py of (process.platform === 'win32' ? ['python', 'py', 'python3'] : ['python3', 'python'])) {
    r = spawnSync(py, args, { encoding: 'utf8' });
    if (!r.error) break;
  }
  if (r.status !== 0) hata(`indir.py kaydedemedi:\n${r.stderr || r.stdout}`);
  const m = (r.stdout || '').match(/kaydedildi:\s*(\S+)/);
  return m ? m[1] : null;
}

async function main() {
  const a = argumanlari_oku(process.argv.slice(2));
  const html = path.resolve(a.html);
  if (!fs.existsSync(html)) hata(`HTML bulunamadı: ${html}`);
  if (spawnSync('ffmpeg', ['-version']).status !== 0) hata('ffmpeg bulunamadı. Ne yapılacağını görmek için: python3 scripts/arac_kontrol.py');

  const proje = a.cikti ? null : proje_bul(html);
  const hedef = brief_oku(proje_bul(html));
  const boyut = (a.boyut || hedef.boyut).match(/^(\d+)x(\d+)$/);
  if (!boyut) hata(`--boyut 1080x1920 biçiminde olmalı (gelen: ${a.boyut})`);
  const W = Number(boyut[1]);
  const H = Number(boyut[2]);
  if (W % 2 || H % 2) hata('Genişlik ve yükseklik çift sayı olmalı (H.264 için)');
  const fps = a.fps || hedef.fps;
  if (!(fps > 0)) hata('--fps pozitif olmalı');

  const eslesme = path.basename(html).match(SAHNE_ADI);
  const sahne = a.ad || (eslesme && eslesme[1]);
  if (proje && !sahne) hata('Dosya adı S03_v1.html biçiminde değil; --ad S03 ver ya da --cikti ile başka yere yaz.');

  const pw = playwright_yukle();
  const tarayici = await tarayici_ac(pw);
  const baslangic = Date.now();
  let gecici = null;
  try {
    const baglam = await tarayici.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    await baglam.addInitScript(baslangic_betigi);
    // Kök: HTML video-lab içindeyse video-lab klasörü, değilse HTML'nin kendi klasörü
    const kok = html.startsWith(LAB_KOKU + path.sep) ? LAB_KOKU : path.dirname(html);
    await sanal_sunucu_kur(baglam, kok);
    const sayfa = await baglam.newPage();
    const sayfaHatalari = [];
    sayfa.on('pageerror', (e) => sayfaHatalari.push(e.message));
    sayfa.on('console', (m) => { if (m.type() === 'error') console.error(`sayfa konsolu: ${m.text()}`); });
    sayfa.on('requestfailed', (r) => console.error(`UYARI: yüklenemedi: ${r.url()} (${(r.failure() || {}).errorText || ''})`));
    sayfa.on('response', (r) => { if (r.status() >= 400) console.error(`UYARI: ${r.status()} ${r.url()}`); });
    const hatalari_denetle = (yer) => {
      if (sayfaHatalari.length) hata(`Sayfada JavaScript hatası (${yer}): ${sayfaHatalari[0]}`);
    };
    // Kare yakalama: Chromium'un hızlı kayıpsız PNG modu (normal ekran görüntüsünden yaklaşık 3,5 kat hızlı).
    // Desteklenmezse Playwright'ın kendi ekran görüntüsüne düşer.
    const cdp = await baglam.newCDPSession(sayfa);
    let hizli = true;
    const yakala = async () => {
      if (hizli) {
        try {
          const r = await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true });
          return Buffer.from(r.data, 'base64');
        } catch (e) {
          hizli = false;
        }
      }
      return sayfa.screenshot({ type: 'png' });
    };

    await sayfa.goto(`${sanal_adres(kok, html)}?w=${W}&h=${H}&render=1`, { waitUntil: 'load', timeout: 60000 });
    const bilgi = await sure_bekle(sayfa.evaluate(async () => {
      if (window.HAZIR) await window.HAZIR;
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
      return {
        sure: Number(window.SURE) || null,
        kareVar: typeof window.kare === 'function',
        animasyon: document.getAnimations().length,
      };
    }), 60000, 'window.HAZIR 60 saniyede çözülmedi (yüklenemeyen yazı tipi ya da görsel olabilir)');
    hatalari_denetle('yükleme');
    if (!bilgi.kareVar && !bilgi.animasyon) hata('Sayfada window.kare(t) yok ve CSS animasyonu da yok; çekilecek hareket bulunamadı.');
    const sure = a.sure || bilgi.sure;
    if (!(sure > 0)) hata('Süre bilinmiyor: sayfada window.SURE tanımla ya da --sure ver.');
    const kareSayisi = Math.max(1, Math.round(sure * fps));

    // 1) Sadece inceleme kareleri
    if (a.kareler) {
      const klasor = a.cikti ? path.resolve(a.cikti)
        : path.join(proje || path.dirname(html), proje ? 'renders' : '', '_kareler', path.basename(html, path.extname(html)));
      fs.mkdirSync(klasor, { recursive: true });
      const dosyalar = [];
      for (const t of zamanlari_coz(a.kareler, sure, fps, kareSayisi)) {
        await kareye_git(sayfa, t);
        hatalari_denetle(`t=${t.toFixed(2)}`);
        const dosya = path.join(klasor, `t${t.toFixed(2)}.png`);
        fs.writeFileSync(dosya, await yakala());
        dosyalar.push(dosya);
      }
      console.log(JSON.stringify({ html, boyut: `${W}x${H}`, sure_sn: sure, kareler: dosyalar }, null, 2));
      return;
    }

    // 2) Kapı 2 panosu için ilk ve son kare (frames/ altına sürümlü kaydedilir)
    if (a.ilkSon) {
      if (!proje) hata('--ilk-son sadece bir projenin kod/ klasörü  altındaki dosyalarla çalışır.');
      gecici = fs.mkdtempSync(path.join(os.tmpdir(), 'kod_kare_'));
      const sonuc = {};
      for (const [etiket, t] of [['ilk', 0], ['son', (kareSayisi - 1) / fps]]) {
        await kareye_git(sayfa, t);
        hatalari_denetle(`${etiket} kare`);
        const dosya = path.join(gecici, `${etiket}.png`);
        fs.writeFileSync(dosya, await yakala());
        sonuc[etiket] = projeye_kaydet(proje, {
          ad: `${sahne}_${etiket}`, tur: 'gorsel', dosya, shot: sahne,
          kaynak: path.relative(proje, html), not: `kod karesi t=${t.toFixed(2)}`,
        });
      }
      console.log(JSON.stringify({ html, boyut: `${W}x${H}`, ilk_kare: sonuc.ilk, son_kare: sonuc.son }, null, 2));
      return;
    }

    // 3) Video
    let cikti;
    if (a.cikti) cikti = path.resolve(a.cikti);
    else if (proje) {
      gecici = fs.mkdtempSync(path.join(os.tmpdir(), 'kod_render_'));
      cikti = path.join(gecici, `${sahne}.mp4`);
    } else cikti = path.join(path.dirname(html), `${path.basename(html, path.extname(html))}.mp4`);
    fs.mkdirSync(path.dirname(cikti), { recursive: true });

    const { p, bitti } = kodlayici_ac(cikti, fps);
    try {
      let sonYuzde = -1;
      for (let i = 0; i < kareSayisi; i++) {
        await kareye_git(sayfa, i / fps);
        hatalari_denetle(`kare ${i}`);
        await yaz(p.stdin, await yakala());
        const yuzde = Math.floor(((i + 1) / kareSayisi) * 4) * 25;
        if (yuzde !== sonYuzde && yuzde > 0) { console.error(`kare ${i + 1}/${kareSayisi} (%${yuzde})`); sonYuzde = yuzde; }
      }
      p.stdin.end();
      await bitti;
    } catch (e) {
      p.kill('SIGKILL');
      bitti.catch(() => {});
      fs.rmSync(cikti, { force: true });   // yarım kalmış video bırakma
      throw e;
    }

    let kayit = cikti;
    if (proje) {
      kayit = projeye_kaydet(proje, {
        ad: sahne, tur: 'video', dosya: cikti, shot: sahne,
        kaynak: path.relative(proje, html), not: `kod render ${W}x${H} ${fps}fps`,
      });
    }
    console.log(JSON.stringify({
      html, cikti: kayit, boyut: `${W}x${H}`, fps, sure_sn: sure, kare_sayisi: kareSayisi,
      render_sn: Math.round((Date.now() - baslangic) / 100) / 10,
    }, null, 2));
  } finally {
    await tarayici.close();
    if (gecici) fs.rmSync(gecici, { recursive: true, force: true });
  }
}

main().catch((e) => {
  console.error(`HATA: ${e instanceof KodHatasi ? e.message : (e && e.stack) || e}`);
  process.exitCode = 1;
});
