// "Gözündeki delik" — kör nokta testi. Artı ile kafa arası sabit; ölçü render sonunda konsola yazılır.
// Kör nokta: bakış noktasının şakak tarafında ~12-15°, ~5,5° geniş, 7,5° yüksek.
'use strict';
const C = { wall: hex('#2fa59b'), cream: hex('#fff3dc'), gold: hex('#f0a81c'), red: hex('#e23b2e'), blk: hex('#1a1720'), white: hex('#fbf8f2'), iris: hex('#2f7fe6'), hedge: hex('#2f8048'), lawn: hex('#6fb84a'), path: hex('#e8cf9e'), pal: hex('#f6d9a8'), palw: hex('#6fa9d8'), roof: hex('#5a6d9c'), pink: hex('#f29bb0'), ret: hex('#e2614a'), nerve: hex('#ffcf5a'), puff: hex('#ffffff') };
const MAN = { skin: hex('#f0c09a'), hair: hex('#2b1a14'), top: hex('#7a3fc0'), pants: hex('#2c2440'), shoe: hex('#1d1a26'), h: 1.0, collar: hex('#ffffff'), beard: 1 };
const KING = { skin: hex('#edbd98'), hair: hex('#2a1812'), top: hex('#c4203a'), pants: hex('#f3ead8'), shoe: hex('#1d1a26'), h: 1.06, collar: hex('#ffffff'), long: 1 };
const GUIDE = { skin: hex('#f1c7a6'), hair: hex('#8a4420'), top: hex('#f5b41c'), pants: hex('#35507a'), shoe: hex('#f3efe6'), h: 1.0, long: 1, knit: 1 };
const LINE = [MAN, { ...MAN, top: hex('#2f7fe6'), hair: hex('#c9863a'), skin: hex('#e2ab82') }, { ...MAN, top: hex('#27a862'), hair: hex('#8d8a86'), beard: 0, long: 1 }, { ...MAN, top: hex('#f08a24'), hair: hex('#17110f'), skin: hex('#b97a52'), beard: 1 }];
let K = {}, HS = null;
// --- kafayı yok etme: person() çizerken baş parçalarını ölçekler ---
const put0 = put;
put = function (k, m, c, mat = 0, glow = 0) { if (HS && m[13] > HS.y) { if (HS.k < .02) return; m = mul(T(...HS.c), S(HS.k), T(...scl(HS.c, -1)), m); } put0(k, m, c, mat, glow); };
function man(o, q, k = 1) { const h = o.h*(q.sc || 1), y0 = (q.pos[1] || 0)+(q.up || 0); HS = { y: y0+h*1.445, c: [q.pos[0], y0+h*1.60, q.pos[2]], k }; const r = person(o, q); const c = HS.c; HS = null; return { ...r, c }; }
function puff(p, t, t0, s = 1) { const u = prog(t, t0, t0+.5); if (u <= 0 || u >= 1) return; for (let i = 0; i < 11; i++) { const a = i*2.4, r = (.10+.34*outCubic(u))*s; ball(I(), [p[0]+Math.cos(a)*r, p[1]+Math.sin(a)*r*.9, p[2]+.05+.1*Math.sin(i*5)], .13*s*(1-u)*(.7+.5*rnd(i)), C.puff, 0, .25); } }
function setup(d) {
  DATA = d; WORDS = d.words; SC = d.s; initGL(document.getElementById('gl')); G2 = document.getElementById('ov').getContext('2d');
  K = { delik: at('delik', 0), hic: at('hiç', 0), king: SC[1]-.06, char: at('kralı', 1), tek: at('tek', 1)-.06, kap: at('kapatıp', 1), kars: at('karşısındakilerin', 1)-.05, kafa: at('kafasını', 1), yok: at('yok', 1), test: SC[2]-.06, sol: at('sol', 2), arti: at('soldaki', 2), tel: at('telefonu', 3), yak: at('yavaşça', 3), kay: at('kaybolacak', 3), kayE: at('kaybolacak', 3, 't1'), why: SC[4]-.06, sinir: at('sinirinin', 4), in: at('yerde', 4)-.35, isik: at('ışığı', 4), hyok: at('hücre', 4), brain: SC[5]-.06, boya: at('çevredeki', 5)-.1, boyE: at('boyuyor', 5, 't1'), obur: at('öbür', 5)-.08, tam: at('tamamlıyor', 5), rev: SC[6]-.06, sag: at('sağ', 6), kfs: at('adamın', 6), kay2: at('artı', 6), end0: SC[7]-.06, hang: at('hangisi', 7), yor: at('yorumlara', 7), end: d.total };
  buildCaptions(); CAPS.forEach(c => c.t1 = Math.min(c.t1, c[c.length-1].t1+.45));
}
// --- göz karakteri --- g: [yaw,pitch] bakış
function eyeball(p, r, t, g, o = {}) { const M = mul(T(...p), S(r)), E = mul(M, RY(g[0]), RX(g[1])), w = o.walk || 0;
  ball(E, [0,0,0], 1, C.white, 0, .10); ball(E, [0,0,.80], [.50,.50,.262], C.iris, 4, .10); for (let k = 0; k < 18; k++) { const a = k*Math.PI/9; limb(E, [Math.cos(a)*.22,Math.sin(a)*.22,1.028], [Math.cos(a)*.40,Math.sin(a)*.40,.965], .016, .012, hex('#8cc4ff'), 4); }
  put(cyl(.96), mul(E, T(0,0,.95), RX(Math.PI/2), S(.235,.125,.235)), C.blk, 4); ball(E, [.10,.13,1.05], [.075,.075,.03], [1,1,1], 4, .8); put(torus(.09), mul(E, T(0,0,.862), S(.50,.50,.4)), hex('#1c4fa8'));
  for (let k = 0; k < 6; k++) { const a = 2.2+k*.42; let q = null; for (let j = 0; j < 4; j++) { const b = 1.9-.2*j, aa = a+.12*Math.sin(j*2+k), n = [Math.sin(b)*Math.cos(aa), Math.sin(b)*Math.sin(aa), Math.cos(b)]; const s = scl(n, 1.0); if (q) limb(E, q, s, .014, .010, hex('#e8857c')); q = s; } }
  if (o.hole != null) { const H = mul(E, RY(.98), RX(-.10)), k = o.hole; ball(H, [0,0,.93], [.24*k,.24*k,.085], C.blk); put(torus(.22), mul(H, T(0,0,.975), S(.25*k,.25*k,.25)), C.ret); }
  if (o.lid != null) { const L = o.lid; for (const s of [1,-1]) { const a = s*lerp(1.28,.06,L); put(mesh('lid', () => grid(28, 8, (u, v) => { const a = u*2*Math.PI, b = v*Math.PI/2, q = [Math.sin(b)*Math.cos(a), Math.cos(b), Math.sin(b)*Math.sin(a)]; return [q, q]; })), mul(M, RY(g[0]*.5), RX(s > 0 ? -a+.75 : -a-.75+Math.PI), S(1.065)), hex('#f0b48f')); } }
  if (!o.noLeg) { for (const s of [-1,1]) { limb(M, [s*.36,-.86,0], [s*.38,-1.42,.02], .085, .075, hex('#f0b48f')); ball(M, [s*.38,-1.47,.10], [.15,.10,.25], C.red); const wv = Math.sin(t*5+s)*.18, el = [s*1.22,-.42,.12], hd = [s*1.46,-.10+wv,.32]; limb(M, [s*.93,-.25,.05], el, .07, .06, hex('#f0b48f')); limb(M, el, hd, .06, .055, hex('#f0b48f')); ball(M, hd, .115, C.cream); } }
  return E; }
// --- saray bahçesi ---
function garden(t) { box(I(), [0,-.06,-3], [40,.12,26], C.lawn, 1, .01); box(I(), [0,-.045,-2], [4.2,.12,22], C.path, 2, .01);
  for (const s of [-1,1]) { box(I(), [s*2.75,.32,-3], [.7,.75,9], C.hedge, 0, .10); for (let i = 0; i < 4; i++) { const x = s*2.75, z = 1-i*2.5; put(cyl(1), mul(T(x,.6,z), S(.10,.4,.10)), COL.wood); ball(I(), [x,1.25,z], .52, C.hedge); ball(I(), [x,1.95,z], .33, C.hedge); for (let k = 0; k < 7; k++) ball(I(), [x+Math.cos(k*2.4)*.47,1.25+Math.sin(k*1.7)*.36,z+.30+.1*Math.sin(k)], .06, [C.red,C.gold,C.white][k%3]); } conifer([s*4.8,0,-5], 1.35, s); conifer([s*5.6,0,-2.2], 1.1, s+2); }
  box(I(), [0,2.3,-9], [13,4.8,1.4], C.pal, 0, .04); for (let r = 0; r < 2; r++) for (let i = 0; i < 9; i++) { const x = (i-4)*1.35; if (r == 0 && i == 4) continue; box(I(), [x,1.35+r*1.95,-8.28], [.74,1.25,.10], C.cream, 0, .02); box(I(), [x,1.35+r*1.95,-8.22], [.56,1.06,.06], C.palw, 4, .01, .1); } box(I(), [0,1.1,-8.25], [1.1,2.2,.14], hex('#8a4a26'), 0, .03); box(I(), [0,4.75,-8.9], [13.4,.24,1.7], C.cream, 0, .04);
  put(prism(), mul(T(0,4.86,-9), S(13,1.5,1.5)), C.roof, 5); put(prism(), mul(T(0,4.86,-8.2), S(3.2,1.25,.5)), C.cream); limb(I(), [0,6.2,-9], [0,7.6,-9], .05, .04, COL.metal); for (let k = 0; k < 6; k++) box(I(), [.12+k*.16,7.25+.06*Math.sin(t*4*1-k*.8),-9], [.17,.55,.03], C.red, 0, .005); }
function crown(Hd) { const M = mul(Hd, T(0,.185,-.02), RX(-.12)); put(cyl(1.0), mul(M, S(.158,.075,.158)), C.gold, 4); for (let k = 0; k < 8; k++) { const a = k*Math.PI/4, x = Math.cos(a)*.15, z = Math.sin(a)*.15; put(cyl(.1), mul(M, T(x,.06,z), S(.045,.12,.045)), C.gold, 4); ball(M, [x,.19,z], .021, k % 2 ? C.red : C.white, 4); } ball(M, [0,.05,0], [.13,.10,.13], C.red); }
function king(q) { const P = person(KING, q); crown(P.Hd); for (const s of [-1,1]) for (let k = 0; k < 4; k++) ball(P.Hd, [s*(.185-.01*k),-.06-.085*k,.03+.012*Math.sin(k*2)], [.062,.055,.07], KING.hair); put(cyl(.52), mul(P.B, T(0,-.66,-.11), S(.40,1.24,.24)), hex('#a3142e')); for (let k = 0; k < 9; k++) { const a = -Math.PI*.05-k*(Math.PI*.9/8); ball(P.B, [Math.cos(a)*.42,-.62,-.11+Math.sin(a)*.26], .055, C.white); } ball(P.B, [0,.36,.175], [.05,.06,.02], C.gold, 4); limb(P.B, [-.10,.56,.12], [0,.38,.18], .012, .012, C.gold, 4); limb(P.B, [.10,.56,.12], [0,.38,.18], .012, .012, C.gold, 4); ball(P.Hd, [0,-.062,.195], [.05,.010,.015], KING.hair); return P; }
function wink(Hd, s, o) { ball(Hd, [s*.072,.012,.178], [.044,.050,.026], o.skin); limb(Hd, [s*.072-.032,.004,.200], [s*.072+.032,.004,.200], .006, .006, o.hair); }
// --- test duvarı --- kamera sabit: 1 birim = 425 px
const TX = { cross: -1.0, man: .86, y: 1.585 }, TCAM = { eye: [0,.645,8.85], at: [0,.645,0], fov: .5, focus: 8.8, dof: 0, shc: [0,1,0] };
function cross3(k = 1, c = C.white) { if (k < .02) return; const M = mul(T(TX.cross,TX.y,0), S(k)); box(M, [0,0,0], [.31,.10,.06], c, 0, .015, 1); box(M, [0,0,0], [.10,.31,.06], c, 0, .015, 1); }
function wall() { box(I(), [0,1,-5.2], [22,18,.2], C.wall, 0, .02); }
function phone(M, p, lit = 1) { box(M, p, [.20,.36,.028], C.blk, 4, .012); box(M, [p[0],p[1],p[2]-.016], [.17,.32,.008], hex('#ffffff'), 0, .003, .5*lit); box(M, [p[0]+.05,p[1]+.12,p[2]+.017], [.05,.07,.01], hex('#3a3a46'), 4, .004); }
function testWorld(t, o) { wall(); cross3(o.ck ?? 1); put(cyl(1), mul(T(TX.man,-.30,0), S(.34,.30,.34)), C.cream); put(torus(.08), mul(T(TX.man,0,0), RX(Math.PI/2), S(.34)), C.gold);
  const m = man(MAN, { pos: [TX.man,0,0], yaw: -.10, t: t*.6, id: 2, look: [0,0], hL: [-.27,.05,.10], hR: [.27,.05,.10] }, o.hk ?? 1);
  if (o.guide != null) { const near = o.near, lf = o.left, cov = o.cover, hd = [lf ? .085 : -.085, .85, .255], rest = [lf ? .30 : -.30,.10,.12], ph = [lf ? -.04 : .04, .80, lerp(.47,.30,near)], h1 = mix3(rest, hd, cov);
    const g = person(GUIDE, { pos: [-.42,-1.30+o.guide,.55], yaw: .62, t, id: 1, sc: 1.15, look: [0,0], lean: lerp(-.13,.20,near), hL: lf ? ph : h1, hR: lf ? h1 : ph }); phone(g.B, [ph[0]*.3, ph[1]+.05, ph[2]+.075]); }
  return m; }
// --- beyin karakteri ---
function brain(p, t, s, roll) { const M = mul(T(...p), RZ(Math.sin(t*6)*.05), S(s)); ball(M, [0,.62,0], [.40,.32,.32], C.pink); for (let k = 0; k < 26; k++) { const a = k*2.4, y = 1-(k+.5)/26*1.55, r = Math.sqrt(Math.max(0, 1-y*y)); const q = [Math.cos(a)*r*.36, .62+y*.29, Math.sin(a)*r*.29]; if (q[2] > .2 && Math.abs(q[1]-.60) < .13 && Math.abs(q[0]) < .22) continue; ball(M, q, [.105,.085,.10], scl(C.pink, k % 2 ? 1.04 : .92)); }
  for (const e of [-1,1]) { ball(M, [e*.11,.62,.31], [.085,.10,.05], [1,1,1], 4, .2); ball(M, [e*.11+.025,.65,.355], [.04,.05,.02], C.blk, 4); limb(M, [e*.15,.36,0], [e*.16,.06,.02], .05, .045, C.pink); ball(M, [e*.16,.04,.06], [.08,.05,.13], C.gold); } ball(M, [0,.49,.31], [.06,.022,.02], hex('#8e2f45'));
  const h = pt(I(), roll), loc = [(h[0]-p[0])/s, (h[1]-p[1])/s, (h[2]-p[2])/s], hand = add([.36,.60,.05], scl(norm(sub(loc, [.36,.60,.05])), .24)); limb(M, [.34,.55,.05], hand, .05, .045, C.pink); ball(M, hand, .07, C.pink); limb(M, [-.36,.55,.05], [-.52,.40+.05*Math.sin(t*6),.15], .05, .045, C.pink); ball(M, [-.52,.40+.05*Math.sin(t*6),.15], .07, C.pink);
  limb(M, hand, loc, .022, .022, COL.wood); }
// --- gözün içi ---
const ER = 2.6, EC = [0,2.35,0], HD = norm([.30,-.05,-.95]), CELLS = [];
for (let i = 0; i < 620; i++) { const z = -(i+.5)/620*.985, r = Math.sqrt(1-z*z), a = i*2.39996, d = [Math.cos(a)*r, Math.sin(a)*r, z]; if (dot(d, HD) < .976) CELLS.push(d); }
function inside(t) { put(mesh('bowl', () => grid(48, 24, (u, v) => { const a = u*2*Math.PI, b = Math.PI/2+v*Math.PI/2, q = [Math.sin(b)*Math.cos(a), Math.sin(b)*Math.sin(a), Math.cos(b)]; return [q, scl(q, -1)]; })), mul(T(...EC), S(ER+.05)), C.ret, 0, .12); put(torus(.06), mul(T(...EC), S(ER+.05)), C.cream);
  CELLS.forEach((d, i) => { const p = scl(d, ER), hit = Math.pow(Math.max(0, Math.sin(t*3.2+rnd(i)*6.28)), 6), c = [hex('#ff8a4a'),hex('#7bd87a'),hex('#6fb4ff')][i % 3]; const M = T(...EC); limb(M, p, scl(d, ER-.17), .062, .045, c, 0); ball(M, scl(d, ER-.19), .058, mix3(c, [1,1,1], .35*hit), 4, .15+.8*hit); });
  const h = scl(HD, ER), M = mul(T(...add(EC, h)), RY(Math.atan2(HD[0], HD[2])), RX(-Math.asin(HD[1]))); ball(M, [0,0,.0], [.47,.47,.10], C.blk); put(torus(.13), mul(M, T(0,0,-.10), S(.50,.50,.5)), C.nerve, 0, .25); for (let k = 0; k < 14; k++) { const a = k*Math.PI*2/14+.1*Math.sin(t+k); limb(M, [Math.cos(a)*.47,Math.sin(a)*.47,-.12], [Math.cos(a)*.12,Math.sin(a)*.12,.02], .035, .02, C.nerve, 0, .2); }
  for (let i = 0; i < 46; i++) { const u = (t*1.5+rnd(i)) % 1, inH = i % 4 == 0, d = inH ? norm(add(HD, [(rnd(i+9)-.5)*.16,(rnd(i+19)-.5)*.16,0])) : CELLS[Math.floor(rnd(i+5)*CELLS.length)], p1 = add(EC, scl(d, inH ? ER+.25 : ER-.2)), p0 = add(EC, [d[0]*.5,d[1]*.5,4.2]), p = mix3(p0, p1, u); if (p[2] > lerp(5.4, 1.9, ease(prog(t, K.in, K.brain)))-2.3) continue; ball(I(), p, inH && u > .9 ? .055*(1-u)*10 : .055, hex('#fff2a8'), 4, 1); limb(I(), mix3(p0, p1, Math.max(0, u-.06)), p, .012, .03, hex('#ffe26a'), 4, 1); } return add(EC, h); }
// --- çekimler ---
const OCAM = { eye: [0,1.75,7.2], at: [0,1.62,0], fov: .60, focus: 7.0, dof: .035, shc: [0,1,-2] };
function opener(q) { garden(q); // q=0'da sürekli; göz deliğe bakmaya çalışır, delik de onunla döner
  const j = Math.abs(Math.sin(q*5))*.13*(1-ease(prog(Math.abs(q), .9, 1.5))), turn = .32*Math.sin(q*3.3)-.34, bl = Math.pow(Math.max(0, Math.sin(q*2.3+4.2)), 40);
  put(cyl(1), mul(T(0,-.02,0), S(1.0,.26,1.0)), C.cream); put(torus(.06), mul(T(0,.24,0), RX(Math.PI/2), S(1.0)), C.gold);
  const E = eyeball([0,1.62+j,0], .84, q, [turn,.10*Math.sin(q*2.6)], { hole: 1+.10*Math.sin(q*9), lid: bl*.9 }), h = pt(mul(E, RY(.98), RX(-.10)), [0,0,1.0]);
  return { cam: { ...OCAM, eye: [.55*Math.sin(q*.7),1.75,7.2-.5*Math.sin(Math.min(1, Math.abs(q)/2.4)*Math.PI/2)**2] }, open: 1, hole: h }; }
function shot(t) { const e = K;
  if (t < e.king) return opener(t);
  if (t < e.kars) { garden(t); const u = ease(prog(t, e.king, e.kars)), cv = ease(prog(t, e.kap-.35, e.kap+.05)), w = Math.sin(t*2.6);
    const P = king({ pos: [0,0,0], yaw: .10+.06*w, t, id: 3, look: [.05*w,-.02], hR: mix3([.36,.22,.22], [.085,.875,.245], cv), hL: mix3([-.40,.50+.06*w,.22], [-.36,.18,.2], cv) }); 
    man(LINE[1], { pos: [-1.35,0,-2.3], yaw: .4, t, id: 4 }); man(LINE[2], { pos: [1.3,0,-2.6], yaw: -.4, t, id: 5 });
    return { cam: { ...camMix({ eye: [.9,1.75,5.0], at: [0,1.30,0], fov: .60, focus: 5, dof: .04 }, { eye: [-.15,1.75,3.45], at: [0,1.42,0], fov: .60, focus: 3.4, dof: .045 }, u), shc: [0,1,-2] }, king: P.head }; }
  if (t < e.test) { garden(t); const hs = [e.kafa-.05, e.kafa+.28, e.yok, e.yok+.28], heads = []; // sırayla kafalar gider
    LINE.forEach((o, i) => { const x = [-.35,.42,1.12,-1.08][i], z = [-.6,-.75,-.5,-.7][i], k = 1-back(clamp(prog(t, hs[i], hs[i]+.16))), pn = t > hs[i]+.25; const m = man(o, { pos: [x,0,z], yaw: -x*.15, t: t+i, id: i, look: [-.05,-.03], up: pn ? Math.abs(Math.sin((t+i)*9))*.05 : 0, hL: pn ? [-.34,.60+.05*Math.sin(t*15+i),.22] : null, hR: pn ? [.34,.60-.05*Math.sin(t*15+i),.22] : null }, Math.max(0, k)); puff(m.c, t, hs[i], 1.1); });
    const u = ease(prog(t, e.kars, e.test)); king({ pos: [-.38,-.45,2.6], yaw: Math.PI-.42, t, id: 3, sc: .95, look: [0,0], hR: [.085,.875,.245], hL: [-.38,.55,.30] });
    return { cam: { eye: [lerp(.5,.15,u),1.95,lerp(6.4,5.9,u)], at: [.12,1.22,-.5], fov: .60, focus: 6.4, dof: .03, shc: [0,1,-1] }, line: 1 }; }
  if (t < e.why) { const cov = ease(prog(t, e.sol, e.sol+.45)), near = ease(prog(t, e.yak, e.kayE+1.6)), inn = back(clamp(prog(t, e.test, e.test+.35)));
    testWorld(t, { guide: -1.3*(1-inn), cover: cov, near, left: 1, ck: back(clamp(prog(t, e.test, e.test+.3))) }); return { cam: TCAM, test: 1, near }; }
  if (t < e.in) { const u = ease(prog(t, e.why, e.in)); box(I(), [0,2,-4], [20,14,.2], hex('#3f3a8c'), 0, .02); // yandan göz + sinir
    const E = eyeball([-.26,1.85,0], .62, t, [-.98+.10*Math.sin(t*4),0], { noLeg: 1 }), N = mul(E, RY(2.86)); let p = [0,0,.92]; for (let k = 0; k < 14; k++) { const q = [.05*Math.sin(k*.6+t*4)*k*.12, -.02*k, .92+.13*(k+1)]; limb(N, p, q, .20-.004*k, .20-.004*k, C.nerve, 0); ball(N, q, .196-.004*k, C.nerve); if (k % 2) ball(N, [q[0],q[1]+.02,q[2]], [.215,.215,.03], hex('#e8a83a')); p = q; }
    const sp = (t*2.2) % 1; for (let k = 0; k < 3; k++) { const z = 1.0+((sp+k/3) % 1)*1.75; ball(N, [0,.17-.1*(z-1),z], .075, [1,1,1], 4, 1); } put(torus(.18), mul(N, T(0,0,.97), S(.27,.27,.3)), C.ret);
    return { cam: { eye: [lerp(.5,1.0,u),2.1,lerp(7.2,6.0,u)], at: [lerp(.1,.45,u),1.85,0], fov: .60, focus: 6.4, dof: .02, shc: [0,1,0] }, side: pt(N, [0,0,1.25]) }; }
  if (t < e.brain) { const h = inside(t), u = ease(prog(t, e.in, e.brain)); return { cam: { eye: [lerp(-.3,.35,u),lerp(2.5,2.4,u),lerp(5.4,1.9,u)], at: mix3([.25,2.35,-1.5], h, u), fov: .72, focus: lerp(7.2,4.2,u), dof: .03, shc: [0,2,0] }, ins: h }; }
  if (t < e.rev) { wall(); const pr = prog(t, e.boya, e.boyE-.1), bk = back(clamp(prog(t, e.tam-.05, e.tam+.2))), hk = t < e.tam-.05 ? 0 : bk, c = [.45,1.60,.12], R = .36, n = 44;
    put(cyl(1), mul(T(.45,-.30,0), S(.40,.30,.40)), C.cream); man(MAN, { pos: [.45,0,-.12], yaw: -.08, t, id: 2, look: [0,0], hL: [-.40,.42+.05*Math.sin(t*8),.2], hR: [.40,.42-.05*Math.sin(t*8),.2] }, hk); puff([.45,1.6,.05], t, e.tam-.05, 1.2);
    const row = pr*n; for (let i = 0; i < n; i++) if (i >= row) { const y = R-(i+.5)*2*R/n, w = Math.sqrt(Math.max(0, R*R-y*y)); box(I(), [c[0],c[1]+y,c[2]], [w*2,2*R/n+.002,.02], C.blk, 0, .002); }
    const ry = c[1]+R-pr*2*R, rx = c[0]+Math.sin(t*17)*.17*(pr > 0 && pr < 1), out = ease(prog(t, e.boyE, e.obur+.3)), roll = [rx-.62*out,ry+.10*out,.26]; put(cyl(1), mul(T(roll[0]-.17,roll[1],roll[2]), RZ(-Math.PI/2), S(.065,.34,.065)), scl(C.wall, 1.15)); box(I(), [-.62,-.10,.5], [.95,1.10,.7], C.gold, 0, .04); brain([-.62,.45,.5], t, 1.05, roll);
    const eg = back(clamp(prog(t, e.obur, e.obur+.35))); if (t > e.obur) { eyeball([-.62,lerp(4.4,2.12,eg),.1], .36, t, [.55,.25+.05*Math.sin(t*5)], { noLeg: 1, lid: Math.max(0, 1-prog(t, e.obur+.25, e.obur+.5))*.95 }); }
    const u = ease(prog(t, e.brain, e.rev)); return { cam: { eye: [lerp(.35,-.1,u),1.35,lerp(7.6,7.0,u)], at: [-.08,1.12,0], fov: .54, focus: 7.2, dof: .015, shc: [0,1,0] }, paint: 1 }; }
  if (t < e.end0) { const cov = ease(prog(t, e.sag, e.sag+.4)), near = ease(prog(t, e.kfs, e.end0-.3)); testWorld(t, { guide: 0, cover: cov, near, left: 0 }); return { cam: TCAM, test: 2, near }; }
  return { ...opener(t-e.end), last: 1 };
}
// --- üst katman ---
function halo(p, t, a, r) { const g = G2; if (a <= 0) return; g.save(); g.globalAlpha = a; g.lineWidth = 11; g.strokeStyle = '#FFC21A'; g.setLineDash([30, 20]); g.lineDashOffset = -t*70; g.beginPath(); g.arc(p[0], p[1], r+6*Math.sin(t*8), 0, 7); g.stroke(); g.restore(); }
function chevrons(t, x, y, a) { const g = G2; g.save(); g.lineWidth = 20; g.lineCap = g.lineJoin = 'round'; g.strokeStyle = '#fff'; for (let k = 0; k < 3; k++) { g.globalAlpha = a*(.25+.75*Math.pow(.5+.5*Math.sin(t*7+k*1.1), 2)); g.beginPath(); g.moveTo(x-k*46+20, y-34); g.lineTo(x-k*46-14, y); g.lineTo(x-k*46+20, y+34); g.stroke(); } g.restore(); }
function overlay(t, s) { const e = K, pop = (a, d = .28) => back(clamp(prog(t, a, a+d)));
  if (s.open) { const o = s.last ? prog(t, e.end-.28, e.end-.04) : 1-prog(t, e.king-.2, e.king-.02), z = 1+.025*Math.sin((s.last ? t-e.end : t)*6); txt('Gözünde bir', W/2, 215, 122, '#fff', { st: 24, a: o, sc: z }); txt('DELİK VAR', W/2, 350, 158, '#FFC21A', { st: 28, a: o, sc: z }); }
  if (s.last) { const o = 1-prog(t, e.end-.40, e.end-.24); G2.save(); G2.globalAlpha = o; txt('Ne kayboldu?', W/2, 205, 112, '#fff', { st: 24, sc: pop(e.end0+.05) }); pill('KAFA', W/2-215, 355, 76, '#fff', '#1c1208', pop(e.hang)); pill('ARTI', W/2+215, 355, 76, '#FFC21A', '#1c1208', pop(e.hang+.16)); G2.restore(); }
  if (s.king) pill('KRAL 2. CHARLES', W/2, 205, 62, '#fff', '#1c1208', pop(e.char));
  if (s.test) { const c = project([TX.cross,TX.y,0]), m = project([TX.man,TX.y,0]);
    if (s.test == 1) { pill('SOL GÖZÜNÜ KAPAT', W/2, 235, 68, '#fff', '#1c1208', pop(e.sol)); if (t > e.arti-.05) { halo(c, t, 1-prog(t, e.tel-.2, e.tel+.2), 104); const k = pop(e.arti)*(1-prog(t, e.tel-.28, e.tel-.03)); if (k > 0) pill('BURAYA BAK', 215, c[1]-170, 44, '#FFC21A', '#1c1208', k); } if (t > e.tel) { pill('YAVAŞÇA YAKLAŞTIR', W/2, 372, 52, '#FFC21A', '#1c1208', pop(e.tel)); chevrons(t, 690, 985, 1); } }
    else { pill('SAĞ GÖZÜNÜ KAPAT', W/2, 235, 68, '#fff', '#1c1208', pop(e.sag)); halo(m, t, prog(t, e.kfs, e.kfs+.2)*(1-prog(t, e.kay2+.3, e.kay2+.6)), 135); if (t > e.kfs) { pill('KAFAYA BAK', W/2+250, 385, 48, '#FFC21A', '#1c1208', pop(e.kfs)*(1-prog(t, e.kay2+.3, e.kay2+.6))); chevrons(t, 690, 985, prog(t, e.kfs, e.kfs+.3)); } } }
  if (s.side) { const q = project(s.side); pill('GÖRME SİNİRİ', clamp(q[0], 330, 750), q[1]-190, 58, '#fff', '#1c1208', pop(e.sinir-.2)); }
  if (s.ins && t > e.hyok-.05) pill('HÜCRE YOK', W/2, 270, 92, '#E2342C', '#fff', pop(e.hyok-.05));
  if (s.paint) { if (t < e.obur) pill('BEYNİN BOYUYOR', W/2, 215, 64, '#fff', '#1c1208', pop(e.boya)); else pill('ÖBÜR GÖZÜN TAMAMLIYOR', W/2, 215, 56, '#FFC21A', '#1c1208', pop(e.obur)); }
  captions(t); }
function render(t) { const fr = Math.round(t*30), s = shot(t); draw(s.cam, { fr }); G2.clearRect(0, 0, W, H); overlay(t, s); }
