// "Fark eder miydin?" — bölüme özel dünya, karakterler, çekimler
'use strict';
const C = { lawn: hex('#7fae4a'), brick: hex('#d9b48c'), wall: hex('#d98f6a'), trim: hex('#f6ead6'), glass: hex('#5d86a6'), wood: hex('#a86a3a'), dark: hex('#2b2a33'), metal: hex('#3d4656'),
  leaf0: hex('#5fae3c'), leaf1: hex('#f08a1d'), roof0: hex('#c8452f'), roof1: hex('#2f7f9a'), knit0: hex('#f2b41f'), knit1: hex('#e0528c') };
let DATA, G2, WORDS, SC;
const at = (p, s = 0, e = 't0') => WORDS.find(w => w.s >= s && w.w.toLowerCase().startsWith(p.toLowerCase()))[e];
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
const TORSO = [[0,.62],[.09,.615],[.15,.585],[.185,.52],[.195,.42],[.198,.28],[.205,.14],[.215,.03],[.20,-.02],[.14,-.045],[0,-.05]];
const HAIRCAP = [[0,1.0],[.38,.93],[.72,.70],[.93,.38],[1.0,.05],[1.0,-.12],[.9,-.16]];
function person(o, q) { // q: pos,yaw,look[yaw,pitch],talk,hL,hR (yerel hedef),walk,lean,sc,t,up
  const t = q.t || 0, id = q.id || 0, br = Math.sin(t*2.3+id*2)*.008, h = (o.h || 1) * (q.sc || 1), sq = q.sq || 1;
  let bob = br, f = [[-.105,.05,.02],[.105,.05,.02]];
  if (q.walk != null) { bob += Math.abs(Math.sin(q.walk))*.03; f = [0,1].map(i => { const a = q.walk+i*Math.PI; return [i ? .1 : -.1, .05+Math.max(0, Math.cos(a))*.11, Math.sin(a)*.27]; }); }
  const M = mul(T(q.pos[0], (q.pos[1] || 0)+(q.up || 0), q.pos[2]), RY(q.yaw || 0), S(h/Math.sqrt(sq), h*sq, h/Math.sqrt(sq)));
  const B = mul(M, T(0, .74+bob, 0), RX(q.lean || 0), RZ(Math.sin(t*1.1+id)*.012), RY(q.twist || 0));
  // bacaklar
  for (const i of [0,1]) { const hip = [i ? .1 : -.1, .76+bob, 0], [kn, ft] = ik(hip, [f[i][0], f[i][1]+.05, f[i][2]], .36, .36, [0,0,1]); limb(M, hip, kn, .088, .074, o.pants); ball(M, kn, .074, o.pants); limb(M, kn, ft, .074, .062, o.pants);
    ball(M, [ft[0], ft[1]-.045, ft[2]+.045], [.073,.052,.125], o.shoe); box(M, [ft[0], ft[1]-.085, ft[2]+.045], [.135,.03,.235], hex('#efe9dc'), 0, .015); }
  // gövde
  put(lathe('torso', TORSO), mul(B, S(1.05, 1, .82)), o.top);
  if (o.knit) for (let k = 0; k < 6; k++) { const r = [.219,.213,.208,.205,.202,.192][k]; put(torus(.045), mul(B, T(0, .03+k*.087, 0), S(1.05,1,.82), RX(Math.PI/2), S(r, r, r*1.1)), scl(o.top, k % 2 ? .88 : 1.08)); }
  else { put(torus(.05), mul(B, T(0,.0,0), S(1.05,1,.82), RX(Math.PI/2), S(.213)), scl(o.top, .8)); box(B, [0,.28,.163], [.014,.5,.012], scl(o.top,.55), 0, .004); for (const y of [.12,.26,.4]) ball(B, [.03,y,.17], .012, hex('#f7f2e6')); }
  put(torus(.3), mul(B, T(0,.60,.0), RX(Math.PI/2-.12), S(.088,.088,.1)), o.collar || scl(o.top, .9));
  limb(B, [0,.58,0], [0,.70,.01], .062, .058, o.skin);
  // kollar
  for (const i of [0,1]) { const sh = [i ? .205 : -.205, .50, 0], sw = q.walk != null ? Math.sin(q.walk+(i ? 0 : Math.PI))*.2 : 0, tg = (i ? q.hR : q.hL) || [i ? .27 : -.27, .03, .05+sw]; const [el, hd] = ik(sh, tg, .27, .26, [i ? .5 : -.5, -.7, -.5]);
    ball(B, sh, .078, o.top); limb(B, sh, el, .076, .062, o.top); ball(B, el, .062, o.top); const wr = add(el, scl(sub(hd, el), .82)); limb(B, el, wr, .062, .056, o.top); put(torus(.25), mul(B, T(...wr), S(.001)), o.top); limb(B, wr, hd, .040, .038, o.skin); ball(B, hd, [.056,.06,.056], o.skin);
    const dv = norm(sub(hd, el)); ball(B, add(hd, add(scl(dv,.035), [i ? -.04 : .04,.02,.01])), .022, o.skin); if ((i ? q.ptR : q.ptL)) limb(B, hd, add(hd, scl(dv, .13)), .02, .016, o.skin); }
  // baş
  const lk = q.look || [0,0], Hd = mul(B, T(0,.845,.015), RY(lk[0]), RX(lk[1]+Math.sin(t*3.1+id)*.02*(q.talk ? 1.6 : .5)), RZ(q.tilt || 0)), R = .2;
  ball(Hd, [0,0,0], [R*.95, R*1.03, R*.96], o.skin); ball(Hd, [0,-.07,.025], [.155,.125,.15], o.skin);
  for (const s of [-1,1]) { ball(Hd, [s*.19,-.01,-.005], [.03,.045,.035], scl(o.skin,.93)); }
  const bl = (((t*.37+id*.31) % 1) < .035) ? .12 : 1, eo = q.wow ? 1.3 : 1;
  for (const s of [-1,1]) { ball(Hd, [s*.072,.012,.172], [.036*eo,.044*bl*eo,.022], hex('#ffffff'), 4); ball(Hd, [s*.070+(q.ex || 0)*.012,.012,.189], [.0205,.028*bl,.012], hex('#1b1414'), 4); ball(Hd, [s*.070+.007,.023,.200], .006*bl, [1,1,1], 4, .6);
    put(rbox(.07,.018,.02,.008), mul(Hd, T(s*.073,.080+(q.wow ? .025 : 0)+(q.talk ? Math.sin(t*5+id)*.006 : 0),.183), RZ(-s*.12), RY(s*.35)), o.hair); ball(Hd, [s*.112,-.05,.148], [.034,.022,.014], mix3(o.skin, hex('#e8584a'), .35)); }
  ball(Hd, [0,-.028,.198], [.026,.024,.028], mix3(o.skin, hex('#d8705a'), .25));
  const mo = q.talk ? .25+.75*Math.abs(Math.sin(t*11+id)*Math.sin(t*6.3+id*2)) : (q.wow ? 1.2 : .12);
  ball(Hd, [0,-.092,.168], [.036-(q.wow ? .008 : 0),.006+.022*mo,.016], hex('#6e1f22')); if (mo > .5) ball(Hd, [0,-.1-.006*mo,.176], [.02,.008,.012], hex('#e06a66'));
  if (o.beard) { put(sphere(), mul(Hd, T(0,-.115,.02), S(.162,.09,.155)), o.hair); put(torus(.35), mul(Hd, T(0,-.09,.155), RX(-.15), S(.048,.032,.05)), o.hair); }
  put(lathe('hair', HAIRCAP), mul(Hd, T(0,.035,-.018), RX(-.42), S(...(o.cap ? [.203,.17,.203] : [.212,.205,.212]))), o.hair);
  if (o.long) { ball(Hd, [0,-.06,-.1], [.19,.24,.12], o.hair); for (const s of [-1,1]) { ball(Hd, [s*.165,-.08,-.01], [.052,.18,.085], o.hair); } ball(Hd, [.075,.155,.115], [.12,.055,.08], o.hair); ball(Hd, [-.09,.145,.11], [.09,.05,.07], o.hair); }
  else if (!o.cap) { for (let k = 0; k < 6; k++) ball(Hd, [-.1+k*.042, .165+.018*Math.sin(k*2), .10-.01*Math.abs(k-2.5)], [.042,.045,.06], o.hair); }
  if (o.cap) { put(lathe('cap', [[0,1],[.4,.92],[.75,.68],[.96,.32],[1.02,0],[.98,-.03]]), mul(Hd, T(0,.055,-.01), RX(-.08), S(.216,.185,.22)), o.cap); put(sphere(), mul(Hd, T(0,.065,.19), RX(.16), S(.15,.014,.12)), scl(o.cap,.85)); ball(Hd, [0,.24,-.01], .018, scl(o.cap,.8)); }
  if (o.glasses) { for (const s of [-1,1]) put(torus(.13), mul(Hd, T(s*.074,.012,.2), RY(s*.18), S(.055,.055,.05)), C.dark, 4); box(Hd, [0,.018,.212], [.04,.012,.01], C.dark, 4, .004); }
  return { M, B, Hd, head: pt(Hd, [0,.28,0]) };
}
function map3(M, p, rx, k = 1) { for (let i = 0; i < 4; i++) put(rbox(.13,.30,.008,.004), mul(M, T(...p), RX(rx), T((i-1.5)*.122*k,0,(i%2?.012:-.012)), RY((i%2?-1:1)*.22), S(k,k,1)), i%2 ? hex('#f3ead0') : hex('#e2efcf'));
  for (let i = 0; i < 7; i++) put(rbox(.06,.012,.004,.002), mul(M, T(...p), RX(rx), T((i-3)*.06,Math.sin(i*1.3)*.08,.026), RZ(Math.sin(i*2)*.7)), i == 4 ? hex('#e23b2e') : hex('#4a8fd0')); }
// --- dünya ---
function tree(p, s, c, seed, t) { const M = mul(T(...p), S(s), RZ(Math.sin(t*.9+seed)*.012)); limb(M, [0,0,0], [.03,1.5,0], .17, .11, C.wood); limb(M, [.02,1.1,0], [.55,1.75,.1], .08, .05, C.wood); limb(M, [.02,1.2,0], [-.5,1.8,.05], .08, .05, C.wood);
  const L = [[0,2.35,0,.85],[-.68,1.95,.12,.6],[.7,2.0,.15,.62],[.12,1.85,.5,.55],[-.3,2.75,-.05,.55],[.42,2.72,.05,.52],[0,3.05,0,.42]]; L.forEach((l, i) => put(blob(i % 3), mul(M, T(l[0]+Math.sin(t*1.3+i)*.015, l[1], l[2]), RY(i*1.7+seed), S(l[3])), scl(c, .88+.22*rnd(i+seed)))); }
function conifer(p, s, seed) { const M = mul(T(...p), S(s)); limb(M, [0,0,0], [0,.5,0], .1, .1, C.wood); for (let i = 0; i < 4; i++) put(cyl(.12), mul(M, T(0,.4+i*.48,0), RY(i+seed), S(.72-i*.15,.85,.72-i*.15)), scl(hex('#2f7048'), .9+.1*i)); }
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
function bike(p, yaw) { const M = mul(T(...p), RY(yaw), RX(-.10)), c = hex('#19b6a4'); for (const x of [-.44,.44]) { put(torus(.07), mul(M, T(x,.31,0), S(.29)), C.dark); put(torus(.03), mul(M, T(x,.31,0), S(.265)), hex('#cfd6dc'), 4); for (let k = 0; k < 6; k++) { const a = k*Math.PI/6; limb(M, [x+Math.cos(a)*.26,.31+Math.sin(a)*.26,0], [x-Math.cos(a)*.26,.31-Math.sin(a)*.26,0], .005, .005, hex('#cfd6dc')); } }
  const a = [-.44,.31,0], b = [-.06,.30,0], s = [-.17,.70,0], h = [.30,.72,0], f = [.44,.31,0]; for (const [u, v] of [[a,b],[a,s],[b,s],[s,h],[b,h],[h,f]]) limb(M, u, v, .024, .024, c); limb(M, s, [-.19,.80,0], .018, .018, C.metal); ball(M, [-.2,.82,0], [.13,.035,.065], C.dark); limb(M, h, [.27,.86,0], .018, .018, C.metal); limb(M, [.27,.86,-.2], [.27,.86,.2], .016, .016, C.metal); box(M, [.52,.72,0], [.22,.17,.26], hex('#c9935a'), 0, .03); }
function lamp(p) { const M = T(...p); put(cyl(.7), mul(M, S(.13,.25,.13)), C.metal); limb(M, [0,.2,0], [0,2.7,0], .045, .035, C.metal); ball(M, [0,2.88,0], .19, hex('#fff1cc'), 4, .45); put(cyl(.3), mul(M, T(0,3.02,0), S(.16,.12,.16)), C.metal); }
function bench(p, yaw) { const M = mul(T(...p), RY(yaw)); for (let i = 0; i < 3; i++) box(M, [0,.44,-.16+i*.15], [1.35,.05,.125], C.wood); for (let i = 0; i < 2; i++) box(M, [0,.66+i*.17,-.27-.03*i], [1.35,.12,.045], C.wood); for (const s of [-.55,.55]) { box(M, [s,.22,0], [.06,.44,.4], C.metal); box(M, [s,.62,-.29], [.06,.5,.05], C.metal); } return M; }
function pet(M, cat, t) { const c = cat ? hex('#e88a3a') : hex('#c98a4e'), w = hex('#fff3e2'), tail = Math.sin(t*(cat ? 1.6 : 9))*(cat ? .35 : .5); M = mul(M, S(1.12));
  ball(M, [0,.15,-.05], [.135,.165,.15], c); ball(M, [0,.25,.03], [.105,.16,.105], c); ball(M, [0,.22,.095], [.07,.12,.05], w); for (const s of [-1,1]) { limb(M, [s*.06,.2,.09], [s*.06,.02,.13], .038, .034, c); ball(M, [s*.06,.02,.15], [.042,.028,.055], w); ball(M, [s*.12,.07,.0], [.06,.075,.1], c); }
  const H = mul(M, T(0,.46,.07), RZ(Math.sin(t*1.3)*.08), RY(.25+Math.sin(t*.7)*.2)); ball(H, [0,0,0], cat ? [.125,.108,.108] : [.112,.118,.115], c);
  if (cat) { for (const s of [-1,1]) { put(cyl(.05), mul(H, T(s*.075,.065,0), RZ(-s*.28), S(.048,.11,.03)), c); put(cyl(.05), mul(H, T(s*.073,.068,.014), RZ(-s*.28), S(.028,.075,.022)), hex('#f3a7a0')); for (const y of [-.02,-.036]) limb(H, [s*.05,y,.1], [s*.17,y*1.9+.02,.09], .003, .002, w); } ball(H, [0,-.03,.085], [.055,.038,.04], w); ball(H, [0,-.012,.122], [.014,.01,.01], hex('#e06a66')); for (let k = -1; k < 2; k++) box(H, [k*.03,.092,.055], [.014,.02,.05], hex('#a9531a'), 0, .005); }
  else { for (const s of [-1,1]) put(sphere(), mul(H, T(s*.112,-.02,-.005), RZ(s*.25), S(.034,.095,.055)), hex('#7a4a26')); ball(H, [0,-.035,.115], [.058,.046,.075], w); ball(H, [0,-.012,.186], [.026,.02,.018], C.dark, 4); ball(H, [0,-.075,.15], [.024,.012,.04], hex('#e8606a')); put(torus(.16), mul(M, T(0,.36,.045), RX(1.35), S(.088)), hex('#d8322c')); }
  for (const s of [-1,1]) { ball(H, [s*.047,.022,.098], [.017,.021,.012], hex('#17110e'), 4); ball(H, [s*.047+.005,.03,.109], .005, [1,1,1], 4, .6); }
  let p0 = [0,.08,-.17]; for (let k = 1; k <= 6; k++) { const a = k/6, p1 = cat ? [.05+Math.sin(a*2.4+tail)*.17,.08+a*.30,-.2-.05*a] : [Math.sin(tail)*a*.16,.08+a*.22,-.18-a*.10]; limb(M, p0, p1, .034, .03, c); ball(M, p1, .031, c); p0 = p1; } }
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
const WPOS = [-.60,0,.72], RPOS = [.52,0,-.55], yawTo = (a, b) => Math.atan2(b[0]-a[0], b[2]-a[2]);
const CAM0 = { eye: [.12,1.72,6.5], at: [.02,1.72,-1], fov: .80, focus: 6.4, dof: .02 };
const camMix = (a, b, k) => { const o = {}; for (const q of ['eye','at']) o[q] = mix3(a[q], b[q], k); for (const q of ['fov','focus','dof']) o[q] = lerp(a[q], b[q], k); return o; };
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
const F = (s, w = 900) => { G2.font = `${w} ${s}px Inter`; };
function txt(s, x, y, size, col = '#fff', { w = 900, al = 'center', st = 0, a = 1, sc = 1, rot = 0 } = {}) { const g = G2; g.save(); g.globalAlpha *= a; g.translate(x, y); g.rotate(rot); g.scale(sc, sc); F(size, w); g.textAlign = al; g.textBaseline = 'middle'; g.lineJoin = 'round'; if (st) { g.lineWidth = st; g.strokeStyle = 'rgba(20,14,10,.92)'; g.strokeText(s, 0, 0); } g.fillStyle = col; g.fillText(s, 0, 0); g.restore(); }
function pill(s, x, y, size, bg, fg, k = 1) { if (k <= 0) return; const g = G2; g.save(); g.translate(x, y); g.scale(k, k); F(size, 900); const w = g.measureText(s).width+size*1.3, h = size*1.75; g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 22; g.shadowOffsetY = 7; g.fillStyle = bg; g.beginPath(); g.roundRect(-w/2, -h/2, w, h, h/2); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, size*.04); g.restore(); }
let CAPS = [];
function buildCaptions() { F(84); let cur = []; const flush = () => { if (cur.length) CAPS.push(cur); cur = []; }; WORDS.forEach((w, i) => { const s = [...cur, w].map(q => q.w).join(' '); if (cur.length && (cur[0].s != w.s || cur.length >= 3 || G2.measureText(s).width > 860)) flush(); cur.push(w); if (/[.,?]$/.test(w.w)) flush(); }); flush(); CAPS.forEach((c, i) => { c.t0 = i ? c[0].t0-.04 : 0; c.t1 = i+1 < CAPS.length ? CAPS[i+1][0].t0-.04 : 99; }); }
const YC = 1405;
function captions(t) { const c = CAPS.find(c => t >= c.t0 && t < c.t1); if (!c) return; const g = G2; let size = 84; F(size); let gap = 24, ws = c.map(w => g.measureText(w.w).width), tot = ws.reduce((a, b) => a+b, 0)+gap*(c.length-1); const k0 = Math.min(1, 940/tot), inn = c.t0 == 0 ? 1 : .86+.14*back(clamp((t-c.t0)/.16)); g.save(); g.translate(W/2, YC); g.scale(k0*inn, k0*inn); let x = -tot/2;
  c.forEach((w, i) => { const act = t >= w.t0-.03 && (i+1 >= c.length || t < c[i+1].t0-.03); if (act) { const k = .9+.1*back(clamp((t-w.t0+.03)/.12)); g.save(); g.translate(x+ws[i]/2, 0); g.scale(k, k); g.fillStyle = '#FFC21A'; g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 18; g.beginPath(); g.roundRect(-ws[i]/2-15, -58, ws[i]+30, 114, 24); g.fill(); g.restore(); txt(w.w, x+ws[i]/2, 0, size, '#1c1208'); } else txt(w.w, x+ws[i]/2, 0, size, '#fff', { st: 17, a: t < w.t0 ? .96 : 1 }); x += ws[i]+gap; }); g.restore(); }
function ring(x, y, r, a = 1) { const g = G2; g.save(); g.globalAlpha = a; g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 34; g.shadowOffsetY = 12; g.lineCap = 'round'; const q = .80; g.strokeStyle = '#7a4320'; g.lineWidth = 44; g.beginPath(); g.moveTo(x+Math.cos(q)*(r+26), y+Math.sin(q)*(r+26)); g.lineTo(x+Math.cos(q)*(r+190), y+Math.sin(q)*(r+190)); g.stroke(); g.strokeStyle = '#a9622f'; g.lineWidth = 16; g.stroke(); g.lineWidth = 24; const gr = g.createLinearGradient(x-r, y-r, x+r, y+r); gr.addColorStop(0, '#ffe9a8'); gr.addColorStop(.45, '#f2a900'); gr.addColorStop(1, '#a86400'); g.strokeStyle = gr; g.beginPath(); g.arc(x, y, r+8, 0, 7); g.stroke(); g.shadowColor = 'transparent'; g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 9; g.beginPath(); g.arc(x, y, r-22, 3.5, 4.5); g.stroke(); g.restore(); }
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
