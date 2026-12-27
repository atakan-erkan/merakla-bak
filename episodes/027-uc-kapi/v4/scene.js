// "3 kapı" — Monty Hall problemi. İzleyici 1. kapıyı seçer, sunucu 3'ü açar (keçi), araba 2'dedir.
// Açıklama rafı: üç eşit olasılıklı durum (araba 1/2/3'te); sonuçlar koddan hesaplanır (kalan 1/3, geçen 2/3).
'use strict';
const C = { floor: hex('#8a4fc4'), floor2: hex('#7d45b6'), step: hex('#f3e3c4'), gold: hex('#f0a81c'), wall: hex('#4438a0'), wall2: hex('#51449f'), cur: hex('#d02f4c'), cream: hex('#fff3dc'), inn: hex('#ffd98a'), red: hex('#e23b2e'), car: hex('#e8352c'), blk: hex('#22222b'), chr: hex('#dfe5ea'), glass: hex('#9fdcf5'), goat: hex('#f7f1e6'), horn: hex('#a98a63'), hoof: hex('#4a3a30') };
const DC = [hex('#2f7fe6'), hex('#27a862'), hex('#f5b41c')], DP = ['#2f7fe6', '#27a862', '#F5B41C'];
const HOST = { skin: hex('#e2ab82'), hair: hex('#2b1a14'), top: hex('#c22f8a'), pants: hex('#2c2440'), shoe: hex('#1d1a26'), h: 1.0, collar: hex('#ffffff'), beard: 1 };
const MAR = { skin: hex('#f1c7a6'), hair: hex('#4a2618'), top: hex('#2b9c93'), pants: hex('#3a3f52'), shoe: hex('#3a2a22'), h: 1.0, long: 1 };
const STU = { skin: hex('#c98d64'), hair: hex('#17110f'), top: hex('#f08a24'), pants: hex('#35507a'), shoe: hex('#f3efe6'), h: 1.0, glasses: 1, knit: 1 };
const PH = 1.42, DX = 1.34, CARD = 1; // sahne yüksekliği, kapı aralığı, arabanın kapısı (0'dan)
let K = {};
function setup(d) {
  DATA = d; WORDS = d.words; SC = d.s; initGL(document.getElementById('gl')); G2 = document.getElementById('ov').getContext('2d');
  const ask = at('misin?', 2, 't1')+.1;
  K = { pick: at('1', 1), host: at('arabanın', 1)-.05, open: at('açtı', 1)-.05, goat: at('karşına', 1), stay: at('1', 2), go: at('2', 2), ask, ge: SC[3]-.25, many: SC[3]-.06, sw: at('oysa', 3)-.06, jump: at('değiştirmek', 3)-.05, car: at('kazanma', 3)-.15, two: at('2', 3), why: SC[4]-.06, first: at('ilk', 4), wrong: at("2'sinde", 4), elim: at('eleyince', 4)-.1, rest: at('araba', 4)-.05, mar: SC[5]-.06, let: at('anlatınca', 5), thou: at('binlerce', 5), right: at('haklıydı', 5), pig: SC[6]-.06, peck: at('güvercinler', 6), hum: at('insanlardan', 6)-.05, end0: SC[7]-.06, kal: at('kaldın', 7), deg: at('değiştirdin', 7), yor: at('yorumlara', 7), end: d.total };
  buildCaptions(); CAPS.forEach(c => c.t1 = Math.min(c.t1, c[c.length-1].t1+.45));
}
// --- eşya ---
const DIG = { 1: [[-.10,.15],[.02,.25],[.02,-.25]], 2: [[-.14,.13],[-.10,.21],[0,.25],[.10,.21],[.14,.12],[.10,.02],[-.15,-.25],[.16,-.25]], 3: [[-.13,.19],[-.04,.25],[.07,.23],[.12,.14],[.08,.05],[-.02,.02],[.09,-.02],[.14,-.12],[.08,-.22],[-.04,-.25],[-.14,-.19]] };
function digit(M, n, s, c, r = .045) { const P = DIG[n].map(q => [q[0]*s, q[1]*s, 0]); P.forEach((p, i) => { ball(M, p, r*s, c); if (i) limb(M, P[i-1], p, r*s, r*s, c); }); if (n == 1) { limb(M, [-.10*s,-.25*s,0], [.14*s,-.25*s,0], r*s, r*s, c); for (const x of [-.10,.14]) ball(M, [x*s,-.25*s,0], r*s, c); } }
function goat(M, t, id = 0, chew = 1) { const w = C.goat, c = Math.sin(t*9+id)*chew;
  ball(M, [0,.50,-.14], [.20,.21,.34], w); ball(M, [0,.56,.10], [.16,.18,.17], w); for (const x of [-1,1]) for (const z of [-.33,.08]) { limb(M, [x*.10,.42,z], [x*.105,.06,z], .05, .036, w); put(cyl(.9), mul(M, T(x*.105,0,z), S(.045,.075,.05)), C.hoof); }
  limb(M, [0,.60,.12], [0,.86,.26], .115, .085, w); limb(M, [0,.62,-.44], [0,.76,-.52], .045, .02, w);
  const H = mul(M, T(0,.93,.30), RY(Math.sin(t*1.4+id)*.22), RZ(Math.sin(t*2.1+id)*.10), RX(.06*Math.sin(t*3+id)));
  ball(H, [0,.02,-.02], [.125,.13,.13], w); ball(H, [0,-.07,.11], [.092,.10,.13], w); ball(H, [.018*c,-.125,.13], [.07,.045,.095], scl(w,.9)); ball(H, [0,-.045,.225], [.05,.034,.022], hex('#e9a59a')); limb(H, [.018*c,-.15,.12], [.03*c,-.30,.13], .045, .008, hex('#efe2c8'));
  for (const s of [-1,1]) { put(sphere(), mul(H, T(s*.18,.03,-.03), RZ(-s*.35), S(.10,.04,.055)), scl(w,.92)); put(sphere(), mul(H, T(s*.185,.03,-.008), RZ(-s*.35), S(.07,.022,.045)), hex('#e9a59a')); let p = [s*.06,.12,-.01]; for (let k = 1; k <= 4; k++) { const q = [s*(.06+.022*k), .12+.075*k-.008*k*k, -.01-.022*k*k*.8]; limb(H, p, q, .037-.006*k, .031-.006*k, C.horn); p = q; }
    ball(H, [s*.082,.045,.085], [.037,.04,.028], hex('#ffd35a'), 4); box(H, [s*.086,.045,.112], [.042,.017,.012], C.blk, 4, .005); } ball(H, [0,.14,.06], [.07,.05,.06], w); }
function car(M, t, on = 1) { const b = .012*Math.sin(t*22), B = mul(M, T(0,b,0)); for (const x of [-1,1]) for (const z of [-.42,.42]) { put(cyl(1), mul(M, T(x*.36-.055,.15,z), RZ(-Math.PI/2), S(.15,.11,.15)), C.blk); ball(M, [x*.42,.15,z], [.02,.07,.07], C.chr, 4); }
  box(B, [0,.32,0], [.80,.27,1.36], C.car, 4, .11); put(rbox(.66,.32,.70,.13), mul(B, T(0,.55,-.10)), C.car, 4); put(rbox(.55,.20,.05,.02), mul(B, T(0,.575,.235), RX(-.16)), C.glass, 4, .12); for (const s of [-1,1]) box(B, [s*.325,.575,-.10], [.03,.18,.46], C.glass, 4, .012, .1);
  for (const s of [-1,1]) { ball(B, [s*.265,.36,.66], [.095,.095,.05], C.chr, 4); ball(B, [s*.265,.36,.685], [.072,.072,.045], hex('#fff3c0'), 4, on*.8); } box(B, [0,.27,.68], [.30,.07,.03], C.blk, 4, .015); box(B, [0,.17,.68], [.74,.075,.07], C.chr, 4, .03); box(B, [0,.72,-.10], [.10,.03,.71], C.gold, 0, .01); put(rbox(.81,.028,.05,.01), mul(B, T(0,.462,.36)), C.gold); 
  for (const s of [-1,1]) ball(B, [s*.10,.775,.02], [.11,.055,.05], C.gold); ball(B, [0,.77,.03], .045, C.gold); }
const doorX = i => (i-1)*DX;
function booth(i, a, t, hop = 0, tilt = 0, lit = 0) { const M = mul(T(doorX(i),PH+hop,0), RZ(tilt)), D = 1.62, c = DC[i], rt = i == 2 ? 1 : -1;
  for (const s of [-1,1]) { box(M, [s*.58,1.12,-.06], [.13,2.24,.20], C.cream, 0, .03); box(M, [s*.57,1.08,-D/2], [.06,2.16,D-.1], scl(c,.75), 0, .01); }
  box(M, [0,2.30,-.06], [1.32,.19,.26], C.cream, 0, .04); box(M, [0,2.18,-D/2], [1.2,.06,D-.1], scl(c,.7), 0, .01); box(M, [0,1.08,-D+.05], [1.2,2.16,.06], C.inn, 0, .01, a > .02 ? .35 : 0); box(M, [0,.02,-D/2], [1.1,.05,D], C.cream, 0, .01);
  for (let k = 0; k < 7; k++) ball(M, [(k-3)*.19,2.30,.085], .042, hex('#fff0b8'), 4, Math.sin(t*7+k*1.9+i) > (lit ? -.9 : .1) ? .9 : .15);
  put(cyl(1), mul(M, T(0,2.40,-.06), S(.10,.07,.10)), C.gold); ball(M, [0,2.54,-.06], .09, c, 4, .15);
  const P = mul(M, T(rt*.51,1.10,.02), RY(rt*a), T(-rt*.51,0,0)); box(P, [0,0,0], [1.02,2.14,.09], c, 0, .03); for (const [y, h] of [[-.58,.72],[.42,1.02]]) box(P, [0,y,.035], [.78,h,.06], scl(c,1.18), 0, .02); digit(mul(P, T(0,.44,.085)), i+1, 1.45, C.cream); ball(P, [-rt*.41,-.12,.10], .055, C.gold, 4); box(P, [0,0,-.03], [.9,1.9,.05], scl(c,.8), 0, .02);
  return pt(M, [0,2.68,0]); }
function studio(t, o = {}) { const a = o.a || [0,0,0], h = o.hop || [0,0,0], ti = o.tilt || [0,0,0];
  for (let i = 0; i < 13; i++) box(I(), [(i-6)*.8,-.06,1], [.796,.12,14], i % 2 ? C.floor : C.floor2, 0, .006);
  box(I(), [0,PH/2-.02,-1.15], [7.4,PH,3.3], C.step, 0, .05); box(I(), [0,PH*.34,.72], [5.2,PH*.68,.5], scl(C.step,.94), 0, .04); box(I(), [0,PH*.17,1.18], [5.2,PH*.34,.5], scl(C.step,.88), 0, .04); box(I(), [0,PH-.09,.52], [7.42,.13,.05], C.gold, 0, .02);
  for (let k = 0; k < 13; k++) ball(I(), [(k-6)*.44,PH-.09,.565], .045, hex('#fff0b8'), 4, Math.sin(t*6-k*1.1) > 0 ? .9 : .15);
  box(I(), [0,4,-3.0], [16,9,.3], C.wall, 0, .02); for (let k = 0; k < 15; k++) if (k % 2) box(I(), [(k-7)*.62,4,-2.83], [.60,9,.06], C.wall2, 0, .02);
  for (const s of [-1,1]) for (let k = 0; k < 5; k++) put(cyl(1), mul(T(s*(2.45+k*.24)+.03*Math.sin(t*1.1+k),PH-.05,-1.1+.10*(k%2)), S(.15,5.4,.15)), scl(C.cur, k % 2 ? 1 : .82));
  for (let k = 0; k < 9; k++) ball(I(), [(k-4)*.62,PH+3.75-.32*Math.cos((k-4)*.36),-1.05], [.36,.34,.18], scl(C.cur, k % 2 ? .95 : 1.1));
  for (let k = 0; k < 6; k++) { const x = (k-2.5)*.95; put(cyl(.55), mul(T(x,PH+3.05,-2.5), S(.10,.18,.10)), C.gold); ball(I(), [x,PH+2.98,-2.5], .10, hex('#fff0b8'), 4, .8); }
  return [0,1,2].map(i => booth(i, a[i], t, h[i], ti[i], o.lit == i)); }
function pigeon(M, t, id, peck = 0, wow = 0) { const g = hex('#8fa0b8'), d = hex('#59677f'), pk = hex('#e8705e'); for (const s of [-1,1]) { limb(M, [s*.07,.17,0], [s*.075,.02,.03], .018, .016, pk); for (const a of [-.5,0,.5]) limb(M, [s*.075,.015,.03], [s*.075+Math.sin(a)*.07,.012,.03+Math.cos(a)*.08], .012, .008, pk); }
  const B = mul(M, T(0,.32,0), RX(.25*peck)); put(sphere(), mul(B, RX(-.45), S(.18,.17,.26)), g); ball(B, [0,.05,.12], [.145,.15,.13], hex('#a58bb0')); put(rbox(.16,.035,.30,.015), mul(B, T(0,-.05,-.32), RX(-.35)), d);
  for (const s of [-1,1]) { put(sphere(), mul(B, T(s*.155,.01,-.06), RX(-.45), RZ(wow ? s*(.5+.4*Math.sin(t*22)) : 0), S(.05,.12,.24)), scl(g,1.12)); for (const k of [0,1]) put(rbox(.02,.03,.17,.008), mul(B, T(s*.195,-.03-.02*k,-.10-.09*k), RX(-.5)), d); }
  const n0 = [0,.10,.12], n1 = [0, lerp(.34,.13,peck), lerp(.17,.42,peck)]; limb(B, n0, n1, .115, .085, hex('#3f8f7c')); const H = mul(B, T(...n1), RX(peck*1.0), RY(Math.sin(t*2.3+id)*.35*(1-peck))); ball(H, [0,.03,.01], [.105,.11,.115], g); put(cyl(.15), mul(H, T(0,.0,.09), RX(Math.PI/2+.15), S(.035,.13,.03)), hex('#3a3a44')); ball(H, [0,.03,.11], [.035,.022,.025], hex('#ffffff'));
  for (const s of [-1,1]) { ball(H, [s*.082,.05,.055], [.03,.036,.036], hex('#ff8a2a'), 4); ball(H, [s*.098,.05,.062], [.016,.021,.021], hex('#17110e'), 4); ball(H, [s*.108,.06,.072], .006, [1,1,1], 4, .6); } return pt(H, [0,.2,0]); }
function envelope(M, k = 0) { put(rbox(.36,.24,.022,.008), M, k % 3 ? hex('#fffaf0') : hex('#f7e2b8')); for (const s of [-1,1]) limb(M, [s*.17,.112,.013], [0,-.005,.017], .006, .006, hex('#a88f6a')); ball(M, [0,-.005,.016], [.028,.028,.012], C.red); }
// --- kameralar ---
const WIDE = { eye: [0,2.55,9.6], at: [0,2.12,0], fov: .72, focus: 9.2, dof: .015 };
const HP = [.62,0,2.55]; // sunucunun yeri
const cam = (c, o) => ({ ...c, ...o, shc: [0,2,0] });
function opener(q) { // q: 0 = ilk kare; negatif = videonun sonu. q=0'da sürekli.
  const fade = 1-ease(prog(Math.abs(q), 1.0, 1.7)), hop = [0,1,2].map(i => Math.pow(Math.abs(Math.sin(q*6-i*1.05+.5)), 1.5)*.17*fade), tilt = [0,1,2].map(i => Math.sin(q*12-i*1.4)*.035*fade);
  studio(q, { hop, tilt }); const w = Math.sin(q*3.1); person(HOST, { pos: HP, yaw: -.08, t: q, id: 2, look: [Math.sin(q*1.7)*.18,-.04], talk: q > .4 || q < -.6, hL: [-.42,.72+.05*w,.16], hR: [.42,.72-.05*w,.16], ptL: 0 });
  return cam(WIDE, { eye: [.35*Math.sin(q*.55),2.55,9.6-.35*Math.sin(Math.min(1,Math.abs(q)/3.2)*Math.PI/2)**2] }); }
function shot(t) { const e = K;
  if (t < SC[1]-.04) return { cam: opener(t), open: 1 };
  if (t < e.sw && t < e.many) { // seçim, 3'ün açılması, karar
    const oa = 1.95*back(clamp(prog(t, e.open, e.open+.5))), a = [0,0,oa], out = ease(prog(t, e.goat, e.goat+.6)), sel = t > e.pick, pu = Math.sin(prog(t, e.pick, e.pick+.4)*Math.PI);
    const dec = t > SC[2]-.04, wob = t > e.stay && t < e.go-.05 ? 0 : t >= e.go && t < e.ask ? 1 : -1, hop = [0,1,2].map(i => (i == 0 ? pu*.16 : 0)+(wob == i ? Math.abs(Math.sin((t-(i ? e.go : e.stay))*8))*.13 : 0)+(t > e.ask && t < e.ge && i < 2 ? Math.max(0, Math.sin((t-e.ask)*7+i*Math.PI))*.08 : 0)), tilt = [0,1,2].map(i => t > e.open-.45 && t < e.open && i == 2 ? Math.sin(t*50)*.012 : 0);
    const P = studio(t, { a, hop, tilt, lit: sel ? 0 : -1 }); if (t > e.open) goat(mul(T(doorX(2),PH+.05+Math.abs(Math.sin(out*Math.PI*2))*.08*(out < 1),lerp(-.95,-.22,out)), RY(-.12), S(1.18)), t, 1);
    const k1 = ease(prog(t, e.host, e.host+.6)), hp = mix3(HP, [.72,0,2.35], k1), pt3 = t > e.host+.3 && !dec, g = Math.sin(t*3);
    person(HOST, { pos: hp, yaw: pt3 ? .35 : -.05, t, id: 2, look: pt3 ? [t < e.open ? .2 : -.35, -.12] : [wob == 0 ? -.45 : wob == 1 ? -.2 : Math.sin(t*2)*.1, -.06], talk: t < e.open || (dec && t < e.ask), wow: t > e.goat && t < SC[2]-.3, hR: pt3 ? [.34,.98,.06] : [.42,.70+.05*g,.16], ptR: pt3, hL: dec ? (wob == 0 ? [-.46,.82,.05] : wob == 1 ? [-.22,.98,.06] : [-.40,.72-.05*g,.16]) : null });
    const near1 = { eye: [-1.0,2.7,7.2], at: [-.85,2.35,0], fov: .72, focus: 7.0, dof: .02 }, near3 = { eye: [.5,2.5,8.3], at: [.86,2.02,0], fov: .70, focus: 8.2, dof: .02 }, dcam = { eye: [-.25,2.35,8.9], at: [-.12,2.12,0], fov: .74, focus: 8.7, dof: .015 };
    let c = camMix(WIDE, near1, ease(prog(t, SC[1]-.04, e.pick+.35))); c = camMix(c, near3, ease(prog(t, e.host, e.host+.75))); if (dec) { c = { ...dcam, eye: [-.5+.6*prog(t, SC[2], e.ge),2.35,lerp(9.1,8.5,ease(prog(t, SC[2], e.ge)))] }; }
    return { cam: cam(c), P, game: 1, sel, dec }; }
  if (t < e.sw) { // yarışmacılar: çoğu yerinde kalıyor
    studio(t, { a: [0,0,0] }); const ty = at('fark', 3), tk = at('yerinde', 3), u = ease(prog(t, e.many, e.sw)), heads = [], sk = ['#e8b48f','#8a5636','#f3c6a4','#c98d64'], hs = ['#2a1d18','#6b2f1c','#c9863a','#141218','#8d8a86'], tops = ['#e2442f','#3f9b5b','#f2b41f','#2f9c95','#e0528c'];
    for (let i = 0; i < 5; i++) { const r = i < 2 ? 1 : 0, x = r ? (i-.5)*.98 : (i-3)*.86, z = r ? 2.3 : 3.5, y = r ? .75 : 0, sh = ease(prog(t, ty+i*.06, ty+.25+i*.06))*(1-ease(prog(t, tk+.1, tk+.35))), go = i == 1; if (r) box(I(), [x,y/2,z], [1.0,y,.7], C.gold, 0, .04);
      const p = person({ skin: hex(sk[i%4]), hair: hex(hs[i]), top: hex(tops[i]), pants: hex('#35406a'), shoe: hex('#f3efe6'), h: .95+.06*rnd(i+3), long: i % 2, glasses: i == 2, beard: i == 4 }, { pos: [x,y,z], yaw: -x*.12, t: t+i, id: i, look: [Math.sin(t*2+i)*.15, 0], tilt: sh*.22*(i % 2 ? 1 : -1), up: sh*.03, hL: [lerp(-.27,-.40,sh),lerp(.05,.42,sh),lerp(.08,.24,sh)], hR: [lerp(.27,.40,sh),lerp(.05,.42,sh),lerp(.08,.24,sh)] }); heads.push([p.head, go, prog(t, tk+i*.07, tk+.24+i*.07)]); }
    return { cam: cam({ eye: [lerp(.35,-.15,u),2.25,lerp(10.1,9.6,u)], at: [0,1.75,2], fov: .70, focus: 6.6, dof: .035 }), heads }; }
  if (t < e.why) { // 2'ye geçince araba
    const oa = 1.95*back(clamp(prog(t, e.car, e.car+.45))), out = outCubic(prog(t, e.car+.1, e.car+.75)), hop = [0, Math.sin(prog(t, e.jump+.3, e.jump+.6)*Math.PI)*.14, 0], u = ease(prog(t, e.sw, e.car+.4));
    const P = studio(t, { a: [0,oa,1.95], hop, lit: t > e.jump+.4 ? 1 : 0 }); if (t > e.car) car(mul(T(doorX(1),PH+.05,lerp(-1.0,-.05,out)), S(1.10)), t); goat(mul(T(doorX(2),PH+.05,-.22), RY(-.35), S(1.18)), t, 1);
    if (t > e.car+.2) for (let k = 0; k < 90; k++) { const b = t-e.car-.2, vx = (rnd(k)-.5)*5.2, vy = 3+rnd(k+90)*3.6, x = vx*b*.8, y = PH+1.6+vy*b-3.6*b*b, z = .8+rnd(k+33)*1.4; if (y > 0) put(rbox(.10,.06,.012,.004), mul(T(x,y,z), RX(b*9+k), RY(b*7+k*2)), [DC[0],DC[1],DC[2],C.car,C.cream][k % 5]); }
    person(HOST, { pos: [1.35,0,2.45], yaw: -.35, t, id: 2, look: [-.15,-.1], wow: t > e.car, talk: t < e.car, hL: t > e.car ? [-.34,.98+.05*Math.sin(t*12),.06] : [-.35,.6,.2], hR: t > e.car ? [.34,.98-.05*Math.sin(t*12),.06] : null });
    return { cam: cam(camMix({ eye: [-.7,2.6,8.4], at: [-.45,2.25,0], fov: .72, focus: 8.2, dof: .015 }, { eye: [.35,2.5,6.9], at: [.05,2.3,0], fov: .72, focus: 6.8, dof: .02 }, u)), P, sw: 1 }; }
  if (t < e.mar) { // üç durum rafı
    const CW = 1.16, CH = 1.22, X = c => (c-1)*CW, Y = r => 3.62-r*CH, cells = []; for (let i = 0; i < 13; i++) box(I(), [(i-6)*.8,-.06,1], [.796,.12,14], i % 2 ? C.floor : C.floor2, 0, .006); box(I(), [0,4,-1.6], [16,11,.3], C.wall, 0, .02); for (let k = 0; k < 15; k++) if (k % 2) box(I(), [(k-7)*.62,4,-1.43], [.60,11,.06], C.wall2, 0, .02);
    box(I(), [0,2.42+.42,-.72], [3.76,3.98,.10], C.cream, 0, .04); for (let r = 0; r <= 3; r++) box(I(), [0,Y(r)+CH-.02,-.2], [3.76,.08,1.0], C.cream, 0, .02); for (let c = 0; c <= 3; c++) box(I(), [(c-1.5)*CW,2.42+.42,-.2], [.08,3.7,1.0], C.cream, 0, .02);
    for (const s of [-1,1]) box(I(), [s*1.6,.5,-.3], [.16,1.1,.6], C.gold, 0, .03);
    for (let r = 0; r < 3; r++) { const pop = back(clamp(prog(t, e.why+.05+r*.12, e.why+.35+r*.12))), elimC = r == 0 ? 2 : 3-r, rest = r == 0 ? 1 : r;
      for (let c = 0; c < 3; c++) { const isCar = c == r, b = [X(c), Y(r)+.04, -.25], hw = c == 0 && r > 0 ? Math.abs(Math.sin(prog(t, e.wrong, e.wrong+.7)*Math.PI*2))*.12 : 0, hr = c == rest && t > e.rest ? Math.abs(Math.sin((t-e.rest)*7))*.09 : 0, dn = c == elimC ? ease(prog(t, e.elim+r*.1, e.elim+.3+r*.1)) : 0;
        box(I(), [X(c),Y(r)+CH/2-.02,-.64], [CW-.08,CH-.08,.05], mix3(DC[c], [1,1,1], .25), 0, .01, .12); const k = .92*Math.max(.01, pop); if (dn < 1) { if (isCar) car(mul(T(b[0],b[1]+hw+hr,b[2]+.05), RY(-.35), S(k*.92)), t); else goat(mul(T(b[0],b[1]+hw+hr,b[2]+.05), RY(-.3+.6*(c/2)), S(k*.86)), t, r*3+c); }
        if (dn > 0) { box(I(), [X(c),Y(r)+CH-.06-(CH-.10)*dn/2,.27], [CW-.10,Math.max(.02,(CH-.10)*dn),.06], DC[c], 0, .01); if (dn >= 1) digit(T(X(c),Y(r)+CH/2-.03,.33), c+1, 1.35, C.cream); }
        cells.push({ r, c, p: [X(c), Y(r)+CH/2, .3] }); } }
    const fk = prog(t, e.first, e.first+.3); if (fk > 0) { const g = [.05,3*CH+.02], x0 = X(0), y0 = Y(2)-.02+3*CH/2; for (const s of [-1,1]) { box(I(), [x0+s*CW/2,y0,.36], [.09,g[1]*outCubic(fk),.09], C.gold, 4, .03, .25); if (fk >= 1) box(I(), [x0,y0+s*3*CH/2,.36], [CW+.09,.09,.09], C.gold, 4, .03, .25); } }
    const u = ease(prog(t, e.why, e.mar)); return { cam: { eye: [lerp(.45,-.15,u),2.8,lerp(9.9,9.45,u)], at: [0,2.42,0], fov: .72, focus: 9.4, dof: .012, shc: [0,2,0] }, cells, top: Y(0)+CH, bot: Y(2) }; }
  if (t < e.pig) { // Marilyn vos Savant'ın masası
    const g = hex('#e9a13a'); for (let i = 0; i < 13; i++) box(I(), [(i-6)*.8,-.06,1], [.796,.12,14], i % 2 ? hex('#9a5f34') : hex('#8b542d'), 0, .006); box(I(), [0,4,-2.6], [16,9,.3], g, 0, .02); box(I(), [0,.5,-2.42], [16,1.1,.1], hex('#f8ead0'), 0, .02);
    for (const s of [-1,1]) { box(I(), [s*1.95,1.9,-2.2], [1.5,3.8,.5], hex('#7a4524'), 0, .03); for (let r = 0; r < 5; r++) { box(I(), [s*1.95,.42+r*.72,-1.96], [1.36,.60,.06], hex('#54301a'), 0, .01); let x = -.60; for (let k = 0; k < 9; k++) { const w = .09+.06*rnd(k+r*9+(s+1)*50), h = .38+.16*rnd(k*3+r+s); box(I(), [s*1.95+x+w/2,.14+r*.72+h/2,-1.86], [w*.95,h,.22], [C.red,hex('#2f9c95'),DC[0],hex('#f7f2e6'),hex('#8a4fd0'),DC[2]][(k*5+r*3) % 6], 0, .01); x += w+.008; } } }
    put(torus(.12), mul(T(0,3.35,-2.4), S(.36)), C.cream); put(cyl(1), mul(T(0,3.35,-2.42), RX(Math.PI/2), S(.34,.04,.34)), hex('#ffffff')); limb(I(), [0,3.35,-2.34], [0,3.58,-2.34], .02, .02, C.blk); limb(I(), [0,3.35,-2.34], [.17,3.35,-2.34], .02, .02, C.blk);
    const ok = t > e.right-.05, ov = prog(t, e.thou, e.right-.4)*(1-prog(t, e.right-.15, e.right+.05)); box(I(), [0,.98,.55], [2.9,.11,1.0], hex('#a4602f'), 0, .03); for (const s of [-1,1]) box(I(), [s*1.15,.47,.55], [.55,.94,.85], hex('#8f5128'), 0, .03); box(I(), [0,.6,.12], [1.8,.65,.06], hex('#7f4623'), 0, .02);
    const typ = t < e.let+.4 ? Math.sin(t*26) : 0; person(MAR, { pos: [0,.32,-.35], yaw: 0, t, id: 6, look: ok ? [Math.sin(t*3)*.12,-.02] : [Math.sin(t*2.2)*.32*ov,lerp(.12,-.22,ov)], wow: ov > .3 && !ok, hL: ok ? [-.42,.62,.18] : ov > .3 ? [-.36,.74,.2] : [-.13,.20+.03*typ,.44], hR: ok ? [.26,.62,.40] : ov > .3 ? [.36,.74,.2] : [.13,.20-.03*typ,.44], tilt: ok ? .1 : 0 });
    if (ok) { /* baş parmak */ const M = T(.30,1.02,.12); ball(M, [0,0,0], [.0001,.0001,.0001], MAR.skin); }
    const tw = T(0,1.04,.55); box(tw, [0,.09,0], [.62,.17,.42], hex('#2f6f7a'), 0, .05); put(cyl(1), mul(tw, T(-.33,.23,-.10), RZ(-Math.PI/2), S(.055,.66,.055)), C.blk); box(tw, [0,.36,-.12], [.42,.32,.012], hex('#ffffff'), 0, .004);
    for (let i = 0; i < 120; i++) { const t0 = e.let-.1+i*.024, u = t-t0; if (u < 0) continue; const f = .62+.2*rnd(i), k = clamp(u/f), R = rnd(i+7), side = i % 2 ? 1 : -1, desk = i % 3 == 0; let p; if (desk) p = [side*(.55+.75*R), 1.06+.028*(i/3 % 9), .35+.5*rnd(i+50)]; else p = [side*(.25+1.5*R), .05+.0055*i*(1-.35*R), 1.25+.95*rnd(i+50)]; const y = lerp(4.9, p[1], k*k), spin = (1-k);
      envelope(mul(T(p[0]+Math.sin(u*7+i)*.12*spin, y, p[2]), RY(rnd(i+3)*2.6-1.3+spin*4), RX(-1.35+spin*5)), i); }
    const u = ease(prog(t, e.mar, e.thou+.6)), v = ease(prog(t, e.right-.2, e.right+.25)); let c = camMix({ eye: [.9,2.0,5.6], at: [0,1.55,0], fov: .66, focus: 5.6, dof: .03 }, { eye: [-.3,2.45,7.6], at: [0,1.72,0], fov: .70, focus: 7.5, dof: .02 }, u); c = camMix(c, { eye: [0,2.0,5.2], at: [0,1.68,0], fov: .66, focus: 5.4, dof: .035 }, v); return { cam: { ...c, shc: [0,1.5,0] }, mar: 1 }; }
  if (t < e.end0) { // güvercin deneyi
    for (let i = 0; i < 13; i++) box(I(), [(i-6)*.8,-.06,1], [.796,.12,14], i % 2 ? hex('#dfe6ea') : hex('#cfd8de'), 0, .006); box(I(), [0,4,-2.2], [16,9,.3], hex('#5fb7d8'), 0, .02); for (let x = -5; x < 6; x++) box(I(), [x*.9,4,-2.04], [.03,9,.02], hex('#8fd0e6'), 0, .005); for (let y = 0; y < 8; y++) box(I(), [0,y*.9,-2.04], [16,.03,.02], hex('#8fd0e6'), 0, .005);
    box(I(), [0,.92,.4], [4.4,.14,1.5], hex('#f7f2e6'), 0, .04); for (const s of [-1,1]) box(I(), [s*1.5,.44,.4], [.14,.88,1.1], C.metal || COL.metal, 0, .02); box(I(), [0,2.75,-1.7], [2.6,.10,.5], C.cream, 0, .02); for (let k = 0; k < 5; k++) { const x = (k-2)*.5; put(cyl(k % 2 ? .35 : 1), mul(T(x,2.8,-1.7), S(.13,.34,.13)), [DC[0],C.red,DC[2],DC[1],hex('#8a4fd0')][k], 4); ball(I(), [x,3.17,-1.7], k % 2 ? .06 : .10, C.cream); }
    const hu = t > e.hum, beat = (t-e.peck)/.42, ph = beat < 0 ? 1 : beat-Math.floor(beat), pk = beat < 0 ? 0 : Math.pow(Math.max(0, Math.cos(ph*Math.PI*2)), 2), n = Math.max(0, Math.floor(beat)+1);
    // üç düğmeli panel
    const panel = (x, z, s, ry, lit) => { const M = mul(T(x,.99,z), RY(ry), S(s)); box(M, [0,.05,0], [1.15,.12,.40], hex('#4a5568'), 0, .04); for (let i = 0; i < 3; i++) { const on = lit == i; put(cyl(.92), mul(M, T((i-1)*.36,.10,0), S(.145,on ? .035 : .06,.145)), DC[i], 4, on ? .9 : .05); } };
    panel(.62, .78, 1.0, 0, pk > .5 ? 1 : -1); const ph1 = pigeon(mul(T(.62,.99,.13), S(1.75)), t, 1, pk, t > at('iyi', 6)); pigeon(mul(T(1.62,.99,-.12), RY(-.5), S(1.35)), t+3, 4, 0);
    const wv = Math.sin(t*2.4); panel(-1.12, .80, .82, 0, Math.floor(t*2.6) % 2 ? 0 : -1); const hp = person(STU, { pos: [-1.08,.05,-.55], yaw: .12, t, id: 5, look: [hu ? .35*wv : .55, hu ? .22 : .15], tilt: hu ? .16 : 0, wow: 0, hL: hu ? [-.30,.86+.03*Math.sin(t*16),.10] : [-.2,.35,.35], hR: [lerp(.1,.02,.5+.5*wv),.34,.42] });
    const u = ease(prog(t, e.pig, e.hum+.3)); return { cam: { eye: [lerp(1.3,-.3,u),lerp(2.35,2.55,u),lerp(4.9,7.5,u)], at: [lerp(.62,-.22,u),lerp(1.52,1.62,u),0], fov: .68, focus: lerp(4.9,7.4,u), dof: .028, shc: [0,1.5,0] }, pig: 1, pH: ph1, hH: hp.head, n, key: [.62,1.1,.78], pk }; }
  return { cam: opener(t-e.end), open: 1, last: 1 };
}
// --- üst katman ---
function star(x, y, s, a) { const g = G2; g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); for (let k = 0; k < 10; k++) { const r = k % 2 ? s*.45 : s, q = k*Math.PI/5; g.lineTo(Math.sin(q)*r, -Math.cos(q)*r); } g.closePath(); g.fillStyle = '#FFC21A'; g.fill(); g.restore(); }
function overlay(t, s) { const g = G2, e = K, pop = (a, d = .28) => back(clamp(prog(t, a, a+d)));
  if (s.open) { const o = s.last ? prog(t, e.end-.30, e.end-.05) : 1-prog(t, SC[1]-.24, SC[1]-.06), z = 1+.025*Math.sin((s.last ? t-e.end : t)*6); txt('Hangi kapıyı', W/2, 205, 122, '#fff', { st: 24, a: o, sc: z }); txt('seçerdin?', W/2, 330, 128, '#FFC21A', { st: 24, a: o, sc: z }); }
  if (s.last) { const o = 1-prog(t, e.end-.42, e.end-.22); g.save(); g.globalAlpha = o; txt('Kaldın mı?', W/2, 205, 118, '#fff', { st: 24, sc: pop(e.kal-.05) }); txt('Değiştirdin mi?', W/2, 330, 118, '#FFC21A', { st: 24, sc: pop(e.deg-.05) }); g.restore(); }
  if (s.game) { const q = project([doorX(0),PH+1.55,.1]), k = pop(e.pick);
    if (s.sel && t > e.pick) { const d = project([doorX(0),PH+2.62,.1]); if (d[0] > 60) pill('SENİN KAPIN', clamp(d[0], 210, 870), d[1]-52, s.dec ? 40 : 50, '#fff', '#1c1208', k); }
    if (t > e.goat+.1 && !s.dec) { const d = project([doorX(2),PH+2.62,.1]); pill('KEÇİ!', clamp(d[0], 150, 930), d[1]-52, 58, '#E2342C', '#fff', pop(e.goat+.1)); }
    if (s.dec) { const y0 = 208; const a = pop(e.stay-.05), b = pop(e.go-.05), w = 1+.05*Math.sin((t-e.ask)*9)*(t > e.ask), w2 = 1-.05*Math.sin((t-e.ask)*9)*(t > e.ask); pill("1'DE KAL", W/2-245, y0, 66, DP[0], '#fff', a*w); pill("2'YE GEÇ", W/2+245, y0, 66, DP[1], '#fff', b*w2);
      if (t > e.ask) { const u = prog(t, e.ask, e.ge), n = Math.max(1, 3-Math.floor(u*3)), f = (u*3) % 1; pill('KARARINI VER', W/2, 1240, 62, '#FFC21A', '#1c1208', pop(e.ask)); g.fillStyle = 'rgba(28,18,8,.6)'; g.beginPath(); g.roundRect(W/2-300, 1325, 600, 26, 13); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(W/2-300, 1325, Math.max(26, 600*(1-u)), 26, 13); g.fill(); txt(String(n), W/2, 1490, 170, '#fff', { st: 30, sc: lerp(1.35, 1, outCubic(clamp(f*3))) }); } } }
  if (s.heads) for (const [p, go, on] of s.heads) if (on > 0) { const q = project(p); pill(go ? 'GEÇ' : 'KAL', q[0], q[1]-34, 50, go ? DP[1] : DP[0], '#fff', back(clamp(on))); }
  if (s.sw) { const k = ease(prog(t, e.jump, e.jump+.45)); if (t < e.car+.25) { const a = project([doorX(0),PH+2.5,.1]), b = project([doorX(1),PH+2.5,.1]), x = lerp(a[0], b[0], k), y = lerp(a[1], b[1], k)-52-130*Math.sin(k*Math.PI); pill('SENİN KAPIN', clamp(x, 210, 870), y, 48, '#fff', '#1c1208'); }
    if (t > e.two-.6) { txt('Kazanma şansı', W/2, 175, 84, '#fff', { st: 20, sc: pop(e.two-.6) }); } if (t > e.two-.05) { const z = clamp(prog(t, e.two-.05, e.two+.18)); txt('2 KATI', W/2, 318, 190, '#FFC21A', { st: 32, sc: lerp(2, 1, outCubic(z)), a: clamp(z*3), rot: -.04 }); } }
  if (s.cells) { const P = (r, c) => project(s.cells.find(q => q.r == r && q.c == c).p), h = project([(-1)*1.16, s.top, .3]); pill('İLK SEÇİMİN', clamp(h[0], 205, 860), h[1]-62, 44, '#FFC21A', '#1c1208', pop(e.first));
    if (t > e.wrong-.05 && t < e.elim+.1) for (const r of [1,2]) { const q = P(r, 0); pill('KEÇİ', q[0], q[1]+116, 42, '#E2342C', '#fff', pop(e.wrong-.05+(r-1)*.14)); }
    if (t > e.rest) for (let r = 0; r < 3; r++) { const win = r > 0, q = P(r, r == 0 ? 1 : r); pill(win ? 'ARABA ✓' : 'KEÇİ ✕', q[0], q[1]+116, 40, win ? '#1f9d55' : '#E2342C', '#fff', pop(e.rest+(win ? r-1 : 2)*.12)); }
    if (t > e.rest+.2) pill("GEÇERSEN 3'TE 2", 725, project([0, s.top, .3])[1]-62, 56, '#fff', '#1c1208', pop(e.rest+.25)); }
  if (s.mar) { if (t < e.right-.1) { pill('1990, ABD', W/2, 200, 56, '#fff', '#1c1208', pop(e.mar+.15)); if (t > e.thou-.05) { txt('“Yanılıyorsun!”', W/2, 335, 112, '#fff', { st: 24, sc: pop(e.thou-.05), rot: .012*Math.sin(t*22) }); } } else { const z = clamp(prog(t, e.right-.08, e.right+.14)); txt('HAKLIYDI', W/2, 270, 146, '#FFC21A', { st: 32, sc: lerp(2, 1, outCubic(z)), a: clamp(z*3), rot: -.03 }); } }
  if (s.pig) { pill('GERÇEK DENEY', W/2, 200, 56, '#fff', '#1c1208', pop(e.pig+.1)); if (s.pk > .5 && t < e.hum+3) { const q = project(s.key); g.save(); g.globalAlpha = .8; g.lineWidth = 10; g.strokeStyle = '#fff'; g.beginPath(); g.ellipse(q[0], q[1], 80, 40, 0, 0, 7); g.stroke(); g.restore(); }
    if (t > e.hum) { const a = project(s.hH), b = project([.62,2.55,.1]); txt('Kapı değiştirme oranı', W/2, 305, 60, '#fff', { st: 16, sc: pop(e.hum) }); pill('İNSAN %66', clamp(a[0], 235, 800), a[1]-62, 56, '#fff', '#1c1208', pop(e.hum+.05)); pill('GÜVERCİN %96', clamp(b[0], 300, 760), b[1]-20, 56, '#FFC21A', '#1c1208', pop(at('daha', 6))); } }
  captions(t); }
function render(t) { const fr = Math.round(t*30), s = shot(t); draw(s.cam, { fr }); G2.clearRect(0, 0, W, H); overlay(t, s); }
