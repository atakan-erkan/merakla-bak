// v4 kiti: karakterler, eşyalar, altyazı ve üst katman araçları (bölüme özel değil)
'use strict';
let DATA, G2, WORDS, SC;
const at = (p, s = 0, e = 't0') => WORDS.find(w => w.s >= s && w.w.toLowerCase().startsWith(p.toLowerCase()))[e];
const COL = { dark: hex('#2b2a33'), metal: hex('#3d4656'), wood: hex('#a86a3a') };
const TORSO = [[0,.62],[.09,.615],[.15,.585],[.185,.52],[.195,.42],[.198,.28],[.205,.14],[.215,.03],[.20,-.02],[.14,-.045],[0,-.05]];
const HAIRCAP = [[0,1.0],[.38,.93],[.72,.70],[.93,.38],[1.0,.05],[1.0,-.12],[.9,-.16]];
function person(o, q) { // q: pos,yaw,look[yaw,pitch],talk,hL,hR (yerel hedef),walk,lean,sc,t,up
  const t = q.t || 0, id = q.id || 0, br = Math.sin(t*2.3+id*2)*.008, h = (o.h || 1) * (q.sc || 1), sq = q.sq || 1;
  let bob = br, f = [[-.105,.05,.02],[.105,.05,.02]];
  if (q.walk != null) { bob += Math.abs(Math.sin(q.walk))*.03; f = [0,1].map(i => { const a = q.walk+i*Math.PI; return [i ? .1 : -.1, .05+Math.max(0, Math.cos(a))*.11, Math.sin(a)*.27]; }); }
  if (q.feet) f = q.feet; // oturma vb. için ayak hedefleri (yerel)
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
  if (o.glasses) { for (const s of [-1,1]) put(torus(.13), mul(Hd, T(s*.074,.012,.2), RY(s*.18), S(.055,.055,.05)), COL.dark, 4); box(Hd, [0,.018,.212], [.04,.012,.01], COL.dark, 4, .004); }
  return { M, B, Hd, head: pt(Hd, [0,.28,0]) };
}
function map3(M, p, rx, k = 1) { for (let i = 0; i < 4; i++) put(rbox(.13,.30,.008,.004), mul(M, T(...p), RX(rx), T((i-1.5)*.122*k,0,(i%2?.012:-.012)), RY((i%2?-1:1)*.22), S(k,k,1)), i%2 ? hex('#f3ead0') : hex('#e2efcf'));
  for (let i = 0; i < 7; i++) put(rbox(.06,.012,.004,.002), mul(M, T(...p), RX(rx), T((i-3)*.06,Math.sin(i*1.3)*.08,.026), RZ(Math.sin(i*2)*.7)), i == 4 ? hex('#e23b2e') : hex('#4a8fd0')); }
function conifer(p, s, seed) { const M = mul(T(...p), S(s)); limb(M, [0,0,0], [0,.5,0], .1, .1, COL.wood); for (let i = 0; i < 4; i++) put(cyl(.12), mul(M, T(0,.4+i*.48,0), RY(i+seed), S(.72-i*.15,.85,.72-i*.15)), scl(hex('#2f7048'), .9+.1*i)); }
function bike(p, yaw) { const M = mul(T(...p), RY(yaw), RX(-.10)), c = hex('#19b6a4'); for (const x of [-.44,.44]) { put(torus(.07), mul(M, T(x,.31,0), S(.29)), COL.dark); put(torus(.03), mul(M, T(x,.31,0), S(.265)), hex('#cfd6dc'), 4); for (let k = 0; k < 6; k++) { const a = k*Math.PI/6; limb(M, [x+Math.cos(a)*.26,.31+Math.sin(a)*.26,0], [x-Math.cos(a)*.26,.31-Math.sin(a)*.26,0], .005, .005, hex('#cfd6dc')); } }
  const a = [-.44,.31,0], b = [-.06,.30,0], s = [-.17,.70,0], h = [.30,.72,0], f = [.44,.31,0]; for (const [u, v] of [[a,b],[a,s],[b,s],[s,h],[b,h],[h,f]]) limb(M, u, v, .024, .024, c); limb(M, s, [-.19,.80,0], .018, .018, COL.metal); ball(M, [-.2,.82,0], [.13,.035,.065], COL.dark); limb(M, h, [.27,.86,0], .018, .018, COL.metal); limb(M, [.27,.86,-.2], [.27,.86,.2], .016, .016, COL.metal); box(M, [.52,.72,0], [.22,.17,.26], hex('#c9935a'), 0, .03); }
function lamp(p) { const M = T(...p); put(cyl(.7), mul(M, S(.13,.25,.13)), COL.metal); limb(M, [0,.2,0], [0,2.7,0], .045, .035, COL.metal); ball(M, [0,2.88,0], .19, hex('#fff1cc'), 4, .45); put(cyl(.3), mul(M, T(0,3.02,0), S(.16,.12,.16)), COL.metal); }
function bench(p, yaw) { const M = mul(T(...p), RY(yaw)); for (let i = 0; i < 3; i++) box(M, [0,.44,-.16+i*.15], [1.35,.05,.125], COL.wood); for (let i = 0; i < 2; i++) box(M, [0,.66+i*.17,-.27-.03*i], [1.35,.12,.045], COL.wood); for (const s of [-.55,.55]) { box(M, [s,.22,0], [.06,.44,.4], COL.metal); box(M, [s,.62,-.29], [.06,.5,.05], COL.metal); } return M; }
function pet(M, cat, t) { const c = cat ? hex('#e88a3a') : hex('#c98a4e'), w = hex('#fff3e2'), tail = Math.sin(t*(cat ? 1.6 : 9))*(cat ? .35 : .5); M = mul(M, S(1.12));
  ball(M, [0,.15,-.05], [.135,.165,.15], c); ball(M, [0,.25,.03], [.105,.16,.105], c); ball(M, [0,.22,.095], [.07,.12,.05], w); for (const s of [-1,1]) { limb(M, [s*.06,.2,.09], [s*.06,.02,.13], .038, .034, c); ball(M, [s*.06,.02,.15], [.042,.028,.055], w); ball(M, [s*.12,.07,.0], [.06,.075,.1], c); }
  const H = mul(M, T(0,.46,.07), RZ(Math.sin(t*1.3)*.08), RY(.25+Math.sin(t*.7)*.2)); ball(H, [0,0,0], cat ? [.125,.108,.108] : [.112,.118,.115], c);
  if (cat) { for (const s of [-1,1]) { put(cyl(.05), mul(H, T(s*.075,.065,0), RZ(-s*.28), S(.048,.11,.03)), c); put(cyl(.05), mul(H, T(s*.073,.068,.014), RZ(-s*.28), S(.028,.075,.022)), hex('#f3a7a0')); for (const y of [-.02,-.036]) limb(H, [s*.05,y,.1], [s*.17,y*1.9+.02,.09], .003, .002, w); } ball(H, [0,-.03,.085], [.055,.038,.04], w); ball(H, [0,-.012,.122], [.014,.01,.01], hex('#e06a66')); for (let k = -1; k < 2; k++) box(H, [k*.03,.092,.055], [.014,.02,.05], hex('#a9531a'), 0, .005); }
  else { for (const s of [-1,1]) put(sphere(), mul(H, T(s*.112,-.02,-.005), RZ(s*.25), S(.034,.095,.055)), hex('#7a4a26')); ball(H, [0,-.035,.115], [.058,.046,.075], w); ball(H, [0,-.012,.186], [.026,.02,.018], COL.dark, 4); ball(H, [0,-.075,.15], [.024,.012,.04], hex('#e8606a')); put(torus(.16), mul(M, T(0,.36,.045), RX(1.35), S(.088)), hex('#d8322c')); }
  for (const s of [-1,1]) { ball(H, [s*.047,.022,.098], [.017,.021,.012], hex('#17110e'), 4); ball(H, [s*.047+.005,.03,.109], .005, [1,1,1], 4, .6); }
  let p0 = [0,.08,-.17]; for (let k = 1; k <= 6; k++) { const a = k/6, p1 = cat ? [.05+Math.sin(a*2.4+tail)*.17,.08+a*.30,-.2-.05*a] : [Math.sin(tail)*a*.16,.08+a*.22,-.18-a*.10]; limb(M, p0, p1, .034, .03, c); ball(M, p1, .031, c); p0 = p1; } }
const F = (s, w = 900) => { G2.font = `${w} ${s}px Inter`; };
function txt(s, x, y, size, col = '#fff', { w = 900, al = 'center', st = 0, a = 1, sc = 1, rot = 0 } = {}) { const g = G2; g.save(); g.globalAlpha *= a; g.translate(x, y); g.rotate(rot); g.scale(sc, sc); F(size, w); g.textAlign = al; g.textBaseline = 'middle'; g.lineJoin = 'round'; if (st) { g.lineWidth = st; g.strokeStyle = 'rgba(20,14,10,.92)'; g.strokeText(s, 0, 0); } g.fillStyle = col; g.fillText(s, 0, 0); g.restore(); }
function pill(s, x, y, size, bg, fg, k = 1) { if (k <= 0) return; const g = G2; g.save(); g.translate(x, y); g.scale(k, k); F(size, 900); const w = g.measureText(s).width+size*1.3, h = size*1.75; g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 22; g.shadowOffsetY = 7; g.fillStyle = bg; g.beginPath(); g.roundRect(-w/2, -h/2, w, h, h/2); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, size*.04); g.restore(); }
let CAPS = [];
function buildCaptions() { F(84); let cur = []; const flush = () => { if (cur.length) CAPS.push(cur); cur = []; }; WORDS.forEach((w, i) => { const s = [...cur, w].map(q => q.w).join(' '); if (cur.length && (cur[0].s != w.s || cur.length >= 3 || G2.measureText(s).width > 860)) flush(); cur.push(w); if (/[.,?]$/.test(w.w)) flush(); }); flush(); CAPS.forEach((c, i) => { c.t0 = i ? c[0].t0-.04 : 0; c.t1 = i+1 < CAPS.length ? CAPS[i+1][0].t0-.04 : 99; }); }
const YC = 1405;
function captions(t) { const c = CAPS.find(c => t >= c.t0 && t < c.t1); if (!c) return; const g = G2; let size = 84; F(size); let gap = 24, ws = c.map(w => g.measureText(w.w).width), tot = ws.reduce((a, b) => a+b, 0)+gap*(c.length-1); const k0 = Math.min(1, 940/tot), inn = c.t0 == 0 ? 1 : .86+.14*back(clamp((t-c.t0)/.16)); g.save(); g.translate(W/2, YC); g.scale(k0*inn, k0*inn); let x = -tot/2;
  c.forEach((w, i) => { const act = t >= w.t0-.03 && (i+1 >= c.length || t < c[i+1].t0-.03); if (act) { const k = .9+.1*back(clamp((t-w.t0+.03)/.12)); g.save(); g.translate(x+ws[i]/2, 0); g.scale(k, k); g.fillStyle = '#FFC21A'; g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 18; g.beginPath(); g.roundRect(-ws[i]/2-15, -58, ws[i]+30, 114, 24); g.fill(); g.restore(); txt(w.w, x+ws[i]/2, 0, size, '#1c1208'); } else txt(w.w, x+ws[i]/2, 0, size, '#fff', { st: 17, a: t < w.t0 ? .96 : 1 }); x += ws[i]+gap; }); g.restore(); }
function ring(x, y, r, a = 1) { const g = G2; g.save(); g.globalAlpha = a; g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 34; g.shadowOffsetY = 12; g.lineCap = 'round'; const q = .80; g.strokeStyle = '#7a4320'; g.lineWidth = 44; g.beginPath(); g.moveTo(x+Math.cos(q)*(r+26), y+Math.sin(q)*(r+26)); g.lineTo(x+Math.cos(q)*(r+190), y+Math.sin(q)*(r+190)); g.stroke(); g.strokeStyle = '#a9622f'; g.lineWidth = 16; g.stroke(); g.lineWidth = 24; const gr = g.createLinearGradient(x-r, y-r, x+r, y+r); gr.addColorStop(0, '#ffe9a8'); gr.addColorStop(.45, '#f2a900'); gr.addColorStop(1, '#a86400'); g.strokeStyle = gr; g.beginPath(); g.arc(x, y, r+8, 0, 7); g.stroke(); g.shadowColor = 'transparent'; g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 9; g.beginPath(); g.arc(x, y, r-22, 3.5, 4.5); g.stroke(); g.restore(); }
// --- ortak araçlar ---
const camMix = (a, b, k) => { const o = {}; for (const q of ['eye','at']) o[q] = mix3(a[q], b[q], k); for (const q of ['fov','focus','dof']) o[q] = lerp(a[q], b[q], k); return o; };
const yawTo = (a, b) => Math.atan2(b[0]-a[0], b[2]-a[2]);
