// Got It Agency — "Taniej niż kawa". Every frame is a pure function of time: seek(t) sets all styles.
// ?v=25 (main cut) or ?v=15 (cut-down). Rendered frame by frame with tools/render.js.
const V = new URLSearchParams(location.search).get('v') || '25';
const CFG = V === '15'
  ? { D: 15, ab: 1.2, s2: 2.5, s3: 5.5, s4: 8.5, s5: 11, s6: 13, end: 13, pops: [.5, 1, 1.5, 2], days: [.2, .5, .8],
      caps: [[.3, 2.3, '15 złotych za kawę?']] }
  : { D: 25, ab: 1.5, s2: 3, s3: 7, s4: 12, s5: 17, s6: 20, end: 22, pops: [.5, 1.5, 2.5, 3.5], days: [.4, .9, 1.4],
      caps: [[.35, 2.75, '15 złotych za kawę?'], [20.15, 21.85, 'Sprawdź ofertę\ni zamów swoją stronę.']] };

const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, a, d) => cl((t - a) / d);
const eo = x => 1 - Math.pow(1 - x, 3), eo5 = x => 1 - Math.pow(1 - x, 5), ei = x => x * x * x;
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const back = x => 1 + 2.70158 * Math.pow(x - 1, 3) + 1.70158 * Math.pow(x - 1, 2);
const lerp = (a, b, x) => a + (b - a) * x;
const $ = id => document.getElementById(id);
const tf = (el, { x = 0, y = 0, s = 1, r = 0, rx = 0, ry = 0, o = 1 }) => {
  el.style.transform = `translate3d(${x}px,${y}px,0) rotateX(${rx}deg) rotateY(${ry}deg) rotate(${r}deg) scale(${s})`; el.style.opacity = o;
};
const show = (el, on) => { el.style.display = on ? '' : 'none'; return on; };
const rev = (el, t, a, d = .55) => { el.style.transform = `translateY(${(1 - eo5(pr(t, a, d))) * 118}%)`; };

// ---------- devices
const phone = (src, w) => `<div class="phone" style="width:${w}px;height:${w * 1.95}px;border-radius:${w * .15}px;padding:${w * .032}px"><div class="scr" style="border-radius:${w * .12}px"><img src="assets/${src}"></div><div class="notch" style="width:${w * .28}px;height:${w * .052}px;top:${w * .05}px"></div></div>`;
const laptop = (src, w) => `<div class="laptop" style="width:${w}px"><div class="lid" style="padding:${w * .018}px;border-radius:${w * .03}px ${w * .03}px 0 0"><div class="scr" style="height:${w * .964 * .59}px;border-radius:${w * .008}px"><img src="assets/${src}"></div></div><div class="base" style="height:${w * .028}px"></div></div>`;
const tablet = (src, w) => `<div class="tablet" style="width:${w}px;height:${w * 1.36}px;border-radius:${w * .075}px;padding:${w * .036}px"><div class="scr" style="border-radius:${w * .04}px"><img src="assets/${src}"></div></div>`;
const check = (c, w, sw) => `<svg width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>`;
const ico = p => `<svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${p}</svg>`;
const ICONS = [
  ico('<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/>'),
  ico('<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>'),
  ico('<path d="M4 14v-2a8 8 0 0116 0v2"/><rect x="2.5" y="13" width="4.5" height="7" rx="2"/><rect x="17" y="13" width="4.5" height="7" rx="2"/>'),
  ico('<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18h2"/>')];
const ROWS = ['Hosting', 'Podstawowe SEO', 'Wsparcie techniczne', 'Wersja mobilna'];

$('s2').innerHTML = `
<div class="hl" style="top:398px;font-size:112px"><span class="ln"><i id="s2h">TWOJA STRONA</i></span></div>
<div id="price"><div style="display:flex;align-items:baseline;gap:22px;line-height:1"><span id="approx">≈</span><span id="num">2,60</span><span id="zl">zł</span></div></div><div id="ring"></div>
<div id="netto">NETTO DZIENNIE</div>
<div class="persp"><div class="dv" id="s2dv">
  <div id="cupw" style="left:84px;top:960px"><div id="cupc"><img src="assets/cup.jpg"></div><div class="tag" style="left:54px;top:-38px;background:#fff;color:var(--deep)">15 zł</div></div>
  <div id="s2ph" style="left:440px;top:912px">${phone('demo-rootline-phone.webp', 470)}</div>
</div></div>`;
$('s3').innerHTML = `
<div class="hl" style="top:286px;font-size:104px"><span class="ln"><i id="s3h"><b class="pill">0 ZŁ</b> NA START</i></span></div>
<div class="sub" id="s3sub" style="top:436px">Stworzymy stronę dla Twojej firmy</div>
<div id="tabs"><div id="tabhi"></div><span>Komputer</span><span>Tablet</span><span>Telefon</span></div>
<div class="persp">
 <div class="dv" id="d0"><div style="left:130px;top:650px">${laptop('demo-rootline.webp', 830)}</div><div style="left:66px;top:800px">${phone('demo-rootline-phone.webp', 240)}</div></div>
 <div class="dv" id="d1"><div style="left:180px;top:625px">${tablet('demo-hollyreach-tablet.webp', 520)}</div><div style="left:650px;top:850px">${phone('demo-hollyreach-phone.webp', 245)}</div></div>
 <div class="dv" id="d2"><div style="left:50px;top:760px;transform:rotateY(24deg) scale(.94)">${phone('demo-layerling-phone.webp', 290)}</div><div style="left:740px;top:760px;transform:rotateY(-24deg) scale(.94)">${phone('demo-sideb-phone.webp', 290)}</div><div style="left:335px;top:625px">${phone('demo-teplobot-phone.webp', 410)}</div></div>
</div>`;
$('s4').innerHTML = `<div class="hl" style="top:292px;font-size:88px"><span class="ln"><i id="s4h">WSZYSTKO <em style="font-style:normal;color:var(--sky)">W CENIE</em></i></span></div>` +
  ROWS.map((r, i) => `<div class="card" id="c${i}" style="top:${430 + i * 192}px"><div class="ic">${ICONS[i]}</div>${r}<div class="ck"><svg width="72" height="72" viewBox="0 0 72 72"><path id="ck${i}" d="M21 37l10 10 20-22" stroke="#2D5BFF" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg></div></div>`).join('');
$('s5').innerHTML = `<div class="hl" style="top:286px;font-size:104px"><span class="ln"><i id="s5h">GOTOWA W <b class="pill">3 DNI</b></i></span></div>
<div class="sub" id="s5sub" style="top:436px;font-size:46px">Od otrzymania kompletu materiałów.</div>` +
  [1, 2, 3].map((n, i) => `<div class="day" id="day${i}" style="left:${80 + i * 315}px"><div class="bgg"></div><div class="bgw"></div><small>DZIEŃ</small><b>${n}</b></div>`).join('') +
  `<div class="persp"><div class="dv" id="s5dv"><div style="left:215px;top:826px">${laptop('demo-rootline.webp', 650)}</div></div></div>
<div id="done" style="left:0;top:1040px"><i>${check('#fff', 34, 3.4)}</i>Strona gotowa</div>`;
$('end').innerHTML = `<div id="logo"><img src="assets/logo-got-it.svg"></div>
<div class="hl" style="top:468px;font-size:116px"><span class="ln"><i id="eh0">STRONA DLA</i></span><span class="ln" style="margin-top:-22px"><i id="eh1">TWOJEJ FIRMY</i></span></div>
<div class="pc" id="p0" style="left:80px;background:#fff;color:var(--deep)"><b>0 <small>zł</small></b><span style="color:var(--muted)">na start</span></div>
<div class="pc" id="p1" style="left:552px;background:var(--night)"><b>79 <small>zł</small></b><span style="color:var(--sky)">netto / miesiąc</span></div>
<div id="cta">SPRAWDŹ OFERTĘ <svg id="arr" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#2D5BFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h15M13 6l6 6-6 6"/></svg></div>
<div id="foot">Abonament na minimum 12 miesięcy.</div>`;

const DOCK = ['rootline', 'hollyreach', 'teplobot', 'layerling', 'sideb', 'halolinen'];
$('dock').innerHTML = [...DOCK, ...DOCK].map(n => `<img src="assets/demo-${n}.webp">`).join('');

// ---------- helpers that need layout
const AR = 1376 / 768;
function photo(el, fx, fy, s, tx, ty, blur = 0) {
  const w = 1080 * s, h = w * AR;
  const x = cl(tx - fx * w, 1080 - w, 0), y = cl(ty - fy * h, 1920 - h, 0);
  el.style.width = w + 'px'; el.style.height = h + 'px'; el.style.transform = `translate3d(${x}px,${y}px,0)`;
  el.style.filter = 'contrast(1.06) saturate(1.1)' + (blur > .05 ? ` blur(${blur}px)` : '');
}
let KW = 0, KH = 0, DW = 0;
const scrolls = el => el.querySelectorAll('.scr img').forEach(im => { im.style.transform = `translateY(${-el._p * im._r}px)`; });
function setScroll(el, p) { el._p = eio(cl(p)); scrolls(el); }

window.ready = (async () => {
  await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => { })));
  KW = $('kawa').offsetWidth; KH = $('kawa').offsetHeight; DW = $('done').offsetWidth;
  document.querySelectorAll('.scr img').forEach(im => { im._r = Math.max(0, im.offsetHeight - im.parentNode.clientHeight); });
  seek(0); return true;
})();

// ---------- the timeline
function seek(t) {
  const C = CFG, hasC = C.end > C.s6;
  const pa = $('pa'), pb = $('pb'), pc = $('pc'), stage = $('stage');

  // café shots
  if (show(pa, t < C.ab)) photo(pa, .545, .665, lerp(1.55, 1.7, eo(pr(t, 0, C.ab))), 540, 950, 8 * (1 - pr(t, 0, .2)));
  if (show(pb, t >= C.ab && t < C.s2 + .35)) {
    const u = t - C.ab, z = pr(t, C.s2 - .32, .5), zz = eio(z);
    const s = (lerp(1.72, 1.56, eo(pr(u, 0, .4))) + .07 * pr(u, 0, C.s2 - C.ab)) * (1 + ei(z) * 5);
    photo(pb, lerp(.455, .469, zz), lerp(.655, .609, zz), s, 540, lerp(905, 960, zz), 26 * z);
  }
  if (show(pc, hasC && t >= C.s6 && t < C.end + .35)) {
    const u = t - C.s6, z = pr(t, C.end - .32, .5), zz = eio(z);
    const s = lerp(1.22, 1.85, eio(pr(u, 0, C.end - C.s6))) * (1 + .1 * (1 - eo(pr(u, 0, .35)))) * (1 + ei(z) * 4);
    photo(pc, .513, lerp(.5, .47, zz), s, 540, 900, 26 * z);
  }
  $('sweep').style.transform = `translateX(${lerp(0, 2300, pr(t, .15, 1.5))}px) rotate(18deg)`;
  const tp = C.ab + .55;
  if (show($('paid'), t > tp && t < C.s2 + .2))
    tf($('paid'), { x: 540 - $('paid').offsetWidth / 2, y: 590 - 30 * eo(pr(t, tp, .5)), s: lerp(.6, 1, back(pr(t, tp, .38))), o: pr(t, tp, .12) * (1 - pr(t, C.s2 - .3, .2)) });

  // blue stage: circle reveal out of the phone, hidden while the last café shot plays
  const inC = hasC && t >= C.s6 && t < C.end - .22;
  if (show(stage, t >= C.s2 - .22 && !inC)) {
    const r = t < C.s6 ? eio(pr(t, C.s2 - .22, .55)) : (hasC ? eio(pr(t, C.end - .22, .55)) : 1);
    stage.style.clipPath = r >= 1 ? 'none' : `circle(${r * 1500}px at 540px ${t < C.s6 ? 960 : 900}px)`;
  }
  tf($('glow1'), { x: 420 + 140 * Math.sin(t * .55), y: -260 + 110 * Math.cos(t * .45) });
  tf($('glow2'), { x: -420 + 120 * Math.sin(t * .35 + 1), y: 1050 + 160 * Math.cos(t * .4) });
  $('bgnight').style.opacity = pr(t, C.s4 - .12, .35) * (1 - pr(t, C.s5 - .22, .35));
  const dk = pr(t, C.s4 + .2, .5) * (hasC && t >= C.s6 ? pr(t, C.end + .5, .6) : 1);
  $('dock').style.opacity = dk * (t < C.s5 - .1 ? .5 : .96);
  $('dock').style.transform = `translate3d(${-60 - (t - C.s4) * 46}px,${(1 - eo(dk)) * 120}px,0) rotate(-5deg)`;
  const scene = (id, a, b, last) => {
    const el = $(id); if (!show(el, t >= a - .3 && t < b + .05)) return false;
    const q = last ? 0 : ei(pr(t, b - .26, .26)); el.style.transform = `translateY(${-90 * q}px)`; el.style.opacity = 1 - q; return true;
  };

  // "KAWA — 15 ZŁ": big card in the café, then a struck-out chip above the new price
  const kw = $('kawa');
  if (show(kw, t > .08 && t < C.s3)) {
    const m = eio(pr(t, C.s2 - .15, .6)), k2 = (C.s3 - C.s2) / 4, sx = pr(t, C.s2 + 1.55 * k2, .3);
    tf(kw, { x: 540 - KW / 2, y: lerp(400, 318, m) - KH / 2, s: lerp(.5, 1, back(pr(t, .1, .42))) * lerp(1, .62, m), r: lerp(-2.5, 0, m),
      o: pr(t, .1, .12) * (1 - ei(pr(t, C.s3 - .26, .26))) * lerp(1, .82, sx) });
    $('strike').style.width = eo(sx) * (KW - 60) + 'px';
  }

  // S2 — the price
  if (scene('s2', C.s2, C.s3)) {
    const k = (C.s3 - C.s2) / 4, T = x => C.s2 + x * k;
    rev($('s2h'), t, T(.1));
    const pp = pr(t, T(.5), .45), hit = pr(t, T(1.0), .5);
    tf($('price'), { s: lerp(.55, 1, back(pp)) * (1 + .05 * Math.sin(Math.PI * hit)), o: pr(t, T(.5), .14) });
    $('num').textContent = lerp(15, 2.6, eo(pr(t, T(.55), .45))).toFixed(2).replace('.', ',');
    tf($('ring'), { s: 1 + .22 * eo(hit), o: t >= T(1.0) ? (1 - hit) * .9 : 0 });
    tf($('netto'), { y: 24 * (1 - eo(pr(t, T(1.12), .35))), o: pr(t, T(1.12), .3) });
    const ph = eo5(pr(t, T(.45), 1.0));
    tf($('s2ph'), { y: 1000 * (1 - ph) + Math.sin(t * 1.7) * 7, ry: lerp(-42, -15, ph), rx: 7, r: lerp(12, 4, ph) });
    setScroll($('s2ph'), pr(t, T(1.3), 2.2));
    const cp = pr(t, T(.95), .42);
    tf($('cupw'), { s: lerp(.4, 1, back(cp)), o: pr(t, T(.95), .14), r: -6, y: Math.sin(t * 1.5 + 2) * 6 });
  }

  // S3 — the sites on three screens
  if (scene('s3', C.s3, C.s4)) {
    const d = C.s4 - C.s3, L = (d - .45) / 3;
    rev($('s3h'), t, C.s3 - .1);
    tf($('s3sub'), { y: 20 * (1 - eo(pr(t, C.s3 + .3, .35))), o: pr(t, C.s3 + .3, .3) });
    const A = j => C.s3 + .22 + j * L, pos = eio(pr(t, A(1) - .2, .4)) + eio(pr(t, A(2) - .2, .4));
    $('tabs').style.opacity = pr(t, C.s3 + .35, .3); $('tabhi').style.transform = `translateX(${pos * 230}px)`;
    $('tabs').querySelectorAll('span').forEach((sp, i) => { sp.style.color = Math.abs(pos - i) < .5 ? '#0B1033' : '#fff'; });
    for (let j = 0; j < 3; j++) {
      const el = $('d' + j), a = A(j), p = eo5(pr(t, a, .6)), q = j < 2 ? ei(pr(t, a + L - .28, .28)) : 0;
      if (!show(el, t >= a && q < 1)) continue;
      tf(el, { x: (1 - p) * 640 - q * 640, ry: (1 - p) * -40 + q * 40 + Math.sin((t - a) * 1.3) * 3.5, s: lerp(.92, 1.08, p), y: 34 + Math.sin((t - a) * 1.6) * 6, o: Math.min(pr(t, a, .16), 1 - q) });
      setScroll(el, pr(t, a + .35, L - .3));
    }
  }

  // S4 — what is included
  if (scene('s4', C.s4, C.s5)) {
    rev($('s4h'), t, C.s4 - .1);
    C.pops.forEach((b, i) => {
      const a = C.s4 + b - .06, p = pr(t, a, .42);
      tf($('c' + i), { y: (1 - eo(p)) * 70, s: lerp(.86, 1, back(p)), o: pr(t, a, .14) });
      $('ck' + i).setAttribute('stroke-dashoffset', 1 - eo(pr(t, a + .2, .3)));
    });
  }

  // S5 — three days
  if (scene('s5', C.s5, hasC ? C.s6 + .02 : C.s6, hasC)) {
    rev($('s5h'), t, C.s5 - .1);
    tf($('s5sub'), { y: 20 * (1 - eo(pr(t, C.s5 + .28, .35))), o: pr(t, C.s5 + .28, .3) });
    C.days.forEach((b, i) => {
      const el = $('day' + i), a = C.s5 + b, w = eo(pr(t, a, .2)), ap = pr(t, C.s5 + .08 + i * .05, .3);
      tf(el, { y: (1 - eo(ap)) * 50, s: 1 + .09 * Math.sin(Math.PI * pr(t, a, .36)), o: ap });
      el.querySelector('.bgw').style.opacity = w;
      el.querySelector('b').style.color = w > .5 ? '#2D5BFF' : 'rgba(255,255,255,.75)';
      el.querySelector('small').style.color = w > .5 ? '#4E5675' : 'rgba(255,255,255,.7)';
    });
    const a3 = C.s5 + C.days[2], lp = pr(t, a3 + .12, .5);
    tf($('s5dv'), { y: (1 - eo5(lp)) * 380, s: lerp(.7, 1, back(lp)), o: pr(t, a3 + .12, .15), rx: (1 - eo(lp)) * 24 });
    const dp = pr(t, a3 + .42, .38);
    tf($('done'), { x: 540 - DW / 2, s: lerp(.5, 1, back(dp)), o: pr(t, a3 + .42, .12) });
  }

  // end card
  if (scene('end', C.end, C.D + 1, true)) {
    const E = C.end, k = Math.min(1, (C.D - C.end) / 3), T = x => E + x * k, bp = (x, d = .45) => pr(t, T(x), d);
    tf($('logo'), { y: (1 - eo(bp(.05))) * -60, s: lerp(.6, 1, back(bp(.05))), o: pr(t, T(.05), .15) });
    rev($('eh0'), t, T(.2)); rev($('eh1'), t, T(.3));
    tf($('p0'), { y: (1 - eo(bp(.55))) * 70, s: lerp(.8, 1, back(bp(.55))), o: pr(t, T(.55), .14), r: -2 * (1 - eo(bp(.55))) });
    tf($('p1'), { y: (1 - eo(bp(.68))) * 70, s: lerp(.8, 1, back(bp(.68))), o: pr(t, T(.68), .14), r: 2 * (1 - eo(bp(.68))) });
    const w = t > T(1.4) ? Math.sin((t - T(1.4)) * Math.PI * 2) : 0;
    tf($('cta'), { y: (1 - eo(bp(.95))) * 60, s: lerp(.7, 1, back(bp(.95))) * (1 + .022 * Math.max(0, w)), o: pr(t, T(.95), .14) });
    $('arr').style.transform = `translateX(${10 * Math.max(0, w)}px)`;
    tf($('foot'), { y: 16 * (1 - eo(pr(t, T(1.25), .35))), o: pr(t, T(1.25), .3) });
  }

  // captions (the voice-over lines)
  const cap = $('cap'), sp = cap.firstElementChild; let on = false;
  for (const [a, b, txt] of C.caps) if (t >= a && t < b) {
    on = true; if (sp._t !== txt) { sp._t = txt; sp.innerHTML = txt.replace('\n', '<br>'); }
    tf(cap, { y: 16 * (1 - eo(pr(t, a, .18))), o: pr(t, a, .12) * (1 - pr(t, b - .1, .1)) });
  }
  show(cap, on);
}
window.seek = seek;
