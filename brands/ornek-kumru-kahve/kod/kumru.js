// Kumru Kahve (hayali örnek marka) KOD SAHNESİ YARDIMCILARI
// Sahnede:
//   <script src="/brands/marka.js"></script>
//   <script src="/brands/ornek-kumru-kahve/kod/kumru.js"></script>
//   const K = kumruKur();                       // tuval, ölçü ve yardımcılar
//   window.HAZIR = K.hazir;                     // marka (renk, yazı tipi, logo) yüklenince çözülür
//   function kare(t) { K.zemin(t); ... }
// Bütün çizimler t'nin saf fonksiyonudur (kareler arasında durum yok). Renk ve yazı tipi marka.json'dan gelir.
(function () {
  function kumruKur(slug = 'ornek-kumru-kahve') {
    const parametre = new URLSearchParams(location.search);
    const W = Number(parametre.get('w')) || 1080;
    const H = Number(parametre.get('h')) || 1920;
    const U = Math.min(W, H) / 1080;
    const tuval = document.getElementById('tuval');
    tuval.width = W; tuval.height = H;
    const g = tuval.getContext('2d');

    const K = { W, H, U, g, M: null, parametre };
    K.hazir = markaYukle(slug).then((m) => { K.M = m; });

    const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
    const lerp = (a, b, k) => a + (b - a) * k;
    const ilerleme = (t, bas, sure) => clamp((t - bas) / sure);
    const EASE = {
      out: (k) => 1 - Math.pow(1 - k, 3),
      out5: (k) => 1 - Math.pow(1 - k, 5),
      inOut: (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2),
      geri: (k, s = 1.2) => 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2),
    };
    function rng(tohum) {
      let s = tohum >>> 0;
      return () => {
        s = (s + 0x6d2b79f5) | 0;
        let t = Math.imul(s ^ (s >>> 15), 1 | s);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }
    Object.assign(K, { clamp, lerp, ilerleme, EASE, rng });
    K.R = (ad) => K.M.renk[ad] ? K.M.renk[ad].hex : K.M.ek_renk[ad];
    K.buyuk = (s) => s.toLocaleUpperCase('tr-TR');

    // Kâğıt dokusu: tohumlu noktalar bir kez üretilir
    const DOKU = (() => {
      const r = rng(11);
      return Array.from({ length: 900 }, () => ({ x: r(), y: r(), a: r() }));
    })();

    // Zemin: süt köpüğü rengi, iki yumuşak sıcak leke yavaşça kayar, ince kâğıt dokusu
    K.zemin = (t, ton = 'warm') => {
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.fillStyle = K.R(ton);
      g.fillRect(0, 0, W, H);
      const lekeler = [
        { x: 0.15 + 0.05 * Math.sin(t * 0.5), y: 0.2 + 0.03 * Math.cos(t * 0.4), r: 0.75, renk: 'rgba(233, 212, 180, 0.75)' },
        { x: 0.9 + 0.04 * Math.cos(t * 0.45), y: 0.82 + 0.03 * Math.sin(t * 0.55), r: 0.65, renk: 'rgba(181, 72, 42, 0.10)' },
      ];
      for (const l of lekeler) {
        const gr = g.createRadialGradient(l.x * W, l.y * H, 0, l.x * W, l.y * H, l.r * W);
        gr.addColorStop(0, l.renk);
        gr.addColorStop(1, 'rgba(243, 233, 218, 0)');
        g.fillStyle = gr;
        g.fillRect(0, 0, W, H);
      }
      g.fillStyle = K.R('ink');
      for (const p of DOKU) {
        g.globalAlpha = 0.025 + 0.03 * p.a;
        g.fillRect(p.x * W, p.y * H, 2 * U, 2 * U);
      }
      g.globalAlpha = 1;
    };

    // Buhar: üç yumuşak dalga çizgisi, sürekli yukarı süzülür. (cx, alt) buharın çıktığı nokta, boy piksel.
    K.buhar = (t, cx, alt, boy, renk, kalinlik = 10, guc = 1) => {
      g.save();
      g.lineCap = 'round';
      g.strokeStyle = renk;
      g.lineWidth = kalinlik * U;
      for (let i = 0; i < 3; i++) {
        const faz = ((t * 0.45 + i / 3) % 1);
        const y0 = alt - faz * boy * 0.35;
        const a = Math.sin(faz * Math.PI) * guc;
        if (a <= 0.01) continue;
        g.globalAlpha = a * 0.85;
        g.beginPath();
        const x0 = cx + (i - 1) * 34 * U;
        for (let s = 0; s <= 24; s++) {
          const k = s / 24;
          const x = x0 + Math.sin(k * Math.PI * 2 + t * 2.2 + i) * 14 * U * (0.4 + k);
          const y = y0 - k * boy * 0.65;
          if (s === 0) g.moveTo(x, y); else g.lineTo(x, y);
        }
        g.stroke();
      }
      g.restore();
    };

    // Fincan (yandan): gövde, kulp ve tabak. (cx, cy) gövdenin üst kenarının ortası, s ölçek (1 = 300 px genişlik)
    K.fincan = (cx, cy, s, renk) => {
      const w = 300 * U * s, h = 200 * U * s;
      g.save();
      g.fillStyle = renk;
      g.strokeStyle = renk;
      g.beginPath();
      g.moveTo(cx - w / 2, cy);
      g.lineTo(cx + w / 2, cy);
      g.lineTo(cx + w / 2, cy + h * 0.35);
      g.bezierCurveTo(cx + w / 2, cy + h * 0.95, cx + w * 0.22, cy + h, cx, cy + h);
      g.bezierCurveTo(cx - w * 0.22, cy + h, cx - w / 2, cy + h * 0.95, cx - w / 2, cy + h * 0.35);
      g.closePath();
      g.fill();
      g.lineWidth = 24 * U * s;
      g.lineCap = 'round';
      g.beginPath();
      g.moveTo(cx + w / 2, cy + h * 0.18);
      g.bezierCurveTo(cx + w * 0.82, cy + h * 0.15, cx + w * 0.82, cy + h * 0.62, cx + w * 0.44, cy + h * 0.7);
      g.stroke();
      const tw = w * 1.45, th = 26 * U * s;
      g.beginPath();
      g.roundRect(cx - tw / 2, cy + h + 14 * U * s, tw, th, th / 2);
      g.fill();
      g.restore();
      return { w, h };
    };

    // Kelimeler maskenin içinden sırayla yükselir (Türkçe işaretler için üstte ve altta pay)
    K.kelimeKelime = (t, satirlar, merkezY, font, puntoPx, oran, bas, renkler, aralik = 0.09) => {
      g.font = font;
      g.textBaseline = 'alphabetic';
      g.textAlign = 'left';
      const satirAraligi = puntoPx * 1.12;
      const ustY = merkezY - ((satirlar.length - 1) * satirAraligi) / 2;
      let sira = 0;
      satirlar.forEach((satir, si) => {
        const taban = ustY + si * satirAraligi + puntoPx * oran / 2;
        const kelimeler = satir.split(' ');
        const bosluk = g.measureText(' ').width;
        const gen = kelimeler.map((k) => g.measureText(k).width);
        const toplam = gen.reduce((a, b) => a + b, 0) + bosluk * (kelimeler.length - 1);
        let x = (W - toplam) / 2;
        g.save();
        g.beginPath();
        g.rect(0, taban - puntoPx * 1.05, W, puntoPx * 1.4);
        g.clip();
        kelimeler.forEach((kelime, ki) => {
          const k = ilerleme(t, bas + sira * aralik, 0.65);
          g.globalAlpha = clamp(k * 4);
          g.fillStyle = Array.isArray(renkler) ? renkler[si] : renkler;
          g.fillText(kelime, x, taban + (1 - EASE.geri(k)) * puntoPx * 1.1);
          x += gen[ki] + bosluk;
          sira += 1;
        });
        g.restore();
      });
      g.globalAlpha = 1;
      return { ust: ustY - puntoPx * oran / 2, alt: ustY + (satirlar.length - 1) * satirAraligi + puntoPx * oran / 2 };
    };

    // Ortalanmış etiket: büyük harf, geniş aralık
    K.etiket = (metin, x, y, buyukHarfPx, renk, alfa = 1) => {
      const p = K.M.punto(buyukHarfPx * U);
      const ar = 0.18 * p;
      g.font = K.M.font(800, p);
      g.letterSpacing = `${ar}px`;
      g.textAlign = 'center';
      g.globalAlpha = alfa;
      g.fillStyle = renk;
      g.fillText(K.buyuk(metin), x + ar / 2, y);
      g.letterSpacing = '0px';
      g.textAlign = 'left';
      g.globalAlpha = 1;
    };

    // Marka işareti (rozet): ölçeklenerek ve hafif dönerek girer. k: 0..1
    K.isaret = (cx, cy, cap, k) => {
      if (k <= 0) return;
      const im = K.M.logo.isaret;
      const s = EASE.geri(clamp(k), 1.6);
      g.save();
      g.translate(cx, cy);
      g.rotate((1 - EASE.out(clamp(k))) * -0.5);
      g.scale(s, s);
      g.drawImage(im, -cap / 2, -cap / 2, cap, cap);
      g.restore();
    };

    // Yazı logosu: "Kumru Kahve", harf harf açılır (soldan sağa maske). k: 0..1
    K.yaziLogo = (cx, taban, buyukHarfPx, k, renk) => {
      const yl = K.M.yazi_logosu || { metin: K.M.ad, agirlik: 700 };
      const p = K.M.punto2(buyukHarfPx * U);
      g.font = K.M.font2(yl.agirlik || 700, p);
      g.textAlign = 'left';
      const w = g.measureText(yl.metin).width;
      const x = cx - w / 2;
      g.save();
      g.beginPath();
      g.rect(x - 10 * U, taban - p * 1.1, (w + 20 * U) * EASE.inOut(clamp(k)), p * 1.5);
      g.clip();
      g.fillStyle = renk;
      g.fillText(yl.metin, x, taban);
      g.restore();
      return w;
    };

    // Önizleme döngüsü (render sırasında çalışmaz): boşluk durdurur, oklar kare kare, ?t=1.5 tek kare
    K.onizleme = (SURE, kare) => {
      if (window.KOD_RENDER) return;
      document.body.classList.add('onizleme');
      const bilgi = document.getElementById('bilgi');
      const sabit = parametre.get('t');
      K.hazir.then(() => {
        if (sabit !== null) { kare(Number(sabit)); return; }
        let t = 0, onceki = null, durdu = false;
        addEventListener('keydown', (e) => {
          if (e.code === 'Space') { durdu = !durdu; e.preventDefault(); }
          if (e.code === 'ArrowRight') { durdu = true; t = Math.min(SURE, t + 1 / 30); }
          if (e.code === 'ArrowLeft') { durdu = true; t = Math.max(0, t - 1 / 30); }
        });
        const dongu = (an) => {
          if (onceki !== null && !durdu) t = (t + (an - onceki) / 1000) % SURE;
          onceki = an;
          kare(t);
          if (bilgi) bilgi.textContent = `${t.toFixed(2)} / ${SURE} sn`;
          requestAnimationFrame(dongu);
        };
        requestAnimationFrame(dongu);
      });
    };
    return K;
  }
  window.kumruKur = kumruKur;
})();
