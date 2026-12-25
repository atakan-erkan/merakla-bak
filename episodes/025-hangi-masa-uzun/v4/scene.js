// "Hangi masa daha uzun?" — Shepard masaları: marangoz atölyesi. İki tabla EKRANDA birebir aynı paralelkenardır:
// köşeler piksel olarak tanımlanır, kameradan masa yüksekliğindeki düzleme izdüşürülür (unproj). Yakınlaştırma yalnızca
// ekran benzerliğiyle (CROP) yapılır; bu yüzden eşlik her karede korunur.
'use strict';
const C = { wall: hex('#2f9c95'), wains: hex('#f3e2c2'), red: hex('#e5342c'), blue: hex('#2a62dc'), oak: hex('#d9a566'), oakD: hex('#a8713c'), white: hex('#fbf3e4'), dark: hex('#2b2a33'), metal: hex('#8d97a5'), steel: hex('#c9d1d8'), yel: hex('#f5b82e') };
const MA = { skin: hex('#e9b48e'), hair: hex('#1f1a22'), top: hex('#f5b82e'), pants: hex('#3f4a6b'), shoe: hex('#7a4326'), h: .98, long: 1 };
const MB = { skin: hex('#8f5a3a'), hair: hex('#17110f'), top: hex('#f1eee6'), pants: hex('#5b4636'), shoe: hex('#2b2a33'), h: 1.04, beard: 1, cap: hex('#2f9c58') };
const PSY = { skin: hex('#efc3a2'), hair: hex('#7d6a5c'), top: hex('#7a4fc0'), pants: hex('#3a3f52'), shoe: hex('#3a2a22'), h: 1.04, glasses: 1, knit: 1 };
let K = {};
// --- ekran benzerliği (yakınlaştırma) ---
let CROP = I(), CZ = 1; const persp0 = persp; persp = (...a) => mul(CROP, persp0(...a));
function crop(fx, fy, z, cx = W / 2, cy = 800) { CZ = z; CROP = I(); CROP[0] = CROP[5] = z; CROP[12] = (cx / W * 2 - 1) - z * (fx / W * 2 - 1); CROP[13] = (1 - cy / H * 2) - z * (1 - fy / H * 2); }
const nocrop = () => { CROP = I(); CZ = 1; };
// --- ana kamera ve izdüşüm ---
const PH = 35 * Math.PI / 180, AT = [0, .74, 0], DD = 13, FOV = .5;
const MAIN = { eye: [0, AT[1] + DD * Math.sin(PH), DD * Math.cos(PH)], at: AT, fov: FOV, focus: DD, dof: 0, shc: [0, 1, -1] };
function unproj(px, py, y) { const f = norm(sub(MAIN.at, MAIN.eye)), s = norm(cross(f, [0, 1, 0])), u = cross(s, f), k = Math.tan(FOV / 2), d = add(f, add(scl(s, (px / W * 2 - 1) * k * W / H), scl(u, (1 - py / H * 2) * k))); return add(MAIN.eye, scl(d, (y - MAIN.eye[1]) / d[1])); }
// --- paralelkenar: [merkez x, merkez y, açı]; uzun kenar 440 px, kısa 220 px, iç açı 76.8° ---
const LONG = 440, SHORT = 220, INNER = 76.8, HT = .74, TH = .07, RAD = Math.PI / 180;
const POSL = [250, 836, 70], POSR = [765, 880, 6.8];
function quad([cx, cy, a]) { const l = [Math.cos(a * RAD) * LONG / 2, -Math.sin(a * RAD) * LONG / 2], s = [Math.cos((a - INNER) * RAD) * SHORT / 2, -Math.sin((a - INNER) * RAD) * SHORT / 2]; return [[-1, -1], [-1, 1], [1, 1], [1, -1]].map(([i, j]) => [cx + l[0] * i + s[0] * j, cy + l[1] * i + s[1] * j]); }
const q3 = (q, y) => quad(q).map(p => unproj(p[0], p[1], y));
// dört köşeli tabla: üst yüz verilen köşelerdir, kenarda küçük pah
let SID = 0;
function slab(P, th, c, { inset = 0, bev = .012, keep = null } = {}) { const cen = scl(P.reduce(add), .25); if (inset) P = P.map(p => { const d = sub(cen, p); return add(p, scl(d, inset / len(d))); });
  const key = keep || 'slab' + (SID++); if (!GEO[key]) mesh(key, () => { const g = { p: [], n: [], i: [] }, out = P.map(p => { const d = sub(p, cen); return add(p, [d[0] / len(d) * bev, -bev, d[2] / len(d) * bev]); }), lo = out.map(p => [p[0], P[0][1] - th, p[2]]);
    const f = (a, b, c, d, n0) => { let n = norm(cross(sub(b, a), sub(d, a))); if (dot(n, n0) < 0) n = scl(n, -1); const o = g.p.length / 3; for (const q of [a, b, c, d]) { g.p.push(...q); g.n.push(...n); } g.i.push(o, o + 1, o + 2, o, o + 2, o + 3); };
    f(...P, [0, 1, 0]); f(...lo, [0, -1, 0]); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4, m = sub(scl(add(P[i], P[j]), .5), cen); f(P[i], P[j], out[j], out[i], add(m, [0, .1, 0])); f(out[i], out[j], lo[j], lo[i], m); } return g; });
  put(key, I(), c); return key; }
function table(id, pos, dy, col) { const P = q3(pos, HT), base = P.map(p => [p[0], HT - TH - .002, p[2]]), cen = scl(P.reduce(add), .25), M = T(0, dy, 0), done = [];
  const key = slab(base, .11, C.oak, { inset: .09, keep: 'base' + id }); batches[key].splice(-24, 24); put(key, M, C.oak);
  if (col) { const k2 = slab(P, TH, col, { keep: 'top' + id }); batches[k2].splice(-24, 24); put(k2, M, col); }
  for (const p of P) { const d = sub(cen, p), q = add(p, scl(d, .17 / len(d))); limb(M, [q[0], 0, q[2]], [q[0], HT - TH - .02, q[2]], .034, .05, C.oakD); ball(M, [q[0], .03, q[2]], .045, C.oakD); } }
function setup(d) {
  DATA = d; WORDS = d.words; SC = d.s;
  initGL(document.getElementById('gl')); G2 = document.getElementById('ov').getContext('2d');
  K = { kr: at('Kırmızı', 1), mv: at('mavi', 1), pick: at('içinden', 1), sec: at('seç', 1), lift: at('kaldırıyorum', 2) - .15, r0: at('uzatıp', 2) - .05, r1: at('çeviriyorum', 2, 't1'), drop: at('koyuyorum', 2) - .05, land: at('koyuyorum', 2) + .28, fit: SC[3], why: at('çünkü', 3), boy: at('boyu', 3), en: at('eni', 3), sek: at('şekli', 3), same: at('aynısı', 3), sh: SC[4], brain: at('Beynin', 4), depth: at('derinlik', 4), far: at('uzağa', 4), exp: at('olduğundan', 4), face: SC[5], no: at('neredeyse', 5), back: at('o', 5), basa: at('başa', 5), last: SC[6], lk: at('kırmızı', 6), lm: at('mavi', 6), yaz: at('yorumlara', 6), end: d.total };
  K.back = WORDS.find(w => w.s == 5 && w.w == 'o').t0;
  buildCaptions();
}
// --- atölye ---
function saw(M) { box(M, [.1, 0, 0], [.62, .16, .015], C.steel, 4, .005); for (let k = 0; k < 9; k++) box(M, [-.17 + k * .065, -.085, 0], [.035, .03, .014], C.steel, 4, .004); put(torus(.34), mul(M, T(-.29, .01, 0), S(.09, .1, .06)), hex('#e07a2f')); }
function hammer(M) { limb(M, [0, -.3, 0], [0, .12, 0], .022, .02, C.oakD); box(M, [0, .15, 0], [.26, .1, .09], C.metal, 0, .02); }
function can(p, s, c) { const M = mul(T(...p), S(s)); put(cyl(1), mul(M, S(.12, .24, .12)), C.steel); put(cyl(1), mul(M, T(0, .05, 0), S(.124, .14, .124)), c); put(cyl(1), mul(M, T(0, .235, 0), S(.105, .015, .105)), scl(c, .9)); }
function windowS(x, y, z, t) { const M = T(x, y, z); box(M, [0, 0, 0], [1.5, 1.6, .1], C.white, 0, .03); box(M, [0, 0, .04], [1.3, 1.4, .06], hex('#7fb4e6'), 0, .01, .25); for (let i = 0; i < 26; i++) { const n = 2 + (i % 3), v = 1 - ((t / DATA.total * n * 2 + rnd(i)) % 1); ball(M, [(rnd(i + 40) - .5) * 1.2 + .03 * Math.sin(t * 2 + i), (v - .5) * 1.3, .085], .022 + .012 * rnd(i + 9), [1, 1, 1], 0, .4); }
  put(sphere(), mul(M, T(0, -.64, .06), S(.64, .13, .05)), [1, 1, 1], 0, .3); box(M, [0, 0, .1], [.05, 1.42, .05], C.white, 0, .01); box(M, [0, .05, .1], [1.32, .05, .05], C.white, 0, .01); box(M, [0, -.82, .12], [1.7, .09, .3], C.white, 0, .02); }
const WZ = -3.5;
function shop(t, o = {}) {
  for (let i = 0; i < 26; i++) box(I(), [-5.2 + i * .42, -.06, 1.2], [.41, .12, 10], scl(hex('#e2b780'), .86 + .2 * rnd(i)), 0, .008);
  box(I(), [0, 2.6, WZ - .1], [11, 5.4, .2], o.wall || C.wall, 0, .02); box(I(), [0, .42, WZ + .03], [11, .84, .08], C.wains, 0, .02); box(I(), [0, .87, WZ + .06], [11, .08, .14], C.white, 0, .02); for (let i = 0; i < 16; i++) box(I(), [-5 + i * .66, .42, WZ + .08], [.03, .76, .02], scl(C.wains, .8), 0, .005);
  if (o.plain) return;
  windowS(.18, 2.35, WZ + .02, t);
  // alet panosu
  box(I(), [-1.62, 2.2, WZ + .03], [1.5, 1.5, .06], hex('#e8c48c'), 0, .02); const sw = Math.sin(t * 1.4) * .05; saw(mul(T(-1.66, 2.62, WZ + .1), RZ(-.15 + sw * .5))); hammer(mul(T(-2.05, 2.05, WZ + .12), RZ(sw))); hammer(mul(T(-1.72, 2.0, WZ + .12), RZ(-sw), S(.85))); put(torus(.12), mul(T(-1.28, 2.0, WZ + .12), S(.17)), hex('#f5b82e')); ball(T(-1.28, 2.0, WZ + .12), [0, 0, 0], [.07, .07, .03], C.dark);
  // boya rafı
  box(I(), [1.95, 1.95, WZ + .2], [1.6, .06, .36], C.oakD, 0, .015); box(I(), [1.95, 2.7, WZ + .2], [1.6, .06, .36], C.oakD, 0, .015); ['#e5342c', '#f5b82e', '#2a62dc', '#8a4fd0'].forEach((c, i) => can([1.38 + i * .38, 1.98, WZ + .2], 1.25, hex(c))); ['#2f9c58', '#ff7a1a', '#e0528c'].forEach((c, i) => can([1.5 + i * .42, 2.73, WZ + .2], 1.25, hex(c)));
  // yonga, tahta yığını
  for (let i = 0; i < 60; i++) { const x = (rnd(i) - .5) * 5, z = rnd(i + 70) * 6.4 - 2.9; put(torus(.28), mul(T(x, .015, z), RY(i), RX(1.2 + rnd(i + 5)), S(.03 + .025 * rnd(i + 3))), scl(hex('#f3d7a4'), .9 + .15 * rnd(i + 2))); }
  for (let k = 0; k < 4; k++) box(I(), [2.05, .07 + k * .11, 2.35 + .04 * (k % 2)], [1.3, .09, .5], scl(C.oak, .85 + .12 * (k % 3)), 0, .015);
}
function apron(p, c) { box(p.B, [0, .26, .165], [.30, .40, .03], c, 0, .015); box(p.B, [0, -.02, .19], [.38, .30, .035], c, 0, .015); box(p.B, [0, .04, .215], [.2, .12, .02], scl(c, .82), 0, .01); for (const s of [-1, 1]) limb(p.B, [s * .13, .44, .165], [s * .1, .6, .06], .014, .014, c); }
const FA = () => unproj(112, 868, 0), FB = () => unproj(790, 880, 0), FC = () => unproj(486, 1205, 0);
// a/b: kişi durumları
function people(t, a = {}, b = {}) { const hop = a.hop || 0;
  const pa = person(MA, { pos: FA(), yaw: .35, t, id: 1, look: [.1, -.12], up: hop, ...a }), pb = person(MB, { pos: FB(), yaw: -.12, t, id: 4, look: [-.05, -.12], up: hop, ...b }); apron(pa, hex('#c8452f')); apron(pb, hex('#2a62dc')); return [pa, pb]; }
const cat = t => pet(mul(T(...FC()), RY(.15), S(1.15)), true, t);
const fall = u => u < 0 ? .5 : u < .2 ? .5 * (1 - (u / .2) ** 2) : .10 * Math.abs(Math.sin((u - .2) * 13)) * Math.exp(-(u - .2) * 7);
const hopY = (t, d) => t > K.end - .32 ? .5 * outCubic(prog(t, K.end - .32 + d * .4, K.end - .02)) : fall(t - d);
function dust(t, t0, pos) { const u = t - t0; if (u < 0 || u > .7) return; const c = scl(q3(pos, 0).reduce(add), .25); for (let i = 0; i < 18; i++) { const a = i * 2.4, r = .5 + outCubic(u / .7) * (.5 + .4 * rnd(i)); ball(I(), [c[0] + Math.cos(a) * r, .05 + u * .35 * rnd(i + 3), c[2] + Math.sin(a) * r], .06 * (1 - u / .7) * (.6 + rnd(i + 8)), hex('#f3dcb4')); } }
// kırmızı tablanın uçuşu: ekranda yalnızca kayar ve döner
function flight(t) { const up = ease(prog(t, K.lift, K.r0)), rot = ease(prog(t, K.r0, K.r1)), dn = prog(t, K.drop, K.land); const dY = TH * Math.cos(PH) * 290; const hov = 1 - ease(dn), e = up * (dn > 0 ? 1 - dn * dn : 1);
  const y = HT + .75 * e + TH * rot, cx = lerp(POSL[0], POSR[0], rot), cy = lerp(POSL[1], POSR[1] - dY, rot) - 178 * e - 45 * Math.sin(rot * Math.PI) + 5 * Math.sin(t * 3) * up * hov; return { q: [cx, cy, lerp(POSL[2], POSR[2], rot)], y, up, rot, dn }; }
const PUT = () => [POSR[0], POSR[1] - TH * Math.cos(PH) * 290, POSR[2]];
const orbit = (yaw, el, d, at, fov) => ({ eye: add(at, [Math.sin(yaw) * Math.cos(el) * d, Math.sin(el) * d, Math.cos(yaw) * Math.cos(el) * d]), at, fov, focus: d, dof: 0, shc: [0, 1, -1] });
function shot(t) {
  const e = K; nocrop(); const g = Math.sin(t * 5) * .05, out = { cam: MAIN, main: true };
  if (t < e.kr - .08 || t >= e.back - .03) { // açılış ve kapanış aynı dünya
    const late = t >= e.back - .03, dR = hopY(t, 0), dB = hopY(t, .14); shop(t); table('L', POSL, late && t < e.end - .4 ? 0 : dR, C.red); table('R', POSR, late && t < e.end - .4 ? 0 : dB, C.blue); if (!late) { dust(t, .2, POSL); dust(t, .34, POSR); }
    const j = !late ? .16 * Math.sin(clamp(prog(t, .22, .5)) * Math.PI) : 0, lk = late && t > e.lk - .05 && t < e.lm - .05, lm = late && t >= e.lm - .05 && t < e.yaz;
    people(t, { hop: j, wow: !late && t < .7, talk: late ? lk : t > .7 && t < 2.2, hR: lk ? [.36, .85 + g, .2] : [.36, .38 + g, .26], ptR: true, look: late ? [.05, -.16] : [.35, .05] }, { hop: j, wow: !late && t < .7, talk: late ? lm : t >= 2, hL: lm ? [-.36, .85 + g, .2] : [-.30, .36 - g, .30], hR: lm ? [.36, .85 - g, .2] : null, look: late ? [0, -.16] : [-.3, .02] }); cat(t);
    if (!late) { const u = ease(prog(t, 0, e.kr)); crop(540, 800, lerp(1.0, 1.06, u), 540, 800); } else { const u = ease(prog(t, e.back, e.last)) * (1 - ease(prog(t, e.yaz, e.end - .05))); crop(540, 800, 1 + .05 * u); }
    out.sc = late ? 'last' : 'open'; return out; }
  if (t < e.pick - .1) { const b = t >= e.mv - .1; shop(t); table('L', POSL, 0, C.red); table('R', POSR, 0, C.blue); people(t, { talk: !b, up: b ? 0 : .10 * Math.abs(Math.sin((t - e.kr) * 8)), hL: [-.34, .86 + g, .12], hR: [.34, .86 - g, .12], wow: b, look: b ? [.4, 0] : [0, -.2] }, { talk: b, up: b ? .10 * Math.abs(Math.sin((t - e.mv) * 8)) : 0, hL: b ? [-.34, .86 + g, .12] : null, hR: b ? [.34, .86 - g, .12] : null, look: b ? [0, -.2] : [-.4, 0] }); cat(t);
    const u = prog(t, b ? e.mv - .1 : e.kr - .08, b ? e.pick : e.mv); if (b) crop(765, 800, lerp(1.45, 1.53, u), 540, 875); else crop(262, 800, lerp(1.42, 1.50, u), 540, 875); out.sc = b ? 'pB' : 'pR'; return out; }
  if (t < e.lift - .55) { shop(t); table('L', POSL, 0, C.red); table('R', POSR, 0, C.blue); const th = [.10, .74 + .015 * Math.sin(t * 6), .24]; people(t, { hR: th, tilt: .14, look: [.3, .1] }, { hL: [-.10, .74, .24], tilt: -.14, look: [-.35, .1] }); cat(t); const u = ease(prog(t, e.pick - .1, SC[2])); crop(540, 800, lerp(1.1, 1.0, u)); out.sc = 'pick'; return out; }
  if (t < e.brain && t >= e.sh - .05) { // Shepard çizim başında
    shop(t, { wall: hex('#e39a4a'), plain: 1 }); const u = prog(t, e.sh, e.brain); for (let r = 0; r < 3; r++) { box(I(), [1.75, 1.35 + r * .7, WZ + .22], [2.3, .06, .4], C.oakD, 0, .015); for (let i = 0; i < 13; i++) { const h = .34 + .16 * rnd(i + r * 20); box(I(), [.76 + i * .165, 1.38 + r * .7 + h / 2, WZ + .24], [.13, h, .26], hex(['#e5342c', '#2a62dc', '#f5b82e', '#2f9c58', '#8a4fd0', '#fbf3e4'][(i * 5 + r) % 6]), 0, .015); } }
    const E = mul(T(-.42, 0, -.3), RY(.10)); for (const s of [-.55, .55]) limb(E, [s * 1.15, 0, .12], [s * .75, 2.75, -.06], .035, .03, C.oakD); limb(E, [0, 0, -.8], [0, 2.6, -.1], .03, .03, C.oakD); box(E, [0, .72, .1], [1.6, .07, .2], C.oakD, 0, .02); box(E, [0, 1.56, .04], [1.62, 1.62, .05], hex('#fffdf6'), 0, .01, .12); out.board = [[-.76, 2.32, .075], [.76, 2.32, .075], [-.76, .80, .075]].map(p => pt(E, p));
    const p = person(PSY, { pos: [.98, 0, .25], yaw: -.75, t, id: 2, look: [-.2 + .5 * ease(prog(t, e.brain - .9, e.brain - .5)), 0], talk: t > e.brain - .7, hL: [-.26, .62 + .06 * Math.sin(t * 6), .36], hR: [.2, .28, .26] }); limb(p.B, [-.24, .60 + .06 * Math.sin(t * 6), .34], [-.36, .78 + .06 * Math.sin(t * 6), .5], .016, .012, C.yel);
    out.cam = { eye: [lerp(.6, .0, u), 1.75, lerp(5.7, 5.2, u)], at: [.02, 1.5, -.2], fov: .80, focus: 5.4, dof: .012, shc: [0, 1, -1] }; out.sc = 'shep'; return out; }
  if (t >= e.brain && t < e.face - .05) { // beynin kurduğu üç boyut
    shop(t); table('L', POSL, 0, C.red); table('R', POSR, 0, C.blue); const k = ease(prog(t, e.depth - .15, e.far + .15)), v = prog(t, e.far, e.face); people(t, { look: [.2, .1] }, { look: [-.2, .1] }); cat(t);
    const c1 = orbit(-.50 - .10 * v, .98, 11, [-.38, .3, -.62], .60); const m = camMix(MAIN, c1, k); m.shc = [0, 1, -1]; out.cam = m; const u = prog(t, e.brain, e.depth); if (k == 0) crop(540, 800, lerp(1.05, 1, u)); else crop(540, lerp(800, 960, k), 1, 540, 800); out.sc = 'brain'; out.k = k; return out; }
  if (t >= e.face - .05) { shop(t); const u = prog(t, e.face, e.back), nay = t > e.no - .05, sh = nay ? Math.sin(t * 12) * .28 : 0; const pa = person(MA, { pos: [-.44, 0, .9], yaw: .16, t, id: 1, talk: t < e.no, look: [nay ? sh : .02, .02], hL: [-.42, nay ? .52 : .3, .2], hR: [.36, .52 + g, .24], tilt: nay ? .1 : 0 }), pb = person(MB, { pos: [.44, 0, .85], yaw: -.16, t, id: 4, talk: nay, look: [nay ? -sh : -.25, .02], hL: [-.34, nay ? .52 - g : .25, .24], hR: [.42, nay ? .52 : .3, .2], tilt: nay ? -.1 : 0 }); apron(pa, hex('#c8452f')); apron(pb, hex('#2a62dc'));
    out.cam = { eye: [lerp(-.4, .35, u), 1.62, lerp(4.5, 4.05, u)], at: [0, 1.36, .4], fov: .78, focus: 3.5, dof: .025, shc: [0, 1, -1] }; out.sc = 'face'; return out; }
  // tablanın kalkması, dönmesi, oturması ve ölçüler
  shop(t); table('L', POSL, 0, null); table('R', POSR, 0, C.blue); const f = flight(t); if (t >= e.land) { f.q = PUT(); f.y = HT + TH; } const h0 = SID; const key = slab(q3(f.q, f.y), TH, C.red); out.f = f;
  const air = t < e.land, jy = .14 * Math.sin(clamp(prog(t, e.land, e.land + .3)) * Math.PI);
  people(t, { hop: jy, wow: t > e.lift, hL: air ? [-.30, .80 + g, .2] : [-.3, .5 + g, .25], hR: air ? [.32, .84 - g, .24] : [.3, .5 - g, .25], look: air ? [.35, -.2] : [.5, 0] }, { hop: jy, wow: t > e.lift, hL: air ? [-.32, .80 + g, .2] : [-.32, .9 + g, .1], hR: air ? [.32, .74 - g, .2] : [.32, .9 - g, .1], look: air ? [-.3 + .3 * f.rot, -.2] : [0, .2] }); cat(t);
  if (air) { const u = ease(prog(t, e.lift - .5, e.r0)), v = ease(prog(t, e.r1 - .2, e.land)); crop(lerp(lerp(540, 400, u), 720, v), 800, lerp(lerp(1, 1.16, u), 1.32, v), 540, lerp(lerp(800, 850, u), 875, v)); out.sc = 'fly'; }
  else if (t < e.why - .08) { const u = prog(t, e.land, e.why); crop(765, 800, lerp(1.45, 1.53, outCubic(u)), 540, 880); out.sc = 'fit'; }
  else { const u = prog(t, e.why, e.sh); crop(540, 800, lerp(1.0, 1.05, u)); out.sc = 'meas'; }
  return out;
}
// --- üst katman ---
const cp = ([x, y]) => [((x / W * 2 - 1) * CROP[0] + CROP[12] + 1) * W / 2, (1 - ((1 - y / H * 2) * CROP[5] + CROP[13])) * H / 2];
function outline(q, { a = 1, w = 11, col = '#FFC21A', dash = null, off = 0, fill = null } = {}) { const g = G2, P = quad(q).map(cp); g.save(); g.globalAlpha = a; g.lineJoin = 'round'; g.beginPath(); P.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (dash) { g.setLineDash(dash); g.lineDashOffset = off; } g.strokeStyle = 'rgba(28,18,8,.75)'; g.lineWidth = w + 9; g.stroke(); g.strokeStyle = col; g.lineWidth = w; g.stroke(); g.restore(); return P; }
function arrow(A, B, k, col, w = 15, two = true) { if (k <= 0) return; const g = G2, m = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], a = two ? [lerp(m[0], A[0], k), lerp(m[1], A[1], k)] : A, b = two ? [lerp(m[0], B[0], k), lerp(m[1], B[1], k)] : [lerp(A[0], B[0], k), lerp(A[1], B[1], k)], an = Math.atan2(b[1] - a[1], b[0] - a[0]); g.save(); g.lineCap = g.lineJoin = 'round'; for (const [c, lw] of [['rgba(28,18,8,.85)', w + 12], [col, w]]) { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); g.moveTo(...a); g.lineTo(...b); const hd = (p, s) => { for (const q of [-.6, .6]) { g.moveTo(...p); g.lineTo(p[0] - s * Math.cos(an + q) * 36, p[1] - s * Math.sin(an + q) * 36); } }; hd(b, 1); if (two) hd(a, -1); g.stroke(); } g.restore(); }
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
function lab(s, x, y, size, rot, k) { if (k <= 0) return; const g = G2; g.save(); g.translate(x, y); g.rotate(rot); pill(s, 0, 0, size, '#1c1208', '#FFC21A', k); g.restore(); }
// ölçü: kenarın dışına kaydırılmış ok + ekrandan hesaplanan piksel değeri
function ruler(P, i, j, k, name) { const A = P[i], B = P[j], c = P.reduce((s, p) => [s[0] + p[0] / 4, s[1] + p[1] / 4], [0, 0]), m = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2]; let n = [-(B[1] - A[1]), B[0] - A[0]]; const L = Math.hypot(...n); n = [n[0] / L, n[1] / L]; if ((m[0] - c[0]) * n[0] + (m[1] - c[1]) * n[1] < 0) n = [-n[0], -n[1]];
  arrow(A, B, k, '#fff', 11); let an = Math.atan2(B[1] - A[1], B[0] - A[0]); if (an > Math.PI / 2) an -= Math.PI; if (an <= -Math.PI / 2) an += Math.PI; lab(String(Math.round(dist(A, B) / CZ * k)), m[0], m[1], 42, an, k); }
function drawing(board, t) { const [A, B, D] = board.map(project), g = G2, k = prog(t, K.sh + .1, K.brain - .7); g.save(); g.setTransform((B[0] - A[0]) / 1000, (B[1] - A[1]) / 1000, (D[0] - A[0]) / 1000, (D[1] - A[1]) / 1000, A[0], A[1]); const mp = ([x, y]) => [x * .93 - 2, (y - 560) * .93 + 170]; let tip = null; const seg = [];
  for (const [q, c] of [[POSL, '#e5342c'], [POSR, '#2a62dc']]) { const P = quad(q); const kk = clamp((k - (q == POSR ? .5 : 0)) * 2); if (kk > .75) { g.globalAlpha = clamp((kk - .75) * 4) * .9; g.fillStyle = c; g.beginPath(); P.map(mp).forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.fill(); g.globalAlpha = 1; } for (let i = 0; i < 4; i++) seg.push([mp(P[i]), mp(P[(i + 1) % 4])]); for (const i of [0, 1, 2, 3]) { const hid = (q == POSL && i == 3 && 0) ; const p = P[i]; const far = p[1] == Math.min(...P.map(z => z[1])); if (!far && !hid) seg.push([mp(p), mp([p[0], p[1] + 165])]); } }
  g.strokeStyle = '#2b2a33'; g.lineWidth = 13; g.lineCap = 'round'; const n = k * seg.length; seg.forEach(([a, b], i) => { const u = clamp(n - i); if (u <= 0) return; const e = [lerp(a[0], b[0], u), lerp(a[1], b[1], u)]; g.beginPath(); g.moveTo(...a); g.lineTo(...e); g.stroke(); if (u < 1) tip = e; });
  if (tip) { g.save(); g.translate(...tip); g.rotate(.7 + .08 * Math.sin(t * 30)); g.fillStyle = '#f3d7a4'; g.beginPath(); g.moveTo(0, 0); g.lineTo(-20, -52); g.lineTo(20, -52); g.fill(); g.fillStyle = '#2b2a33'; g.beginPath(); g.moveTo(0, 0); g.lineTo(-8, -20); g.lineTo(8, -20); g.fill(); g.fillStyle = '#f5b82e'; g.fillRect(-20, -230, 40, 178); g.fillStyle = '#e0528c'; g.fillRect(-20, -262, 40, 34); g.restore(); } g.restore(); }
function overlay(t, s) { const g = G2, e = K, pop = (a, d = .25) => back(clamp(prog(t, a, a + d)));
  if (s.sc == 'open' || t > e.end - .3) { const o = s.sc == 'open' ? 1 : prog(t, e.end - .3, e.end - .1), b = 1 + .05 * Math.sin(clamp(prog(t, .2, .5)) * Math.PI) * (s.sc == 'open' ? 1 : 0); txt('Hangisi', W / 2, 232, 124, '#fff', { st: 24, a: o, sc: b }); txt('daha uzun?', W / 2, 364, 124, '#FFC21A', { st: 24, a: o, sc: b }); }
  if (s.sc == 'pR') txt('KIRMIZI?', W / 2, 232, 128, '#ff5a4e', { st: 28, sc: pop(e.kr - .06), rot: -.04 });
  if (s.sc == 'pB') txt('MAVİ?', W / 2, 232, 128, '#7db0ff', { st: 28, sc: pop(e.mv - .08), rot: .04 });
  if (s.sc == 'pick') { if (t < SC[2] - .05) { txt('Birini seç!', W / 2, 262, 124, '#FFC21A', { st: 24, sc: pop(e.pick - .08) }); const p = 1 - prog(t, e.sec, SC[2] - .08); g.save(); g.lineCap = 'round'; g.lineWidth = 34; g.strokeStyle = 'rgba(28,18,8,.8)'; g.beginPath(); g.moveTo(230, 382); g.lineTo(850, 382); g.stroke(); if (p > .01) { g.lineWidth = 20; g.strokeStyle = '#FFC21A'; g.beginPath(); g.moveTo(230, 382); g.lineTo(230 + 620 * p, 382); g.stroke(); } g.restore();
      const a = cp([250, 836]), b = cp([765, 880]); txt('1', a[0], a[1], 150, '#fff', { st: 24, sc: pop(e.pick + .1) * (1 + .06 * Math.sin(t * 8)) }); txt('2', b[0], b[1], 150, '#fff', { st: 24, sc: pop(e.pick + .22) * (1 + .06 * Math.sin(t * 8 + 3)) }); } }
  if (s.sc == 'fly') { const k = s.f.up; if (k > .02) outline(s.f.q, { a: clamp(k * 2) }); if (t > e.lift) outline(POSL, { a: .9, w: 7, dash: [26, 20], off: -t * 60, col: '#fff' }); if (t > e.r0 - .25 && t < e.drop + .1) pill('SADECE DÖNÜYOR', W / 2, 300, 58, '#1c1208', '#FFC21A', pop(e.r0 - .22)); }
  if (s.sc == 'fit') { const u = prog(t, e.land, e.land + .5), w = 11 + 16 * (1 - u); outline(PUT(), { w }); txt('Tıpatıp!', W / 2, 232, 132, '#FFC21A', { st: 28, sc: pop(e.land + .06), rot: -.04 }); const c = cp(PUT()); g.save(); g.strokeStyle = `rgba(255,194,26,${1 - u})`; g.lineWidth = 12; g.lineCap = 'round'; for (let i = 0; i < 14; i++) { const a = i / 14 * 2 * Math.PI, r0 = 330 + 130 * u; g.beginPath(); g.moveTo(c[0] + Math.cos(a) * r0 * 1.15, c[1] + Math.sin(a) * r0 * .8); g.lineTo(c[0] + Math.cos(a) * (r0 + 60) * 1.15, c[1] + Math.sin(a) * (r0 + 60) * .8); g.stroke(); } g.restore(); }
  if (s.sc == 'meas') { const A = outline(POSL, { fill: 'rgba(229,52,44,.25)' }), B = outline(PUT()); pill('EKRANDAKİ ÖLÇÜ (PİKSEL)', W / 2, 212, 44, '#fff', '#1c1208', pop(e.why - .05)); const kb = clamp(prog(t, e.boy - .08, e.boy + .3)), ke = clamp(prog(t, e.en - .08, e.en + .25));
    const item = (n, a, x) => { const k = pop(a - .08); pill((t > a - .08 ? '✓ ' : '') + n, x, 330, 54, '#27B565', '#fff', k); }; item('BOY', e.boy, 250); item('EN', e.en, 505); item('ŞEKİL', e.sek, 785);
    if (kb > 0) { ruler(A, 1, 2, outCubic(kb)); ruler(B, 1, 2, outCubic(kb)); } if (ke > 0) { ruler(A, 0, 1, outCubic(ke)); ruler(B, 0, 1, outCubic(ke)); }
    if (t > e.sek - .05) { const k = ease(prog(t, e.sek - .05, e.same)), P = PUT(); if (k < 1) outline([lerp(POSL[0], P[0], k), lerp(POSL[1], P[1], k) - 60 * Math.sin(k * Math.PI), lerp(POSL[2], P[2], k)], { col: '#7dff9f', w: 14, fill: 'rgba(125,255,159,.25)' }); else outline(P, { col: '#7dff9f', w: 14 + 10 * (1 - prog(t, e.same, e.same + .3)), fill: 'rgba(125,255,159,.25)' }); } }
  if (s.sc == 'shep') { drawing(s.board, t); pill('ROGER SHEPARD', W / 2, 236, 62, '#fff', '#1c1208', pop(at('Roger', 4) - .1, .3)); pill('1990', W / 2, 356, 62, '#E2342C', '#fff', pop(at('1990', 4), .3)); }
  if (s.sc == 'brain') { if (s.k == 0) { outline(POSL, { w: 7, a: .8 }); outline(POSR, { w: 7, a: .8 }); pill('DÜZ EKRAN', W / 2, 250, 66, '#fff', '#1c1208', pop(e.brain + .02)); } else { pill('BEYNİNİN KURDUĞU DERİNLİK', W / 2, 250, 48, '#1c1208', '#FFC21A', pop(e.depth)); const Q = q3(POSL, HT).map(project), k = outCubic(prog(t, e.far - .02, e.exp + .5)); if (s.k > .9) arrow([(Q[0][0] + Q[1][0]) / 2, (Q[0][1] + Q[1][1]) / 2], [(Q[2][0] + Q[3][0]) / 2, (Q[2][1] + Q[3][1]) / 2], k, '#FFC21A', 20, false); } }
  if (s.sc == 'face' && t > e.no - .05) txt('Yine kanarsın!', W / 2, 262, 116, '#FFC21A', { st: 24, sc: pop(e.no - .05), rot: -.03 });
  if (s.sc == 'last') { if (t < e.last - .05) txt('Bir daha bak', W / 2, 262, 124, '#FFC21A', { st: 24, sc: pop(e.basa - .1) }); else if (t < e.end - .3) { txt('İlk seçimin?', W / 2, 262, 124, '#fff', { st: 24, sc: pop(e.last - .04) }); const a = cp([250, 836]), b = cp([765, 880]); if (t > e.lk - .05) pill('KIRMIZI', a[0] + 6, a[1], 54, '#fff', '#c1261f', pop(e.lk - .05) * (1 + .05 * Math.sin(t * 9))); if (t > e.lm - .05) pill('MAVİ', b[0], b[1], 54, '#fff', '#2a62dc', pop(e.lm - .05) * (1 + .05 * Math.sin(t * 9 + 3))); if (t > e.yaz - .05) pill('YORUMLARA YAZ', W / 2, 390, 54, '#E2342C', '#fff', pop(e.yaz - .05)); }
    if (t > e.basa && t < e.basa + .75) { const k = Math.sin(prog(t, e.basa, e.basa + .75) * Math.PI); g.save(); g.globalAlpha = k; g.translate(W / 2 - 12 * Math.sin(t * 20), 420); g.fillStyle = '#fff'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 24; for (const x of [-95, 15]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 95, -68); g.lineTo(x + 95, 68); g.closePath(); g.fill(); } g.restore(); } }
  captions(t); }
function render(t) { const fr = Math.round(t * 30), s = shot(t); const c = K.back - .03; let gli = clamp(1 - Math.abs(t - c) / .16) * .8; draw(s.cam, { fr, glitch: gli }); for (const k in GEO) if (k.startsWith('slab')) { gl.deleteVertexArray(GEO[k].vao); gl.deleteBuffer(GEO[k].inst); delete GEO[k]; }
  G2.setTransform(1, 0, 0, 1, 0, 0); G2.clearRect(0, 0, W, H); overlay(t, s); }
