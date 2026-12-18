/* FitTakip – uygulama mantığı (framework yok, düz JavaScript) */
{
'use strict';

/* ================= Yardımcılar ================= */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const pad = n => String(n).padStart(2, '0');
const ymd = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const parseYmd = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
const addDays = (s, n) => { const d = parseYmd(s); d.setDate(d.getDate() + n); return ymd(d); };
const today = () => ymd(new Date());
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const fmt = (n, d = 0) => Number(n || 0).toLocaleString('tr-TR', { maximumFractionDigits: d, minimumFractionDigits: 0 });
const num = v => { const x = parseFloat(String(v).replace(',', '.')); return Number.isFinite(x) ? x : 0; };
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const hhmm = d => `${pad(d.getHours())}:${pad(d.getMinutes())}`;
const toMin = t => { const [h, m] = String(t).split(':').map(Number); return (h || 0) * 60 + (m || 0); };
const L = ml => `${fmt(ml / 1000, 2)} L`;
const norm = s => String(s).toLocaleLowerCase('tr-TR')
  .replace(/ı/g, 'i').replace(/ş/g, 's').replace(/ğ/g, 'g').replace(/ü/g, 'u').replace(/ö/g, 'o').replace(/ç/g, 'c');
const MONTHS = ['Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz', 'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara'];
const WD = ['Paz', 'Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt'];
const dShort = s => { const d = parseYmd(s); return `${d.getDate()} ${MONTHS[d.getMonth()]}`; };
const dateLabel = s => {
  const t = today();
  if (s === t) return 'Bugün';
  if (s === addDays(t, -1)) return 'Dün';
  const d = parseYmd(s); return `${d.getDate()} ${MONTHS[d.getMonth()]} ${WD[d.getDay()]}`;
};

const ICON = {
  plus: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
  x: '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  back: '<svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>',
  check: '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
  alert: '<svg viewBox="0 0 24 24"><path d="M12 3l10 18H2z"/><path d="M12 10v4M12 17.5v.01"/></svg>',
  ok: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6"/></svg>',
  bell: '<svg viewBox="0 0 24 24"><path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 20a2 2 0 0 0 4 0"/></svg>',
  drop: '<svg viewBox="0 0 24 24"><path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/></svg>',
  flame: '<svg viewBox="0 0 24 24"><path d="M12 21a7 7 0 0 0 7-7c0-4-3-6-4-10-2 2-3 4-3 6-1-1-2-2-2-4-2 2-5 5-5 8a7 7 0 0 0 7 7z"/></svg>',
  pulse: '<svg viewBox="0 0 24 24"><path d="M3 12h4l2-5 4 10 2-5h6"/></svg>',
  body: '<svg viewBox="0 0 24 24"><circle cx="12" cy="4.5" r="2"/><path d="M4 8l8 2 8-2M12 10v5l-4 6M12 15l4 6"/></svg>',
  scale: '<svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="4"/><path d="M8.5 10a4.5 4.5 0 0 1 7 0L12 13"/></svg>',
  play: '<svg viewBox="0 0 24 24"><path d="M7 4.5v15l13-7.5z"/></svg>',
  pause: '<svg viewBox="0 0 24 24"><rect x="6" y="4.5" width="4" height="15" rx="1"/><rect x="14" y="4.5" width="4" height="15" rx="1"/></svg>',
  prev: '<svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>',
  next: '<svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg>',
  search: '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>',
  copy: '<svg viewBox="0 0 24 24"><rect x="8" y="8" width="12" height="12" rx="3"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/></svg>',
  food: '<svg viewBox="0 0 24 24"><path d="M7 3v8a2 2 0 0 0 2 2v8M11 3v8a2 2 0 0 1-2 2M9 3v6"/><path d="M17 21V3c-2 1.5-3 4-3 7s1 4 3 4"/></svg>',
  pill: '<svg viewBox="0 0 24 24"><path d="M10.5 20.5a5 5 0 0 1-7-7l6-6a5 5 0 0 1 7 7z"/><path d="M7.5 10.5l6 6"/></svg>'
};

/* ================= Platform (Capacitor / web) ================= */
const CAP = window.Capacitor;
const NATIVE = !!(CAP && typeof CAP.isNativePlatform === 'function' && CAP.isNativePlatform());
const PLUG = (CAP && CAP.Plugins) || {};
const LN = NATIVE ? PLUG.LocalNotifications : null;
const FS = NATIVE ? PLUG.Filesystem : null;
const DATA_FILE = 'fittakip-data.json';
const KEY = 'fittakip.v1';

/* ================= Veri ================= */
const MEALS = [
  { k: 'kahvalti', n: 'Kahvaltı' }, { k: 'ogle', n: 'Öğle' }, { k: 'aksam', n: 'Akşam' }, { k: 'ara', n: 'Ara öğün' }
];
const mealName = k => (MEALS.find(m => m.k === k) || MEALS[3]).n;
const CARDIO = [
  { k: 'yuruyus', n: 'Yürüyüş', met: 4.3 }, { k: 'egimli', n: 'Eğimli yürüyüş', met: 6.5 }, { k: 'kosu', n: 'Koşu', met: 9.8 },
  { k: 'bisiklet', n: 'Bisiklet', met: 7.5 }, { k: 'eliptik', n: 'Eliptik', met: 5 }, { k: 'merdiven', n: 'Merdiven', met: 9 },
  { k: 'kurek', n: 'Kürek', met: 7 }, { k: 'ip', n: 'İp atlama', met: 11 }, { k: 'yuzme', n: 'Yüzme', met: 7 },
  { k: 'hiit', n: 'HIIT', met: 8 }, { k: 'diger', n: 'Diğer', met: 5 }
];
const cardioName = k => (CARDIO.find(c => c.k === k) || { n: k }).n;
const WATER_MAX = 10000;
const STRETCHES = window.FT_STRETCHES || [];
const CATS = window.FT_CATEGORIES || [];
const CAT_COLOR = { 'Protein': '#b6f36a', 'Karbonhidrat': '#5fe3d0', 'Süt ürünü': '#e9f1ff', 'Takviye': '#c9a7ff', 'Atıştırmalık': '#ffd166', 'Sebze & meyve': '#7be07b', 'Yağ': '#ffb27a', 'Sos & diğer': '#ff8f8f' };

const DEFAULTS = () => ({
  v: 1,
  settings: {
    kcal: 2300, protein: 170, carb: 230, fat: 75, fiber: 30, water: 4000,
    warn: { kcal: true, carb: true, fat: true, protein: false },
    goalWeight: '', goalDir: 'lose', sound: true
  },
  notif: {
    stretch: { on: true, times: ['12:00', '00:00'] },
    meals: { on: true, kahvalti: '12:30', ogle: '16:30', aksam: '21:30' },
    water: { on: true, start: '11:00', end: '23:00', every: 3 },
    weight: { on: false, time: '10:00' },
    cardio: { on: false, time: '20:00' },
    meds: { on: true }
  },
  meds: [
    { id: 'm-cigneme-sabah', name: 'Çiğneme tableti', kind: 'ilac', slot: 'ac', time: '11:30', note: 'Aç karnına, kahvaltıdan önce (sana söylendiği gibi).' },
    { id: 'm-bagirsak-sabah', name: 'Bağırsak hapı', kind: 'ilac', slot: 'kahvalti', time: '12:30', note: 'Kahvaltıdan hemen sonra.' },
    { id: 'm-d3k2', name: 'D3K2 damla', kind: 'vitamin', slot: 'ogle', time: '16:30', note: 'Yağ içeren ana öğünle: yağda çözünür, yağla daha iyi emilir. Mideyi yormaz.' },
    { id: 'm-c', name: 'C vitamini', kind: 'vitamin', slot: 'ogle', time: '16:30', note: 'Asla aç karnına değil; yemeğin ortasında ya da hemen sonunda.' },
    { id: 'm-bagirsak-aksam', name: 'Bağırsak hapı', kind: 'ilac', slot: 'aksam', time: '21:30', note: 'Akşam yemeğinden hemen sonra.' },
    { id: 'm-mg', name: 'Magnezyum malat', kind: 'vitamin', slot: 'aksam', time: '21:30', note: 'Yemekle al; aç karnına ishal/kramp yapabilir. Gece tabletinden 2+ saat önce.' },
    { id: 'm-cigneme-gece', name: 'Çiğneme tableti', kind: 'ilac', slot: 'yatma', time: '23:45', note: 'Yatmadan önce (sana söylendiği gibi).' }
  ],
  foods: [], seeded: [], days: {}, weights: [], fired: {},
  signedAt: null, lastBuild: null, askedPerm: false
});

function merge(base, extra) {
  if (!extra || typeof extra !== 'object' || Array.isArray(extra)) return extra === undefined ? base : extra;
  const out = Array.isArray(base) ? [...base] : { ...base };
  for (const k of Object.keys(extra)) {
    out[k] = (base && typeof base[k] === 'object' && base[k] !== null && !Array.isArray(base[k])) ? merge(base[k], extra[k]) : extra[k];
  }
  return out;
}

let S = DEFAULTS();
let saveTimer = null;
let storageWarned = false;

async function loadState() {
  let raw = null;
  if (FS) {
    try { const r = await FS.readFile({ path: DATA_FILE, directory: 'DATA', encoding: 'utf8' }); raw = r && r.data; } catch (e) { /* ilk açılış */ }
  }
  if (!raw) { try { raw = localStorage.getItem(KEY); } catch (e) { /* yok */ } }
  if (raw) { try { S = merge(DEFAULTS(), JSON.parse(raw)); } catch (e) { console.warn('Veri okunamadı', e); } }
  seedFoods();
}
function seedFoods() {
  for (const f of (window.FT_DEFAULT_FOODS || [])) {
    if (!S.seeded.includes(f.id)) { S.foods.push(JSON.parse(JSON.stringify(f))); S.seeded.push(f.id); }
  }
}
function save(immediate) {
  const json = JSON.stringify(S);
  try { localStorage.setItem(KEY, json); } catch (e) {
    if (!FS && !storageWarned) { storageWarned = true; toast('Tarayıcı veriyi kaydedemiyor. Ayarlar > Yedekle ile verini dışa aktar.', 'bad'); }
  }
  if (FS) {
    clearTimeout(saveTimer);
    const write = () => FS.writeFile({ path: DATA_FILE, directory: 'DATA', data: json, encoding: 'utf8' }).catch(e => console.warn(e));
    if (immediate) write(); else saveTimer = setTimeout(write, 300);
  }
  queueReschedule();
}
function commit() { save(); render(); }

const emptyDay = () => ({ food: [], water: [], cardio: [], stretch: [], meds: {} });
const getDay = d => S.days[d] || emptyDay();
const ensureDay = d => {
  S.days[d] = merge(emptyDay(), S.days[d] || {});
  return S.days[d];
};
const totals = d => getDay(d).food.reduce((a, e) => {
  a.kcal += e.kcal; a.p += e.p; a.c += e.c; a.f += e.f; a.fib += e.fib || 0; return a;
}, { kcal: 0, p: 0, c: 0, f: 0, fib: 0 });
const waterTotal = d => getDay(d).water.reduce((a, w) => a + w.ml, 0);
const cardioTotals = d => getDay(d).cardio.reduce((a, c) => { a.min += c.min; a.kcal += c.kcal; return a; }, { min: 0, kcal: 0 });
const sortedWeights = () => [...S.weights].sort((a, b) => a.date.localeCompare(b.date));
const latestWeight = () => { const w = sortedWeights(); return w.length ? w[w.length - 1] : null; };

/* Esneme seansı hangi güne / hangi saate ait? En yakın hatırlatma saatine göre. */
function nearestOccurrence(now = new Date()) {
  let best = null;
  for (const t of S.notif.stretch.times) {
    for (const off of [-1, 0, 1]) {
      const d = new Date(now); d.setDate(d.getDate() + off);
      const [h, m] = t.split(':').map(Number); d.setHours(h, m, 0, 0);
      const diff = Math.abs(d - now);
      if (!best || diff < best.diff) best = { diff, date: ymd(d), time: t };
    }
  }
  return best || { date: today(), time: '12:00' };
}
const stretchDone = (date, time) => getDay(date).stretch.some(s => s.time === time);
const slotName = t => {
  const h = Number(t.split(':')[0]);
  if (h >= 21 || h < 4) return 'Gece'; if (h < 11) return 'Sabah'; if (h < 17) return 'Öğlen'; return 'Akşam';
};
function dueStretch() {
  const now = new Date(), t = today();
  for (const tm of S.notif.stretch.times) {
    const d = parseYmd(t); const [h, m] = tm.split(':').map(Number); d.setHours(h, m, 0, 0);
    const diff = (now - d) / 60000;
    if (diff >= 0 && diff < 240 && !stretchDone(t, tm)) return tm;
  }
  return null;
}
function streak() {
  let n = 0, d = today();
  if (!getDay(d).stretch.length) d = addDays(d, -1);
  while (getDay(d).stretch.length) { n++; d = addDays(d, -1); }
  return n;
}

/* ================= Arayüz durumu ================= */
const UI = { date: today(), view: 'ozet', foodTab: 'log', foodQ: '', foodCat: 'Tümü', cType: 'yuruyus', wRange: 90, followToday: true };
const TABS = ['ozet', 'yemek', 'su', 'kardiyo', 'esneme', 'ilac', 'kilo'];

/* ================= Toast & dialog ================= */
function toast(msg, type = '', action) {
  const box = $('#toasts');
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.innerHTML = `<i></i><span>${esc(msg)}</span>${action ? `<button>${esc(action.label)}</button>` : ''}`;
  if (action) el.querySelector('button').onclick = () => { action.fn(); el.remove(); };
  box.appendChild(el);
  while (box.children.length > 3) box.firstChild.remove();
  setTimeout(() => el.remove(), action ? 5000 : 3600);
}
function ask(title, msg, okLabel = 'Tamam', danger = false) {
  return new Promise(res => {
    const w = $('#dialog');
    w.innerHTML = `<div class="dialog"><h3>${esc(title)}</h3>${msg ? `<p>${esc(msg)}</p>` : ''}
      <div class="row"><button class="btn" data-r="0">Vazgeç</button><button class="btn ${danger ? 'danger' : 'primary'}" data-r="1">${esc(okLabel)}</button></div></div>`;
    w.hidden = false;
    w.onclick = e => {
      const b = e.target.closest('[data-r]');
      if (b || e.target === w) { w.hidden = true; w.innerHTML = ''; res(!!(b && b.dataset.r === '1')); }
    };
  });
}

/* ================= Sheet (alt panel) ================= */
let sheetClose = null;
function openSheet(html, opts = {}) {
  const sh = $('#sheet');
  sh.className = 'sheet' + (opts.full ? ' full' : '');
  sh.innerHTML = `<div class="grab"></div>${html}`;
  sh.hidden = false; $('#scrim').hidden = false;
  document.body.style.overflow = 'hidden';
  sheetClose = opts.onClose || null;
  sh.scrollTop = 0;
  return sh;
}
function closeSheet() {
  if (sheetClose) { const f = sheetClose; sheetClose = null; f(); }
  $('#sheet').hidden = true; $('#scrim').hidden = true; $('#sheet').innerHTML = '';
  document.body.style.overflow = '';
}
const sheetHead = (title, back) => `<div class="sheet-head">${back ? `<button class="icon-btn" data-act="${back}" aria-label="Geri">${ICON.back}</button>` : ''}<h2>${esc(title)}</h2><button class="icon-btn" data-act="sheet-close" aria-label="Kapat">${ICON.x}</button></div>`;

/* ================= Ses ================= */
let actx = null;
function beep(freq = 880, dur = 0.18, times = 1) {
  if (!S.settings.sound) return;
  try {
    actx = actx || new (window.AudioContext || window.webkitAudioContext)();
    for (let i = 0; i < times; i++) {
      const o = actx.createOscillator(), g = actx.createGain();
      const t0 = actx.currentTime + i * (dur + 0.08);
      o.frequency.value = freq; o.type = 'sine';
      g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.25, t0 + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      o.connect(g).connect(actx.destination); o.start(t0); o.stop(t0 + dur + 0.02);
    }
  } catch (e) { /* ses yok */ }
  if (navigator.vibrate) navigator.vibrate(times > 1 ? [120, 80, 120] : 120);
}

/* ================= Grafik parçaları ================= */
function ringSVG(pct, color, stroke = 16) {
  const r = 100 - stroke / 2 - 2, C = 2 * Math.PI * r, p = clamp(pct, 0, 1);
  return `<svg viewBox="0 0 200 200" aria-hidden="true">
    <defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${color}"/><stop offset="1" stop-color="${color === 'var(--lime)' ? '#e3ffb8' : color}"/></linearGradient></defs>
    <circle class="track" cx="100" cy="100" r="${r}" fill="none" stroke-width="${stroke}"/>
    <circle class="bar" cx="100" cy="100" r="${r}" fill="none" stroke="url(#rg)" stroke-width="${stroke}" stroke-linecap="round"
      stroke-dasharray="${C}" stroke-dashoffset="${C * (1 - p)}" ${p === 0 ? 'opacity="0"' : ''}/></svg>`;
}
function pieSVG(segs) {
  const r = 40, C = 2 * Math.PI * r, total = segs.reduce((a, s) => a + s.v, 0);
  if (!total) return `<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="${r}" fill="none" stroke="var(--s3)" stroke-width="14"/></svg>`;
  let off = 0; const gap = segs.filter(s => s.v > 0).length > 1 ? 1.2 : 0;
  return `<svg viewBox="0 0 100 100" aria-hidden="true">${segs.map(s => {
    const len = (s.v / total) * C; const out = s.v ? `<circle cx="50" cy="50" r="${r}" fill="none" stroke="${s.color}" stroke-width="14"
      stroke-dasharray="${Math.max(len - gap, 0.01)} ${C}" stroke-dashoffset="${-off}"/>` : '';
    off += len; return out;
  }).join('')}</svg>`;
}
function bar(label, val, limit, color, unit, warnOn) {
  const pct = limit ? val / limit : 0, over = warnOn && val > limit;
  return `<div><div class="mbar-top"><span>${label}</span><span class="${over ? 'over' : ''}">${fmt(val)} / ${fmt(limit)} ${unit}</span></div>
    <div class="track"><div class="fill ${over ? 'over' : ''}" style="width:${clamp(pct, 0, 1) * 100}%;background:${color}"></div></div></div>`;
}
function weekChart(values, { color, goal, fmtV, sel }) {
  const max = Math.max(goal || 0, ...values.map(v => v.v), 1);
  return `<div class="week">${values.map(v => `<div class="wcol ${v.date === sel ? 'sel' : ''}">
      <span class="v">${v.v ? fmtV(v.v) : ''}</span>
      <div class="bwrap" style="height:100%">${goal ? `<div class="goal" style="bottom:${goal / max * 100}%"></div>` : ''}
        <div class="b" style="height:${v.v / max * 100}%;background:${typeof color === 'function' ? color(v.v) : color}"></div></div>
      <span class="d">${WD[parseYmd(v.date).getDay()]}</span></div>`).join('')}</div>`;
}
const last7 = (end, fn) => Array.from({ length: 7 }, (_, i) => { const date = addDays(end, i - 6); return { date, v: fn(date) }; });

/* ================= Limit uyarıları ================= */
function limitAlerts(t) {
  const s = S.settings, out = [];
  const defs = [
    { k: 'kcal', v: t.kcal, lim: s.kcal, n: 'Kalori', u: 'kcal' },
    { k: 'carb', v: t.c, lim: s.carb, n: 'Karbonhidrat', u: 'g' },
    { k: 'fat', v: t.f, lim: s.fat, n: 'Yağ', u: 'g' },
    { k: 'protein', v: t.p, lim: s.protein, n: 'Protein', u: 'g' }
  ];
  for (const d of defs) {
    if (!d.lim) continue;
    if (s.warn[d.k]) {
      if (d.v > d.lim) out.push({ type: 'bad', msg: `${d.n} limitini ${fmt(d.v - d.lim)} ${d.u} aştın.` });
      else if (d.v >= d.lim * 0.9) out.push({ type: 'warn', msg: `${d.n} limitine yaklaştın: ${fmt(d.lim - d.v)} ${d.u} kaldı.` });
    } else if (d.k === 'protein' && d.v >= d.lim) out.push({ type: 'ok', msg: `Protein hedefine ulaştın (${fmt(d.v)} g).` });
  }
  return out;
}
function exceedCheck(before, after) {
  const s = S.settings, msgs = [];
  const defs = [['kcal', 'kcal', 'Kalori', 'kcal'], ['carb', 'c', 'Karbonhidrat', 'g'], ['fat', 'f', 'Yağ', 'g'], ['protein', 'p', 'Protein', 'g']];
  for (const [k, f, n, u] of defs) {
    if (!s.warn[k] || !s[k]) continue;
    if (after[f] > s[k] && before[f] <= s[k]) msgs.push(`${n} limitini ${fmt(after[f] - s[k])} ${u} aştın`);
  }
  return msgs;
}
const alertHTML = a => `<div class="alert ${a.type}">${a.type === 'ok' ? ICON.ok : ICON.alert}<span>${esc(a.msg)}</span>${a.btn || ''}</div>`;

/* ================= Render ================= */
function render() {
  const t = today();
  $('#dateLabel').textContent = dateLabel(UI.date);
  $('#dateLabel').classList.toggle('today', UI.date === t);
  $('#dayNext').disabled = UI.date >= t;
  $('#datebar').style.visibility = UI.view === 'kilo' ? 'hidden' : '';
  const mt = $('#tabs a[data-tab="ilac"]');
  mt.querySelector('.badge')?.remove();
  if (medsDue(medToday()).some(m => Date.now() - medAt(medToday(), m.time) > 3600000)) mt.insertAdjacentHTML('beforeend', '<span class="badge"></span>');
  $$('#tabs a').forEach(a => a.classList.toggle('on', a.dataset.tab === UI.view));
  const badge = $('#tabs a[data-tab="esneme"]');
  badge.querySelector('.badge')?.remove();
  if (dueStretch()) badge.insertAdjacentHTML('beforeend', '<span class="badge"></span>');
  const v = $('#view');
  ({ ozet: renderHome, yemek: renderFood, su: renderWater, kardiyo: renderCardio, esneme: renderStretch, ilac: renderMeds, kilo: renderWeight }[UI.view] || renderHome)(v);
}

/* ---------- Özet ---------- */
function renderHome(v) {
  const s = S.settings, t = totals(UI.date), ct = cardioTotals(UI.date), w = waterTotal(UI.date);
  const pct = s.kcal ? t.kcal / s.kcal : 0, left = s.kcal - t.kcal, over = left < 0;
  const ringColor = over && s.warn.kcal ? 'var(--bad)' : pct >= 0.9 && s.warn.kcal ? 'var(--warn)' : 'var(--lime)';
  const alerts = limitAlerts(t);
  const due = UI.date === today() && dueStretch();
  if (due) alerts.unshift({ type: 'warn', msg: `${slotName(due)} esnemesi (${due}) bekliyor.`, btn: `<button class="btn sm primary" data-act="player">Başlat</button>` });
  if (UI.date === today()) {
    const late = medsDue(medToday()).filter(m => Date.now() - medAt(medToday(), m.time) > 3600000);
    if (late.length) alerts.push({ type: 'warn', msg: `İşaretlenmemiş: ${late.map(m => `${m.time} ${m.name}`).join(', ')}`, btn: `<a class="btn sm" href="#ilac">Aç</a>` });
  }
  const mDate = UI.date === today() ? medToday() : UI.date, mDone = S.meds.filter(m => medTaken(mDate, m.id)).length, mNext = mDate === medToday() ? medNext(mDate) : null;
  const kp = t.p * 4, kc = t.c * 4, kf = t.f * 9, kt = kp + kc + kf;
  const share = x => kt ? Math.round(x / kt * 100) : 0;
  const sts = S.notif.stretch.times, doneN = sts.filter(tm => stretchDone(UI.date, tm)).length;
  const lw = latestWeight(), ws = sortedWeights(), prevW = ws.length > 1 ? ws[ws.length - 2] : null;
  const mealK = MEALS.map(m => ({ ...m, kcal: getDay(UI.date).food.filter(e => e.meal === m.k).reduce((a, e) => a + e.kcal, 0) }));
  const maxMeal = Math.max(...mealK.map(m => m.kcal), 1);

  v.innerHTML = `
  <section class="card hero wide">
    <div class="ring">${ringSVG(pct, ringColor)}
      <div class="ring-center"><b class="num">${fmt(t.kcal)}</b><span>/ ${fmt(s.kcal)} kcal</span>
        <em class="${over ? 'over' : ''}">%${fmt(pct * 100)}</em></div></div>
    <div class="hero-stats">
      <div class="hstat big ${over ? 'over' : ''}"><span>${over ? 'Aşıldı' : 'Kalan'}</span><b class="num">${fmt(Math.abs(left))} kcal</b></div>
      <div class="hstat"><span>Yakılan</span><b class="num">${fmt(ct.kcal)} kcal</b></div>
      <div class="hstat"><span>Net</span><b class="num">${fmt(t.kcal - ct.kcal)} kcal</b></div>
    </div>
  </section>
  ${alerts.length ? `<div class="alerts wide">${alerts.map(alertHTML).join('')}</div>` : ''}
  <section class="card">
    <div class="card-head"><h2>Makrolar</h2><span class="sub">kaloriye göre dağılım</span></div>
    <div class="macro-wrap">
      <div class="pie">${pieSVG([{ v: kp, color: 'var(--p)' }, { v: kc, color: 'var(--c)' }, { v: kf, color: 'var(--f)' }])}
        <div class="pie-center">${kt ? `<b class="num">${fmt(t.p + t.c + t.f)} g</b><span>toplam</span>` : `<span>Henüz<br>yemek yok</span>`}</div></div>
      <div class="legend">
        <div class="lg"><i style="background:var(--p)"></i><span>Protein</span><b class="num">${fmt(t.p)} g<small>%${share(kp)}</small></b></div>
        <div class="lg"><i style="background:var(--c)"></i><span>Karbonhidrat</span><b class="num">${fmt(t.c)} g<small>%${share(kc)}</small></b></div>
        <div class="lg"><i style="background:var(--f)"></i><span>Yağ</span><b class="num">${fmt(t.f)} g<small>%${share(kf)}</small></b></div>
      </div>
    </div>
    <div class="bars">
      ${bar('Protein', t.p, s.protein, 'var(--p)', 'g', s.warn.protein)}
      ${bar('Karbonhidrat', t.c, s.carb, 'var(--c)', 'g', s.warn.carb)}
      ${bar('Yağ', t.f, s.fat, 'var(--f)', 'g', s.warn.fat)}
      ${bar('Lif', t.fib, s.fiber, 'var(--fib)', 'g', false)}
    </div>
  </section>
  <div class="grid2">
    <a class="card mini" href="#su"><div class="mini-top"><span class="mini-ico" style="color:var(--water)">${ICON.drop}</span>Su</div>
      <b class="num">${fmt(w / 1000, 2)}<small>/ ${fmt(s.water / 1000, 1)} L</small></b>
      <div class="track"><div class="fill" style="width:${clamp(w / s.water, 0, 1) * 100}%;background:var(--water)"></div></div></a>
    <a class="card mini" href="#kardiyo"><div class="mini-top"><span class="mini-ico" style="color:var(--f)">${ICON.flame}</span>Kardiyo</div>
      <b class="num">${fmt(ct.min)}<small>dk</small></b><span class="foot">${fmt(ct.kcal)} kcal yakıldı</span></a>
    <a class="card mini" href="#esneme"><div class="mini-top"><span class="mini-ico lime">${ICON.body}</span>Esneme</div>
      <b class="num">${doneN}<small>/ ${sts.length}</small></b><div class="dots">${sts.map(tm => `<i class="${stretchDone(UI.date, tm) ? 'on' : ''}"></i>`).join('')}</div></a>
    <a class="card mini" href="#kilo"><div class="mini-top"><span class="mini-ico">${ICON.scale}</span>Kilo</div>
      <b class="num">${lw ? fmt(lw.kg, 1) : '–'}<small>kg</small></b>
      <span class="foot">${lw && prevW ? `${lw.kg - prevW.kg > 0 ? '+' : ''}${fmt(lw.kg - prevW.kg, 1)} kg önceki tartıma göre` : 'Tartımını ekle'}</span></a>
  </div>
  <a class="card mini wide" href="#ilac"><div class="mini-top"><span class="mini-ico lime">${ICON.pill}</span>İlaç &amp; vitamin<span style="margin-left:auto" class="num">${mDone}/${S.meds.length}</span></div>
    <div class="dots">${S.meds.map(m => `<i class="${medTaken(mDate, m.id) ? 'on' : ''}"></i>`).join('')}</div>
    <span class="foot">${mDone === S.meds.length ? 'Bugünkü hepsi tamam' : mNext ? `Sıradaki ${mNext.time}: ${esc(mNext.name)}` : 'Zamanı gelenleri işaretle'}</span></a>
  <a class="card mini" href="#yemek" style="gap:12px"><div class="card-head" style="margin:0"><h2>Öğünler</h2><span class="sub">${getDay(UI.date).food.length} kayıt</span></div>
    ${mealK.map(m => `<div><div class="mbar-top"><span>${m.n}</span><span>${fmt(m.kcal)} kcal</span></div>
      <div class="track"><div class="fill" style="width:${m.kcal / maxMeal * 100}%;background:var(--lime)"></div></div></div>`).join('')}
  </a>`;
}

/* ---------- Yemek ---------- */
function renderFood(v) {
  const seg = `<div class="seg wide"><button class="${UI.foodTab === 'log' ? 'on' : ''}" data-act="food-tab" data-t="log">Günlük</button><button class="${UI.foodTab === 'db' ? 'on' : ''}" data-act="food-tab" data-t="db">Besinler (${S.foods.length})</button></div>`;
  if (UI.foodTab === 'db') { v.innerHTML = seg + foodDbHTML(); return; }
  const s = S.settings, t = totals(UI.date), d = getDay(UI.date);
  const ts = (n, val, lim, color, u, w) => `<div class="tstat"><span>${n}</span><b class="num ${w && val > lim ? 'bad' : ''}">${fmt(val)}<small>/${fmt(lim)}${u}</small></b>
    <div class="track"><div class="fill ${w && val > lim ? 'over' : ''}" style="width:${clamp(lim ? val / lim : 0, 0, 1) * 100}%;background:${color}"></div></div></div>`;
  v.innerHTML = seg + `
  <div class="totals-strip wide">
    ${ts('Kalori', t.kcal, s.kcal, 'var(--lime)', '', s.warn.kcal)}
    ${ts('Protein', t.p, s.protein, 'var(--p)', 'g', s.warn.protein)}
    ${ts('Karb', t.c, s.carb, 'var(--c)', 'g', s.warn.carb)}
    ${ts('Yağ', t.f, s.fat, 'var(--f)', 'g', s.warn.fat)}
  </div>
  ${MEALS.map(m => {
    const items = d.food.filter(e => e.meal === m.k);
    const kc = items.reduce((a, e) => a + e.kcal, 0);
    const prev = getDay(addDays(UI.date, -1)).food.filter(e => e.meal === m.k);
    return `<section class="card meal">
      <div class="meal-head"><h2>${m.n}</h2><span class="kc num">${fmt(kc)} <small>kcal</small></span>
        <button class="add-round" data-act="add-food" data-meal="${m.k}" aria-label="${m.n} öğününe ekle">${ICON.plus}</button></div>
      ${items.length ? `<ul class="items">${items.map(e => `<li class="item" data-act="edit-entry" data-id="${e.id}">
          <div class="item-main"><b>${esc(e.name)}${e.brand ? `<span class="brand-tag">${esc(e.brand)}</span>` : ''}</b>
            <span>${esc(e.unitLabel || `${fmt(e.g)} g`)} · <span class="mac"><i class="mp">${fmt(e.p, 1)}</i><i class="mc">${fmt(e.c, 1)}</i><i class="mf">${fmt(e.f, 1)}</i></span></span></div>
          <div class="item-kc num">${fmt(e.kcal)}<small>kcal</small></div></li>`).join('')}</ul>`
        : `<div class="empty-meal"><span>Henüz bir şey eklenmedi</span>${prev.length ? `<button class="btn sm" data-act="copy-meal" data-meal="${m.k}">${ICON.copy}Dünü kopyala</button>` : ''}</div>`}
    </section>`;
  }).join('')}`;
}
function foodDbHTML() {
  return `<div class="card wide" style="display:grid;gap:12px">
    <div class="row"><div class="search"><span>${ICON.search}</span><input class="inp" id="dbq" data-in="dbq" placeholder="Besin ara" value="${esc(UI.foodQ)}" autocomplete="off"></div>
      <button class="btn primary" data-act="food-new" style="flex:none">${ICON.plus}Yeni</button></div>
    <div class="chips">${['Tümü', ...CATS].map(c => `<button class="chip ${UI.foodCat === c ? 'on' : ''}" data-act="db-cat" data-c="${esc(c)}">${esc(c)}</button>`).join('')}</div>
    <p class="small muted">Değerler 100 g içindir. Ambalaj etiketiyle farklıysa besine dokunup düzenle.</p>
    <div id="dbList">${foodListHTML(filterFoods(UI.foodQ, UI.foodCat), 'food-edit')}</div></div>`;
}
function filterFoods(q, cat) {
  const nq = norm(q.trim());
  return S.foods.filter(f => (cat === 'Tümü' || f.cat === cat) && (!nq || norm(`${f.name} ${f.brand || ''}`).includes(nq)))
    .sort((a, b) => a.name.localeCompare(b.name, 'tr'));
}
function foodListHTML(list, act, extra = {}) {
  if (!list.length) return `<div class="empty">${ICON.search}Eşleşen besin yok.</div>`;
  return list.map(f => {
    const col = CAT_COLOR[f.cat] || '#b6f36a';
    const ex = extra[f.id];
    return `<button class="food-row" data-act="${act}" data-id="${esc(f.id)}">
      <span class="fi" style="background:${col}22;color:${col}">${esc(f.name.charAt(0))}</span>
      <span class="fm"><b>${esc(f.name)}${f.brand ? `<span class="brand-tag">${esc(f.brand)}</span>` : ''}</b>
        <span>${ex ? esc(ex) : `P ${fmt(f.p, 1)} · K ${fmt(f.c, 1)} · Y ${fmt(f.f, 1)}`}</span></span>
      <span class="fk num">${fmt(f.kcal)}<small>kcal/100g</small></span></button>`;
  }).join('');
}

/* Besin ekleme paneli */
const AF = { meal: 'kahvalti', q: '', cat: 'Tümü', food: null, qty: 100, unit: -1, editId: null };
function defaultMeal() {
  const h = new Date().getHours();
  if (h >= 5 && h < 12) return 'kahvalti'; if (h < 17 && h >= 12) return 'ogle'; if (h >= 17 && h < 23) return 'aksam'; return 'ara';
}
function frequentFoods() {
  const m = new Map();
  const dates = Object.keys(S.days).sort().slice(-30);
  for (const d of dates) for (const e of S.days[d].food || []) {
    const r = m.get(e.fid) || { n: 0, last: e }; r.n++; r.last = e; m.set(e.fid, r);
  }
  return [...m.entries()].filter(([id]) => S.foods.some(f => f.id === id)).sort((a, b) => b[1].n - a[1].n).slice(0, 6);
}
function openAddFood(meal) {
  Object.assign(AF, { meal: meal || defaultMeal(), q: '', cat: 'Tümü', food: null, editId: null });
  drawAddList();
}
function drawAddList() {
  const sh = openSheet(`${sheetHead('Besin ekle')}
    <div style="display:grid;gap:12px">
      <div class="chips">${MEALS.map(m => `<button class="chip ${AF.meal === m.k ? 'on' : ''}" data-act="af-meal" data-meal="${m.k}">${m.n}</button>`).join('')}</div>
      <div class="search"><span>${ICON.search}</span><input class="inp" id="afq" data-in="afq" placeholder="Besin ara: yulaf, tavuk, kuark…" value="${esc(AF.q)}" autocomplete="off"></div>
      <div class="chips">${['Tümü', ...CATS].map(c => `<button class="chip ${AF.cat === c ? 'on' : ''}" data-act="af-cat" data-c="${esc(c)}">${esc(c)}</button>`).join('')}</div>
      <div id="afList"></div>
      <button class="btn ghost block" data-act="food-new" data-from="add">${ICON.plus}Listede yok, yeni besin oluştur</button>
    </div>`, { full: true });
  drawAddResults();
  if (!('ontouchstart' in window)) setTimeout(() => sh.querySelector('#afq')?.focus(), 60);
}
function drawAddResults() {
  const box = $('#afList'); if (!box) return;
  const list = filterFoods(AF.q, AF.cat);
  let html = '';
  if (!AF.q && AF.cat === 'Tümü') {
    const fr = frequentFoods();
    if (fr.length) {
      const ex = {}; fr.forEach(([id, r]) => { ex[id] = `Son: ${r.last.unitLabel || fmt(r.last.g) + ' g'} · ${fmt(r.last.kcal)} kcal`; });
      html += `<p class="sec-label">Sık kullandıkların</p>${foodListHTML(fr.map(([id]) => S.foods.find(f => f.id === id)), 'af-pick', ex)}<p class="sec-label">Tüm besinler</p>`;
    }
  }
  box.innerHTML = html + foodListHTML(list, 'af-pick');
}
function pickFood(id, entry) {
  const f = S.foods.find(x => x.id === id);
  if (!f && !entry) return;
  AF.food = f || { id: entry.fid, name: entry.name, brand: entry.brand, kcal: entry.kcal / entry.g * 100, p: entry.p / entry.g * 100, c: entry.c / entry.g * 100, f: entry.f / entry.g * 100, fib: (entry.fib || 0) / entry.g * 100, units: [] };
  if (entry) { AF.qty = entry.qty ?? entry.g; AF.unit = entry.unit ?? -1; AF.meal = entry.meal; AF.editId = entry.id; }
  else {
    const fr = frequentFoods().find(([fid]) => fid === id);
    if (fr) { AF.qty = fr[1].last.qty ?? fr[1].last.g; AF.unit = fr[1].last.unit ?? -1; }
    else if (f.units && f.units.length) { AF.qty = 1; AF.unit = 0; }
    else { AF.qty = 100; AF.unit = -1; }
  }
  if (AF.unit >= (AF.food.units || []).length) { AF.unit = -1; AF.qty = entry ? entry.g : 100; }
  drawAddDetail();
}
function portion() {
  const f = AF.food, g = AF.unit < 0 ? AF.qty : AF.qty * f.units[AF.unit].g, k = g / 100;
  return { g, kcal: f.kcal * k, p: f.p * k, c: f.c * k, f: f.f * k, fib: (f.fib || 0) * k };
}
function drawAddDetail() {
  const f = AF.food, editing = !!AF.editId;
  openSheet(`${sheetHead(editing ? 'Kaydı düzenle' : f.name, editing ? null : 'af-back')}
    <div class="form">
      ${editing ? `<h3 style="font-size:20px;font-weight:800">${esc(f.name)}</h3>` : ''}
      <p class="small muted">${f.brand ? `<span class="brand-tag" style="margin:0 6px 0 0">${esc(f.brand)}</span>` : ''}100 g: ${fmt(f.kcal)} kcal · P ${fmt(f.p, 1)} g · K ${fmt(f.c, 1)} g · Y ${fmt(f.f, 1)} g${f.src ? `<br><span style="color:var(--dim)">Kaynak: ${esc(f.src)}</span>` : ''}</p>
      <div class="chips">${MEALS.map(m => `<button class="chip ${AF.meal === m.k ? 'on' : ''}" data-act="af-meal2" data-meal="${m.k}">${m.n}</button>`).join('')}</div>
      <div class="row">
        <label class="f">Miktar<input class="inp big num" id="afQty" data-in="afqty" type="number" inputmode="decimal" min="0" step="any" value="${AF.qty}"></label>
        <label class="f">Birim<select class="inp" id="afUnit" data-in="afunit" style="min-height:62px">
          <option value="-1" ${AF.unit < 0 ? 'selected' : ''}>gram</option>
          ${(f.units || []).map((u, i) => `<option value="${i}" ${AF.unit === i ? 'selected' : ''}>${esc(u.n)} (${fmt(u.g, 1)} g)</option>`).join('')}
        </select></label>
      </div>
      <div class="chips" id="afQuick"></div>
      <div class="preview" id="afPrev"></div>
      <div id="afWarn"></div>
      <div class="row">
        ${editing ? `<button class="btn danger" data-act="entry-del" style="flex:0 0 auto">Sil</button>` : ''}
        <button class="btn primary block" data-act="af-save">${editing ? 'Kaydet' : `${mealName(AF.meal)} öğününe ekle`}</button>
      </div>
    </div>`);
  updateAddPreview();
}
function updateAddPreview() {
  const p = portion();
  const quick = AF.unit < 0 ? [50, 100, 150, 200, 250] : [0.5, 1, 1.5, 2, 3];
  $('#afQuick').innerHTML = quick.map(q => `<button class="chip ${num(AF.qty) === q ? 'on' : ''}" data-act="af-q" data-q="${q}">${AF.unit < 0 ? q + ' g' : '×' + fmt(q, 1)}</button>`).join('');
  $('#afPrev').innerHTML = `<div class="k"><b class="num">${fmt(p.kcal)}</b><span>kcal</span></div>
    <div><b class="num" style="color:var(--p)">${fmt(p.p, 1)}</b><span>Protein</span></div>
    <div><b class="num" style="color:var(--c)">${fmt(p.c, 1)}</b><span>Karb</span></div>
    <div><b class="num" style="color:var(--f)">${fmt(p.f, 1)}</b><span>Yağ</span></div>`;
  const before = totals(UI.date);
  if (AF.editId) { const e = getDay(UI.date).food.find(x => x.id === AF.editId); if (e) { before.kcal -= e.kcal; before.p -= e.p; before.c -= e.c; before.f -= e.f; } }
  const after = { kcal: before.kcal + p.kcal, p: before.p + p.p, c: before.c + p.c, f: before.f + p.f };
  const s = S.settings, w = [];
  for (const [k, f, n, u] of [['kcal', 'kcal', 'Kalori', 'kcal'], ['carb', 'c', 'Karbonhidrat', 'g'], ['fat', 'f', 'Yağ', 'g'], ['protein', 'p', 'Protein', 'g']]) {
    if (s.warn[k] && s[k] && after[f] > s[k]) w.push(`${n}: ${fmt(after[f])} / ${fmt(s[k])} ${u} (+${fmt(after[f] - s[k])})`);
  }
  $('#afWarn').innerHTML = w.length ? alertHTML({ type: 'bad', msg: `Bu ekleme ile limit aşılıyor. ${w.join(' · ')}` }) : '';
  const btn = $('[data-act="af-save"]'); if (btn) btn.disabled = !(p.g > 0);
}
function saveEntry() {
  const p = portion(); if (!(p.g > 0)) return;
  const f = AF.food, d = ensureDay(UI.date);
  const before = totals(UI.date);
  const un = AF.unit < 0 ? '' : f.units[AF.unit].n;
  const unitLabel = AF.unit < 0 ? `${fmt(p.g)} g` : /^1 /.test(un) ? `${fmt(AF.qty, 2)} ${un.slice(2)} (${fmt(p.g)} g)` : `${fmt(AF.qty, 2)} × ${un} (${fmt(p.g)} g)`;
  const rec = { fid: f.id, name: f.name, brand: f.brand || '', meal: AF.meal, g: p.g, qty: num(AF.qty), unit: AF.unit, unitLabel,
    kcal: p.kcal, p: p.p, c: p.c, f: p.f, fib: p.fib };
  if (AF.editId) {
    const i = d.food.findIndex(x => x.id === AF.editId);
    if (i >= 0) d.food[i] = { ...d.food[i], ...rec };
  } else d.food.push({ id: uid(), t: Date.now(), ...rec });
  const after = totals(UI.date);
  closeSheet(); commit();
  const ex = exceedCheck(before, after);
  if (ex.length) { toast(ex.join(' · '), 'bad'); beep(330, 0.25, 2); }
  else toast(AF.editId ? 'Kayıt güncellendi' : `${f.name} eklendi · ${fmt(p.kcal)} kcal`);
}

/* Besin düzenleyici */
function openFoodEditor(id, from) {
  const f = id ? S.foods.find(x => x.id === id) : { name: AF.q || '', brand: '', cat: 'Protein', kcal: '', p: '', c: '', f: '', fib: '', units: [] };
  const units = (f.units || []).map(u => ({ ...u }));
  const unitRow = (u, i) => `<div class="unit-row" data-i="${i}"><input class="inp" placeholder="Porsiyon adı (örn. 1 ölçek)" value="${esc(u.n)}" data-u="n"><input class="inp" type="number" inputmode="decimal" placeholder="gram" value="${u.g ?? ''}" data-u="g"><button type="button" class="x-btn" data-act="unit-del" aria-label="Porsiyonu sil">${ICON.x}</button></div>`;
  openSheet(`${sheetHead(id ? 'Besini düzenle' : 'Yeni besin', from === 'add' ? 'af-back' : null)}
    <form class="form" id="foodForm" data-id="${esc(id || '')}" data-from="${esc(from || '')}">
      <label class="f">Ad<input class="inp" name="name" required value="${esc(f.name)}" placeholder="Örn. Tavuk göğsü"></label>
      <div class="row"><label class="f">Marka<input class="inp" name="brand" value="${esc(f.brand || '')}" placeholder="isteğe bağlı"></label>
        <label class="f">Kategori<select class="inp" name="cat">${CATS.map(c => `<option ${f.cat === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select></label></div>
      <p class="sec-label" style="margin:4px 0 0">100 g için besin değerleri</p>
      ${f.src ? `<p class="small muted">Kaynak: ${esc(f.src)}</p>` : ''}
      <div class="grid3">
        <label class="f">Kalori<input class="inp" name="kcal" type="number" inputmode="decimal" step="any" value="${f.kcal}"></label>
        <label class="f">Protein g<input class="inp" name="p" type="number" inputmode="decimal" step="any" value="${f.p}"></label>
        <label class="f">Karb g<input class="inp" name="c" type="number" inputmode="decimal" step="any" value="${f.c}"></label>
        <label class="f">Yağ g<input class="inp" name="f" type="number" inputmode="decimal" step="any" value="${f.f}"></label>
        <label class="f">Lif g<input class="inp" name="fib" type="number" inputmode="decimal" step="any" value="${f.fib ?? ''}"></label>
        <div class="f" style="display:grid;gap:6px;font-size:13px;color:var(--mute);font-weight:600">Makrodan<button type="button" class="btn" data-act="calc-kcal" style="min-height:48px">kcal hesapla</button></div>
      </div>
      <p class="sec-label" style="margin:4px 0 0">Porsiyonlar</p>
      <div id="unitRows" style="display:grid;gap:8px">${units.map(unitRow).join('')}</div>
      <button type="button" class="btn sm" data-act="unit-add" style="justify-self:start">${ICON.plus}Porsiyon ekle</button>
      <div class="row" style="margin-top:6px">${id ? `<button type="button" class="btn danger" data-act="food-del" style="flex:0 0 auto">Sil</button>` : ''}<button class="btn primary block">Kaydet</button></div>
    </form>`, { full: true });
  window.__unitRow = unitRow;
}
function saveFoodForm(form) {
  const fd = new FormData(form), id = form.dataset.id;
  const name = String(fd.get('name') || '').trim();
  if (!name) { toast('Besin adı gerekli', 'bad'); return; }
  const units = $$('.unit-row', form).map(r => ({ n: r.querySelector('[data-u="n"]').value.trim(), g: num(r.querySelector('[data-u="g"]').value) })).filter(u => u.n && u.g > 0);
  const rec = { name, brand: String(fd.get('brand') || '').trim(), cat: fd.get('cat'), kcal: num(fd.get('kcal')), p: num(fd.get('p')), c: num(fd.get('c')), f: num(fd.get('f')), fib: num(fd.get('fib')), units };
  let food;
  if (id) {
    food = S.foods.find(x => x.id === id);
    const changed = ['kcal', 'p', 'c', 'f'].some(k => Number(food[k]) !== rec[k]);
    Object.assign(food, rec); if (changed) food.src = 'Senin girdiğin değerler';
  }
  else { food = { id: 'u-' + uid(), ...rec }; S.foods.push(food); }
  save();
  if (form.dataset.from === 'add') { pickFood(food.id); toast('Besin kaydedildi'); return; }
  closeSheet(); render(); toast('Besin kaydedildi');
}

/* ---------- Su ---------- */
function bottleSVG(ml, target) {
  const top = 46, bot = 250, h = bot - top, lvl = clamp(ml / WATER_MAX, 0, 1), y = bot - h * lvl, ty = bot - h * clamp(target / WATER_MAX, 0, 1);
  const shape = 'M44 10h32v18c0 6 22 12 22 30v178a16 16 0 0 1-16 16H38a16 16 0 0 1-16-16V58c0-18 22-24 22-30z';
  const ticks = Array.from({ length: 11 }, (_, i) => { const yy = bot - h * i / 10; return `<line x1="100" x2="${i % 5 ? 106 : 110}" y1="${yy}" y2="${yy}" stroke="var(--dim)" stroke-width="1.5"/>${i % 2 === 0 ? `<text x="113" y="${yy + 4}" fill="var(--mute)" font-size="10" font-weight="700">${i}L</text>` : ''}`; }).join('');
  return `<svg viewBox="0 0 130 260" aria-label="Su şişesi">
    <defs><clipPath id="bc"><path d="${shape}"/></clipPath>
      <linearGradient id="wg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9adcff"/><stop offset="1" stop-color="#3a9fe0"/></linearGradient></defs>
    <path d="${shape}" fill="var(--s2)" stroke="var(--line)" stroke-width="2"/>
    <g clip-path="url(#bc)"><rect x="0" y="${y}" width="120" height="${260 - y}" fill="url(#wg)" style="transition:y .7s"/>
      ${lvl > 0 ? `<path d="M0 ${y} q15 -6 30 0 t30 0 t30 0 t30 0 v6 H0z" fill="#b9e8ff" opacity=".6"/>` : ''}</g>
    <line x1="22" x2="98" y1="${ty}" y2="${ty}" stroke="var(--lime)" stroke-width="2" stroke-dasharray="5 4"/>
    <text x="60" y="${ty - 6}" text-anchor="middle" fill="var(--lime)" font-size="10" font-weight="800">hedef</text>
    ${ticks}
    <rect x="40" y="2" width="40" height="10" rx="4" fill="var(--s3)"/></svg>`;
}
function renderWater(v) {
  const s = S.settings, w = waterTotal(UI.date), d = getDay(UI.date);
  const pct = s.water ? w / s.water : 0;
  const Q = [[200, 'Küçük bardak'], [250, 'Su bardağı'], [330, 'Kutu / pet'], [500, 'Şişe'], [750, 'Büyük şişe'], [1000, 'Matara']];
  v.innerHTML = `
  <section class="card water-hero">
    <div class="bottle">${bottleSVG(w, s.water)}</div>
    <div class="water-num"><b class="num">${fmt(w / 1000, 2)}<small> L</small></b>
      <p>Hedef ${fmt(s.water / 1000, 1)} L · %${fmt(pct * 100)}</p>
      <p>${w >= WATER_MAX ? '<span class="bad">Günlük 10 L sınırına ulaştın.</span>' : w >= s.water ? '<span class="lime">Hedef tamam, harika!</span>' : `Hedefe ${L(s.water - w)} kaldı`}</p>
      <div class="track" style="margin-top:12px"><div class="fill" style="width:${clamp(pct, 0, 1) * 100}%;background:var(--water)"></div></div>
      ${d.water.length ? `<button class="btn sm" data-act="water-undo" style="margin-top:14px">Son eklemeyi geri al</button>` : ''}
    </div>
  </section>
  <section class="card">
    <div class="card-head"><h2>Hızlı ekle</h2><span class="sub">en fazla 10 L / gün</span></div>
    <div class="qbtns">${Q.map(([ml, n]) => `<button class="qbtn" data-act="water-add" data-ml="${ml}" ${w >= WATER_MAX ? 'disabled' : ''}>${ICON.drop}${ml >= 1000 ? fmt(ml / 1000) + ' L' : ml + ' ml'}<small>${n}</small></button>`).join('')}</div>
    <form class="row" id="waterForm" style="margin-top:12px"><input class="inp" id="waterCustom" type="number" inputmode="numeric" min="1" max="10000" placeholder="Özel miktar (ml)"><button class="btn primary" style="flex:none">Ekle</button></form>
  </section>
  <section class="card">
    <div class="card-head"><h2>Son 7 gün</h2><span class="sub">kesikli çizgi: hedef</span></div>
    ${weekChart(last7(UI.date, waterTotal), { color: x => x >= s.water ? 'var(--water)' : 'rgba(111,200,255,.45)', goal: s.water, fmtV: x => fmt(x / 1000, 1), sel: UI.date })}
  </section>
  <section class="card">
    <div class="card-head"><h2>${dateLabel(UI.date)} kayıtları</h2><span class="sub">${d.water.length} kez</span></div>
    ${d.water.length ? `<ul class="list">${[...d.water].reverse().map(x => `<li><span class="mini-ico" style="color:var(--water)">${ICON.drop}</span>
      <div class="grow"><b class="num">${x.ml >= 1000 ? fmt(x.ml / 1000, 2) + ' L' : x.ml + ' ml'}</b><span>${hhmm(new Date(x.t))}</span></div>
      <button class="x-btn" data-act="water-del" data-id="${x.id}" aria-label="Sil">${ICON.x}</button></li>`).join('')}</ul>`
      : `<div class="empty">${ICON.drop}Henüz su eklenmedi.</div>`}
  </section>`;
}
function addWater(ml) {
  ml = Math.round(num(ml)); if (!(ml > 0)) return;
  const cur = waterTotal(UI.date);
  if (cur >= WATER_MAX) { toast('Günlük 10 L sınırına ulaştın', 'bad'); return; }
  let clipped = false;
  if (cur + ml > WATER_MAX) { ml = WATER_MAX - cur; clipped = true; }
  const d = ensureDay(UI.date), rec = { id: uid(), ml, t: stampFor(UI.date) };
  d.water.push(rec); commit();
  const w = waterTotal(UI.date);
  if (clipped) toast(`10 L sınırı: yalnızca ${ml} ml eklendi`, 'warn');
  else if (cur < S.settings.water && w >= S.settings.water) { toast('Günlük su hedefini tamamladın!'); beep(990, 0.15, 2); }
  else toast(`${ml} ml eklendi · toplam ${L(w)}`, '', { label: 'Geri al', fn: () => { const dd = ensureDay(UI.date); dd.water = dd.water.filter(x => x.id !== rec.id); commit(); } });
}
/* Geçmiş bir güne ekleme yapılırsa zaman damgası o günün öğlesine konur */
function stampFor(date) { if (date === today()) return Date.now(); const d = parseYmd(date); d.setHours(12, 0, 0, 0); return d.getTime(); }

/* ---------- Kardiyo ---------- */
function renderCardio(v) {
  const ct = cardioTotals(UI.date), d = getDay(UI.date);
  const wk = last7(UI.date, x => cardioTotals(x).min), wkK = last7(UI.date, x => cardioTotals(x).kcal);
  const lw = latestWeight();
  v.innerHTML = `
  <div class="big2 wide">
    <div class="bigstat accent"><span>${dateLabel(UI.date)} süre</span><b class="num">${fmt(ct.min)}<small> dk</small></b></div>
    <div class="bigstat"><span>Yakılan kalori</span><b class="num">${fmt(ct.kcal)}<small> kcal</small></b></div>
  </div>
  <section class="card">
    <div class="card-head"><h2>Kardiyo ekle</h2></div>
    <form class="form" id="cardioForm">
      <div class="chips wrap">${CARDIO.map(c => `<button type="button" class="chip ${UI.cType === c.k ? 'on' : ''}" data-act="c-type" data-k="${c.k}">${c.n}</button>`).join('')}</div>
      <div class="row">
        <label class="f">Süre (dk)<input class="inp big num" id="cMin" type="number" inputmode="numeric" min="1" placeholder="30"></label>
        <label class="f">Kalori (kcal)<input class="inp big num" id="cKcal" type="number" inputmode="numeric" min="0" placeholder="250"></label>
      </div>
      <button type="button" class="btn sm" data-act="c-est" style="justify-self:start">${ICON.flame}Kaloriyi tahmin et ${lw ? `(${fmt(lw.kg, 1)} kg)` : '(75 kg varsayılır)'}</button>
      <label class="f">Not<input class="inp" id="cNote" placeholder="isteğe bağlı: hız, eğim, nabız…"></label>
      <button class="btn primary block">${ICON.plus}Ekle</button>
    </form>
  </section>
  <section class="card">
    <div class="card-head"><h2>Son 7 gün</h2><span class="sub">${fmt(wk.reduce((a, x) => a + x.v, 0))} dk · ${fmt(wkK.reduce((a, x) => a + x.v, 0))} kcal</span></div>
    ${weekChart(wk, { color: 'var(--f)', fmtV: x => fmt(x), sel: UI.date })}
  </section>
  <section class="card">
    <div class="card-head"><h2>${dateLabel(UI.date)} kayıtları</h2></div>
    ${d.cardio.length ? `<ul class="list">${d.cardio.map(c => `<li><span class="type-ico">${ICON.pulse}</span>
      <div class="grow"><b>${esc(cardioName(c.type))}</b><span>${fmt(c.min)} dk · ${fmt(c.kcal)} kcal${c.note ? ' · ' + esc(c.note) : ''}</span></div>
      <button class="x-btn" data-act="cardio-del" data-id="${c.id}" aria-label="Sil">${ICON.x}</button></li>`).join('')}</ul>`
      : `<div class="empty">${ICON.pulse}Bu gün için kardiyo yok.</div>`}
  </section>`;
}

/* ---------- Esneme ---------- */
const stepSecs = m => m.sides ? m.sec * 2 : m.sec;
const routineSecs = () => STRETCHES.reduce((a, m) => a + stepSecs(m), 0);
function renderStretch(v) {
  const times = S.notif.stretch.times, isT = UI.date === today(), due = isT ? dueStretch() : null;
  const neck = STRETCHES.filter(m => m.area === 'Boyun').reduce((a, m) => a + stepSecs(m), 0);
  v.innerHTML = `
  <div class="page-title wide"><div><h1>Esneme</h1><p>Tüm vücut, boyun ağırlıklı · ${Math.round(routineSecs() / 60)} dk</p></div></div>
  <button class="start-cta wide" data-act="player"><span class="play">${ICON.play}</span><span><b>Rutini başlat</b><span>${STRETCHES.length} hareket · boyna ${Math.round(neck / 60)} dk ayrıldı</span></span></button>
  <section class="card">
    <div class="card-head"><h2>${dateLabel(UI.date)}</h2><span class="sub">dokunarak işaretle</span></div>
    <div class="slots">${times.map(tm => {
      const done = stretchDone(UI.date, tm);
      return `<button class="slot ${done ? 'done' : due === tm ? 'due' : ''}" data-act="slot-toggle" data-t="${tm}">
        <span class="s-top">${slotName(tm)}<span class="check">${done ? ICON.check : ''}</span></span>
        <b class="num">${tm}</b><span class="st">${done ? 'Tamamlandı' : due === tm ? 'Şimdi zamanı' : 'Bekliyor'}</span></button>`;
    }).join('')}</div>
    <div class="streak" style="margin-top:16px"><b class="num">${streak()}</b><span class="muted small">gün üst üste esneme serisi</span></div>
  </section>
  <section class="card">
    <div class="card-head"><h2>Hatırlatıcılar</h2><button class="btn sm" data-act="settings" data-sec="notif">${ICON.bell}Ayarla</button></div>
    ${notifStatusHTML()}
  </section>
  <section class="card wide">
    <div class="card-head"><h2>Rutin</h2><span class="sub">${fmt(routineSecs() / 60, 1)} dk</span></div>
    <ol class="moves">${STRETCHES.map(m => `<li class="move ${m.area === 'Boyun' ? 'neck' : ''}"><div><b>${esc(m.name)}</b><span class="tag ${m.area === 'Boyun' ? 'neck' : ''}">${esc(m.area)}</span><p>${esc(m.how)}</p></div>
      <span class="dur">${m.sides ? `${m.sec} sn ×2` : `${m.sec} sn`}</span></li>`).join('')}</ol>
    <p class="small muted" style="margin-top:12px">Ağrı değil hafif gerilme hissetmelisin. Boyun hareketlerini yavaş yap, başını arkaya sert devirme. Uyuşma, baş dönmesi ya da keskin ağrı olursa dur.</p>
  </section>`;
}
function notifStatusHTML() {
  const n = S.notif, list = [];
  if (n.stretch.on) list.push(`Esneme: ${n.stretch.times.join(' ve ')}`);
  if (n.meals.on) list.push(`Öğün kontrolü: ${[n.meals.kahvalti, n.meals.ogle, n.meals.aksam].filter(Boolean).join(', ')}`);
  if (n.water.on) list.push(`Su: ${waterSlots().join(', ')}`);
  if (n.weight.on) list.push(`Kilo girişi: ${n.weight.time}`);
  if (n.cardio.on) list.push(`Kardiyo kontrolü: ${n.cardio.time}`);
  if (n.meds && n.meds.on) list.push(`İlaç & vitamin: ${[...new Set(S.meds.map(m => m.time))].sort((a, b) => toMin(a) - toMin(b)).join(', ')}`);
  const perm = NATIVE ? (permState === 'granted' ? '' : `<div class="alert warn" style="margin-bottom:10px">${ICON.alert}<span>Bildirim izni yok.</span><button class="btn sm primary" data-act="perm">İzin ver</button></div>`)
    : (('Notification' in window) && Notification.permission !== 'granted' ? `<div class="alert warn" style="margin-bottom:10px">${ICON.alert}<span>Tarayıcıda bildirimler yalnızca uygulama açıkken çalışır.</span><button class="btn sm primary" data-act="perm">İzin ver</button></div>` : '');
  return `${perm}${list.length ? `<ul class="list">${list.map(x => `<li><span class="mini-ico lime">${ICON.bell}</span><div class="grow"><b>${esc(x)}</b></div></li>`).join('')}</ul>` : '<p class="muted">Tüm hatırlatıcılar kapalı.</p>'}
    <p class="small muted" style="margin-top:10px">Öğün, su, ilaç, kilo ve kardiyo bildirimleri yalnızca o gün kayıt girmediysen gelir.</p>`;
}

/* Oynatıcı */
const PL = { i: 0, left: 0, run: false, timer: null };
function openPlayer() {
  Object.assign(PL, { i: 0, left: stepSecs(STRETCHES[0]), run: false });
  openSheet(`${sheetHead('Esneme rutini')}<div class="player" id="player"></div>`, { full: true, onClose: () => { clearInterval(PL.timer); PL.run = false; } });
  drawPlayer();
}
function drawPlayer() {
  const box = $('#player'); if (!box) return;
  const m = STRETCHES[PL.i], tot = stepSecs(m), r = 92, C = 2 * Math.PI * r;
  const half = m.sides && PL.left <= m.sec;
  const nx = STRETCHES[PL.i + 1];
  box.innerHTML = `
    <div class="p-prog">${STRETCHES.map((_, i) => `<i class="${i < PL.i ? 'on' : i === PL.i ? 'cur' : ''}"></i>`).join('')}</div>
    <span class="tag p-area ${m.area === 'Boyun' ? 'neck' : ''}">${PL.i + 1}/${STRETCHES.length} · ${esc(m.area)}</span>
    <h3 class="p-name">${esc(m.name)}</h3>
    <div class="p-ring"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="${r}" fill="none" stroke="var(--s3)" stroke-width="10"/>
      <circle cx="100" cy="100" r="${r}" fill="none" stroke="var(--lime)" stroke-width="10" stroke-linecap="round" stroke-dasharray="${C}" stroke-dashoffset="${C * (1 - PL.left / tot)}" style="transition:stroke-dashoffset 1s linear"/></svg>
      <div class="t"><b class="num">${PL.left}</b><span>${m.sides ? (half ? '2. taraf' : '1. taraf') : 'saniye'}</span></div></div>
    <p class="p-how">${esc(m.how)}</p>
    <div class="p-ctrl">
      <button data-act="pl-prev" aria-label="Önceki">${ICON.prev}</button>
      <button class="main" data-act="pl-toggle" aria-label="${PL.run ? 'Duraklat' : 'Başlat'}">${PL.run ? ICON.pause : ICON.play}</button>
      <button data-act="pl-next" aria-label="Sonraki">${ICON.next}</button></div>
    <p class="p-next">${nx ? `Sıradaki: ${esc(nx.name)}` : 'Son hareket'}</p>
    <button class="btn ghost" data-act="pl-finish">Rutini bitmiş say</button>`;
}
function plTick() {
  if (!PL.run) return;
  const m = STRETCHES[PL.i];
  PL.left--;
  if (m.sides && PL.left === m.sec) beep(660, 0.15, 1);
  if (PL.left <= 3 && PL.left > 0) beep(520, 0.08, 1);
  if (PL.left <= 0) {
    if (PL.i >= STRETCHES.length - 1) { finishRoutine(); return; }
    PL.i++; PL.left = stepSecs(STRETCHES[PL.i]); beep(880, 0.2, 2);
  }
  drawPlayer();
}
function plToggle() {
  PL.run = !PL.run;
  clearInterval(PL.timer);
  if (PL.run) { beep(880, 0.12, 1); PL.timer = setInterval(plTick, 1000); }
  drawPlayer();
}
function plJump(dir) {
  PL.i = clamp(PL.i + dir, 0, STRETCHES.length - 1);
  PL.left = stepSecs(STRETCHES[PL.i]); drawPlayer();
}
function finishRoutine() {
  clearInterval(PL.timer); PL.run = false;
  const occ = nearestOccurrence(new Date());
  const d = ensureDay(occ.date);
  if (!d.stretch.some(s => s.time === occ.time)) d.stretch.push({ time: occ.time, t: Date.now() });
  save(); beep(990, 0.18, 3);
  const box = $('#player');
  if (box) box.innerHTML = `<div style="display:grid;gap:16px;justify-items:center;padding-top:40px">
    <span class="play" style="width:96px;height:96px;border-radius:50%;background:var(--lime);display:grid;place-items:center;color:#071006">${ICON.check.replace('<svg', '<svg style="width:48px;height:48px;fill:none;stroke:currentColor;stroke-width:3"')}</span>
    <h3 class="p-name">Harika, bitti!</h3><p class="muted">${slotName(occ.time)} esnemesi (${occ.time}) ${dateLabel(occ.date).toLowerCase()} için işaretlendi.<br>Seri: ${streak()} gün</p>
    <button class="btn primary" data-act="sheet-close">Kapat</button></div>`;
  render();
}

/* ---------- İlaç & vitamin ---------- */
const SLOTS = [
  { k: 'ac', n: 'Uyanınca · aç karnına' }, { k: 'kahvalti', n: 'Kahvaltı sonrası' }, { k: 'ogle', n: 'Öğle yemeğiyle' },
  { k: 'aksam', n: 'Akşam yemeği sonrası' }, { k: 'yatma', n: 'Yatmadan önce' }
];
const slotLabel = k => (SLOTS.find(s => s.k === k) || { n: k }).n;
/* Gece 05:00'e kadar alınanlar bir önceki güne sayılır (geç yatma) */
const medToday = () => new Date().getHours() < 5 ? addDays(today(), -1) : today();
const medDate = () => UI.followToday ? medToday() : UI.date;
const medAt = (date, time) => { const x = parseYmd(toMin(time) < 300 ? addDays(date, 1) : date); const [h, m] = time.split(':').map(Number); x.setHours(h, m, 0, 0); return x; };
const medTaken = (date, id) => !!(getDay(date).meds || {})[id];
const medGroups = () => SLOTS.map(s => ({ ...s, items: S.meds.filter(m => m.slot === s.k).sort((a, b) => toMin(a.time) - toMin(b.time)) })).filter(g => g.items.length);
function medsDue(date) {
  const now = new Date();
  return S.meds.filter(m => !medTaken(date, m.id) && medAt(date, m.time) <= now).sort((a, b) => toMin(a.time) - toMin(b.time));
}
function medNext(date) {
  const now = new Date();
  return S.meds.filter(m => !medTaken(date, m.id) && medAt(date, m.time) > now).sort((a, b) => medAt(date, a.time) - medAt(date, b.time))[0];
}
function renderMeds(v) {
  const date = medDate(), total = S.meds.length, done = S.meds.filter(m => medTaken(date, m.id)).length;
  const isNow = date === medToday(), due = isNow ? medsDue(date) : [], nx = isNow ? medNext(date) : null;
  v.innerHTML = `
  <div class="page-title wide"><div><h1>İlaç &amp; vitamin</h1><p>${dateLabel(date)}${date !== UI.date ? ' (gece 05:00’e kadar önceki gün sayılır)' : ''}</p></div>
    <button class="btn sm" data-act="meds-edit">Düzenle</button></div>
  <section class="card med-hero wide">
    <div class="ring sm">${ringSVG(total ? done / total : 0, 'var(--lime)', 18)}<div class="ring-center"><b class="num">${done}/${total}</b><span>alındı</span></div></div>
    <div class="med-hero-txt">
      ${done === total && total ? '<b class="lime">Bugünkü hepsi tamam</b><span>Harika gidiyorsun.</span>'
        : due.length ? `<b class="warn">${due.length} tanesi zamanı geçti</b><span>${due.map(m => `${m.time} ${esc(m.name)}`).join(' · ')}</span>`
        : nx ? `<b>Sıradaki: ${nx.time}</b><span>${esc(slotLabel(nx.slot))} · ${esc(nx.name)}</span>` : `<b>${total - done} kaldı</b><span>Aldıkça işaretle.</span>`}
    </div>
  </section>
  ${medGroups().map(g => {
    const allDone = g.items.every(m => medTaken(date, m.id));
    return `<section class="card meal">
      <div class="meal-head"><span class="slot-time num">${g.items[0].time}</span><h2>${esc(g.n)}</h2>
        ${allDone ? `<span class="lime small" style="font-weight:800">Tamam</span>` : `<button class="btn sm" data-act="med-slot" data-slot="${g.k}">Hepsini aldım</button>`}</div>
      <ul class="items">${g.items.map(m => { const t = (getDay(date).meds || {})[m.id]; return `<li class="item med ${t ? 'taken' : ''}" data-act="med-toggle" data-id="${esc(m.id)}">
        <span class="mcheck">${t ? ICON.check : ''}</span>
        <div class="item-main"><b>${esc(m.name)}<span class="tag ${m.kind === 'vitamin' ? 'neck' : ''}">${m.kind === 'vitamin' ? 'Vitamin' : 'İlaç'}</span></b>
          <span class="mnote">${t ? `${hhmm(new Date(t))} alındı · ` : `${m.time} · `}${esc(m.note || '')}</span></div></li>`; }).join('')}</ul>
    </section>`;
  }).join('') || `<section class="card wide"><div class="empty">${ICON.pill}Listen boş. Düzenle'den ekle.</div></section>`}
  <section class="card wide">
    <div class="card-head"><h2>Hassas mide için düzen</h2></div>
    <ul class="tips">
      <li><b>Aç karnına vitamin yok.</b> Çiğneme tableti dışında her şey yemekle ya da yemekten hemen sonra.</li>
      <li><b>D3K2 en yağlı öğünle.</b> Yağda çözünür; yağ içeren yemekle alınınca kandaki D3 belirgin şekilde daha yüksek çıkıyor. Öğle (pirinç-tavuk-zeytinyağı) ya da yumurta-tereyağlı kahvaltı uygun.</li>
      <li><b>C vitamini yemeğin ortasında.</b> Askorbik asit aç midede yakabilir. Yakmaya devam ederse tamponlu form (kalsiyum ya da sodyum askorbat) seç veya dozu ikiye böl. Günde 1000 mg’ı aşma.</li>
      <li><b>Magnezyum malat yemekle.</b> Aç karnına ishal ve kramp yapabiliyor. Akşam yemeği sonrası iyi bir yer.</li>
      <li><b>Çiğneme tabletiyle arayı aç.</b> Tablet antiasitse (ör. Rennie, Gaviscon) magnezyum ve C vitaminini ondan yaklaşık 2 saat uzak tut. Bu düzende en yakın aralık 2 saatin üzerinde.</li>
      <li><b>İlaç saatlerini değiştirmedim.</b> Çiğneme tableti ve bağırsak hapı, sana söylendiği gibi duruyor. Tabletin ne olduğunu eczacına teyit ettirmeni öneririm.</li>
    </ul>
    <p class="small muted" style="margin-top:12px">Saatler senin öğün saatlerine göre değişebilir: Düzenle’den her birinin saatini değiştir, bildirimler kendiliğinden güncellenir. Bu bilgiler genel öneridir; doktor/eczacı tavsiyesinin yerini tutmaz.</p>
  </section>`;
}
function toggleMed(id, date) {
  const d = ensureDay(date); d.meds = d.meds || {};
  if (d.meds[id]) delete d.meds[id]; else { d.meds[id] = date === medToday() ? Date.now() : stampFor(date); beep(990, 0.1, 1); }
  commit();
  if (S.meds.length && S.meds.every(m => medTaken(date, m.id))) toast('Bugünkü tüm ilaç ve vitaminler tamam');
}
function openMedsList() {
  openSheet(`${sheetHead('İlaç & vitamin listesi')}
    <div style="display:grid;gap:4px">${medGroups().map(g => `<p class="sec-label">${esc(g.n)}</p>${g.items.map(m => `<button class="food-row" data-act="med-edit" data-id="${esc(m.id)}">
      <span class="fi" style="background:var(--lime-soft);color:var(--lime)">${esc(m.time)}</span>
      <span class="fm"><b>${esc(m.name)}</b><span>${m.kind === 'vitamin' ? 'Vitamin' : 'İlaç'}</span></span></button>`).join('')}`).join('')}
    <button class="btn primary block" data-act="med-edit" style="margin-top:14px">${ICON.plus}Yeni ekle</button></div>`, { full: true });
}
function openMedEditor(id) {
  const m = id ? S.meds.find(x => x.id === id) : { name: '', kind: 'vitamin', slot: 'ogle', time: '16:30', note: '' };
  openSheet(`${sheetHead(id ? 'Düzenle' : 'Yeni ilaç / vitamin', 'meds-edit')}
    <form class="form" id="medForm" data-id="${esc(id || '')}">
      <label class="f">Ad<input class="inp" id="mdName" required value="${esc(m.name)}" placeholder="Örn. Omega-3"></label>
      <div class="row"><label class="f">Tür<select class="inp" id="mdKind"><option value="vitamin" ${m.kind === 'vitamin' ? 'selected' : ''}>Vitamin / takviye</option><option value="ilac" ${m.kind === 'ilac' ? 'selected' : ''}>İlaç</option></select></label>
        <label class="f">Saat<input class="inp" type="time" id="mdTime" value="${esc(m.time)}"></label></div>
      <label class="f">Ne zaman<select class="inp" id="mdSlot">${SLOTS.map(s => `<option value="${s.k}" ${m.slot === s.k ? 'selected' : ''}>${esc(s.n)}</option>`).join('')}</select></label>
      <label class="f">Not<input class="inp" id="mdNote" value="${esc(m.note || '')}" placeholder="Örn. yemekle, 1 tablet"></label>
      <div class="row">${id ? `<button type="button" class="btn danger" data-act="med-del" style="flex:0 0 auto">Sil</button>` : ''}<button class="btn primary block">Kaydet</button></div>
    </form>`, { full: true });
}
function saveMedForm(form) {
  const id = form.dataset.id, name = $('#mdName').value.trim();
  if (!name) { toast('Ad gerekli', 'bad'); return; }
  const rec = { name, kind: $('#mdKind').value, time: $('#mdTime').value || '12:00', slot: $('#mdSlot').value, note: $('#mdNote').value.trim() };
  if (id) Object.assign(S.meds.find(x => x.id === id), rec); else S.meds.push({ id: 'm-' + uid(), ...rec });
  save(); render(); openMedsList(); toast('Kaydedildi');
}

/* ---------- Kilo ---------- */
function renderWeight(v) {
  const ws = sortedWeights(), s = S.settings, lw = ws[ws.length - 1];
  const first = ws[0];
  const weekAgo = [...ws].reverse().find(w => w.date <= addDays(today(), -7));
  const goal = num(s.goalWeight);
  const good = delta => s.goalDir === 'keep' ? 'flat' : Math.abs(delta) < 0.05 ? 'flat' : (s.goalDir === 'lose' ? delta < 0 : delta > 0) ? 'good' : 'badd';
  const dTag = (x) => `<span class="delta ${good(x)}">${Math.abs(x) < 0.05 ? '•' : x > 0 ? '▲' : '▼'} ${fmt(Math.abs(x), 1)}</span>`;
  const rows = [...ws].reverse();
  v.innerHTML = `
  <div class="page-title wide"><div><h1>Kilo</h1><p>${ws.length ? `${ws.length} tartım · son: ${dShort(lw.date)}` : 'İlk tartımını ekle'}</p></div></div>
  <section class="card wide">
    <form class="w-entry" id="weightForm">
      <label class="f">Tarih<input class="inp" id="wDate" type="date" value="${today()}" max="${today()}"></label>
      <label class="f">Kilo (kg)<input class="inp num" id="wKg" type="number" inputmode="decimal" step="0.1" min="20" max="400" placeholder="${lw ? fmt(lw.kg, 1).replace(',', '.') : '80.0'}" style="font-size:20px;font-weight:800"></label>
      <button class="btn primary">Kaydet</button>
    </form>
  </section>
  ${ws.length ? `<div class="wstats wide">
    <div><span>Güncel</span><b class="num">${fmt(lw.kg, 1)} kg</b></div>
    <div><span>Başlangıçtan</span><b class="num">${lw.kg - first.kg > 0 ? '+' : ''}${fmt(lw.kg - first.kg, 1)} kg</b></div>
    <div><span>Son 7 gün</span><b class="num">${weekAgo ? `${lw.kg - weekAgo.kg > 0 ? '+' : ''}${fmt(lw.kg - weekAgo.kg, 1)} kg` : '–'}</b></div>
    <div><span>Hedefe</span><b class="num">${goal ? `${fmt(Math.abs(lw.kg - goal), 1)} kg` : '<span class="muted small">Ayarla</span>'}</b></div>
  </div>
  <section class="card wide">
    <div class="card-head" style="flex-wrap:wrap"><h2>Değişim grafiği</h2>
      <div class="chips">${[[30, '30G'], [90, '3A'], [365, '1Y'], [0, 'Tümü']].map(([d, n]) => `<button class="chip ${UI.wRange === d ? 'on' : ''}" data-act="w-range" data-d="${d}">${n}</button>`).join('')}</div></div>
    <div id="wChartBox"><svg class="chart" id="wChart"></svg></div>
  </section>
  <section class="card wide">
    <div class="card-head"><h2>Tartım tablosu</h2><span class="sub">${s.goalDir === 'lose' ? 'hedef: kilo vermek' : s.goalDir === 'gain' ? 'hedef: kilo almak' : 'hedef: korumak'}</span></div>
    <table class="tbl"><thead><tr><th>Tarih</th><th class="r">Kilo</th><th class="r">Değişim</th><th class="r">Toplam</th><th></th></tr></thead>
    <tbody>${rows.map((w, i) => { const prev = rows[i + 1]; return `<tr><td>${dShort(w.date)} <span class="muted small">${parseYmd(w.date).getFullYear() !== new Date().getFullYear() ? parseYmd(w.date).getFullYear() : ''}</span></td>
      <td class="r num"><b>${fmt(w.kg, 1)}</b></td><td class="r">${prev ? dTag(w.kg - prev.kg) : '<span class="muted small">ilk</span>'}</td>
      <td class="r">${dTag(w.kg - first.kg)}</td>
      <td><button class="x-btn" data-act="w-del" data-date="${w.date}" aria-label="Sil">${ICON.x}</button></td></tr>`; }).join('')}</tbody></table>
  </section>` : `<section class="card wide"><div class="empty">${ICON.scale}Tartımlarını ekledikçe burada grafik ve tablo oluşacak.</div></section>`}`;
  if (ws.length) { requestAnimationFrame(drawWeightChart); chartRO.disconnect(); const box = $('#wChartBox'); if (box) chartRO.observe(box); }
}
function drawWeightChart() {
  const svg = $('#wChart'); if (!svg) return;
  const W = svg.clientWidth || 600, H = svg.clientHeight || 230;
  let ws = sortedWeights();
  if (UI.wRange) { const from = addDays(today(), -UI.wRange); const f = ws.filter(w => w.date >= from); ws = f.length ? f : ws.slice(-1); }
  const goal = num(S.settings.goalWeight);
  const vals = ws.map(w => w.kg); if (goal) vals.push(goal);
  let lo = Math.min(...vals), hi = Math.max(...vals);
  if (hi - lo < 2) { const m = (hi + lo) / 2; lo = m - 1; hi = m + 1; }
  const padV = (hi - lo) * 0.15; lo -= padV; hi += padV;
  const L0 = 38, R0 = 16, T0 = 14, B0 = 26;
  const t0 = parseYmd(ws[0].date).getTime(), t1 = parseYmd(ws[ws.length - 1].date).getTime();
  const X = d => ws.length === 1 ? (L0 + (W - R0)) / 2 : L0 + (parseYmd(d).getTime() - t0) / (t1 - t0) * (W - L0 - R0);
  const Y = kg => T0 + (hi - kg) / (hi - lo) * (H - T0 - B0);
  const grid = Array.from({ length: 4 }, (_, i) => { const kg = lo + (hi - lo) * (i + 0.5) / 4; return `<line x1="${L0}" x2="${W - R0}" y1="${Y(kg)}" y2="${Y(kg)}"/><text x="${L0 - 6}" y="${Y(kg) + 4}" text-anchor="end">${fmt(kg, 1)}</text>`; }).join('');
  const pts = ws.map(w => [X(w.date), Y(w.kg)]);
  const line = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
  const area = ws.length > 1 ? `${line} L${pts[pts.length - 1][0]} ${H - B0} L${pts[0][0]} ${H - B0}Z` : '';
  const xl = ws.length > 1 ? [ws[0], ws[Math.floor((ws.length - 1) / 2)], ws[ws.length - 1]].filter((w, i, a) => a.indexOf(w) === i) : ws;
  const last = pts[pts.length - 1];
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.innerHTML = `<defs><linearGradient id="wa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b6f36a" stop-opacity=".35"/><stop offset="1" stop-color="#b6f36a" stop-opacity="0"/></linearGradient></defs>
    <g class="grid">${grid}</g>
    ${goal ? `<line x1="${L0}" x2="${W - R0}" y1="${Y(goal)}" y2="${Y(goal)}" stroke="var(--warn)" stroke-dasharray="6 5" stroke-width="1.5"/><text x="${W - R0}" y="${Y(goal) - 6}" text-anchor="end" style="fill:var(--warn)">hedef ${fmt(goal, 1)}</text>` : ''}
    ${area ? `<path d="${area}" fill="url(#wa)"/>` : ''}
    <path d="${line}" fill="none" stroke="var(--lime)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
    ${ws.length <= 60 ? pts.map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="3.5" fill="var(--bg)" stroke="var(--lime)" stroke-width="2"/>`).join('') : ''}
    <circle cx="${last[0]}" cy="${last[1]}" r="6" fill="var(--lime)"/>
    <text x="${clamp(last[0], L0 + 20, W - R0 - 20)}" y="${last[1] - 12}" text-anchor="middle" style="fill:var(--ink);font-weight:800;font-size:12px">${fmt(ws[ws.length - 1].kg, 1)}</text>
    ${xl.map((w, i) => `<text x="${X(w.date)}" y="${H - 6}" text-anchor="${xl.length > 1 && i === 0 ? 'start' : xl.length > 1 && i === xl.length - 1 ? 'end' : 'middle'}">${dShort(w.date)}</text>`).join('')}`;
}
const chartRO = new ResizeObserver(() => { if (UI.view === 'kilo') drawWeightChart(); });

/* ---------- Ayarlar ---------- */
function openSettings(sec) {
  const s = S.settings, n = S.notif;
  const tIn = (id, val) => `<input class="inp" type="time" id="${id}" value="${esc(val)}">`;
  const sw = (id, label, on) => `<label class="switch">${label}<input type="checkbox" id="${id}" ${on ? 'checked' : ''}></label>`;
  const signInfo = NATIVE ? signingInfo() : null;
  const sh = openSheet(`${sheetHead('Ayarlar')}
  <form class="form" id="setForm">
    <p class="sec-label">Günlük hedef ve limitler</p>
    <div class="grid2">
      <label class="f">Kalori (kcal)<input class="inp" type="number" inputmode="numeric" id="sKcal" value="${s.kcal}"></label>
      <label class="f">Protein (g)<input class="inp" type="number" inputmode="numeric" id="sP" value="${s.protein}"></label>
      <label class="f">Karbonhidrat (g)<input class="inp" type="number" inputmode="numeric" id="sC" value="${s.carb}"></label>
      <label class="f">Yağ (g)<input class="inp" type="number" inputmode="numeric" id="sF" value="${s.fat}"></label>
      <label class="f">Lif (g)<input class="inp" type="number" inputmode="numeric" id="sFib" value="${s.fiber}"></label>
      <label class="f">Su hedefi (L)<input class="inp" type="number" inputmode="decimal" step="0.25" min="0.5" max="10" id="sW" value="${s.water / 1000}"></label>
    </div>
    <div class="card" style="padding:4px 16px;background:var(--s2)">
      <p class="small muted" style="padding-top:10px">Aşınca uyar</p>
      ${sw('wKcal', 'Kalori', s.warn.kcal)}${sw('wCarb', 'Karbonhidrat', s.warn.carb)}${sw('wFat', 'Yağ', s.warn.fat)}${sw('wP', 'Protein', s.warn.protein)}
    </div>
    <p class="sec-label">Kilo hedefi</p>
    <div class="grid2">
      <label class="f">Hedef kilo (kg)<input class="inp" type="number" inputmode="decimal" step="0.1" id="sGoal" value="${esc(s.goalWeight)}" placeholder="örn. 78"></label>
      <label class="f">Amaç<select class="inp" id="sDir"><option value="lose" ${s.goalDir === 'lose' ? 'selected' : ''}>Kilo vermek</option><option value="gain" ${s.goalDir === 'gain' ? 'selected' : ''}>Kilo almak</option><option value="keep" ${s.goalDir === 'keep' ? 'selected' : ''}>Korumak</option></select></label>
    </div>

    <p class="sec-label" id="notifSec">Bildirimler ${NATIVE ? '' : '<span class="small muted">(tarayıcıda yalnızca uygulama açıkken)</span>'}</p>
    <div class="card" style="padding:6px 16px 14px;background:var(--s2);display:grid;gap:8px">
      ${sw('nStretch', 'Esneme hatırlatıcısı', n.stretch.on)}
      <div class="grid2">${n.stretch.times.map((t, i) => `<label class="f">${i === 0 ? '1. saat' : '2. saat'}${tIn('nSt' + i, t)}</label>`).join('')}</div>
      ${sw('nMeals', 'Öğün girilmediyse hatırlat', n.meals.on)}
      <div class="grid3"><label class="f">Kahvaltı${tIn('nMk', n.meals.kahvalti)}</label><label class="f">Öğle${tIn('nMo', n.meals.ogle)}</label><label class="f">Akşam${tIn('nMa', n.meals.aksam)}</label></div>
      ${sw('nWater', 'Su hedefin gerideyse hatırlat', n.water.on)}
      <div class="grid3"><label class="f">Başlangıç${tIn('nWs', n.water.start)}</label><label class="f">Bitiş${tIn('nWe', n.water.end)}</label>
        <label class="f">Aralık<select class="inp" id="nWi">${[1, 1.5, 2, 3, 4].map(h => `<option value="${h}" ${n.water.every === h ? 'selected' : ''}>${fmt(h, 1)} saat</option>`).join('')}</select></label></div>
      ${sw('nWeight', 'Kilo girilmediyse hatırlat', n.weight.on)}
      <label class="f">Kilo saati${tIn('nWt', n.weight.time)}</label>
      ${sw('nMeds', 'İlaç & vitamin hatırlatıcısı (saatler İlaç sayfasında)', n.meds && n.meds.on)}
      ${sw('nCardio', 'Kardiyo girilmediyse hatırlat', n.cardio.on)}
      <label class="f">Kardiyo saati${tIn('nCt', n.cardio.time)}</label>
      <div class="row" style="flex-wrap:wrap"><button type="button" class="btn sm" data-act="perm">${ICON.bell}İzin ver</button><button type="button" class="btn sm" data-act="notif-test">Test bildirimi</button>
        ${NATIVE ? '' : '<button type="button" class="btn sm" data-act="ics">Takvime ekle (.ics)</button>'}</div>
    </div>
    ${sw('sSound', 'Ses ve titreşim', s.sound)}

    ${signInfo ? `<p class="sec-label">Uygulama imzası (ücretsiz Apple ID)</p>
    <div class="card" style="background:var(--s2);display:grid;gap:10px"><p class="small">${signInfo}</p>
      <button type="button" class="btn sm" data-act="signed-now" style="justify-self:start">Bugün Xcode'dan yeniden yükledim</button></div>` : ''}

    <p class="sec-label">Veri</p>
    <div class="row" style="flex-wrap:wrap">
      <button type="button" class="btn sm" data-act="export">Yedekle (JSON)</button>
      <label class="btn sm" style="cursor:pointer">Yedeği geri yükle<input type="file" id="importFile" accept="application/json,.json" hidden></label>
      <button type="button" class="btn sm danger" data-act="wipe">Tüm veriyi sil</button>
    </div>
    <p class="small muted">Veriler yalnızca bu cihazda saklanır. Besin değerleri yaklaşıktır; ambalaj etiketine göre düzenleyebilirsin.</p>
    <button class="btn primary block" style="position:sticky;bottom:0">Kaydet</button>
  </form>`, { full: true });
  if (sec === 'notif') setTimeout(() => sh.querySelector('#notifSec')?.scrollIntoView({ block: 'start' }), 80);
}
function saveSettings() {
  const g = id => $('#' + id), s = S.settings, n = S.notif;
  s.kcal = Math.max(0, Math.round(num(g('sKcal').value))); s.protein = num(g('sP').value); s.carb = num(g('sC').value);
  s.fat = num(g('sF').value); s.fiber = num(g('sFib').value); s.water = Math.round(clamp(num(g('sW').value) || 4, 0.5, 10) * 1000);
  s.warn = { kcal: g('wKcal').checked, carb: g('wCarb').checked, fat: g('wFat').checked, protein: g('wP').checked };
  s.goalWeight = g('sGoal').value; s.goalDir = g('sDir').value; s.sound = g('sSound').checked;
  n.stretch.on = g('nStretch').checked; n.stretch.times = n.stretch.times.map((t, i) => g('nSt' + i).value || t);
  n.meals = { on: g('nMeals').checked, kahvalti: g('nMk').value, ogle: g('nMo').value, aksam: g('nMa').value };
  n.water = { on: g('nWater').checked, start: g('nWs').value || '11:00', end: g('nWe').value || '23:00', every: num(g('nWi').value) || 3 };
  n.weight = { on: g('nWeight').checked, time: g('nWt').value || '10:00' };
  n.cardio = { on: g('nCardio').checked, time: g('nCt').value || '20:00' };
  n.meds = { on: g('nMeds').checked };
  closeSheet(); commit(); toast('Ayarlar kaydedildi');
  if (NATIVE && permState !== 'granted' && (n.stretch.on || n.meals.on || n.water.on || n.meds.on)) requestPerm();
}

/* ================= Bildirim planlayıcı ================= */
let permState = 'unknown';
function waterSlots() {
  const w = S.notif.water, a = toMin(w.start), b = toMin(w.end) < a ? toMin(w.end) + 1440 : toMin(w.end), step = Math.max(30, (w.every || 3) * 60);
  const out = []; for (let m = a; m <= b && out.length < 16; m += step) { const mm = m % 1440; out.push(`${pad(Math.floor(mm / 60))}:${pad(mm % 60)}`); }
  return out;
}
/* Bir günün hatırlatmalarını, o günün kayıtlarına bakarak hesaplar (kayıt girildiyse bildirim düşmez). */
function planDay(date) {
  const n = S.notif, d = getDay(date), out = [];
  const at = tm => { const x = parseYmd(date); const [h, m] = tm.split(':').map(Number); x.setHours(h, m, 0, 0); return x; };
  if (n.stretch.on) n.stretch.times.forEach((tm, i) => {
    if (!stretchDone(date, tm)) out.push({ code: 10 + i, at: at(tm), title: `${slotName(tm)} esnemesi`, body: `Boyun ağırlıklı ${Math.round(routineSecs() / 60)} dakikalık rutin seni bekliyor. Omuzlarını gevşet, başlayalım.`, route: 'esneme' });
  });
  if (n.meals.on) ['kahvalti', 'ogle', 'aksam'].forEach((k, i) => {
    const tm = n.meals[k]; if (!tm || d.food.some(e => e.meal === k)) return;
    const kc = d.food.reduce((a, e) => a + e.kcal, 0);
    out.push({ code: 20 + i, at: at(tm), title: `${mealName(k)} logladın mı?`, body: kc ? `Bugün ${fmt(kc)} kcal girdin ama ${mealName(k).toLowerCase()} öğünü boş. Ne yediysen hemen ekle.` : `Bugün henüz yemek girmedin. ${mealName(k)} öğününü eklemeyi unutma.`, route: 'yemek' });
  });
  if (n.water.on) {
    const slots = waterSlots(), have = waterTotal(date), target = S.settings.water;
    slots.forEach((tm, i) => {
      const expected = target * (i + 1) / slots.length;
      if (have >= expected * 0.85 || have >= target) return;
      out.push({ code: 30 + i, at: at(tm), title: 'Su içme vakti', body: have ? `Şu ana kadar ${L(have)} içtin; bu saatte hedefin ~${L(expected)}. Bir bardak iç ve logla.` : `Bugün henüz su loglamadın. Hedefin ${L(target)}; bir bardakla başla.`, route: 'su' });
    });
  }
  if (n.meds && n.meds.on) SLOTS.forEach((sl, i) => {
    const open = S.meds.filter(m => m.slot === sl.k && !medTaken(date, m.id));
    if (!open.length) return;
    const first = open.reduce((a, m) => toMin(m.time) < toMin(a.time) ? m : a);
    out.push({ code: 60 + i, at: medAt(date, first.time), title: `${sl.n}: ${open.map(m => m.name).join(', ')}`, body: `${open.map(m => m.note ? `${m.name}: ${m.note}` : m.name).join(' ')} Aldıysan uygulamadan işaretle.`, route: 'ilac' });
  });
  if (n.weight.on && !S.weights.some(w => w.date === date)) out.push({ code: 50, at: at(n.weight.time), title: 'Tartılma zamanı', body: 'Bugünkü kilonu girmedin. Aç karnına tartılıp ekle.', route: 'kilo' });
  if (n.cardio.on && !d.cardio.length) out.push({ code: 51, at: at(n.cardio.time), title: 'Kardiyo yaptın mı?', body: 'Bugün kardiyo kaydı yok. Yaptıysan dakika ve kaloriyi gir.', route: 'kardiyo' });
  const base = Number(date.replace(/-/g, '').slice(2)) * 100;
  return out.map(x => ({ ...x, id: base + x.code }));
}
let reschedTimer = null, reschedBusy = Promise.resolve();
function queueReschedule() { clearTimeout(reschedTimer); reschedTimer = setTimeout(() => { reschedBusy = reschedBusy.then(rescheduleNative).catch(e => console.warn(e)); }, 1200); }
async function rescheduleNative() {
  if (!LN || permState !== 'granted') return;
  const now = Date.now() + 15000;
  let list = [];
  for (let i = 0; i < 5; i++) list.push(...planDay(addDays(today(), i)));
  list = list.filter(x => x.at.getTime() > now).sort((a, b) => a.at - b.at);
  // iOS en fazla 64 bekleyen bildirim tutar: en yakın 58'i planla
  const dropped = list[58];
  list = list.slice(0, 58);
  // Uygulama uzun süre açılmazsa hatırlatıcılar biter: o noktada bir "aç" bildirimi
  let keep = parseYmd(addDays(today(), 5)); keep.setHours(13, 0, 0, 0);
  if (dropped) keep = dropped.at;
  list.push({ id: 900001, at: keep, title: 'FitTakip seni özledi', body: 'Hatırlatıcıların devam etmesi için uygulamayı bir kez aç.', route: 'ozet' });
  const sw = signingWarnAt();
  if (sw && sw.getTime() > now) list.push({ id: 900002, at: sw, title: 'Uygulama imzası yarın doluyor', body: "Mac'te Terminal'de 'npm run ios' çalıştır ve Xcode'da Çalıştır'a bas. Verilerin silinmez.", route: 'ozet' });
  try {
    const pend = await LN.getPending();
    if (pend && pend.notifications && pend.notifications.length) await LN.cancel({ notifications: pend.notifications.map(p => ({ id: p.id })) });
    await LN.schedule({ notifications: list.map(x => ({ id: x.id, title: x.title, body: x.body, schedule: { at: x.at, allowWhileIdle: true }, extra: { route: x.route } })) });
  } catch (e) { console.warn('Bildirim planlanamadı', e); }
}
async function requestPerm() {
  if (LN) {
    try { const r = await LN.requestPermissions(); permState = r.display; } catch (e) { permState = 'denied'; }
    S.askedPerm = true; save();
    if (permState === 'granted') { toast('Bildirimler açık'); queueReschedule(); }
    else toast('Bildirim izni verilmedi. iPhone Ayarlar > FitTakip > Bildirimler bölümünden açabilirsin.', 'warn');
    render(); return;
  }
  if (!('Notification' in window)) { toast('Bu tarayıcı bildirim desteklemiyor', 'bad'); return; }
  const r = await Notification.requestPermission(); permState = r;
  toast(r === 'granted' ? 'Bildirimler açık (uygulama açıkken)' : 'Bildirim izni verilmedi', r === 'granted' ? '' : 'warn'); render();
}
async function testNotif() {
  if (LN) {
    if (permState !== 'granted') { await requestPerm(); if (permState !== 'granted') return; }
    await LN.schedule({ notifications: [{ id: 900100, title: 'FitTakip test', body: 'Bildirimler çalışıyor. Boynunu bir esnet!', schedule: { at: new Date(Date.now() + 5000) }, extra: { route: 'esneme' } }] });
    toast('5 saniye içinde test bildirimi gelecek. Uygulamayı arka plana alabilirsin.');
    return;
  }
  showWebNotif({ title: 'FitTakip test', body: 'Bildirimler çalışıyor.', route: 'esneme' });
}
function showWebNotif(x) {
  toast(`${x.title}: ${x.body}`, 'warn', { label: 'Aç', fn: () => { location.hash = x.route; } });
  beep(880, 0.2, 2);
  try { if ('Notification' in window && Notification.permission === 'granted') { const nn = new Notification(x.title, { body: x.body, icon: 'icons/icon-192.png', tag: String(x.id || x.title) }); nn.onclick = () => { window.focus(); location.hash = x.route; }; } } catch (e) { /* yok */ }
}
/* Web (uygulama açıkken) hatırlatıcı döngüsü; yerel uygulamada iOS kendisi bildirir */
function webReminderLoop() {
  if (NATIVE) return;
  const now = Date.now(), t = today();
  for (const x of planDay(t)) {
    const dt = now - x.at.getTime();
    if (dt >= 0 && dt < 180000 && !S.fired[x.id]) { S.fired[x.id] = 1; save(); showWebNotif(x); }
  }
  const keys = Object.keys(S.fired); if (keys.length > 200) { keys.slice(0, keys.length - 100).forEach(k => delete S.fired[k]); }
}
/* Ücretsiz Apple ID imzası 7 gün geçerli: yeniden yükleme hatırlatıcısı */
function signingWarnAt() { if (!S.signedAt) return null; const d = new Date(S.signedAt); d.setDate(d.getDate() + 6); d.setHours(20, 0, 0, 0); return d; }
function signingInfo() {
  if (!S.signedAt) return 'Bilinmiyor';
  const exp = S.signedAt + 7 * 864e5, left = Math.ceil((exp - Date.now()) / 864e5);
  const dd = new Date(S.signedAt);
  return `Son yükleme: ${dd.getDate()} ${MONTHS[dd.getMonth()]} ${hhmm(dd)}. Ücretsiz Apple ID ile imza yaklaşık 7 gün geçerli: ${left > 0 ? `<b class="lime">${left} gün kaldı</b>` : '<b class="bad">süresi dolmuş olabilir</b>'}. Bitmeden bir gün önce bildirim gelir.`;
}
function makeICS() {
  const n = S.notif, ev = [];
  const start = today().replace(/-/g, '');
  const add = (tm, title, desc, i) => ev.push(`BEGIN:VEVENT\r\nUID:fittakip-${i}-${tm.replace(':', '')}@fittakip\r\nDTSTAMP:${start}T000000Z\r\nDTSTART:${start}T${tm.replace(':', '')}00\r\nDURATION:PT15M\r\nRRULE:FREQ=DAILY\r\nSUMMARY:${title}\r\nDESCRIPTION:${desc}\r\nBEGIN:VALARM\r\nACTION:DISPLAY\r\nDESCRIPTION:${title}\r\nTRIGGER:PT0M\r\nEND:VALARM\r\nEND:VEVENT`);
  n.stretch.times.forEach((t, i) => add(t, 'Esneme zamanı (FitTakip)', 'Boyun ağırlıklı esneme rutini', 'st' + i));
  if (n.meals.on) ['kahvalti', 'ogle', 'aksam'].forEach((k, i) => n.meals[k] && add(n.meals[k], `${mealName(k)} logla (FitTakip)`, 'Öğününü uygulamaya gir', 'm' + i));
  return `BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//FitTakip//TR\r\nCALSCALE:GREGORIAN\r\n${ev.join('\r\n')}\r\nEND:VCALENDAR\r\n`;
}
function download(name, text, type) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], { type })); a.download = name;
  document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}

/* ================= Olaylar ================= */
const ACT = {
  'day-prev': () => { UI.date = addDays(UI.date, -1); UI.followToday = false; render(); },
  'day-next': () => { if (UI.date < today()) { UI.date = addDays(UI.date, 1); UI.followToday = UI.date === today(); render(); } },
  'day-today': () => { UI.date = today(); UI.followToday = true; render(); },
  'settings': b => openSettings(b.dataset.sec),
  'sheet-close': () => closeSheet(),
  'food-tab': b => { UI.foodTab = b.dataset.t; render(); },
  'add-food': b => openAddFood(b.dataset.meal),
  'af-meal': b => { AF.meal = b.dataset.meal; $$('[data-act="af-meal"]').forEach(x => x.classList.toggle('on', x === b)); },
  'af-meal2': b => { AF.meal = b.dataset.meal; $$('[data-act="af-meal2"]').forEach(x => x.classList.toggle('on', x === b)); const s = $('[data-act="af-save"]'); if (s && !AF.editId) s.textContent = `${mealName(AF.meal)} öğününe ekle`; },
  'af-cat': b => { AF.cat = b.dataset.c; $$('[data-act="af-cat"]').forEach(x => x.classList.toggle('on', x === b)); drawAddResults(); },
  'af-pick': b => pickFood(b.dataset.id),
  'af-back': () => drawAddList(),
  'af-q': b => { AF.qty = num(b.dataset.q); $('#afQty').value = AF.qty; updateAddPreview(); },
  'af-save': () => saveEntry(),
  'edit-entry': b => { const e = getDay(UI.date).food.find(x => x.id === b.dataset.id); if (e) pickFood(e.fid, e); },
  'entry-del': async () => {
    const id = AF.editId; const d = ensureDay(UI.date); const e = d.food.find(x => x.id === id);
    closeSheet(); d.food = d.food.filter(x => x.id !== id); commit();
    toast(`${e ? e.name : 'Kayıt'} silindi`, '', { label: 'Geri al', fn: () => { ensureDay(UI.date).food.push(e); commit(); } });
  },
  'copy-meal': b => {
    const k = b.dataset.meal, prev = getDay(addDays(UI.date, -1)).food.filter(e => e.meal === k);
    const d = ensureDay(UI.date); const before = totals(UI.date);
    prev.forEach(e => d.food.push({ ...e, id: uid(), t: stampFor(UI.date) }));
    commit(); const ex = exceedCheck(before, totals(UI.date));
    toast(ex.length ? ex.join(' · ') : `${prev.length} kayıt dünden kopyalandı`, ex.length ? 'bad' : '');
  },
  'db-cat': b => { UI.foodCat = b.dataset.c; render(); },
  'food-new': b => openFoodEditor(null, b.dataset.from),
  'food-edit': b => openFoodEditor(b.dataset.id),
  'food-del': async () => {
    const id = $('#foodForm').dataset.id; const f = S.foods.find(x => x.id === id);
    if (!(await ask('Besin silinsin mi?', `${f.name} veritabanından kaldırılacak. Geçmiş kayıtların etkilenmez.`, 'Sil', true))) return;
    S.foods = S.foods.filter(x => x.id !== id); closeSheet(); commit(); toast('Besin silindi');
  },
  'unit-add': () => { const box = $('#unitRows'); box.insertAdjacentHTML('beforeend', window.__unitRow({ n: '', g: '' }, box.children.length)); box.lastElementChild.querySelector('input').focus(); },
  'unit-del': b => b.closest('.unit-row').remove(),
  'calc-kcal': () => { const f = $('#foodForm'); const k = num(f.p.value) * 4 + num(f.c.value) * 4 + num(f.f.value) * 9; f.kcal.value = Math.round(k); toast(`Hesaplanan: ${Math.round(k)} kcal / 100 g`); },
  'water-add': b => addWater(b.dataset.ml),
  'water-undo': () => { const d = ensureDay(UI.date); const x = d.water.pop(); commit(); if (x) toast(`${x.ml} ml geri alındı`); },
  'water-del': b => { const d = ensureDay(UI.date); d.water = d.water.filter(x => x.id !== b.dataset.id); commit(); },
  'c-type': b => { UI.cType = b.dataset.k; $$('[data-act="c-type"]').forEach(x => x.classList.toggle('on', x === b)); },
  'c-est': () => {
    const min = num($('#cMin').value); if (!min) { toast('Önce süreyi gir', 'warn'); $('#cMin').focus(); return; }
    const kg = latestWeight()?.kg || 75, met = (CARDIO.find(c => c.k === UI.cType) || { met: 5 }).met;
    $('#cKcal').value = Math.round(met * 3.5 * kg / 200 * min);
  },
  'cardio-del': b => { const d = ensureDay(UI.date); d.cardio = d.cardio.filter(x => x.id !== b.dataset.id); commit(); },
  'player': () => openPlayer(),
  'pl-toggle': () => plToggle(),
  'pl-prev': () => plJump(-1),
  'pl-next': () => plJump(1),
  'pl-finish': () => finishRoutine(),
  'slot-toggle': b => {
    const d = ensureDay(UI.date), tm = b.dataset.t;
    if (stretchDone(UI.date, tm)) d.stretch = d.stretch.filter(x => x.time !== tm);
    else { d.stretch.push({ time: tm, t: stampFor(UI.date) }); beep(990, 0.12, 1); }
    commit();
  },
  'w-range': b => { UI.wRange = Number(b.dataset.d); render(); },
  'w-del': async b => {
    const date = b.dataset.date; const w = S.weights.find(x => x.date === date);
    S.weights = S.weights.filter(x => x.date !== date); commit();
    toast(`${dShort(date)} tartımı silindi`, '', { label: 'Geri al', fn: () => { S.weights.push(w); commit(); } });
  },
  'med-toggle': b => toggleMed(b.dataset.id, medDate()),
  'med-slot': b => { const date = medDate(), d = ensureDay(date); d.meds = d.meds || {}; S.meds.filter(m => m.slot === b.dataset.slot && !d.meds[m.id]).forEach(m => { d.meds[m.id] = date === medToday() ? Date.now() : stampFor(date); }); beep(990, 0.1, 1); commit(); if (S.meds.every(m => medTaken(date, m.id))) toast('Bugünkü tüm ilaç ve vitaminler tamam'); },
  'meds-edit': () => openMedsList(),
  'med-edit': b => openMedEditor(b.dataset.id),
  'med-del': async () => {
    const id = $('#medForm').dataset.id, m = S.meds.find(x => x.id === id);
    if (!(await ask('Silinsin mi?', `${m.name} (${m.time}) listeden kaldırılacak.`, 'Sil', true))) return;
    S.meds = S.meds.filter(x => x.id !== id); save(); render(); openMedsList();
  },
  'perm': () => requestPerm(),
  'notif-test': () => testNotif(),
  'ics': () => { download('fittakip-hatirlatici.ics', makeICS(), 'text/calendar'); toast('Takvim dosyası indirildi; açıp takvimine ekle.'); },
  'signed-now': () => { S.signedAt = Date.now(); save(); toast('İmza tarihi güncellendi'); openSettings(); },
  'export': async () => {
    const json = JSON.stringify(S, null, 1), name = `FitTakip-yedek-${today()}.json`;
    if (FS) {
      try { await FS.writeFile({ path: name, directory: 'DOCUMENTS', data: json, encoding: 'utf8' }); toast(`Kaydedildi: Dosyalar > iPhone'umda > FitTakip > ${name}`); }
      catch (e) { toast('Yedek kaydedilemedi', 'bad'); }
      return;
    }
    download(name, json, 'application/json'); toast('Yedek indirildi');
  },
  'wipe': async () => {
    if (!(await ask('Tüm veri silinsin mi?', 'Yemek, su, kardiyo, esneme ve kilo kayıtların ile ayarların silinir. Önce yedek almanı öneririm.', 'Hepsini sil', true))) return;
    S = DEFAULTS(); seedFoods(); save(true); closeSheet(); render(); toast('Veriler silindi');
  }
};

document.addEventListener('click', e => {
  const b = e.target.closest('[data-act]');
  if (!b || b.disabled) return;
  const f = ACT[b.dataset.act]; if (!f) return;
  if (b.tagName === 'A') e.preventDefault();
  f(b, e);
});
document.addEventListener('input', e => {
  const k = e.target.dataset.in; if (!k) return;
  if (k === 'afq') { AF.q = e.target.value; drawAddResults(); }
  else if (k === 'dbq') { UI.foodQ = e.target.value; $('#dbList').innerHTML = foodListHTML(filterFoods(UI.foodQ, UI.foodCat), 'food-edit'); }
  else if (k === 'afqty') { AF.qty = num(e.target.value); updateAddPreview(); }
});
document.addEventListener('change', e => {
  if (e.target.dataset.in === 'afunit') {
    const prevG = portion().g; AF.unit = Number(e.target.value);
    AF.qty = AF.unit < 0 ? Math.round(prevG) : 1; $('#afQty').value = AF.qty; updateAddPreview();
  }
  if (e.target.id === 'importFile' && e.target.files[0]) {
    const r = new FileReader();
    r.onload = async () => {
      try {
        const data = JSON.parse(r.result);
        if (!data || typeof data !== 'object' || !('days' in data || 'foods' in data)) throw new Error('format');
        if (!(await ask('Yedek geri yüklensin mi?', 'Mevcut verilerin yedekteki verilerle değiştirilecek.', 'Geri yükle'))) return;
        S = merge(DEFAULTS(), data); seedFoods(); save(true); closeSheet(); render(); toast('Yedek geri yüklendi');
      } catch (err) { toast('Dosya okunamadı: geçerli bir FitTakip yedeği değil', 'bad'); }
    };
    r.readAsText(e.target.files[0]);
  }
});
document.addEventListener('submit', e => {
  e.preventDefault();
  const id = e.target.id;
  if (id === 'foodForm') saveFoodForm(e.target);
  else if (id === 'setForm') saveSettings();
  else if (id === 'medForm') saveMedForm(e.target);
  else if (id === 'waterForm') { const v = $('#waterCustom').value; if (num(v) > 0) addWater(v); }
  else if (id === 'cardioForm') {
    const min = num($('#cMin').value), kcal = num($('#cKcal').value);
    if (!(min > 0)) { toast('Süreyi dakika olarak gir', 'warn'); $('#cMin').focus(); return; }
    ensureDay(UI.date).cardio.push({ id: uid(), type: UI.cType, min, kcal: Math.round(kcal), note: $('#cNote').value.trim(), t: stampFor(UI.date) });
    commit(); toast(`${cardioName(UI.cType)} eklendi · ${fmt(min)} dk, ${fmt(kcal)} kcal`);
  } else if (id === 'weightForm') {
    const date = $('#wDate').value || today(), kg = num($('#wKg').value);
    if (!(kg >= 20 && kg <= 400)) { toast('Geçerli bir kilo gir (örn. 82.4)', 'warn'); return; }
    const ex = S.weights.find(w => w.date === date);
    if (ex) ex.kg = kg; else S.weights.push({ date, kg, t: Date.now() });
    commit(); toast(ex ? `${dShort(date)} tartımı güncellendi` : `${fmt(kg, 1)} kg kaydedildi`);
  }
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') { if (!$('#dialog').hidden) return; if (!$('#sheet').hidden) closeSheet(); }
});

/* ================= Yönlendirme ================= */
function route() {
  const h = location.hash.replace('#', '');
  UI.view = TABS.includes(h) ? h : 'ozet';
  if (!$('#sheet').hidden) closeSheet();
  render();
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', route);

function onWake() {
  if (UI.followToday && UI.date !== today()) UI.date = today();
  render(); queueReschedule();
}
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible') onWake();
  else if (FS) save(true);
});
setInterval(() => {
  if (UI.followToday && UI.date !== today()) { UI.date = today(); render(); }
  webReminderLoop();
}, 30000);

/* ================= Açılış ================= */
async function boot() {
  await loadState();
  if (NATIVE) {
    // Yeni bir derleme yüklendiyse imza tarihini güncelle (ücretsiz Apple ID: 7 gün)
    if (window.FT_BUILD && S.lastBuild !== window.FT_BUILD) { S.lastBuild = window.FT_BUILD; S.signedAt = Date.now(); }
    if (LN) {
      try { const p = await LN.checkPermissions(); permState = p.display; } catch (e) { permState = 'unknown'; }
      LN.addListener('localNotificationActionPerformed', ev => { const r = ev?.notification?.extra?.route; if (r) location.hash = r; });
      if (permState !== 'granted' && !S.askedPerm) setTimeout(requestPerm, 900);
    }
  } else if ('Notification' in window) permState = Notification.permission;
  save();
  route();
  webReminderLoop();
  if (!NATIVE && 'serviceWorker' in navigator && location.protocol.startsWith('http')) {
    navigator.serviceWorker.register('sw.js').catch(() => {});
  }
}
boot();
}
