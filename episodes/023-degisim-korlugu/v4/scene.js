// "Fark eder miydin?" — bölüme özel dünya, karakterler, çekimler
'use strict';
const C = { lawn: hex('#7fae4a'), brick: hex('#d9b48c'), wall: hex('#d98f6a'), trim: hex('#f6ead6'), glass: hex('#5d86a6'), wood: hex('#a86a3a'), dark: hex('#2b2a33'), metal: hex('#3d4656'),
  leaf0: hex('#5fae3c'), leaf1: hex('#f08a1d'), roof0: hex('#c8452f'), roof1: hex('#2f7f9a'), knit0: hex('#f2b41f'), knit1: hex('#e0528c') };
let K = {};
function setup(d) {
  DATA = d; WORDS = d.words; SC = d.s;
  initGL(document.getElementById('gl')); G2 = document.getElementById('ov').getContext('2d');
  K = { morphEnd: at('dönüşse', 0, 't1'), door: at('kapı', 2) + .25, replay: at('kapının', 2) + .1, cmp: SC[3], crowd: at('ama', 3), you: SC[4], wide: at('Bu', 4), five: at('5', 4), reveal: SC[5], last: SC[6], rew: at('yorumlara', 6) + .1, end: d.total };
  buildCaptions();
}
// --- karakter ---
const P_A = { skin: hex('#e8b48f'), hair: hex('#2a1d18'), top: hex('#2f6fd6'), pants: hex('#3a3f52'), shoe: hex('#f3efe6'), h: 1.0, glasses: 1, collar: hex('#f4f4f4') };
const P_B = { skin: hex('#d99c74'), hair: hex('#c9863a'), top: hex('#e8dcc4'), pants: hex('#6b4a34'), shoe: hex('#3a2a22'), h: 1.05, beard: 1, cap: hex('#c23b34') };
const P_W = { skin: hex('#f0c09c'), hair: hex('#6b2f1c'), top: C.knit0, pants: hex('#35507a'), shoe: hex('#ffffff'), h: .97, long: 1, knit: 1 };
const MORPH = [P_A,
  { ...P_B, skin: hex('#8a5636'), hair: hex('#15100e'), top: hex('#e2442f'), cap: null, beard: 1, h: 1.08 },
  { ...P_A, skin: hex('#f3c6a4'), hair: hex('#e8e4dc'), top: hex('#3f9b5b'), pants: hex('#6b5b48'), h: .93, beard: 1 },
  { ...P_W, hair: hex('#141218'), top: hex('#8a4fd0'), knit: 0, h: .96 },
  { ...P_B, h: 1.0, cap: hex('#f2b41f'), top: hex('#ff7a1a'), beard: 0 },
  { ...P_A, skin: hex('#7a4a30'), top: hex('#f4f4f4'), hair: hex('#1a1412'), h: 1.04 }];
const CARR = { skin: hex('#d9a078'), hair: hex('#3a2a20'), top: hex('#f0741f'), pants: hex('#3c5a86'), shoe: hex('#5a3a22'), h: 1.0, cap: hex('#f6c928') };
// --- dünya ---
function tree(p, s, c, seed, t) { const M = mul(T(...p), S(s), RZ(Math.sin(t*.9+seed)*.012)); limb(M, [0,0,0], [.03,1.5,0], .17, .11, C.wood); limb(M, [.02,1.1,0], [.55,1.75,.1], .08, .05, C.wood); limb(M, [.02,1.2,0], [-.5,1.8,.05], .08, .05, C.wood);
  const L = [[0,2.35,0,.85],[-.68,1.95,.12,.6],[.7,2.0,.15,.62],[.12,1.85,.5,.55],[-.3,2.75,-.05,.55],[.42,2.72,.05,.52],[0,3.05,0,.42]]; L.forEach((l, i) => put(blob(i % 3), mul(M, T(l[0]+Math.sin(t*1.3+i)*.015, l[1], l[2]), RY(i*1.7+seed), S(l[3])), scl(c, .88+.22*rnd(i+seed)))); }
function building(roof, t) { const M = T(0,0,-11.5), W0 = 8.6, H0 = 3.7;
  box(M, [0,H0/2,0], [W0,H0,3], C.wall, 3, .04); box(M, [0,.18,.05], [W0+.2,.36,3.1], C.trim); box(M, [0,H0,.0], [W0+.4,.2,3.4], C.trim, 0, .06);
  put(prism(), mul(M, T(0,H0+.08,0), RY(Math.PI/2), S(3.9,1.75,W0+.7)), roof, 5);
  for (let i = 0; i < 6; i++) { const x = -3.7+i*1.48; if (Math.abs(x) < 1) continue; for (const y of [1.15,2.65]) { box(M, [x,y,1.5], [.74,1.02,.1], C.trim); box(M, [x,y,1.54], [.58,.86,.08], C.glass, 4, .02, .12); box(M, [x,y,1.59], [.035,.86,.03], C.trim, 0, .01); box(M, [x,y,1.59], [.58,.035,.03], C.trim, 0, .01); } }
  // giriş ve saat kulesi
  box(M, [0,2.9,1.0], [2.1,5.8,1.5], scl(C.wall,1.06), 3, .04); box(M, [0,5.8,1.0], [2.4,.2,1.8], C.trim, 0, .05); put(cyl(.02), mul(M, T(0,5.88,1), RY(Math.PI/4), S(1.55,1.9,1.55)), roof, 5); ball(M, [0,7.85,1], .09, hex('#f2c14a'), 4);
  put(cyl(1), mul(M, T(0,4.85,1.72), RX(Math.PI/2), S(.62,.1,.62)), C.trim); put(cyl(1), mul(M, T(0,4.85,1.78), RX(Math.PI/2), S(.52,.07,.52)), hex('#fffaf0'), 0, .15);
  for (let i = 0; i < 12; i++) { const a = i/12*2*Math.PI; box(M, [Math.sin(a)*.42,4.85+Math.cos(a)*.42,1.86], [.035,.035,.02], C.dark, 0, .008); }
  put(rbox(.04,.36,.02,.008), mul(M, T(0,4.85,1.89), RZ(-.55), T(0,.16,0)), C.dark); put(rbox(.05,.26,.02,.008), mul(M, T(0,4.85,1.90), RZ(1.9), T(0,.11,0)), C.dark);
  box(M, [0,1.05,1.78], [1.0,2.1,.12], hex('#6b3a22')); box(M, [0,1.05,1.85], [.03,2.0,.03], C.dark); for (const s of [-1,1]) { put(cyl(.9), mul(M, T(s*.8,.3,2.15), S(.12,2.2,.12)), C.trim); ball(M, [s*.1,1.05,1.88], .035, hex('#f2c14a'), 4); } box(M, [0,2.6,2.0], [2.05,.22,.75], C.trim, 0, .05); for (let i = 0; i < 3; i++) box(M, [0,.08+i*.1,2.55-i*.2], [2.3-i*.15,.16,.5], C.trim, 0, .03); }
function door(x, t) { const M = T(x, .13+Math.abs(Math.sin(t*13))*.02, .10); box(M, [0,1.12,0], [2.5,2.24,.09], hex('#8f4f28'), 0, .025); for (const u of [-.63,.63]) for (const [y, h] of [[.62,.82],[1.62,.86]]) { for (const z of [-1,1]) { box(M, [u,y,z*.045], [.98,h,.04], hex('#7a3f1e'), 0, .018); box(M, [u,y,z*.06], [.78,h-.2,.04], hex('#a25d32'), 0, .018); } } box(M, [0,1.12,0], [.03,2.24,.11], hex('#4a2511')); for (const s of [-1,1]) for (const z of [-1,1]) ball(M, [s*.12,1.08,z*.09], .045, hex('#f2c14a'), 4); }
const TUFT = []; for (let i = 0; i < 520; i++) { const x = (rnd(i)-.5)*17, z = -rnd(i+900)*11+3.5; const r = Math.hypot(x*.9, z+.1); if (r > 3.3 && !(Math.abs(x) < 1.35 && z < 0) && z > -8.6) TUFT.push([x, z, i]); }
function world(st, t) {
  put(cyl(1), mul(T(0,-.3,-6), S(30,.3,30)), C.lawn, 1);
  put(cyl(1), mul(T(0,-.27,-.1), S(3.15,.3,3.15)), C.brick, 2); put(torus(.03), mul(T(0,.025,-.1), RX(Math.PI/2), S(3.15)), C.trim); box(I(), [0,-.08,-5.5], [2.3,.2,6.6], C.brick, 2, .02);
  building(mix3(C.roof0, C.roof1, st.roof), t); tree([-2.25,0,-5.2], 1.15, mix3(C.leaf0, C.leaf1, st.tree), 1, t);
  tree([3.6,0,-6.8], 1.0, hex('#4d9440'), 5, t); tree([-5.2,0,-7.6], 1.2, hex('#5a9c44'), 9, t); conifer([2.5,0,-8.2], 1.25, 2); conifer([-3.9,0,-8.4], 1.35, 4); conifer([5.6,0,-5.5], 1.4, 1); conifer([-6.2,0,-4], 1.3, 3);
  if (!st.noLamp) lamp([1.72,0,-3.0]); lamp([-3.3,0,-2.2]); if (st.bike) bike([1.42,0,-2.62], .28);
  const bm = bench([-1.35,0,-2.35], .38); pet(mul(bm, T(-.36,.46,.0)), st.cat, t);
  for (const [x, z, i] of TUFT) { const s = .8+rnd(i+3)*.8; for (let k = 0; k < 3; k++) put(cyl(.06), mul(T(x+(k-1)*.035,-.01,z), RZ((k-1)*-.32+Math.sin(t*1.8+x)*.06), S(.017,.13*s,.017)), scl(C.lawn, .8+.5*rnd(i+k))); if (i % 9 == 0) { limb(I(), [x,0,z], [x,.17*s,z], .007, .006, hex('#4d8a3a')); ball(I(), [x,.18*s,z], .038, [hex('#ffffff'), hex('#ffd23f'), hex('#ff7f8e')][i % 3]); ball(I(), [x,.2*s,z+.012], .017, hex('#f2a51f')); } }
  for (let i = 0; i < 5; i++) { const x = ((i*5.3+20) % 24)-12+.35*Math.sin(t/DATA.total*2*Math.PI+i), y = 8.6+1.5*rnd(i), z = -20-3*rnd(i+5); for (let k = 0; k < 5; k++) ball(I(), [x+(k-2)*.75,y+.28*Math.sin(k*1.8+i),z], [.8,.5+.18*Math.sin(k*2.1),.6], [1.0,1.0,1.02], 0, .22); }
}
// --- akış ---
const WPOS = [-.60,0,.72], RPOS = [.52,0,-.55];
const CAM0 = { eye: [.12,1.72,6.5], at: [.02,1.72,-1], fov: .80, focus: 6.4, dof: .02 };
function talkers(t, st, o = {}) { const y1 = yawTo(WPOS, RPOS), y2 = yawTo(RPOS, WPOS), cam = o.you || 0;
  const ge = Math.sin(t*2.6), pointing = o.point || 0;
  person({ ...P_W, top: mix3(C.knit0, C.knit1, st.knit) }, { pos: WPOS, yaw: lerp(y1, .05, cam*.75), look: [lerp(.05+Math.sin(t*.8)*.08, .02, cam), .02], talk: o.wt, t, id: 1, hR: pointing ? [lerp(.27,.42,pointing), lerp(.03,.66+ge*.03,pointing), lerp(.05,.36,pointing)] : null, ptR: pointing > .5, hL: cam ? null : [-.12, .32+ge*.03, .27], tilt: cam*.12, wow: cam > .5 && o.wow });
  if (o.noR) return; const q = { pos: RPOS, yaw: lerp(y2, -.08, cam*.8), look: [0, .03], talk: o.rt, t, id: 3, hL: [-.13,.27,.34], hR: [.13,.27,.34], tilt: -cam*.12, sq: o.sq || 1, ex: 0 };
  const r = person(o.R || (st.sw ? P_B : P_A), q); map3(r.B, [0,.34,.40], -.75); }
function state(t) { const a = K.morphEnd, k = (s, e) => ease(prog(t, s, e)); return { tree: k(.8, K.door-1.2), roof: k(1.6, K.door), knit: k(3.0, K.door+.2), sw: t > K.door, bike: t < K.door, cat: t > K.door }; }
const OLD = { tree: 0, roof: 0, knit: 0, sw: true, bike: true, cat: true };
function doorScene(t, td, st) { // td: kapı zamanı (0 = tam ortada)
  const x = -td*2.55; if (Math.abs(x) < 6) { door(x, td); const w = td*8.2; const hp = s => ({ hL: [-.2,.42,.30], hR: [.2,.42,.30], walk: w, yaw: -Math.PI/2, t });
    person(CARR, { pos: [x-1.62,0,.10], ...hp(), id: 5, yaw: -Math.PI/2, hL: [-.22,.30,-.22], hR: [.22,.30,-.22] });
    const rear = td < 0 ? P_B : P_A; person(rear, { pos: [x+1.60,0,.10], ...hp(), id: 6 }); } }
function shot(t) { // sahneyi kurar, kamerayı döndürür
  const e = K, st = state(t);
  if (t < e.replay) {
    const push = ease(prog(t, SC[1]-.3, SC[1]+2.2)), dv = ease(prog(t, SC[2]-.2, e.door-.25));
    let cam = camMix(CAM0, { eye: [-.18,1.62,4.75], at: [.03,1.52,-1], fov: .80, focus: 5, dof: .02 }, push); cam = camMix(cam, { eye: [.02,1.42,3.35], at: [.06,1.28,-1], fov: .80, focus: 3.6, dof: .02 }, dv); cam.eye[0] += Math.sin(t*.7)*.03; cam.eye[1] += Math.sin(t*.9)*.015;
    const i = Math.floor(t/.24), mor = t < e.morphEnd; const f = (t % .24)/.24; world(st, t);
    talkers(t, st, { rt: t > SC[1] && t < SC[2] || t < e.morphEnd, wt: t > e.morphEnd+.2 && t < SC[1] || t > SC[2]-.1, point: ease(prog(t, SC[1]+3.2, SC[1]+3.8)), R: mor ? MORPH[i % MORPH.length] : null, sq: mor ? 1+.16*Math.sin(f*Math.PI*2)*Math.exp(-f*2) : 1 });
    if (t > e.door-2.4) doorScene(t, t-e.door, st); return { cam };
  }
  if (t < e.cmp) { // tepeden tekrar: değiş tokuş
    const u = prog(t, e.replay, e.cmp), td = lerp(-.62, 1.2, u); world({ ...st, noLamp: true }, t); const k = ease(u); const cam = { eye: [lerp(2.6,1.3,k), lerp(4.9,4.4,k), lerp(-4.7,-4.7,k)], at: [lerp(.55,.1,k),.75,-.05], fov: .74, focus: 6, dof: .05, shc: [0,1,-1] };
    const mid = td; talkers(t, st, { noR: true, wt: 0, point: 1 }); door(-td*2.55, td); const dx = -td*2.55;
    person(CARR, { pos: [dx-1.62,0,.10], yaw: -Math.PI/2, walk: td*8, t, id: 5, hL: [-.22,.30,-.22], hR: [.22,.30,-.22] });
    const y2 = yawTo(RPOS, WPOS), sw = ease(prog(td, -.1, .75)); // B arkadan gelir ve kalır, A kapıyı tutup gider
    const rear = [dx+1.6,0,.1]; let bp = td < 0 ? rear : mix3([1.6+.0,0,.1], RPOS, ease(prog(td, 0, .55))); if (td > 0) bp[2] -= .62*Math.sin(ease(prog(td, 0, .55))*Math.PI); let ap = td < 0 ? RPOS : td < .55 ? mix3(RPOS, [dx+1.62,0,-.05], ease(prog(td, 0, .55))) : [dx+1.6,0,.05];
    person(P_B, { pos: bp, yaw: lerp(-Math.PI/2, y2, ease(prog(td, .1, .6))), walk: td < .55 ? td*8 : null, t, id: 6, hL: [-.13,.3,.32], hR: [.13,.3,.32] });
    person(P_A, { pos: ap, yaw: lerp(y2, -Math.PI/2, ease(prog(td, 0, .4))), walk: td > 0 ? td*9 : null, t, id: 3, hL: [-.15,.36,.3], hR: [.15,.36,.3] });
    return { cam, a: ap, b: bp, td };
  }
  if (t < e.crowd) { world(st, t); const k = back(clamp(prog(t, e.cmp, e.cmp+.35)));
    const talk = t > at('sesi', 3)-.05 && t < at('kıyafeti', 3); const a = person(P_A, { pos: [-.43,0,.9], yaw: .12, t, id: 3, talk, sc: k, look: [.0,0] }), b = person(P_B, { pos: [.43,0,.9], yaw: -.12, t, id: 8, talk, sc: k });
    const u = prog(t, e.cmp, e.crowd); return { cam: { eye: [lerp(-.35,.35,u),1.35,4.9], at: [0,1.04,.9], fov: .80, focus: 4, dof: .05 }, cmp: true }; }
  if (t < e.you) { world(st, t); const u = ease(prog(t, e.crowd-.1, e.crowd+1.6)), n8 = at("8'i", 3); const heads = [];
    for (let i = 0; i < 15; i++) { const r = Math.floor(i/3), c = i % 3, j = (i*7) % 15, miss = j < 8, tm = n8+(miss ? j*.07 : .62+(j-8)*.04), on = prog(t, tm, tm+.25), ap = back(clamp(prog(t, e.crowd+.02*i, e.crowd+.02*i+.3))); if (prog(t, e.crowd+.02*i, 99) <= 0) continue;
      const tops = ['#e2442f','#3f9b5b','#8a4fd0','#f2b41f','#2f6fd6','#ff7a1a','#19b6a4','#e0528c'], hs = ['#2a1d18','#6b2f1c','#c9863a','#141218','#8d8a86'], sk = ['#e8b48f','#8a5636','#f3c6a4','#c98d64'];
      const pos = [(c-1)*1.12, 0, .62-r*.96]; put(cyl(1), mul(T(pos[0],.005,pos[2]), S(.40*Math.max(.01,ap),.03,.40*Math.max(.01,ap))), mix3(hex('#f2e3c8'), miss ? hex('#e2342c') : hex('#25b060'), on), 0, .15*on);
      const p = person({ skin: hex(sk[(i*3) % 4]), hair: hex(hs[(i*2) % 5]), top: hex(tops[(i*5) % 8]), pants: hex(['#35507a','#3a3f52','#6b4a34'][i % 3]), shoe: hex('#f3efe6'), h: .9+.08*rnd(i), long: i % 2, glasses: i % 5 == 0, beard: i % 4 == 2 }, { pos, yaw: 0, t: t+i, id: i, sc: Math.max(.01, ap), talk: miss, wow: !miss && on > .5, up: !miss ? Math.abs(Math.sin(on*Math.PI))*.22 : 0, hR: miss ? [.34,.5+.05*Math.sin(t*5+i),.3] : on > .5 ? [.36,.95,.1] : null, hL: !miss && on > .5 ? [-.36,.95,.1] : null }); heads.push([p.head, miss, on]); }
    return { cam: { eye: [lerp(.6,0,u), lerp(3.6,9.0,u), lerp(5.4,5.4,u)], at: [0,lerp(.9,.35,u),lerp(-.4,-1.55,u)], fov: .74, focus: lerp(6,10.5,u), dof: .02 }, heads }; }
  // sana döner
  world(t > e.end-.12 ? state(0) : st, t); const rew = ease(prog(t, e.rew, e.end-.05)), y = ease(prog(t, e.you, e.you+.55))*(1-ease(prog(t, e.last+1.2, e.rew))), inn = ease(prog(t, e.you, e.you+1.5))*(1-ease(prog(t, e.wide+.1, e.wide+1.6)));
  const endS = t > e.end-.12; talkers(endS ? t-e.end+0 : t, endS ? state(0) : st, { you: y, wow: t > e.five-.1 && t < e.reveal, rt: 0, R: endS ? P_A : null });
  const cam = camMix(CAM0, { eye: [-.10,1.5,4.9], at: [-.10,1.38,-1], fov: .72, focus: 4.7, dof: .06 }, inn); return { cam, lensOk: true };
}
// --- üst katman ---
const TG = () => [['Ağacın', [-2.25,2.7,-5.2], 215], ['binanın', [2.0,4.65,-10.6], 215], ['kadının', [WPOS[0],1.08,WPOS[2]], 185], ['kaybolan', [1.42,.52,-2.62], 200]];
function lensAt(t) { if (t < K.reveal-.35 || t > K.rew) return null; const P = TG().map(([w, p, r]) => [at(w, 5), ...project(p), r]); P.unshift([K.reveal-.45, 1300, 1500, 215]); let i = 0; while (i+1 < P.length && t >= P[i+1][0]-.12) i++; const a = P[Math.max(0, i-1)], b = P[i];
  if (t > K.last-.1) { const l = P[4], u = t-(K.last-.1), k = ease(clamp(u/.7)), s = u*1.25; return [lerp(l[1], 540+300*Math.sin(s), k), lerp(l[2], 760+250*Math.sin(s*1.7+.4), k), 200*(1-ease(prog(t, K.rew-.25, K.rew)))]; }
  const k = i ? outCubic(clamp((t-b[0]+.12)/.34)) : 1; return [lerp(a[1], b[1], k), lerp(a[2], b[2], k), lerp(a[3], b[3], k)]; }
function counter(t) { if (t < K.reveal-.4 || t > K.rew) return; const ts = TG().map(q => at(q[0], 5)+.12); for (let i = 0; i < 5; i++) { const x = W/2+(i-2)*138, y = 262, on = i < 4 ? prog(t, ts[i], ts[i]+.2) : 0, last = i == 4 && t > K.last, k = back(clamp(prog(t, K.reveal-.4+i*.05, K.reveal-.1+i*.05))), pu = last ? 1.12+.12*Math.sin(t*9) : 1+.25*Math.sin(on*Math.PI); const g = G2; g.save(); g.translate(x, y); g.scale(k*pu, k*pu); g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 20; g.shadowOffsetY = 6; g.fillStyle = on > .4 ? '#27B565' : last ? '#E2342C' : 'rgba(28,20,14,.82)'; g.beginPath(); g.arc(0, 0, 54, 0, 7); g.fill(); g.shadowColor = 'transparent'; g.lineWidth = 6; g.strokeStyle = '#fff'; g.stroke(); if (on > .4) { g.lineWidth = 12; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(-22, 2); g.lineTo(-6, 19); g.lineTo(24, -17); g.stroke(); } else txt('?', 0, 3, 62); g.restore(); } }
function overlay(t, s, L) { const g = G2, e = K;
  if (t < SC[1]-.05) { const o = 1-prog(t, SC[1]-.25, SC[1]-.05); txt('Fark eder', W/2, 262, 118, '#fff', { st: 24, a: o }); txt('miydin?', W/2, 388, 118, '#FFC21A', { st: 24, a: o }); }
  if (t > SC[1] && t < SC[2]-.3) { pill('CORNELL ÜNİVERSİTESİ', W/2, 262, 50, '#fff', '#1c1208', back(clamp(prog(t, SC[1]+.1, SC[1]+.45)))); pill('GERÇEK DENEY', W/2, 366, 42, '#E2342C', '#fff', back(clamp(prog(t, SC[1]+.35, SC[1]+.7)))); }
  if (t > e.replay && t < e.cmp) { if (Math.sin(t*9) > -.4) { g.fillStyle = '#E2342C'; g.beginPath(); g.arc(W/2-168, 262, 17, 0, 7); g.fill(); } txt('TEKRAR', W/2+20, 264, 66, '#fff', { st: 16 });
    const lab = (p, name, bg, fg, k) => { const q = project([p[0], 2.28, p[2]]); pill(name, clamp(q[0], 170, 910), q[1], 44, bg, fg, k); }; if (s.td != null) { const k = back(clamp(prog(t, e.replay+.15, e.replay+.45))); const near = Math.abs(project(s.a)[0]-project(s.b)[0]) < 190; lab([s.a[0], s.a[1], s.a[2]+(near ? .16 : 0)], 'ESKİ', '#2f6fd6', '#fff', k); lab(s.b, 'YENİ', '#fff', '#c23b34', k); } }
  if (s.cmp) { const tb = at('Boyu', 3), ts = at('sesi', 3), tk = at('kıyafeti', 3), t2 = tk+.8; const A = project([-.43,1.86,.9]), B = project([.43,1.95,.9]);
    const kb = prog(t, tb+.05, tb+.3); if (kb > 0 && t < ts) { g.save(); g.lineWidth = 9; g.setLineDash([22, 16]); g.strokeStyle = '#FFC21A'; for (const [q, d] of [[A, -1], [B, 1]]) { g.beginPath(); g.moveTo(q[0]-190*kb, q[1]); g.lineTo(q[0]+190*kb, q[1]); g.stroke(); } g.restore(); }
    if (t > ts-.05 && t < tk) { [[A, 2.1, '#5aa2ff'], [B, 5.2, '#ff8a5a']].forEach(([q, f, c]) => { g.save(); g.lineWidth = 12; g.lineCap = 'round'; g.strokeStyle = c; for (let k = 0; k < 11; k++) { const x = q[0]+(k-5)*24, h = 12+48*Math.abs(Math.sin(k*f*.42+t*(6+f*3)))*Math.exp(-Math.abs(k-5)*.12); g.beginPath(); g.moveTo(x, q[1]-60-h); g.lineTo(x, q[1]-60+h); g.stroke(); } g.restore(); }); }
    if (t > tk) { const k = back(clamp(prog(t, tk, tk+.25))); for (const [x, c] of [[-.43, '#5aa2ff'], [.43, '#ff8a5a']]) { const q = project([x,.98,1.05]); g.save(); g.lineWidth = 12; g.strokeStyle = c; g.setLineDash([34, 18]); g.lineDashOffset = -t*70; g.beginPath(); g.ellipse(q[0], q[1], 175*k, 235*k, 0, 0, 7); g.stroke(); g.restore(); } }
    pill(t < ts ? 'BOY' : t < tk ? 'SES' : 'KIYAFET', W/2, 300, 60, '#FFC21A', '#1c1208', back(clamp(prog(t, t < ts ? tb : t < tk ? ts : tk, (t < ts ? tb : t < tk ? ts : tk)+.22)))); }
  if (s.heads) { let n = 0; for (const [p, miss, on] of s.heads) { if (on > .3 && miss) n++; if (on > 0) { const q = project(p); pill(miss ? '✕' : '!', q[0], q[1]-22, 34, miss ? '#E2342C' : '#27B565', '#fff', back(clamp(on))); } } if (n) { txt(`${n}/15`, W/2, 205, 150, '#fff', { st: 26 }); txt('FARK ETMEDİ', W/2, 318, 58, '#FF5A4E', { st: 16 }); } else txt('15 kişi', W/2, 270, 120, '#fff', { st: 24, sc: back(clamp(prog(t, at('15', 3)-.05, at('15', 3)+.2))) }); }
  if (t > at('öyle', 4) && t < e.wide+.1) txt('Emin misin?', W/2, 280, 120, '#FFC21A', { st: 24, sc: back(clamp(prog(t, at('öyle', 4), at('öyle', 4)+.25))), rot: -.03 });
  if (t > e.five-.03 && t < e.reveal-.35) { const k = clamp(prog(t, e.five-.03, e.five+.22)); txt('5', W/2, 330, 330, '#FFC21A', { st: 40, sc: lerp(2.4, 1, outCubic(k)), a: clamp(k*3), rot: lerp(-.3, -.05, k) }); }
  counter(t); if (L && L[2] > 5) { ring(...L); if (t < e.last-.1) pill('ÖNCESİ', clamp(L[0],150,930), L[1]-L[2]-52 < 400 ? L[1]+L[2]+58 : L[1]-L[2]-52, 40, '#fff', '#1c1208'); else { const a = .5+.5*Math.sin(t*8); txt('?', L[0], L[1], 230, '#FFC21A', { st: 30, sc: .9+.1*a }); } }
  if (t > at('başa', 6)-.1 && t < e.rew) pill('5.’Yİ BULAN YORUMA', W/2, 400, 46, '#fff', '#c1261f', back(clamp(prog(t, at('ve', 6), at('ve', 6)+.25))));
  if (t > e.rew-.1) { const k = clamp(prog(t, e.rew-.1, e.rew+.1)); g.save(); g.globalAlpha = (1-prog(t, e.end-.1, e.end))*k; g.translate(W/2-30*Math.sin(t*20)*.3, 800); g.fillStyle = '#fff'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 30; for (const x of [-120, 30]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x+140, -105); g.lineTo(x+140, 105); g.closePath(); g.fill(); } g.restore(); }
  captions(t); }
function render(t) {
  const fr = Math.round(t*30); let gli = 0; if (t > K.replay-.12 && t < K.replay+.22) gli = 1-Math.abs(t-K.replay-.05)/.17; if (t > K.rew) gli = Math.sin(clamp(prog(t, K.rew, K.end))*Math.PI)*1.1; gli = clamp(gli);
  const s = shot(t); s.cam.shc = s.cam.shc || [0,1,-3.5]; draw(s.cam, { fr, glitch: gli });
  let L = s.lensOk ? lensAt(t) : null; if (L && L[2] < 6) L = null;
  if (L && t < K.last+.25) { const y = ease(prog(t, K.you, K.you+.55)); world(OLD, t); talkers(t, OLD, { you: y }); draw(s.cam, { fr, lens: L }); }
  G2.clearRect(0, 0, W, H); overlay(t, s, L);
}
