/* Hakan Yazıcı Video Agent: Video Lab yerel arayüzü. Video üretmez; izler, gösterir, not alır, Claude'a mesaj hazırlar. */
"use strict";

const $ = (s, k = document) => k.querySelector(s);
const $$ = (s, k = document) => [...k.querySelectorAll(s)];
const icerik = $("#icerik");

// ---------- yardımcılar ----------
const kac = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const dosyaUrl = (yol) => "/dosya/" + String(yol).split("/").map(encodeURIComponent).join("/");
const boyutYaz = (b) => (b > 1048576 ? (b / 1048576).toFixed(1) + " MB" : b > 1024 ? Math.round(b / 1024) + " KB" : b + " B");
const sn = (x) => { const v = parseFloat(String(x ?? "").replace(",", ".")); return Number.isFinite(v) ? v : null; };
const sureYaz = (s) => { if (s == null) return "-"; const m = Math.floor(s / 60), r = s - m * 60; return m ? `${m}:${r.toFixed(1).padStart(4, "0")}` : `${r.toFixed(1)} sn`; };

async function api(yol, secenek) {
  const r = await fetch(yol, secenek);
  const veri = await r.json().catch(() => ({ hata: "Sunucudan anlaşılır cevap gelmedi" }));
  if (!r.ok) throw new Error(veri.hata || r.statusText);
  return veri;
}
const gonder = (yol, veri) => api(yol, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(veri) });

function ileti(metin, kotu = false) {
  const d = document.createElement("div");
  d.className = "ileti" + (kotu ? " kotu" : "");
  d.textContent = metin;
  document.body.appendChild(d);
  setTimeout(() => d.remove(), kotu ? 6000 : 3200);
}

async function kopyala(metin) {
  try { await navigator.clipboard.writeText(metin); ileti("Kopyalandı. Claude'a yapıştırabilirsin."); }
  catch { const t = document.createElement("textarea"); t.value = metin; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove(); ileti("Kopyalandı."); }
}

// küçük markdown çevirici (başlık, liste, tablo, kod, kalın, eğik, bağlantı, alıntı)
function md(metin) {
  if (!metin) return '<p class="soluk">Boş.</p>';
  const satirlar = String(metin).replace(/<!--[\s\S]*?-->/g, "").split("\n");
  let html = "", i = 0;
  const satirIci = (s) => kac(s)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/(^|[^*])\*([^*\s][^*]*)\*/g, "$1<i>$2</i>")
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>')
    .replace(/\[\[([^\]]+)\]\]/g, "<b>$1</b>");
  while (i < satirlar.length) {
    const s = satirlar[i];
    if (/^```/.test(s)) {
      const kod = []; i++;
      while (i < satirlar.length && !/^```/.test(satirlar[i])) kod.push(satirlar[i++]);
      i++; html += `<pre><code>${kac(kod.join("\n"))}</code></pre>`; continue;
    }
    const b = s.match(/^(#{1,4})\s+(.*)$/);
    if (b) { html += `<h${b[1].length}>${satirIci(b[2])}</h${b[1].length}>`; i++; continue; }
    if (/^\s*\|.*\|\s*$/.test(s) && i + 1 < satirlar.length && /^\s*\|[\s:|-]+\|\s*$/.test(satirlar[i + 1])) {
      const hucre = (x) => x.trim().replace(/^\||\|$/g, "").split("|").map((h) => h.trim());
      const bas = hucre(s); i += 2; const govde = [];
      while (i < satirlar.length && /^\s*\|.*\|\s*$/.test(satirlar[i])) govde.push(hucre(satirlar[i++]));
      html += `<div class="tablo-kap"><table><thead><tr>${bas.map((h) => `<th>${satirIci(h)}</th>`).join("")}</tr></thead><tbody>` +
        govde.map((r) => `<tr>${r.map((h) => `<td>${satirIci(h).replace(/&lt;br&gt;/g, "<br>")}</td>`).join("")}</tr>`).join("") + "</tbody></table></div>";
      continue;
    }
    if (/^\s*([-*]|\d+\.)\s+/.test(s)) {
      const sirali = /^\s*\d+\./.test(s); const ogeler = [];
      while (i < satirlar.length && /^\s*([-*]|\d+\.)\s+/.test(satirlar[i])) ogeler.push(satirlar[i++].replace(/^\s*([-*]|\d+\.)\s+/, ""));
      html += `<${sirali ? "ol" : "ul"}>${ogeler.map((o) => `<li>${satirIci(o)}</li>`).join("")}</${sirali ? "ol" : "ul"}>`; continue;
    }
    if (/^>\s?/.test(s)) { const q = []; while (i < satirlar.length && /^>\s?/.test(satirlar[i])) q.push(satirlar[i++].replace(/^>\s?/, "")); html += `<blockquote>${satirIci(q.join(" "))}</blockquote>`; continue; }
    if (/^---+\s*$/.test(s)) { html += "<hr>"; i++; continue; }
    if (!s.trim()) { i++; continue; }
    const p = [];
    while (i < satirlar.length && satirlar[i].trim() && !/^(#{1,4}\s|```|\s*\||\s*([-*]|\d+\.)\s|>)/.test(satirlar[i])) p.push(satirlar[i++]);
    if (!p.length) { p.push(satirlar[i++]); }
    html += `<p>${satirIci(p.join(" "))}</p>`;
  }
  return `<div class="md">${html}</div>`;
}

// bir markdown dosyasında "## Başlık" altındaki ilk tabloyu satır nesneleri olarak okur
function mdTablo(metin, baslik) {
  const s = String(metin || "").split("\n");
  let i = baslik ? s.findIndex((x) => x.trim().replace(/^#+\s*/, "") === baslik) : 0;
  if (i < 0) return [];
  while (i < s.length && !/^\s*\|/.test(s[i])) i++;
  if (i + 1 >= s.length) return [];
  const hucre = (x) => x.trim().replace(/^\||\|$/g, "").split("|").map((h) => h.trim());
  const bas = hucre(s[i]); i += 2; const sonuc = [];
  while (i < s.length && /^\s*\|/.test(s[i])) { const r = hucre(s[i++]); sonuc.push(Object.fromEntries(bas.map((b, k) => [b, r[k] ?? ""]))); }
  return sonuc;
}

const ASAMALAR = [["plan", "Plan", "hikâye ve sahneler"], ["kareler", "Kareler", "ilk ve son kareler"], ["video", "Video", "sahne videoları"], ["kurgu", "Kurgu", "montaj ve ses"], ["teslim", "Teslim", "eleştirmen onayı"]];
const DURUM_ADI = { taslak: "Taslak", "kare-hazir": "Kare hazır", "kare-onay": "Kare onaylı", "prompt-hazir": "Prompt hazır", uretildi: "Üretildi", secildi: "Seçildi" };
const DURUM_RENK = { taslak: "gri", "kare-hazir": "", "kare-onay": "", "prompt-hazir": "dikkat", uretildi: "dikkat", secildi: "iyi" };
const SAHNE_RENK = ["#0B1F44", "#1F4FD8", "#163BA6", "#4F74E0", "#2B3F66", "#5B7FE6"];

function asamaHatti(asama) {
  const k = ASAMALAR.findIndex((a) => a[0] === asama);
  return `<div class="hat">${ASAMALAR.map((a, j) => `<div class="adim ${j < k ? "bitti" : j === k ? "simdi" : ""}" data-no="0${j + 1}">${a[1]}<small>${a[2]}</small></div>`).join("")}</div>`;
}
const asamaAdi = (a) => (ASAMALAR.find((x) => x[0] === a) || [, a])[1];

function projeKarti(p) {
  const medya = p.son_video ? `<video src="${dosyaUrl(p.son_video.yol)}#t=1" preload="metadata" muted></video>` : `<div class="soluk kucuk">Henüz montaj yok</div>`;
  return `<a class="kart" href="#/proje/${p.marka}/${p.proje}">
    <div class="medya">${medya}</div>
    <div class="govde">
      <div class="satir ara"><span class="baslik">${kac(p.proje)}</span><span class="rozet">${asamaAdi(p.asama)}</span></div>
      <div class="soluk kucuk">${kac(p.marka)} · ${p.sahne} sahne · ${p.plan_sure ? p.plan_sure + " sn plan" : "süre yok"}</div>
      ${p.fikir ? `<div class="kucuk soluk">${kac(p.fikir.slice(0, 140))}${p.fikir.length > 140 ? "…" : ""}</div>` : ""}
      <div class="alt-satir"><span>${kac(p.degisti)}</span><span>Aç ↗</span></div>
    </div></a>`;
}

function ust(baslik, yol = "", sag = "", ikinci = "", etiket = "") {
  return `<div class="ust"><div>${yol ? `<div class="yol">${yol}</div>` : ""}${etiket ? `<div class="etiket">${etiket}</div>` : ""}<h1>${baslik}${ikinci ? `<span class="ikinci">${ikinci}</span>` : ""}</h1></div><div class="satir">${sag}</div></div>`;
}

// ---------- özel günler (tarifler/ozel-gun.md ile aynı liste) ----------
const OZEL_GUNLER = [
  ["Yılbaşı", 1, 1, "neşeli, umut"], ["Sevgililer Günü", 2, 14, "sıcak"], ["Dünya Kadınlar Günü", 3, 8, "saygılı, güçlü"],
  ["Çanakkale Zaferi ve Şehitleri Anma Günü", 3, 18, "anma, kampanya yok", true], ["23 Nisan Ulusal Egemenlik ve Çocuk Bayramı", 4, 23, "neşeli, çocuklar"],
  ["1 Mayıs Emek ve Dayanışma Günü", 5, 1, "saygılı, emek"], ["19 Mayıs Atatürk'ü Anma, Gençlik ve Spor Bayramı", 5, 19, "coşkulu, gençlik"],
  ["15 Temmuz Demokrasi ve Millî Birlik Günü", 7, 15, "anma, kampanya yok", true], ["30 Ağustos Zafer Bayramı", 8, 30, "gururlu, coşkulu"],
  ["29 Ekim Cumhuriyet Bayramı", 10, 29, "gururlu, coşkulu"], ["10 Kasım Atatürk'ü Anma Günü", 11, 10, "anma, sade, kampanya asla yok", true],
  ["Öğretmenler Günü", 11, 24, "teşekkür, sıcak"],
];
function nPazar(yil, ay, n) { const d = new Date(yil, ay - 1, 1); const ilk = (7 - d.getDay()) % 7; return new Date(yil, ay - 1, 1 + ilk + (n - 1) * 7); }
function sonCuma(yil, ay) { const d = new Date(yil, ay, 0); return new Date(yil, ay - 1, d.getDate() - ((d.getDay() + 2) % 7)); }
function yaklasanGunler(adet) {
  const bugun = new Date(); bugun.setHours(0, 0, 0, 0);
  const liste = [];
  for (const yil of [bugun.getFullYear(), bugun.getFullYear() + 1]) {
    for (const [ad, ay, gun, ton, anma] of OZEL_GUNLER) liste.push({ ad, ton, anma: !!anma, tarih: new Date(yil, ay - 1, gun) });
    liste.push({ ad: "Anneler Günü", ton: "duygusal, sıcak", tarih: nPazar(yil, 5, 2) });
    liste.push({ ad: "Babalar Günü", ton: "sıcak", tarih: nPazar(yil, 6, 3) });
    liste.push({ ad: "Efsane Cuma / Black Friday", ton: "kampanya tarifi", tarih: sonCuma(yil, 11) });
  }
  return liste.filter((g) => g.tarih >= bugun).sort((a, b) => a.tarih - b.tarih).slice(0, adet)
    .map((g) => ({ ...g, kalan: Math.round((g.tarih - bugun) / 86400000) }));
}

// ---------- sayfalar ----------
const sayfalar = {};

sayfalar.panel = async () => {
  const d = await api("/api/durum");
  const ar = d.araclar || {}, ay = d.ayarlar || {};
  const araclar = ar.araclar ? Object.entries(ar.araclar) : [];
  const eksik = araclar.filter(([, v]) => !v.tamam);
  const hf = { yok: "Kullanılmıyor", elle: "Elle", baglayici: "Bağlı" }[ay.higgsfield] || (ay.higgsfield || "-");
  icerik.innerHTML = `
    <section class="acilis">
      <div>
        <div class="etiket">Panel</div>
        <h1>${ay.kullanici_adi ? `Merhaba ${kac(ay.kullanici_adi)}.` : "Videoların."}<span class="ikinci">Hepsi tek yerde.</span></h1>
      </div>
      <div>
        <p>Projelerini, sahnelerini, kurguları ve eleştirileri buradan izle. Videoyu izlerken notunu saniyesiyle yaz; Claude bir sonraki turda uygular.</p>
        <div class="satir" style="margin-top:18px"><a class="dugme ana" href="#/claude">Claude'a mesaj hazırla <span class="ok">↗</span></a><a class="dugme" href="#/projeler">Projeleri incele</a></div>
      </div>
    </section>
    <div class="sutunlar" style="grid-template-columns:repeat(4,1fr)">
      <div><div class="no">01</div><div class="deger">${d.proje_sayisi}</div><div class="ad">Proje</div><div class="not"><a href="#/projeler">Projeleri aç</a></div></div>
      <div><div class="no">02</div><div class="deger">${d.marka_sayisi}</div><div class="ad">Marka</div><div class="not">Aktif: ${ay.aktif_marka ? `<a href="#/marka/${kac(ay.aktif_marka)}">${kac(ay.aktif_marka)}</a>` : "seçilmedi"}</div></div>
      <div><div class="no">03</div><div class="deger">${d.cikti_sayisi}</div><div class="ad">Bitmiş video</div><div class="not">Higgsfield: ${kac(hf)}</div></div>
      <div><div class="no">04</div><div class="deger" style="color:${eksik.length ? "var(--dikkat)" : "var(--iyi)"}">${eksik.length ? eksik.length : "✓"}</div><div class="ad">${eksik.length ? "Eksik araç" : "Araçlar hazır"}</div><div class="not">Kurulum: ${ay.kurulum_tamam ? "tamam" : 'bekliyor, Claude\'a "başlayalım" yaz'}</div></div>
    </div>
    ${eksik.length ? `<div class="panel" style="margin-top:24px;border-color:var(--dikkat)"><div class="etiket" style="color:var(--dikkat)">Eksik araçlar</div>${eksik.map(([k, v]) => `<div class="liste-satir"><span class="rozet dikkat">${kac(k)}</span><span class="kucuk">${kac(v.kurulum)}</span></div>`).join("")}</div>` : ""}
    <div class="ust" style="margin-top:56px"><div><div class="etiket">Son projeler</div><h2 style="margin:0">Kaldığın yerden.<span class="ikinci">Devam et.</span></h2></div><a class="dugme" href="#/projeler">Bütün projeler <span class="ok">→</span></a></div>
    ${d.son_projeler.length ? `<div class="izgara otomatik">${d.son_projeler.map(projeKarti).join("")}</div>` : `<div class="bos">Henüz proje yok. Claude'a "yeni video" yazarak başla.</div>`}
    ${await (async () => { try { const e = await egitimYukle(); const l = tumDersler(e), b = bitenler(); const say = l.filter((d) => b.has(d.id)).length; const sir = l.find((d) => !b.has(d.id)); return `<div class="egitim-serit"><div><div class="etiket">Eğitim</div><div style="font-weight:650;font-size:18px">${sir ? `Sıradaki ders: ${kac(sir.baslik)}` : "Bütün dersleri bitirdin."}</div><div class="kucuk soluk">İlk videodan aylık içerik planına, ${l.length} kısa ders ve hazır mesajlar.</div></div><div><div class="ilerleme"><i style="width:${(say / l.length) * 100}%"></i></div><div class="kucuk soluk" style="margin-top:6px">${say}/${l.length} ders</div></div><a class="dugme" href="#/egitim${sir ? "/" + sir.id : ""}">${say ? "Devam et" : "Başla"} <span class="ok">→</span></a></div>`; } catch { return ""; } })()}
    <div class="ust" style="margin-top:56px"><div><div class="etiket">Takvim</div><h2 style="margin:0">Yaklaşan özel günler.<span class="ikinci">Videosu şimdiden hazır olsun.</span></h2></div><a class="dugme" href="#/belgeler?yol=tarifler/ozel-gun.md">Özel gün tarifi <span class="ok">→</span></a></div>
    <div class="gunler">${yaklasanGunler(8).map((g) => `<div class="gun ${g.anma ? "anma" : ""}"><div class="kalan">${g.kalan === 0 ? "Bugün" : g.kalan}<small>${g.kalan === 0 ? "" : "gün"}</small></div><div class="ad">${kac(g.ad)}</div><div class="tarih">${g.tarih.toLocaleDateString("tr-TR", { day: "numeric", month: "long", weekday: "long" })} · ${kac(g.ton)}</div><a class="kucuk" style="margin-top:6px" href="#/claude?tur=yeni&tarif=ozel-gun&gun=${encodeURIComponent(g.ad)}">Mesajı hazırla ↗</a></div>`).join("")}</div>
    <p class="soluk kucuk" style="margin-top:10px">Ramazan ve Kurban Bayramı her yıl değiştiği için listede yok; tarihini Claude'a söyle.</p>
    <section class="koyu-blok"><div><div class="etiket">Yeni video</div><h2>Fikrini yaz.<span class="ikinci">Gerisini Claude hazırlasın.</span></h2><p>Tarif seç, markayı ve süreyi belirle; Claude'a yapıştıracağın mesaj hazır olsun.</p></div><a class="dugme" href="#/claude?tur=yeni">Mesajı hazırla <span class="ok">↗</span></a></section>`;
};

sayfalar.projeler = async (q) => {
  const [liste, markalar] = await Promise.all([api("/api/projeler"), api("/api/markalar")]);
  const ciz = () => {
    const ara = ($("#ara")?.value || "").toLocaleLowerCase("tr-TR"), m = $("#mfiltre")?.value || "", a = $("#afiltre")?.value || "";
    const s = liste.filter((p) => (!m || p.marka === m) && (!a || p.asama === a) && (!ara || (p.proje + " " + p.marka + " " + p.fikir).toLocaleLowerCase("tr-TR").includes(ara)));
    $("#liste").innerHTML = s.length ? `<div class="izgara otomatik">${s.map(projeKarti).join("")}</div>` : `<div class="bos">Eşleşen proje yok.</div>`;
  };
  icerik.innerHTML = ust("Projeler.", "", `<a class="dugme ana" href="#/claude?tur=yeni">Yeni video için mesaj <span class="ok">↗</span></a>`, "Hepsi tek listede.", "Projeler") + `
    <div class="izgara i3" style="margin-bottom:16px">
      <input id="ara" type="search" placeholder="Proje, marka ya da fikir ara">
      <select id="mfiltre"><option value="">Bütün markalar</option>${markalar.map((m) => `<option value="${kac(m.slug)}" ${q.marka === m.slug ? "selected" : ""}>${kac(m.ad)}</option>`).join("")}<option value="genel">genel</option></select>
      <select id="afiltre"><option value="">Bütün aşamalar</option>${ASAMALAR.map((a) => `<option value="${a[0]}">${a[1]}</option>`).join("")}</select>
    </div><div id="liste"></div>`;
  $$("#ara, #mfiltre, #afiltre").forEach((e) => e.addEventListener("input", ciz));
  ciz();
};

// ---------- proje ----------
const SEKMELER = [["ozet", "Özet"], ["sahneler", "Sahneler"], ["kurgu", "Kurgu ve notlar"], ["karsilastir", "Karşılaştır"], ["ses", "Ses ve efektler"], ["elestiri", "Eleştiriler"], ["kararlar", "Notlar ve kararlar"], ["kayit", "Kayıt ve bütçe"], ["dosyalar", "Dosyalar"]];

sayfalar.proje = async (q, marka, proje, sekme = "ozet") => {
  const d = await api(`/api/proje/${marka}/${proje}`);
  const o = d.ozet;
  const sayilar = { sahneler: d.shots.length, kurgu: d.videolar.length, elestiri: d.reviews.length, ses: d.efektler.length, kayit: d.log.length };
  icerik.innerHTML = ust(kac(proje), `<a href="#/projeler">Projeler</a> / <a href="#/marka/${kac(marka)}">${kac(marka)}</a>`,
      `<a class="dugme" href="#/claude?tur=devam&proje=${marka}/${proje}">Claude'a devam mesajı</a>`) +
    asamaHatti(o.asama) +
    `<nav class="sekmeler">${SEKMELER.map(([k, ad]) => `<a href="#/proje/${marka}/${proje}/${k}" class="${k === sekme ? "aktif" : ""}">${ad}${sayilar[k] ? `<span class="say">${sayilar[k]}</span>` : ""}</a>`).join("")}</nav>
    <div id="sekme"></div>`;
  const kap = $("#sekme");
  (PROJE_SEKME[sekme] || PROJE_SEKME.ozet)(kap, d, marka, proje, q);
};

const PROJE_SEKME = {
  ozet(kap, d, marka, proje) {
    const b = d.brief_alanlari, o = d.ozet;
    const alan = (ad, v) => `<div><div class="soluk kucuk">${ad}</div><div style="font-weight:700">${kac(v || "-")}</div></div>`;
    kap.innerHTML = `
      <div class="izgara i2">
        <div class="panel">
          <h3>Brief</h3>
          ${b.fikir ? `<p>${kac(b.fikir)}</p>` : '<p class="soluk">Fikir henüz yazılmadı.</p>'}
          <div class="izgara i3" style="margin-top:10px">${alan("Platform", b.platform)}${alan("Süre (sn)", b.sure)}${alan("En-boy", b.oran)}${alan("Çözünürlük", b.cozunurluk)}${alan("Marka kiti", b.marka_kiti)}${alan("Tarif", b.tarif)}${alan("Üretim hattı", b.hat)}${alan("Kredi üst sınırı", b.kredi)}${alan("Çağrı", b.cagri)}</div>
          <div class="ayrac"></div>
          <div class="satir"><span class="soluk kucuk">Sahne durumları:</span>${Object.entries(o.durumlar).map(([k, v]) => `<span class="rozet ${DURUM_RENK[k] || ""}">${DURUM_ADI[k] || kac(k)}: ${v}</span>`).join("") || '<span class="soluk kucuk">sahne yok</span>'}</div>
          <div class="bosluk"></div>
          <div class="satir"><button class="dugme kucuk" id="kontrolBtn">Proje kontrolünü çalıştır</button><select id="kontrolAsama" style="width:auto"><option value="">genel</option><option>storyboard</option><option>kareler</option><option>uretim</option><option>kurgu</option></select></div>
          <pre id="kontrolSonuc" class="gizli" style="margin-top:10px;white-space:pre-wrap"></pre>
        </div>
        <div class="panel">
          <h3>Son montaj</h3>
          ${o.son_video ? `<div class="oynatici"><video src="${dosyaUrl(o.son_video.yol)}" controls preload="metadata" style="max-height:48vh"></video></div><div class="satir" style="margin-top:10px"><span class="soluk kucuk">${kac(o.son_video.ad)} · ${kac(o.son_video.degisti)}</span><a class="dugme kucuk" href="#/proje/${marka}/${proje}/kurgu">Not ekle →</a></div>` : '<div class="bos">Henüz montaj yok.</div>'}
        </div>
      </div>
      <div class="panel"><details ${d.story ? "open" : ""}><summary>Hikâye (story.md)</summary><div style="margin-top:10px">${md(d.story)}</div></details></div>
      <div class="panel"><details><summary>Brief'in tamamı (brief.md)</summary><div style="margin-top:10px">${md(d.brief)}</div></details></div>`;
    $("#kontrolBtn").onclick = async () => {
      const kutu = $("#kontrolSonuc"); kutu.classList.remove("gizli"); kutu.textContent = "Çalışıyor…";
      try { const a = $("#kontrolAsama").value; const r = await api(`/api/kontrol/${marka}/${proje}${a ? "?asama=" + a : ""}`); kutu.textContent = (r.cikti + "\n" + r.hata).trim() || (r.kod ? "Hata var" : "Temiz"); kutu.style.color = r.kod ? "var(--kotu)" : "var(--iyi)"; }
      catch (e) { kutu.textContent = e.message; }
    };
  },

  sahneler(kap, d, marka, proje) {
    if (!d.shots.length) { kap.innerHTML = '<div class="bos">Sahne listesi henüz boş. Plan aşamasında Claude yazar.</div>'; return; }
    const kare = (ad) => ad ? (d.frames.find((f) => f.ad === ad) || null) : null;
    const render = (ad) => ad ? d.renders.find((f) => f.ad === ad) : null;
    const toplam = d.shots.reduce((t, s) => t + (sn(s.sure_sn) || 0), 0) || 1;
    kap.innerHTML = `
      <div class="panel" style="margin-bottom:16px">
        <div class="satir ara"><h3 style="margin:0">Plan zaman çizelgesi</h3><span class="soluk kucuk">toplam ${toplam.toFixed(1)} sn</span></div>
        <div class="seritler" style="height:34px;margin-top:10px;border-radius:0">${d.shots.map((s, i) => `<span title="${kac(s.shot_id)} · ${kac(s.sure_sn)} sn" style="flex:${sn(s.sure_sn) || 0.5};background:${SAHNE_RENK[i % SAHNE_RENK.length]};display:flex;align-items:center;padding-left:8px;font-size:12px;font-weight:800;color:#fff;border-right:2px solid #fff">${kac(s.shot_id)}</span>`).join("")}</div>
      </div>
      <div class="izgara" style="gap:14px">${d.shots.map((s) => {
        const ilk = kare(s.ilk_kare), son = kare(s.son_kare), r = render(s.secilen_cekim);
        return `<div class="panel">
          <div class="satir ara"><div class="satir"><h3 style="margin:0">${kac(s.shot_id)}</h3><span class="rozet ${DURUM_RENK[s.durum] || ""}">${DURUM_ADI[s.durum] || kac(s.durum || "taslak")}</span><span class="rozet gri">${s.model === "kod" ? "Kod hattı · kredisiz" : kac(s.model || "hat yok")}</span></div><span class="soluk kucuk">${kac(s.sure_sn)} sn · ${kac(s.kadraj)} · ${kac(s.kamera)} · geçiş: ${kac(s.gecis || "kesme")}</span></div>
          <div class="izgara" style="grid-template-columns:1.4fr 1fr 1fr 1.2fr;margin-top:12px;align-items:start">
            <div><div class="soluk kucuk">Aksiyon</div><div>${kac(s.aksiyon)}</div>${s.altyazi ? `<div class="soluk kucuk" style="margin-top:8px">Altyazı</div><div>${kac(s.altyazi).replace(/ \| /g, "<br>")}</div>` : ""}${s.ses ? `<div class="soluk kucuk" style="margin-top:8px">Ses</div><div>${kac(s.ses)}</div>` : ""}</div>
            <div><div class="soluk kucuk">İlk kare</div>${ilk ? `<a href="${dosyaUrl(ilk.yol)}" target="_blank"><img src="${dosyaUrl(ilk.yol)}" style="width:100%;border-radius:0"></a>` : '<div class="soluk kucuk">-</div>'}</div>
            <div><div class="soluk kucuk">Son kare</div>${son ? `<a href="${dosyaUrl(son.yol)}" target="_blank"><img src="${dosyaUrl(son.yol)}" style="width:100%;border-radius:0"></a>` : '<div class="soluk kucuk">-</div>'}</div>
            <div><div class="soluk kucuk">Seçilen çekim ${s.secilen_cekim ? `(${kac(s.secilen_cekim)}, ${kac(s.giris_sn || 0)}-${kac(s.cikis_sn || "son")} sn)` : ""}</div>${r ? `<video src="${dosyaUrl(r.yol)}" controls preload="metadata" style="width:100%;border-radius:0;max-height:260px;background:#000"></video>` : '<div class="soluk kucuk">-</div>'}</div>
          </div></div>`;
      }).join("")}</div>`;
  },

  kurgu(kap, d, marka, proje, q) {
    if (!d.videolar.length) { kap.innerHTML = '<div class="bos">Henüz montaj yok. Bütün sahneler seçilince Claude kurguyu çıkarır.</div>' + notFormu(d, marka, proje, null); baglaNotFormu(marka, proje, null); return; }
    const secili = d.videolar.find((v) => String(v.surum) === q.surum) || d.videolar[0];
    const sahneler = mdTablo(secili.rapor_metni, "Zaman çizelgesi");
    const efektler = mdTablo(secili.rapor_metni, "Efektler");
    const notlar = mdTablo(d.geri_bildirim, null).filter((n) => (n["Hangi video / sürüm"] || "").includes(secili.ad.replace(".mp4", "")) || (n["Hangi video / sürüm"] || "") === "v" + secili.surum);
    const sesBolumu = (secili.rapor_metni.split("## Ses kontrolü")[1] || "").split("\n## ")[0];
    kap.innerHTML = `
      <div class="satir" style="margin-bottom:12px">${d.videolar.map((v) => `<a class="dugme kucuk ${v === secili ? "ana" : ""}" href="#/proje/${marka}/${proje}/kurgu?surum=${v.surum}">v${v.surum}</a>`).join("")}<span class="soluk kucuk">${kac(secili.ad)} · ${boyutYaz(secili.boyut)} · ${kac(secili.degisti)}</span>
        <a class="dugme kucuk hayalet" href="${dosyaUrl(secili.yol)}?indir=1">İndir</a>${secili.srt ? `<a class="dugme kucuk hayalet" href="${dosyaUrl(secili.srt)}?indir=1">Altyazı (.srt)</a>` : ""}</div>
      <div class="izgara" style="grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);align-items:start">
        <div>
          <div class="oynatici"><div class="video-kap"><video id="oynat" src="${dosyaUrl(secili.yol)}" controls preload="metadata"></video>
            <div class="guvenli gizli" id="guvenli"><div class="ust-b"><span>Uygulama arayüzü</span></div><div class="sag-b"></div><div class="alt-b"><span>Açıklama ve düğmeler</span></div></div></div></div>
          <div class="arac-cubugu">
            <button type="button" id="aGeri" title="Bir kare geri (←)">◀ Kare</button><button type="button" id="aIleri" title="Bir kare ileri (→)">Kare ▶</button>
            <select id="aHiz" title="Oynatma hızı">${[0.25, 0.5, 1, 1.5, 2].map((h) => `<option value="${h}" ${h === 1 ? "selected" : ""}>${h}×</option>`).join("")}</select>
            <button type="button" id="aGuvenli" title="Reels/TikTok arayüzünün kapattığı bölgeler (G)">Güvenli alan</button>
            <button type="button" id="aKare" title="Bu kareyi PNG olarak indir (P)">Kareyi indir</button>
            <button type="button" id="aDongu" title="Seçili sahneyi döngüde oynat">Sahne döngüsü</button>
            <span class="zaman" id="aZaman">0.00 / 0.00</span>
          </div>
          <div class="zaman-cizelgesi" id="cizelge" title="Tıkla: o saniyeye git"></div>
          <div class="kisayollar">Kısayollar: <kbd>Boşluk</kbd> oynat/durdur · <kbd>←</kbd> <kbd>→</kbd> bir kare · <kbd>J</kbd> <kbd>L</kbd> 1 sn · <kbd>G</kbd> güvenli alan · <kbd>P</kbd> kareyi indir · <kbd>N</kbd> not yaz</div>
          <div class="satir soluk kucuk" style="margin-top:6px"><span><span class="nokta" style="color:var(--mavi)"></span> sahne</span><span><span class="nokta" style="color:var(--dikkat)"></span> efekt</span><span><span class="nokta" style="color:var(--kotu)"></span> notun</span><span id="anlik" style="margin-left:auto">0.0 sn</span></div>
          ${notFormu(d, marka, proje, secili)}
        </div>
        <div>
          <div class="panel"><div class="satir ara"><h3 style="margin:0">Ses kontrolü</h3><button class="dugme kucuk" id="sesBtn">Yeniden çalıştır</button></div><div id="sesSonuc" style="margin-top:8px">${sesBolumu ? md(sesBolumu) : '<p class="soluk">Bu sürümün raporunda ses kontrolü yok (eski montaj). Çalıştırabilirsin.</p>'}</div>
            ${secili.dalga ? `<div class="dalga"><img src="${dosyaUrl(secili.dalga)}" alt="ses dalgası"></div>` : ""}</div>
          ${notlar.length ? `<div class="panel"><h3>Bu sürüme notların</h3>${notlar.map((n) => `<div class="liste-satir"><span class="rozet dikkat">${kac(n["Hangi saniye"] || "-")}</span><span>${kac(n["Kullanıcının sözü (kelimesi kelimesine)"])}</span></div>`).join("")}</div>` : ""}
          ${secili.kontak ? `<div class="panel kontak"><h3>Kontak sayfası</h3><a href="${dosyaUrl(secili.kontak)}" target="_blank"><img src="${dosyaUrl(secili.kontak)}"></a></div>` : ""}
        </div>
      </div>
      <div class="panel"><details><summary>Montaj raporu</summary><div style="margin-top:10px">${md(secili.rapor_metni)}</div></details></div>`;

    const v = $("#oynat"), cz = $("#cizelge");
    const ciz = () => {
      const T = v.duration || sahneler.reduce((t, s) => Math.max(t, (sn(s["Başlangıç"]) || 0) + (sn(s["Süre"]) || 0)), 0) || 1;
      cz.innerHTML = sahneler.map((s, i) => { const b = sn(s["Başlangıç"]) || 0, l = sn(s["Süre"]) || 0; return `<div class="sahne" style="left:${(b / T) * 100}%;width:${(l / T) * 100}%;background:${SAHNE_RENK[i % SAHNE_RENK.length]}" title="${kac(s.Sahne)} · ${b.toFixed(2)} sn">${kac(s.Sahne)}</div>`; }).join("") +
        efektler.map((e) => `<div class="efekt" style="left:${((sn(e.Zaman) || 0) / T) * 100}%" title="${kac(e["Tür"])} · ${kac(e.Zaman)} sn"></div>`).join("") +
        notlar.map((n) => sn(n["Hangi saniye"]) != null ? `<div class="not-isareti" style="left:${(sn(n["Hangi saniye"]) / T) * 100}%" title="${kac(n["Kullanıcının sözü (kelimesi kelimesine)"])}"></div>` : "").join("") +
        `<div class="imlec" id="imlec" style="left:0"></div>`;
    };
    v.addEventListener("loadedmetadata", ciz); ciz();
    v.addEventListener("timeupdate", () => { const T = v.duration || 1; const im = $("#imlec"); if (im) im.style.left = (v.currentTime / T) * 100 + "%"; $("#anlik").textContent = v.currentTime.toFixed(1) + " sn"; });
    cz.addEventListener("click", (e) => { const r = cz.getBoundingClientRect(); if (v.duration) v.currentTime = ((e.clientX - r.left) / r.width) * v.duration; });
    baglaNotFormu(marka, proje, secili);
    oynaticiAraclari(v, secili, sahneler);
    $("#sesBtn").onclick = async () => {
      const k = $("#sesSonuc"); k.innerHTML = '<p class="soluk">Ölçülüyor…</p>';
      try {
        const r = await api("/api/ses-kontrol?yol=" + encodeURIComponent(secili.yol)); const s = r.sonuc || {};
        const o = s.olcum || {};
        k.innerHTML = `<div class="satir"><span class="rozet ${s.gecti ? "iyi" : "kotu"}">${s.gecti ? "GEÇTİ" : "GEÇMEDİ"}</span><span class="kucuk">${o.lufs ?? "?"} LUFS · tepe ${o.tepe_dbtp ?? "?"} dBTP · ses ${o.ses_sn?.toFixed?.(2) ?? "?"} sn / görüntü ${o.video_sn?.toFixed?.(2) ?? "?"} sn</span></div>` +
          (s.hatalar || []).map((h) => `<div class="kucuk" style="color:var(--kotu);margin-top:6px">✕ ${kac(h)}</div>`).join("") +
          (s.uyarilar || []).map((h) => `<div class="kucuk" style="color:var(--dikkat);margin-top:6px">! ${kac(h)}</div>`).join("") + (r.hata ? `<pre>${kac(r.hata)}</pre>` : "");
      } catch (e) { k.innerHTML = `<p style="color:var(--kotu)">${kac(e.message)}</p>`; }
    };
  },

  karsilastir(kap, d, marka, proje, q) {
    if (d.videolar.length < 2) { kap.innerHTML = '<div class="bos">Karşılaştırmak için en az iki montaj sürümü gerekir.</div>'; return; }
    const bul = (x, vars) => d.videolar.find((v) => String(v.surum) === x && v.ad) || vars;
    const A = bul(q.a, d.videolar[1]), B = bul(q.b, d.videolar[0]);
    const ozet = (v) => {
      const r = v.rapor_metni || "";
      const al = (desen) => (r.match(desen) || [, "-"])[1];
      return `<div class="kucuk soluk">Süre ${kac(al(/Süre:\s*([\d.]+ sn)/))} · Ses ${kac(al(/Ses:\s*([-\d.?]+ LUFS)/))} · Efekt ${kac(al(/Efekt:\s*(\d+)/))} · Ses kontrolü ${kac(al(/Sonuç:\s*(\S+)/))}</div>`;
    };
    const sec = (ad, secili) => `<select id="sec${ad}" style="width:auto">${d.videolar.map((v) => `<option value="${v.surum}" ${v === secili ? "selected" : ""}>${kac(v.ad)}</option>`).join("")}</select>`;
    kap.innerHTML = `
      <div class="satir" style="margin-bottom:14px"><span class="soluk kucuk">Sol</span>${sec("A", A)}<span class="soluk kucuk">Sağ</span>${sec("B", B)}
        <div class="arac-cubugu" style="border-top:1px solid var(--cizgi);margin-left:auto"><button type="button" id="kOynat">▶ İkisini oynat</button><button type="button" id="kBasa">Başa sar</button><span class="zaman" id="kZaman">0.00</span></div></div>
      <div class="izgara i2" style="align-items:start">
        ${[A, B].map((v, i) => `<div><div class="oynatici"><video id="k${i}" src="${dosyaUrl(v.yol)}" preload="auto" ${i ? "muted" : ""} style="max-height:64vh"></video></div><div style="margin-top:8px"><b>${kac(v.ad)}</b> <span class="soluk kucuk">${kac(v.degisti)}</span>${ozet(v)}</div></div>`).join("")}
      </div>
      <input type="range" id="kCubuk" min="0" max="1000" value="0" style="width:100%;margin-top:14px;accent-color:#0B1F44">
      <p class="soluk kucuk">Sesi sol video verir. Sağdakinin sesi kapalı.</p>`;
    const [v0, v1] = [$("#k0"), $("#k1")];
    const git = () => { location.hash = `#/proje/${marka}/${proje}/karsilastir?a=${$("#secA").value}&b=${$("#secB").value}`; };
    $("#secA").onchange = git; $("#secB").onchange = git;
    $("#kOynat").onclick = () => { if (v0.paused) { v1.currentTime = v0.currentTime; v0.play(); v1.play(); $("#kOynat").textContent = "❚❚ Durdur"; } else { v0.pause(); v1.pause(); $("#kOynat").textContent = "▶ İkisini oynat"; } };
    $("#kBasa").onclick = () => { v0.currentTime = 0; v1.currentTime = 0; };
    v0.addEventListener("timeupdate", () => {
      $("#kZaman").textContent = v0.currentTime.toFixed(2);
      if (v0.duration) $("#kCubuk").value = Math.round((v0.currentTime / v0.duration) * 1000);
      if (!v0.paused && Math.abs(v1.currentTime - v0.currentTime) > 0.15) v1.currentTime = v0.currentTime;
    });
    v0.addEventListener("ended", () => { v1.pause(); $("#kOynat").textContent = "▶ İkisini oynat"; });
    $("#kCubuk").oninput = (e) => { const t = (e.target.value / 1000) * (v0.duration || 0); v0.currentTime = t; v1.currentTime = t; };
  },

  ses(kap, d, marka, proje) {
    let satirlar = d.efektler.map((e) => ({ zaman: e.zaman || "", tur: e.tur || "", seviye_db: e.seviye_db || "", tohum: e.tohum || "", not: e.not || "" }));
    let turler = [];
    const ciz = () => {
      $("#efektGovde").innerHTML = satirlar.map((s, i) => `<tr>
        <td style="width:120px"><input type="text" data-i="${i}" data-k="zaman" value="${kac(s.zaman)}" placeholder="S02-0.25"></td>
        <td style="width:170px"><select data-i="${i}" data-k="tur">${turler.map((t) => `<option ${t.tur === s.tur ? "selected" : ""}>${t.tur}</option>`).join("")}</select></td>
        <td style="width:100px"><input type="text" data-i="${i}" data-k="seviye_db" value="${kac(s.seviye_db)}" placeholder="-12"></td>
        <td style="width:80px"><input type="text" data-i="${i}" data-k="tohum" value="${kac(s.tohum)}" placeholder="1"></td>
        <td style="min-width:200px"><input type="text" data-i="${i}" data-k="not" value="${kac(s.not)}" placeholder="neden burada?"></td>
        <td style="width:110px;white-space:nowrap"><button class="dugme kucuk" data-dinle="${i}" title="Dinle">▶</button> <button class="dugme kucuk hayalet" data-sil="${i}" title="Sil">✕</button></td></tr>`).join("") || `<tr><td colspan="6" class="soluk">Efekt yok. Satır ekle.</td></tr>`;
      $$("#efektGovde [data-k]").forEach((e) => e.addEventListener("input", () => { satirlar[+e.dataset.i][e.dataset.k] = e.value; }));
      $$("#efektGovde [data-sil]").forEach((b) => (b.onclick = () => { satirlar.splice(+b.dataset.sil, 1); ciz(); }));
      $$("#efektGovde [data-dinle]").forEach((b) => (b.onclick = () => { const s = satirlar[+b.dataset.dinle]; cal(s.tur, s.tohum || 1); }));
    };
    kap.innerHTML = `
      <div class="izgara" style="grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);align-items:start">
        <div class="panel">
          <div class="satir ara"><h3 style="margin:0">Efekt listesi (audio/efektler.csv)</h3><div class="satir"><button class="dugme kucuk" id="ekle">+ Satır</button><button class="dugme kucuk ana" id="kaydet">Kaydet</button></div></div>
          <p class="soluk kucuk">Zaman: saniye (3.5), sahne başı (S02), sahneye göre (S02-0.25, S03+1.2) ya da sona göre (son-1). Seviye boşsa -12 dB. Aynı efekt tekrar ediyorsa tohumu değiştir. Kaydetmek videoyu değiştirmez: Claude'a "montajı yenile" yaz.</p>
          <div class="tablo-kap"><table><thead><tr><th>Zaman</th><th>Tür</th><th>Seviye dB</th><th>Tohum</th><th>Not</th><th></th></tr></thead><tbody id="efektGovde"></tbody></table></div>
          <div class="satir" style="margin-top:12px"><button class="dugme kucuk" id="montajMesaj">Claude'a "montajı yenile" mesajını kopyala</button></div>
        </div>
        <div class="panel"><h3>Sahne başlangıçları</h3><p class="soluk kucuk">Son montaja göre. Efekti sahneye bağlamak için adını kullan.</p>
          ${(() => { const v = d.videolar[0]; const t = v ? mdTablo(v.rapor_metni, "Zaman çizelgesi") : []; return t.length ? `<div class="tablo-kap"><table><thead><tr><th>Sahne</th><th>Başlangıç</th><th>Süre</th></tr></thead><tbody>${t.map((s) => `<tr><td>${kac(s.Sahne)}</td><td>${kac(s["Başlangıç"])}</td><td>${kac(s["Süre"])}</td></tr>`).join("")}</tbody></table></div>` : '<p class="soluk">Montaj yok; plan sürelerine bak (Sahneler sekmesi).</p>'; })()}
          <div class="ayrac"></div><a href="#/efektler">Bütün efektleri dinle →</a></div>
      </div>`;
    api("/api/efektler").then((t) => { turler = t; ciz(); });
    $("#ekle").onclick = () => { satirlar.push({ zaman: "", tur: "pop", seviye_db: "", tohum: String(satirlar.length + 1), not: "" }); ciz(); };
    $("#kaydet").onclick = async () => {
      try { const r = await gonder(`/api/efektler/${marka}/${proje}`, { satirlar }); satirlar = r.efektler; ciz(); ileti(`${r.efektler.length} efekt kaydedildi.`); }
      catch (e) { ileti(e.message, true); }
    };
    $("#montajMesaj").onclick = () => kopyala(`projects/${marka}/${proje} projesinde audio/efektler.csv'yi güncelledim. Montajı yenile, ses kontrolünün geçtiğini doğrula ve yeni sürümü göster.`);
  },

  elestiri(kap, d) {
    if (!d.reviews.length) { kap.innerHTML = '<div class="bos">Henüz eleştiri raporu yok. Eleştirmen her onay kapısından önce yazar.</div>'; return; }
    kap.innerHTML = d.reviews.map((r, i) => `<div class="panel"><details ${i === 0 ? "open" : ""}><summary><span class="satir" style="display:inline-flex"><span>${kac(r.ad)}</span><span class="rozet ${/GEÇER/.test(r.karar) ? "iyi" : r.karar ? "kotu" : "gri"}">${kac(r.karar || "karar yok")}</span></span></summary><div style="margin-top:10px">${md(r.metin)}</div></details></div>`).join("");
  },

  kararlar(kap, d, marka, proje) {
    kap.innerHTML = `<div class="izgara i2" style="align-items:start">
      <div class="panel"><div class="satir ara"><h3 style="margin:0">Notların (geri-bildirim.md)</h3><a class="dugme kucuk" href="#/proje/${marka}/${proje}/kurgu">Videodan not ekle</a></div><div style="margin-top:8px">${md(d.geri_bildirim || "Henüz not yok.")}</div>${notFormu(d, marka, proje, d.videolar[0] || null, true)}</div>
      <div class="panel"><h3>Kararlar (KARARLAR.md)</h3>${md(d.kararlar || "Henüz karar dosyası yok.")}</div></div>`;
    baglaNotFormu(marka, proje, d.videolar[0] || null);
  },

  kayit(kap, d) {
    const kolon = ["tarih", "shot_id", "tur", "dosya", "model", "kredi", "sonuc", "neden"];
    kap.innerHTML = `
      <div class="panel"><h3>Üretim kaydı (log.csv)</h3>${d.log.length ? `<div class="tablo-kap"><table><thead><tr>${kolon.map((k) => `<th>${k}</th>`).join("")}</tr></thead><tbody>${d.log.map((r) => `<tr>${kolon.map((k) => `<td>${kac(r[k])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>` : '<p class="soluk">Kayıt yok.</p>'}</div>
      <div class="izgara i2" style="align-items:start"><div class="panel"><h3>Bütçe (budget.md)</h3>${md(d.budget)}</div><div class="panel"><h3>Üretim listesi</h3>${md(d.uretim_listesi)}</div></div>`;
  },

  dosyalar(kap, d) {
    const grup = (ad, liste, aciklama) => `<div class="panel"><div class="satir ara"><h3 style="margin:0">${ad}</h3><span class="soluk kucuk">${aciklama}</span></div>${liste.length ? liste.map((f) => `<div class="liste-satir"><span class="ikon-daire">${/\.(mp4|mov|webm)$/i.test(f.ad) ? "▶" : /\.(png|jpe?g|webp|svg)$/i.test(f.ad) ? "▣" : /\.(wav|mp3|m4a)$/i.test(f.ad) ? "♪" : "❏"}</span><a href="${dosyaUrl(f.yol)}" target="_blank">${kac(f.ad)}</a><span class="soluk kucuk" style="margin-left:auto">${boyutYaz(f.boyut)} · ${kac(f.degisti)}</span></div>`).join("") : '<p class="soluk kucuk">Boş.</p>'}</div>`;
    kap.innerHTML = `<div class="izgara i2" style="align-items:start">
      ${grup("Sahne videoları", d.renders, "renders/")}${grup("Kareler", d.frames, "frames/")}
      ${grup("Kod sahneleri", d.kod, "kod/ (HTML animasyon)")}${grup("Ses", d.audio, "audio/")}
      ${grup("Gelen dosyalar", d.gelen, "gelen/ (senin verdiklerin)")}${grup("Promptlar", d.prompts, "prompts/")}
      ${grup("Karakterler", d.karakterler, "characters/")}${grup("Mekânlar", d.mekanlar, "locations/")}</div>`;
  },
};

let klavyeDinleyici = null;
function oynaticiAraclari(v, secili, sahneler) {
  const KARE = 1 / 30;
  let dongu = null;
  const adim = (x) => { v.pause(); v.currentTime = Math.max(0, Math.min((v.duration || 0) - 0.001, v.currentTime + x)); };
  const kareIndir = () => {
    if (!v.videoWidth) return ileti("Video henüz yüklenmedi", true);
    const c = document.createElement("canvas"); c.width = v.videoWidth; c.height = v.videoHeight;
    c.getContext("2d").drawImage(v, 0, 0);
    const a = document.createElement("a"); a.download = `${secili.ad.replace(".mp4", "")}_${v.currentTime.toFixed(2)}sn.png`;
    a.href = c.toDataURL("image/png"); a.click(); ileti("Kare indirildi.");
  };
  const guvenli = () => { $("#guvenli").classList.toggle("gizli"); $("#aGuvenli").classList.toggle("acik"); };
  $("#aGeri").onclick = () => adim(-KARE);
  $("#aIleri").onclick = () => adim(KARE);
  $("#aHiz").onchange = (e) => { v.playbackRate = +e.target.value; };
  $("#aGuvenli").onclick = guvenli;
  $("#aKare").onclick = kareIndir;
  $("#aDongu").onclick = () => {
    if (dongu) { dongu = null; $("#aDongu").classList.remove("acik"); $("#aDongu").textContent = "Sahne döngüsü"; return; }
    const t = v.currentTime;
    const s = sahneler.find((x) => t >= (sn(x["Başlangıç"]) || 0) && t < (sn(x["Başlangıç"]) || 0) + (sn(x["Süre"]) || 0));
    if (!s) return ileti("Önce bir sahnenin içine git", true);
    dongu = { a: sn(s["Başlangıç"]), b: sn(s["Başlangıç"]) + sn(s["Süre"]), ad: s.Sahne };
    $("#aDongu").classList.add("acik"); $("#aDongu").textContent = `Döngü: ${s.Sahne}`;
    v.currentTime = dongu.a; v.play();
  };
  v.addEventListener("timeupdate", () => {
    $("#aZaman").textContent = `${v.currentTime.toFixed(2)} / ${(v.duration || 0).toFixed(2)}`;
    if (dongu && v.currentTime >= dongu.b - 0.03) v.currentTime = dongu.a;
  });
  if (klavyeDinleyici) document.removeEventListener("keydown", klavyeDinleyici);
  klavyeDinleyici = (e) => {
    if (!document.body.contains(v)) { document.removeEventListener("keydown", klavyeDinleyici); klavyeDinleyici = null; return; }
    if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName) || e.ctrlKey || e.metaKey || e.altKey) return;
    const k = e.key.toLowerCase();
    if (k === " ") { e.preventDefault(); v.paused ? v.play() : v.pause(); }
    else if (k === "arrowleft") { e.preventDefault(); adim(-KARE); }
    else if (k === "arrowright") { e.preventDefault(); adim(KARE); }
    else if (k === "j") adim(-1);
    else if (k === "l") adim(1);
    else if (k === "g") guvenli();
    else if (k === "p") kareIndir();
    else if (k === "n") { e.preventDefault(); v.pause(); $("#notSaniye").value = v.currentTime.toFixed(1); $("#notMetin").focus(); }
  };
  document.addEventListener("keydown", klavyeDinleyici);
}

function notFormu(d, marka, proje, video, kisa = false) {
  return `<div class="panel" style="margin-top:14px">
    <h3>${kisa ? "Yeni not" : "Bu videoya not yaz"}</h3>
    <p class="soluk kucuk">Notun kelimesi kelimesine projenin notlar dosyasına yazılır; Claude bir sonraki turda okuyup uygular. Bir saniyeye bağlamak için videoyu durdurup "şu an"a bas.</p>
    <div class="izgara" style="grid-template-columns:140px 1fr;gap:10px">
      <div class="alan"><label>Saniye</label><div class="satir" style="flex-wrap:nowrap"><input type="text" id="notSaniye" placeholder="ör. 4.2">${kisa ? "" : '<button class="dugme kucuk" id="notSimdi" type="button">şu an</button>'}</div></div>
      <div class="alan"><label>Video / sürüm</label><input type="text" id="notVideo" value="${video ? kac(video.ad.replace(".mp4", "")) : ""}" placeholder="genel"></div>
    </div>
    <div class="alan"><label>Notun</label><textarea id="notMetin" placeholder="ör. Fiyat kartı çok hızlı geçiyor, okuyamadım. Logo biraz daha büyük olsun."></textarea></div>
    <div class="satir"><button class="dugme ana" id="notKaydet">Notu kaydet</button><button class="dugme hayalet" id="notMesaj" type="button">Claude'a "notlarımı uygula" mesajını kopyala</button></div>
  </div>`;
}

function baglaNotFormu(marka, proje, video) {
  const simdi = $("#notSimdi");
  if (simdi) simdi.onclick = () => { const v = $("#oynat"); if (v) { v.pause(); $("#notSaniye").value = v.currentTime.toFixed(1); } };
  $("#notKaydet").onclick = async () => {
    const metin = $("#notMetin").value.trim();
    if (!metin) return ileti("Önce notunu yaz.", true);
    try { await gonder(`/api/not/${marka}/${proje}`, { metin, saniye: $("#notSaniye").value.trim(), video: $("#notVideo").value.trim() }); ileti("Not kaydedildi."); $("#notMetin").value = ""; yonlendir(); }
    catch (e) { ileti(e.message, true); }
  };
  $("#notMesaj").onclick = () => kopyala(`projects/${marka}/${proje} projesinde geri-bildirim.md'ye notlar ekledim${video ? ` (${video.ad.replace(".mp4", "")} için)` : ""}. Notları oku, uygula, montajı yenile ve her notun altına ne yaptığını yaz.`);
}

// ---------- markalar ----------
sayfalar.markalar = async () => {
  const liste = await api("/api/markalar");
  icerik.innerHTML = ust("Markalar.", "", `<a class="dugme ana" href="#/claude?tur=marka">Yeni marka için mesaj <span class="ok">↗</span></a>`, "Her müşteri kendi kitiyle.", "Marka kitleri") +
    (liste.length ? `<div class="izgara otomatik">${liste.map((m) => `<a class="kart" href="#/marka/${m.slug}">
      <div class="medya" style="background:${kac(m.renkler.paper || m.renkler.warm || "#F4F6FA")};padding:22px">${m.logo ? `<img src="${dosyaUrl(m.logo)}" alt="">` : `<span style="font-weight:800;font-size:22px;color:${kac(m.renkler.ink || "#fff")}">${kac(m.ad)}</span>`}</div>
      <div class="seritler" style="border-radius:0">${Object.values(m.renkler).filter(Boolean).map((h) => `<span style="background:${kac(h)}"></span>`).join("")}</div>
      <div class="govde"><div class="satir ara"><span class="baslik">${kac(m.ad)}</span>${m.ornek ? '<span class="rozet gri">örnek</span>' : ""}</div><div class="soluk kucuk">${m.proje_sayisi} proje · ${kac(m.site || "")}</div></div></a>`).join("")}</div>` : '<div class="bos">Henüz marka yok.</div>');
};

sayfalar.marka = async (q, slug) => {
  const m = await api(`/api/marka/${slug}`);
  const j = m.json || {};
  const renkler = Object.entries(j.renk || {}).filter(([, v]) => v && v.hex);
  icerik.innerHTML = ust(kac(j.ad || slug), `<a href="#/markalar">Markalar</a>`, `<a class="dugme" href="#/projeler?marka=${kac(slug)}">Projeleri</a><a class="dugme ana" href="#/claude?tur=yeni&marka=${kac(slug)}">Bu marka için video</a>`) + `
    <div class="izgara" style="grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);align-items:start">
      <div>
        <div class="panel"><h3>Renkler</h3><div class="izgara otomatik-kucuk">${renkler.map(([ad, v]) => `<div class="renk-kutu" data-hex="${kac(v.hex)}"><div class="ornek" style="background:${kac(v.hex)}"></div><div class="bilgi"><b>${kac(ad)}</b> <span class="mono">${kac(v.hex)}</span><div class="soluk">${kac(v.rol || "")}</div></div></div>`).join("") || '<p class="soluk">Renk yok.</p>'}</div><p class="soluk kucuk">Renge tıkla: kodu kopyalanır.</p></div>
        <div class="panel"><h3>Logolar</h3><div class="izgara i2">${m.logolar.map((l) => `<a href="${dosyaUrl(l.yol)}" target="_blank" style="background:var(--bant);border:1px solid var(--cizgi);padding:16px;display:grid;place-items:center"><img src="${dosyaUrl(l.yol)}" style="max-width:100%;max-height:90px"></a>`).join("") || '<p class="soluk">Logo yok.</p>'}</div></div>
        ${m.ornekler.length ? `<div class="panel"><h3>Hazır sahneler</h3>${m.ornekler.filter((o) => /\.mp4$/.test(o.ad)).map((o) => `<video src="${dosyaUrl(o.yol)}" controls preload="metadata" style="width:100%;border-radius:0;max-height:380px;background:#000"></video><div class="soluk kucuk" style="margin:4px 0 10px">${kac(o.ad)}</div>`).join("")}<div class="soluk kucuk">Kod dosyaları: ${m.kod.map((k) => kac(k.ad)).join(", ") || "-"}</div></div>` : ""}
        <div class="panel"><h3>Projeleri</h3>${m.projeler.length ? m.projeler.map((p) => `<a class="liste-satir" href="#/proje/${p.marka}/${p.proje}"><span class="ikon-daire">▤</span><span>${kac(p.proje)}</span><span class="rozet" style="margin-left:auto">${asamaAdi(p.asama)}</span></a>`).join("") : '<p class="soluk">Henüz proje yok.</p>'}</div>
      </div>
      <div class="panel">${md(m.md)}</div>
    </div>`;
  $$(".renk-kutu").forEach((k) => (k.onclick = () => kopyala(k.dataset.hex)));
};

// ---------- bitmiş videolar ----------
sayfalar.videolar = async () => {
  const liste = await api("/api/ciktilar");
  icerik.innerHTML = ust("Bitmiş videolar.", "", `<span class="soluk kucuk">ciktilar/ ve ornekler/ klasörlerinden</span>`, "İzle, indir, paylaş.", "Videolar") +
    (liste.length ? `<div class="izgara otomatik">${liste.map((v) => `<div class="kart"><div class="medya" style="aspect-ratio:9/12"><video src="${dosyaUrl(v.yol)}" controls preload="metadata"></video></div><div class="govde"><div class="baslik">${kac(v.ad)}</div><div class="soluk kucuk">${kac(v.grup)} · ${boyutYaz(v.boyut)} · ${kac(v.degisti)}</div><div class="satir"><a class="dugme kucuk" href="${dosyaUrl(v.yol)}?indir=1">İndir</a><button class="dugme kucuk hayalet" data-yol="${kac(v.yol)}">Yolu kopyala</button></div></div></div>`).join("")}</div>` : '<div class="bos">Henüz bitmiş video yok.</div>');
  $$("[data-yol]").forEach((b) => (b.onclick = () => kopyala(b.dataset.yol)));
};

// ---------- efekt kütüphanesi ----------
let sesCalar = null;
function sesCal(url) { if (sesCalar) sesCalar.pause(); sesCalar = new Audio(url); sesCalar.play().catch(() => ileti("Ses çalınamadı", true)); return sesCalar; }
function cal(tur, tohum) { sesCal(`/api/efekt.wav?tur=${encodeURIComponent(tur)}&tohum=${encodeURIComponent(tohum)}`); }

sayfalar.efektler = async () => {
  const [t, tarzlar] = await Promise.all([api("/api/efektler"), api("/api/muzik-tarzlari")]);
  icerik.innerHTML = ust("Müzik ve efektler.", "", `<a class="dugme" href="#/belgeler?yol=docs/ses.md">Nasıl kullanılır <span class="ok">→</span></a>`, "Kodla üretilir, kredisiz.", "Ses") + `
    <div class="ust" style="margin-top:8px"><div><div class="etiket">Kod müziği</div><h2 style="margin:0">Fon müziği, koddan.</h2></div>
      <div class="satir"><label class="kucuk soluk" for="mSure">Önizleme süresi</label><select id="mSure" style="width:auto"><option value="8">8 sn</option><option value="12" selected>12 sn</option><option value="20">20 sn</option></select></div></div>
    <p class="soluk" style="max-width:760px">Müzik dosyan yoksa Claude fon müziğini kodla besteler: videonun süresine ve sahne kesmelerine oturur, sonda kısa bir ses logosu çalar. Lisans ve kredi yok. Aynı tarz ve çeşit her zaman aynı müziği verir. Dinle, beğendiğin tarzın mesajını kopyalayıp Claude'a yapıştır. Yayın için kendi lisanslı müziğin daha zengin duyulur; kod müziği hızlı ve güvenli bir başlangıçtır.</p>
    <div class="prompt-izgara" style="grid-template-columns:repeat(auto-fill,minmax(360px,1fr));margin-bottom:56px">${tarzlar.map((m, i) => `<div class="prompt-kart"><span class="tur">${String(i + 1).padStart(2, "0")} · ${m.bpm} bpm</span><h3>${kac(m.ad)}</h3><div class="kucuk soluk" style="flex:1">${kac(m.ne)}</div>
      <div class="satir" style="margin-top:6px;gap:6px;flex-wrap:wrap"><button class="dugme kucuk ana" data-tarz="${m.tarz}" data-tohum="1">▶ Dinle</button>${[2, 3].map((s) => `<button class="dugme kucuk" data-tarz="${m.tarz}" data-tohum="${s}">çeşit ${s}</button>`).join("")}<button class="dugme kucuk hayalet" data-mesaj="${m.tarz}">Mesajı kopyala</button></div></div>`).join("")}</div>
    <div class="ust"><div><div class="etiket">Efektler</div><h2 style="margin:0">Vuruşlar ve geçişler.</h2></div></div>`;
  icerik.innerHTML += `
    <p class="soluk" style="max-width:760px">Hepsi kodla, anında üretilir: hazır ses dosyası, lisans ya da kredi yok. Aynı tür + aynı tohum her zaman aynı sesi verir; tekrar eden harekette tohumu değiştir. Bir projede kullanmak için projenin "Ses ve efektler" sekmesine ekle.</p>
    <div class="izgara otomatik">${t.map((e) => `<div class="panel efekt-kart"><div class="satir ara"><h3 style="margin:0">${kac(e.tur)}</h3><button class="dugme kucuk" data-tur="${kac(e.tur)}" data-tohum="1">▶ Dinle</button></div><div class="soluk kucuk">${kac(e.ne)}</div><div class="tohumlar">${[2, 3, 4, 5].map((s) => `<button class="dugme kucuk hayalet" data-tur="${kac(e.tur)}" data-tohum="${s * 101}">çeşit ${s}</button>`).join("")}</div></div>`).join("")}</div>`;
  $$("[data-tur]").forEach((b) => (b.onclick = () => cal(b.dataset.tur, b.dataset.tohum)));
  $$("[data-tarz]").forEach((b) => (b.onclick = () => {
    const eski = b.textContent; b.textContent = "Hazırlanıyor…"; b.disabled = true;
    const a = sesCal(`/api/muzik.wav?tarz=${b.dataset.tarz}&tohum=${b.dataset.tohum}&sure=${$("#mSure").value}`);
    const bitir = () => { b.textContent = eski; b.disabled = false; };
    a.addEventListener("playing", bitir, { once: true }); a.addEventListener("error", bitir, { once: true });
  }));
  $$("[data-mesaj]").forEach((b) => (b.onclick = () => kopyala(`Bu projenin müziğini kodla üret: ${b.dataset.mesaj} tarzı, çeşit 1. Montajı yenile ve ses kontrolünün geçtiğini göster.`)));
};

// ---------- belgeler ----------
sayfalar.belgeler = async (q) => {
  const liste = await api("/api/belgeler");
  const secili = q.yol || "BAŞLA.md";
  icerik.innerHTML = ust("Tarifler ve rehberler.", "", "", "Okuması kısa.", "Belgeler") + `<div class="izgara" style="grid-template-columns:260px minmax(0,1fr);align-items:start">
    <div class="panel" style="position:sticky;top:20px">${liste.map((b) => `<a class="liste-satir ${b.yol === secili ? "secili-satir" : ""}" href="#/belgeler?yol=${encodeURIComponent(b.yol)}"><span class="kucuk">${kac(b.ad)}</span></a>`).join("")}</div>
    <div class="panel" id="belge"><div class="yukleniyor">Yükleniyor…</div></div></div>`;
  try {
    const b = await api("/api/belge?yol=" + encodeURIComponent(secili));
    const tarif = liste.find((x) => x.yol === secili && x.tarif);
    $("#belge").innerHTML = (tarif ? `<div class="satir" style="justify-content:flex-end"><a class="dugme ana kucuk" href="#/claude?tur=yeni&tarif=${tarif.slug}">Bu tarifle video için mesaj</a></div>` : "") + md(b.metin);
    kodKopyaDugmeleri($("#belge"));
  } catch (e) { $("#belge").innerHTML = `<div class="bos">${kac(e.message)}</div>`; }
};

// ---------- Claude'a yaz ----------
sayfalar.claude = async (q) => {
  const [markalar, projeler, belgeler] = await Promise.all([api("/api/markalar"), api("/api/projeler"), api("/api/belgeler")]);
  const tarifler = belgeler.filter((b) => b.tarif);
  const tur = q.tur || "yeni";
  const TURLER = [["yeni", "Yeni video"], ["devam", "Projeye devam"], ["duzelt", "Düzeltme iste"], ["onay", "Onay ver"], ["kural", "Kural videosu yap"], ["format", "Başka format"], ["marka", "Yeni marka"], ["kurulum", "Kurulum ve araçlar"]];
  const projeSec = `<div class="alan"><label>Proje</label><select id="f_proje">${projeler.map((p) => `<option value="${p.marka}/${p.proje}" ${q.proje === p.marka + "/" + p.proje ? "selected" : ""}>${kac(p.marka)} / ${kac(p.proje)}</option>`).join("")}</select></div>`;
  const FORM = {
    yeni: `<div class="izgara i2"><div class="alan"><label>Tarif</label><select id="f_tarif"><option value="">Serbest fikir</option>${tarifler.map((t) => `<option value="${t.slug}" ${q.tarif === t.slug ? "selected" : ""}>${kac(t.ad.replace("Tarif: ", ""))}</option>`).join("")}</select></div>
      <div class="alan"><label>Marka</label><select id="f_marka"><option value="">Aktif marka</option>${markalar.map((m) => `<option value="${m.slug}" ${q.marka === m.slug ? "selected" : ""}>${kac(m.ad)}</option>`).join("")}</select></div></div>
      <div class="alan"><label>Fikir (ne anlatılsın, izleyici ne yapsın)</label><textarea id="f_fikir" placeholder="ör. Yeni soğuk kahve menüsünü tanıtan, sipariş vermeye çağıran kısa video">${q.gun ? kac(q.gun + " için video. Günün tonuna uygun olsun (tarifteki kurallar).") : ""}</textarea></div>
      <div class="izgara i3"><div class="alan"><label>Süre (sn)</label><input type="text" id="f_sure" value="15"></div><div class="alan"><label>Platform</label><select id="f_platform"><option>Instagram Reels</option><option>TikTok</option><option>YouTube Shorts</option><option>Instagram gönderi (1:1)</option><option>YouTube (16:9)</option></select></div><div class="alan"><label>Ses</label><select id="f_ses"><option>müzik + efektler</option><option>seslendirme + müzik + efektler</option><option>sadece müzik</option></select></div></div>
      <div class="alan"><label>Mutlaka olsun / olmasın (isteğe bağlı)</label><input type="text" id="f_sart" placeholder="ör. fiyat 120 TL yazsın, insan yüzü olmasın"></div>`,
    devam: projeSec,
    duzelt: projeSec + `<div class="alan"><label>Ne değişsin? (boş bırakırsan notlar dosyasındakiler uygulanır)</label><textarea id="f_not" placeholder="ör. 0:04'teki fiyat kartı daha uzun kalsın, müzik biraz daha kısık olsun"></textarea></div>`,
    onay: projeSec + `<div class="alan"><label>Hangi kapı</label><select id="f_kapi"><option>plan</option><option>kareler</option><option>kaba kurgu</option><option>final</option></select></div>`,
    kural: projeSec + `<div class="alan"><label>Neden beğendin? (isteğe bağlı)</label><input type="text" id="f_neden" placeholder="ör. tempo, yazı boyu ve kapanış tam istediğim gibi"></div>`,
    format: projeSec + `<div class="alan"><label>Hangi format</label><select id="f_oran"><option>1:1 (1080x1080)</option><option>16:9 (1920x1080)</option><option>4:5 (1080x1350)</option></select></div>`,
    marka: `<div class="izgara i2"><div class="alan"><label>Marka adı</label><input type="text" id="f_ad" placeholder="ör. Kumru Kahve"></div><div class="alan"><label>Web sitesi (varsa)</label><input type="text" id="f_site" placeholder="ornek.com"></div></div>`,
    kurulum: `<p class="soluk">Araçları kontrol ettirir, eksikleri kurdurur (kurulumdan önce Claude onayını alır).</p>`,
  };
  const MESAJ = {
    yeni: () => { const t = $("#f_tarif").value, m = $("#f_marka").value; return [`Yeni video${t ? ` (${t} tarifiyle)` : ""}${m ? `, marka: ${m}` : ""}.`, $("#f_fikir").value.trim() && `Fikir: ${$("#f_fikir").value.trim()}`, `Süre: ${$("#f_sure").value.trim()} sn. Platform: ${$("#f_platform").value}. Ses: ${$("#f_ses").value}.`, $("#f_sart").value.trim() && `Şartlar: ${$("#f_sart").value.trim()}`].filter(Boolean).join("\n"); },
    devam: () => `projects/${$("#f_proje").value} projesine devam edelim. Nerede kalmıştık, sıradaki adım ne?`,
    duzelt: () => { const n = $("#f_not").value.trim(); return `projects/${$("#f_proje").value} projesinde düzeltme istiyorum.\n${n ? `Notum (geri-bildirim.md'ye kelimesi kelimesine yaz): ${n}\n` : "geri-bildirim.md'deki bekleyen notlarımı uygula.\n"}Bitince montajı yenile, ses kontrolünün geçtiğini doğrula ve yeni sürümü göster.`; },
    onay: () => `projects/${$("#f_proje").value}: ${$("#f_kapi").value} onaylıyorum. Sıradaki aşamaya geç.`,
    kural: () => `projects/${$("#f_proje").value} projesinin son videosu tam istediğim gibi. Bunu markanın kural videosu yap: kullandığın her şeyi marka.md'deki "Kural videoları" bölümüne ayrıntılı yaz.${$("#f_neden").value.trim() ? `\nNeden beğendim: ${$("#f_neden").value.trim()}` : ""}`,
    format: () => `projects/${$("#f_proje").value} projesinin son videosunun ${$("#f_oran").value} sürümünü de çıkar.`,
    marka: () => `Yeni marka ekle: ${$("#f_ad").value.trim() || "(ad)"}${$("#f_site").value.trim() ? `, sitesi ${$("#f_site").value.trim()}` : ""}.`,
    kurulum: () => "Araçları kontrol et. Eksik bir şey varsa ne kuracağını söyle, onayımla kur.",
  };
  icerik.innerHTML = ust("Ne istediğini seç.", "", "", "Mesajı biz hazırlayalım.", "Claude'a yaz") + `
    <p class="soluk" style="max-width:760px">Videolar Claude ile sohbette yapılır. Ne istediğini seç, alanları doldur; hazırlanan mesajı kopyalayıp Claude'a yapıştır. Kredi harcayan her adımda Claude yine senin onayını ister.</p>
    <div class="satir" style="margin:8px 0 22px;gap:6px">${TURLER.map(([k, ad]) => `<a class="dugme kucuk ${k === tur ? "ana" : ""}" href="#/claude?tur=${k}${q.proje ? "&proje=" + encodeURIComponent(q.proje) : ""}">${ad}</a>`).join("")}</div>
    <div class="izgara i2" style="align-items:start">
      <div class="panel" id="form">${(["devam", "duzelt", "onay", "kural", "format"].includes(tur) && !projeler.length) ? '<div class="bos">Henüz proje yok.</div>' : FORM[tur]}</div>
      <div class="panel"><div class="satir ara"><h3 style="margin:0">Claude'a yapıştırılacak mesaj</h3><button class="dugme ana kucuk" id="kopyala">Kopyala</button></div><div class="kopya-kutu" id="mesaj" style="margin-top:10px"></div></div>
    </div>`;
  const guncelle = () => { try { $("#mesaj").textContent = MESAJ[tur](); } catch { $("#mesaj").textContent = ""; } };
  $$("#form input, #form select, #form textarea").forEach((e) => e.addEventListener("input", guncelle));
  guncelle();
  $("#kopyala").onclick = () => kopyala($("#mesaj").textContent);
};

// ---------- ayarlar ----------
sayfalar.ayarlar = async (q) => {
  const d = await api("/api/durum" + (q.tazele ? "?tazele=1" : ""));
  const ar = d.araclar || {};
  icerik.innerHTML = ust("Kurulum ve ayarlar.", "", `<a class="dugme" href="#/ayarlar?tazele=1&t=${Date.now()}">Araçları yeniden kontrol et</a>`, "Her şey yerinde mi?", "Kurulum") + `
    <div class="izgara i2" style="align-items:start">
      <div class="panel"><h3>Araçlar</h3><p class="soluk kucuk">${kac(ar.sistem || "")} · Python ${kac(ar.python || "")}</p>
        ${Object.entries(ar.araclar || {}).map(([k, v]) => `<div class="liste-satir"><span class="rozet ${v.tamam ? "iyi" : "dikkat"}"><span class="nokta"></span>${kac(k)}</span><div><div class="kucuk">${kac(v.bilgi || "")}</div>${v.tamam ? "" : `<div class="kucuk" style="color:var(--dikkat)">${kac(v.kurulum)}</div>`}</div></div>`).join("")}
        <div class="ayrac"></div><div class="satir"><span class="rozet ${ar.kurgu_hazir ? "iyi" : "kotu"}">Kurgu ${ar.kurgu_hazir ? "hazır" : "hazır değil"}</span><span class="rozet ${ar.kod_hatti_hazir ? "iyi" : "dikkat"}">Kod hattı ${ar.kod_hatti_hazir ? "hazır" : "hazır değil"}</span></div></div>
      <div class="panel"><h3>ayarlar.json</h3><p class="soluk kucuk">Claude'un ilk açılış sihirbazı yazar. Değiştirmek için Claude'a söyle ("aktif markayı X yap", "kurulumu yeniden yap").</p><pre class="md" style="white-space:pre-wrap">${kac(JSON.stringify(d.ayarlar, null, 2))}</pre>
        <div class="ayrac"></div><h3>Bu arayüz</h3><p class="kucuk">Klasör: <span class="mono">${kac(d.kok)}</span></p><p class="kucuk soluk">Açmak için Claude'a "arayüzü aç" yaz ya da klasörde <span class="mono">python3 scripts/arayuz.py</span> çalıştır. Sadece bu bilgisayardan erişilir; video üretmez, sadece notlar ve efekt listesi dosyalarına yazar.</p></div>
    </div>`;
};

// ---------- eğitim ----------
let egitimIndeks = null, promptOnbellek = null;
async function egitimYukle() {
  if (!egitimIndeks) {
    const r = await fetch("/dosya/egitim/dersler.json");
    if (!r.ok) throw new Error("Eğitim dosyaları bulunamadı (egitim/dersler.json)");
    egitimIndeks = await r.json();
  }
  return egitimIndeks;
}
const tumDersler = (e) => e.moduller.flatMap((m) => m.dersler.map((d) => ({ ...d, modul: m.ad })));
const bitenler = () => { try { return new Set(JSON.parse(localStorage.getItem("egitim_bitti") || "[]")); } catch { return new Set(); } };
const bitenKaydet = (k) => localStorage.setItem("egitim_bitti", JSON.stringify([...k]));
const dersNo = (id) => id.slice(0, 2);

function kodKopyaDugmeleri(kap) {
  $$("pre", kap).forEach((pre) => {
    if (pre.parentElement.classList.contains("pre-kap")) return;
    const sar = document.createElement("div"); sar.className = "pre-kap";
    pre.replaceWith(sar); sar.appendChild(pre);
    const b = document.createElement("button"); b.type = "button"; b.className = "pre-kopya"; b.textContent = "Kopyala";
    b.onclick = () => { kopyala(pre.textContent); b.textContent = "Kopyalandı"; setTimeout(() => (b.textContent = "Kopyala"), 1400); };
    sar.appendChild(b);
  });
}

function promptlariAyir(metin) {
  const sonuc = []; let kat = "", baslik = "", aciklama = [], kod = null;
  for (const satir of String(metin).split("\n")) {
    if (kod !== null) {
      if (/^```/.test(satir)) { sonuc.push({ kat, baslik, aciklama: aciklama.join(" ").trim(), metin: kod.join("\n") }); kod = null; aciklama = []; }
      else kod.push(satir);
      continue;
    }
    if (/^```/.test(satir)) { kod = []; continue; }
    const k = satir.match(/^##\s+(.*)/); if (k && !satir.startsWith("###")) { kat = k[1].trim(); continue; }
    const b = satir.match(/^###\s+(.*)/); if (b) { baslik = b[1].trim(); aciklama = []; continue; }
    if (baslik && satir.trim() && !satir.startsWith("#")) aciklama.push(satir.trim());
  }
  return sonuc;
}
async function promptlarYukle() {
  if (!promptOnbellek) promptOnbellek = promptlariAyir((await api("/api/belge?yol=" + encodeURIComponent("egitim/promptlar.md"))).metin);
  return promptOnbellek;
}

sayfalar.egitim = async (q, ders) => {
  const e = await egitimYukle();
  if (ders === "promptlar") return promptSayfasi(q);
  if (ders) return dersSayfasi(e, ders);
  const liste = tumDersler(e), biten = bitenler();
  const say = liste.filter((d) => biten.has(d.id)).length;
  const siradaki = liste.find((d) => !biten.has(d.id));
  const toplamDk = liste.reduce((t, d) => t + d.sure, 0);
  const promptlar = await promptlarYukle().catch(() => []);
  icerik.innerHTML = ust("Öğren.", "", `<a class="dugme" href="#/egitim/promptlar">Hazır mesajlar <span class="ok">→</span></a>${siradaki ? `<a class="dugme ana" href="#/egitim/${siradaki.id}">${say ? "Kaldığın yerden devam" : "İlk dersle başla"} <span class="ok">→</span></a>` : ""}`, "Adım adım, kısa dersler.", "Eğitim") + `
    <p class="soluk" style="max-width:760px;margin-top:-8px">${kac(e.aciklama)}</p>
    <div class="ilerleme-satir"><div><div class="sayi">${say}/${liste.length}</div><div class="kucuk soluk">ders tamamlandı</div></div><div class="ilerleme"><i style="width:${(say / liste.length) * 100}%"></i></div><div class="kucuk soluk">Toplam ${toplamDk} dk · ${promptlar.length} hazır mesaj</div></div>
    ${e.moduller.map((m, mi) => `<section class="modul"><div><div class="etiket">Bölüm ${String(mi + 1).padStart(2, "0")}</div><h3>${kac(m.ad)}</h3></div><div>${m.dersler.map((d) => `<a class="ders-satir" href="#/egitim/${d.id}"><span class="no">${dersNo(d.id)}</span><span class="ad">${kac(d.baslik)}</span><span class="dk">${d.sure} dk</span><span class="isaret-kutu ${biten.has(d.id) ? "bitti" : ""}">${biten.has(d.id) ? "✓" : ""}</span></a>`).join("")}</div></section>`).join("")}
    <div class="ust" style="margin-top:56px"><div><div class="etiket">Şablonlar</div><h2 style="margin:0">Doldur, Claude'a ver.</h2></div></div>
    <div class="sutunlar" style="grid-template-columns:repeat(3,1fr)">
      <div><div class="no">01</div><div class="ad">İçerik planı</div><div class="not">Sütunlar, seriler ve aylık takvim tablosu.</div><a class="kucuk" href="#/belgeler?yol=${encodeURIComponent("egitim/sablonlar/icerik-plani.md")}">Şablonu aç →</a></div>
      <div><div class="no">02</div><div class="ad">Haftalık rutin</div><div class="not">Ajanslar için gün gün iş ve mesajlar.</div><a class="kucuk" href="#/belgeler?yol=${encodeURIComponent("egitim/sablonlar/haftalik-rutin.md")}">Şablonu aç →</a></div>
      <div><div class="no">03</div><div class="ad">Hazır mesajlar</div><div class="not">${promptlar.length} mesaj, kategoriye göre, tek tıkla kopyala.</div><a class="kucuk" href="#/egitim/promptlar">Kütüphaneyi aç →</a></div>
    </div>`;
};

async function dersSayfasi(e, id) {
  const liste = tumDersler(e), i = liste.findIndex((d) => d.id === id);
  if (i < 0) { icerik.innerHTML = '<div class="bos">Ders bulunamadı. <a href="#/egitim">Derslere dön</a></div>'; return; }
  const d = liste[i], onceki = liste[i - 1], sonraki = liste[i + 1];
  const b = await api("/api/belge?yol=" + encodeURIComponent(`egitim/${id}.md`));
  const govde = String(b.metin).replace(/^#\s+.*\n/, "");
  const ciz = () => {
    const biten = bitenler();
    icerik.innerHTML = ust(kac(d.baslik), `<a href="#/egitim">Eğitim</a> / ${kac(d.modul)}`, "", "", `Ders ${dersNo(id)} · ${d.sure} dk`) + `
      <div class="ders-yerlesim">
        <nav class="ders-yan">${e.moduller.map((m) => `<div class="modul-ad">${kac(m.ad)}</div>${m.dersler.map((x) => `<a href="#/egitim/${x.id}" class="${x.id === id ? "secili" : ""}"><span class="isaret-kutu ${biten.has(x.id) ? "bitti" : ""}">${biten.has(x.id) ? "✓" : ""}</span>${kac(x.baslik)}</a>`).join("")}`).join("")}
          <div class="modul-ad">Kütüphane</div><a href="#/egitim/promptlar">Hazır mesajlar</a></nav>
        <article class="ders-govde">${md(govde)}
          <div class="ders-alt">
            ${onceki ? `<a class="dugme" href="#/egitim/${onceki.id}">← ${kac(onceki.baslik)}</a>` : "<span></span>"}
            <button type="button" class="dugme ${biten.has(id) ? "" : "ana"}" id="bitir">${biten.has(id) ? "Tamamlandı ✓" : "Tamamladım"}</button>
            ${sonraki ? `<a class="dugme" href="#/egitim/${sonraki.id}">${kac(sonraki.baslik)} →</a>` : `<a class="dugme" href="#/egitim">Bütün dersler</a>`}
          </div>
        </article>
      </div>`;
    kodKopyaDugmeleri($(".ders-govde"));
    $("#bitir").onclick = () => {
      const k = bitenler(); k.has(id) ? k.delete(id) : k.add(id); bitenKaydet(k);
      const y = window.scrollY; ciz(); window.scrollTo(0, y);
      if (k.has(id)) ileti(sonraki ? "Ders tamamlandı. Sıradaki: " + sonraki.baslik : "Bütün dersleri bitirdin.");
    };
  };
  ciz();
}

async function promptSayfasi(q) {
  const promptlar = await promptlarYukle();
  const kategoriler = [...new Set(promptlar.map((p) => p.kat))];
  let kat = q.kat || "", ara = q.ara || "";
  icerik.innerHTML = ust("Hazır mesajlar.", `<a href="#/egitim">Eğitim</a>`, `<a class="dugme" href="#/claude">Mesajı formla hazırla <span class="ok">→</span></a>`, "Kopyala, yapıştır.", "Kütüphane") + `
    <p class="soluk" style="max-width:760px;margin-top:-8px">Köşeli parantezli yerleri kendi bilgilerinle değiştir. Her mesaj Claude ile sohbete yapıştırılır; kredi harcayan adımlarda Claude yine onayını ister.</p>
    <div class="satir" style="gap:14px;align-items:flex-start;margin:14px 0 4px"><input type="search" id="pAra" placeholder="Mesajlarda ara" value="${kac(ara)}" style="max-width:320px"></div>
    <div class="cipler" id="cipler"></div><div class="prompt-izgara" id="pIzgara"></div>`;
  const ciz = () => {
    $("#cipler").innerHTML = [["", "Tümü"], ...kategoriler.map((k) => [k, k])].map(([k, ad]) => `<button type="button" class="cip ${k === kat ? "acik" : ""}" data-k="${kac(k)}">${kac(ad)} <span class="soluk2">${k ? promptlar.filter((p) => p.kat === k).length : promptlar.length}</span></button>`).join("");
    $$("#cipler .cip").forEach((c) => (c.onclick = () => { kat = c.dataset.k; ciz(); }));
    const a = kucult(ara);
    const sec = promptlar.filter((p) => (!kat || p.kat === kat) && (!a || kucult(p.baslik + " " + p.metin + " " + p.aciklama).includes(a)));
    $("#pIzgara").innerHTML = sec.map((p, i) => `<div class="prompt-kart"><span class="tur">${kac(p.kat)}</span><h3>${kac(p.baslik)}</h3>${p.aciklama ? `<div class="kucuk soluk">${kac(p.aciklama)}</div>` : ""}<div class="metin">${kac(p.metin).replace(/\[([^\]]+)\]/g, "<mark>[$1]</mark>")}</div><div class="satir" style="justify-content:flex-end"><button type="button" class="dugme kucuk" data-i="${promptlar.indexOf(p)}">Kopyala</button></div></div>`).join("") || '<div class="bos" style="padding:30px">Eşleşen mesaj yok.</div>';
    $$("#pIzgara [data-i]").forEach((b) => (b.onclick = () => { kopyala(promptlar[+b.dataset.i].metin); b.textContent = "Kopyalandı"; setTimeout(() => (b.textContent = "Kopyala"), 1400); }));
  };
  $("#pAra").addEventListener("input", (ev) => { ara = ev.target.value; ciz(); });
  ciz();
}

// ---------- genel arama ----------
let aramaVeri = null, aramaSecili = 0, aramaSonuclari = [];
const SAYFALAR = [["Panel", "#/"], ["Eğitim", "#/egitim"], ["Hazır mesajlar", "#/egitim/promptlar"], ["Projeler", "#/projeler"], ["Markalar", "#/markalar"], ["Bitmiş videolar", "#/videolar"], ["Claude'a yaz", "#/claude"],
  ["Yeni video mesajı", "#/claude?tur=yeni"], ["Düzeltme mesajı", "#/claude?tur=duzelt"], ["Müzik ve efektler", "#/efektler"], ["Tarifler ve rehberler", "#/belgeler"], ["Kurulum ve ayarlar", "#/ayarlar"]];
const kucult = (x) => String(x || "").toLocaleLowerCase("tr-TR");
async function aramaAc() {
  $("#aramaKat").classList.remove("gizli"); $("#aramaGir").value = ""; $("#aramaGir").focus();
  if (!aramaVeri) {
    const [p, m, b, e, pr] = await Promise.all([api("/api/projeler"), api("/api/markalar"), api("/api/belgeler"), egitimYukle().catch(() => null), promptlarYukle().catch(() => [])]);
    aramaVeri = [
      ...SAYFALAR.map(([ad, h]) => ({ tur: "Sayfa", ad, ac: "", h })),
      ...p.map((x) => ({ tur: "Proje", ad: x.proje, ac: `${x.marka} · ${asamaAdi(x.asama)}`, ek: x.fikir, h: `#/proje/${x.marka}/${x.proje}` })),
      ...m.map((x) => ({ tur: "Marka", ad: x.ad, ac: `${x.proje_sayisi} proje`, ek: x.slug, h: `#/marka/${x.slug}` })),
      ...(e ? tumDersler(e).map((d) => ({ tur: "Ders", ad: d.baslik, ac: `${d.modul} · ${d.sure} dk`, h: `#/egitim/${d.id}` })) : []),
      ...pr.map((x) => ({ tur: "Mesaj", ad: x.baslik, ac: x.kat, ek: x.metin, h: `#/egitim/promptlar?ara=${encodeURIComponent(x.baslik)}` })),
      ...b.map((x) => ({ tur: x.tarif ? "Tarif" : x.plan ? "Plan" : "Belge", ad: x.ad.replace("Tarif: ", ""), ac: x.yol, h: `#/belgeler?yol=${encodeURIComponent(x.yol)}` })),
    ];
  }
  aramaCiz();
}
function aramaKapat() { $("#aramaKat").classList.add("gizli"); }
function aramaCiz() {
  const q = kucult($("#aramaGir").value.trim());
  aramaSonuclari = (aramaVeri || []).filter((x) => !q || kucult(x.ad + " " + x.ac + " " + (x.ek || "")).includes(q)).slice(0, 30);
  aramaSecili = Math.min(aramaSecili, Math.max(0, aramaSonuclari.length - 1));
  $("#aramaSonuc").innerHTML = aramaSonuclari.map((x, i) => `<div class="arama-oge ${i === aramaSecili ? "secili" : ""}" data-i="${i}"><span class="tur">${x.tur}</span><span>${kac(x.ad)}</span><span class="ac">${kac(x.ac)}</span></div>`).join("") || '<div class="arama-oge soluk">Sonuç yok</div>';
  $$("#aramaSonuc [data-i]").forEach((o) => (o.onclick = () => { location.hash = aramaSonuclari[+o.dataset.i].h; aramaKapat(); }));
  $("#aramaSonuc .secili")?.scrollIntoView({ block: "nearest" });
}
$("#aramaAc").onclick = aramaAc;
$("#aramaGir").addEventListener("input", () => { aramaSecili = 0; aramaCiz(); });
$("#aramaKat").addEventListener("click", (e) => { if (e.target.id === "aramaKat") aramaKapat(); });
document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); aramaAc(); return; }
  if ($("#aramaKat").classList.contains("gizli")) return;
  if (e.key === "Escape") aramaKapat();
  else if (e.key === "ArrowDown") { e.preventDefault(); aramaSecili = Math.min(aramaSecili + 1, aramaSonuclari.length - 1); aramaCiz(); }
  else if (e.key === "ArrowUp") { e.preventDefault(); aramaSecili = Math.max(aramaSecili - 1, 0); aramaCiz(); }
  else if (e.key === "Enter" && aramaSonuclari[aramaSecili]) { location.hash = aramaSonuclari[aramaSecili].h; aramaKapat(); }
});

// ---------- yönlendirme ----------
function yonlendir() {
  const [yolKismi, sorgu = ""] = (location.hash.replace(/^#/, "") || "/").split("?");
  const q = Object.fromEntries(new URLSearchParams(sorgu));
  const p = yolKismi.split("/").filter(Boolean);
  const bolum = p[0] || "panel";
  $$("#menu a").forEach((a) => a.classList.toggle("aktif", a.dataset.bolum === (bolum === "proje" ? "projeler" : bolum === "marka" ? "markalar" : bolum)));
  const fn = sayfalar[bolum] || sayfalar.panel;
  const kaydir = !(bolum === "proje" && document.querySelector(".sekmeler"));
  fn(q, ...p.slice(1)).then(() => { if (kaydir) window.scrollTo(0, 0); }).catch((e) => { icerik.innerHTML = `<div class="bos">Bir sorun çıktı: ${kac(e.message)}<br><a href="#/">Panele dön</a></div>`; });
}
window.addEventListener("hashchange", yonlendir);
yonlendir();
