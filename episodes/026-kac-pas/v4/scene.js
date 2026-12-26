// "Kaç pas sayacaksın?" — dikkat körlüğü (Simons ve Chabris, 1999). Spor salonu: beyazlar tam 9 pas atar, ayı ortadan geçer.
// Pas zamanları prep.py ile aynı formülle hesaplanır; sayı (9) koddan gelir. Ayının elindeki ANANAS videoda söylenmez.
'use strict';
const C = { floor: hex('#5f7fd8'), floor2: hex('#5675cf'), circ: hex('#a9bdf2'), line: hex('#f6f1e4'), wall: hex('#f2b23c'), wains: hex('#f8ead0'), wood: hex('#b9753c'), red: hex('#e23b2e'), metal: hex('#55606f'), sky: hex('#bfe3f7'), ball: hex('#ee7a1c'), seam: hex('#4a2412'), bear: hex('#52301f'), bearL: hex('#d9a878'), gor: hex('#33333d'), gorL: hex('#83808a') };
const WT = hex('#fbf8f0'), BT = hex('#25252e');
const WH = [ { skin: hex('#8a5636'), hair: hex('#17110f'), top: WT, pants: hex('#e9e4d8'), shoe: hex('#e2442f'), h: 1.02, beard: 1 },
  { skin: hex('#f0c09c'), hair: hex('#8c3a1c'), top: WT, pants: hex('#e9e4d8'), shoe: hex('#2f9c95'), h: .97, long: 1 },
  { skin: hex('#e0aa80'), hair: hex('#2a1d18'), top: WT, pants: hex('#e9e4d8'), shoe: hex('#f2b41f'), h: 1.0, glasses: 1 } ];
const BL = [ { skin: hex('#e8b48f'), hair: hex('#c9863a'), top: BT, pants: hex('#30303a'), shoe: hex('#f3efe6'), h: 1.0 },
  { skin: hex('#c98d64'), hair: hex('#141218'), top: BT, pants: hex('#30303a'), shoe: hex('#f3efe6'), h: .96, long: 1 },
  { skin: hex('#f3c6a4'), hair: hex('#3a2a20'), top: BT, pants: hex('#30303a'), shoe: hex('#f3efe6'), h: 1.03, cap: hex('#30303a') } ];
const PSY = [ { skin: hex('#e9b48e'), hair: hex('#6b5344'), top: hex('#2f9c95'), pants: hex('#4a4038'), shoe: hex('#3a2a22'), h: 1.0, glasses: 1 },
  { skin: hex('#efc3a2'), hair: hex('#1f1a22'), top: hex('#8a4fd0'), pants: hex('#3a3f52'), shoe: hex('#3a2a22'), h: 1.02, beard: 1 } ];
const SEQ = [1,2,0,1,0,2,1,2,0,1], BSEQ = [0,1,2,1,0,2,0,1,2], NP = SEQ.length-1, R = 1.4, FL = .5, BFL = .54, BR = .13;
let K = {};
function setup(d) {
  DATA = d; WORDS = d.words; SC = d.s;
  initGL(document.getElementById('gl')); G2 = document.getElementById('ov').getContext('2d');
  const g0 = at('başlıyoruz', 1, 't1')+.35, ge = SC[3]-.30, p0 = g0+.30;
  K = { g0, ge, p0, dt: (ge-.52-p0)/8, nine: at('9', 3), rep: at('aralarından', 3)-.06, har: SC[4]-.08, view: at('izleyenlerin', 4)-.1, gor: SC[5]-.06, spot: at('saymaya', 5)-.1, ask: SC[6]-.06, rew: at('dön', 6), end: d.total };
  K.ta = g0+.7+1.75/1.05; K.w = Math.PI/3/((g0+.7+3.2/1.05+1.1+1.45/1.05)-K.ta);
  buildCaptions(); CAPS.forEach(c => c.t1 = Math.min(c.t1, c[c.length-1].t1+.45));
}
// --- eşya ---
function bball(p, sp = 0, r = BR) { const M = mul(T(...p), RX(sp), RZ(.5), S(r)); put(sphere(), M, C.ball); for (const q of [I(), RY(Math.PI/2), RX(Math.PI/2)]) put(torus(.03), mul(M, q, S(.992)), C.seam); }
function pineapple(M) { ball(M, [0,0,0], [.135,.185,.135], hex('#f4b019')); for (let i = 0; i < 5; i++) for (let k = 0; k < 9; k++) { const y = -.12+i*.06, r = .135*Math.sqrt(1-(y/.185)**2), a = (k+(i%2)*.5)*Math.PI*2/9; ball(M, [Math.cos(a)*r,y,Math.sin(a)*r], .021, hex('#b8690f')); }
  for (let k = 0; k < 13; k++) { const a = k*2.4, tl = .75-.05*k; put(cyl(.05), mul(M, T(0,.15,0), RY(a), RX(Math.max(.05,tl)), S(.036,.24,.022)), scl(hex('#35a04a'), .8+.05*(k%5))); } }
// ayı / goril kostümü
function beast(q) { const go = q.kind == 'gor', c = go ? C.gor : C.bear, l = go ? C.gorL : C.bearL, t = q.t, w = q.walk, bob = (w != null ? Math.abs(Math.sin(w))*.04 : 0)+Math.sin(t*2.2)*.008;
  const M = mul(T(...q.pos), RY(q.yaw || 0)), B = mul(M, T(0,bob,0), RZ(w != null ? Math.sin(w)*.05 : Math.sin(t*(q.dance ? 7 : 1.3))*(q.dance ? .07 : .012)));
  for (const i of [0,1]) { const s = i ? 1 : -1, a = (w || 0)+i*Math.PI, lift = w != null ? Math.max(0, Math.cos(a))*.10 : 0, z = w != null ? Math.sin(a)*.22 : 0; limb(M, [s*.15,.62,0], [s*.15,.12+lift,z], .155, .13, c); ball(M, [s*.15,.075+lift,z+.05], [.12,.075,.18], scl(c,.85)); }
  ball(B, [0,.95,0], [.335,.42,.285], c); ball(B, [0,1.22,0], [.29,.24,.24], c); ball(B, [0,.93,.09], [.24,.31,.24], go ? scl(c,1.35) : l);
  for (const i of [0,1]) { const s = i ? 1 : -1, sh = [s*.27,1.27,0], tg = (i ? q.hR : q.hL) || [s*.42,.82,.08+(w != null ? Math.sin(w+(i ? 0 : Math.PI))*.2 : 0)], [el, hd] = ik(sh, tg, .31, .30, [s*.8,-.5,-.4]); ball(B, sh, .125, c); limb(B, sh, el, .12, .10, c); ball(B, el, .10, c); limb(B, el, hd, .10, .085, c); ball(B, hd, .10, scl(c,.85)); if (i && q.fruit) pineapple(mul(B, T(hd[0]+.02,hd[1]+.17,hd[2]+.09))); }
  const H = mul(B, T(0,1.62+(q.maskUp || 0),.03), RY(q.look || 0), RX(q.nod || 0), RZ(Math.sin(t*1.7)*.05));
  ball(H, [0,0,0], go ? [.265,.285,.265] : [.285,.265,.265], c);
  if (go) { ball(H, [0,.20,-.03], [.17,.15,.19], c); ball(H, [0,.045,.17], [.19,.10,.12], scl(c,.8)); ball(H, [0,-.02,.18], [.175,.12,.10], l); ball(H, [0,-.11,.19], [.16,.11,.13], l); for (const s of [-1,1]) { ball(H, [s*.27,0,0], [.035,.06,.05], l); ball(H, [s*.035,-.075,.315], [.016,.012,.01], hex('#17110e')); } box(H, [0,-.15,.315], [.14,.014,.012], hex('#2a2022'), 0, .005); }
  else { for (const s of [-1,1]) { ball(H, [s*.20,.21,-.01], [.095,.095,.05], c); ball(H, [s*.20,.21,.03], [.055,.055,.03], l); } ball(H, [0,-.075,.20], [.135,.10,.125], l); ball(H, [0,-.03,.315], [.05,.036,.03], hex('#17110e'), 4); box(H, [0,-.115,.312], [.075,.014,.02], hex('#3a1c14'), 0, .006); }
  for (const s of [-1,1]) { const e = go ? [s*.075,.035,.265] : [s*.10,.055,.225]; ball(H, e, [.042,.046,.026], [1,1,1], 4); ball(H, add(e, [-s*.004,0,.02]), [.025,.03,.014], hex('#17110e'), 4); ball(H, add(e, [.006,.012,.033]), .007, [1,1,1], 4, .6); if (!go) put(rbox(.08,.02,.02,.008), mul(H, T(s*.10,.125,.225), RZ(-s*.15)), scl(c,.6)); }
  return { B, H, head: pt(H, [0,.42,0]) }; }
function world(t) {
  for (let i = 0; i < 19; i++) box(I(), [(i-9)*.8,-.06,1.5], [.796,.12,12.5], i % 2 ? C.floor : C.floor2, 0, .006);
  put(cyl(1), mul(T(0,-.04,0), S(1.98,.05,1.98)), C.circ); put(torus(.022), mul(T(0,.012,0), RX(Math.PI/2), S(2.0,2.0,1.1)), C.line);
  for (const x of [-3.6,3.6]) box(I(), [x,.0,1.2], [.09,.03,10.5], C.line, 0, .01); box(I(), [0,.0,-3.6], [7.2,.03,.09], C.line, 0, .01);
  box(I(), [0,3.2,-4.8], [16,6.6,.3], C.wall, 0, .02); box(I(), [0,.62,-4.62], [16,1.24,.1], C.wains, 0, .02); box(I(), [0,1.27,-4.6], [16,.09,.16], C.wood, 0, .02);
  for (const s of [-1,1]) { box(I(), [s*3.15,3.45,-4.63], [1.75,1.9,.08], C.line, 0, .03); box(I(), [s*3.15,3.45,-4.59], [1.55,1.7,.06], C.sky, 4, .02, .5); box(I(), [s*3.15,3.45,-4.54], [.07,1.7,.05], C.line, 0, .01); box(I(), [s*3.15,3.45,-4.54], [1.55,.07,.05], C.line, 0, .01); }
  // pota
  box(I(), [0,3.35,-4.35], [1.75,1.15,.08], hex('#ffffff'), 0, .03); for (const [p, q] of [[[0,3.55,-4.29],[.62,.05,.03]],[[0,3.1,-4.29],[.62,.05,.03]],[[-.31,3.32,-4.29],[.05,.5,.03]],[[.31,3.32,-4.29],[.05,.5,.03]]]) box(I(), p, q, C.red, 0, .01);
  put(torus(.06), mul(T(0,2.92,-3.98), RX(Math.PI/2), S(.27)), C.red); for (let k = 0; k < 10; k++) { const a = k*Math.PI/5, b = a+.35; limb(I(), [Math.cos(a)*.27,2.9,-3.98+Math.sin(a)*.27], [Math.cos(b)*.17,2.52,-3.98+Math.sin(b)*.17], .009, .009, hex('#ffffff')); }
  // flamalar
  for (let k = 0; k < 11; k++) { const x = (k-5)*.62, y = 4.75-.10*Math.cos((k-5)*.5); put(cyl(.05), mul(T(x,y,-4.5), RX(Math.PI), RZ(Math.sin(t*1.6+k)*.06), S(.2,.4,.02)), [C.red, hex('#2f9c95'), hex('#ffffff')][k % 3]); }
  // yan sıra, seyirciler, top sepeti
  const b1 = bench([-2.75,0,-3.55], .25); pet(mul(b1, T(-.32,.46,0)), true, t); pet(mul(b1, T(.32,.46,0)), false, t);
  const g = T(2.75,0,-3.6); for (const x of [-.55,.55]) for (const z of [-.25,.25]) limb(g, [x,0,z], [x,.8,z], .025, .025, C.metal); for (const y of [.35,.8]) { box(g, [0,y,.25], [1.1,.035,.035], C.metal, 0, .01); box(g, [0,y,-.25], [1.1,.035,.035], C.metal, 0, .01); box(g, [0,y-.05,0], [1.1,.03,.5], C.metal, 0, .01); }
  for (let k = 0; k < 3; k++) { put(sphere(), mul(g, T(-.34+k*.34,.95,0), S(.15)), [C.red, C.wains, hex('#2f9c95')][k]); put(sphere(), mul(g, T(-.34+k*.34,.5,0), S(.15)), [hex('#f7d23f'), C.ball, hex('#8a4fd0')][k]); }
}
// --- oyun ---
const ang = (t, j, blk) => K.w*(clamp(t, K.g0, K.ge)-K.ta)+Math.PI/6+(2*j+(blk ? 1 : 0))*Math.PI/3;
const ppos = (t, j, blk) => { const a = ang(t, j, blk), r = R+.05*Math.sin(t*2.1+j*2+(blk ? 1 : 0)); return [Math.cos(a)*r, 0, Math.sin(a)*r]; };
const hold = p => { const d = norm([-p[0], 0, -p[2]]); return [p[0]+d[0]*.42, 1.09, p[2]+d[2]*.42]; };
function passState(t, seq, p0, dt, fl, blk) { let k = Math.floor((t-p0)/dt); if (k < 0) return { h: seq[0], pos: hold(ppos(t, seq[0], blk)), sp: 0, n: 0 }; k = Math.min(k, seq.length-2); const u = (t-p0-k*dt)/fl;
  if (u >= 1) return { h: seq[k+1], pos: hold(ppos(t, seq[k+1], blk)), sp: 0, n: k+1 };
  const a = hold(ppos(t, seq[k], blk)), b = hold(ppos(t, seq[k+1], blk)), p = mix3(a, b, u); p[1] = blk ? (u < .5 ? lerp(1.09, BR, Math.pow(u*2, 1.35)) : lerp(BR, 1.09, 1-Math.pow(2-u*2, 1.35))) : 1.09+.62*4*u*(1-u); return { h: -1, from: seq[k], to: seq[k+1], u, pos: p, sp: u*9, n: k }; }
const whitePass = t => passState(t, SEQ, K.p0, K.dt, FL, 0), blackPass = t => passState(t, BSEQ, K.p0+.42, K.dt*1.09, BFL, 1);
function player(t, j, blk, ps, o = {}) { const p = ppos(t, j, blk), run = t > K.g0 && t < K.ge, y0 = Math.atan2(-p[0], -p[2]), look = clamp(((yawTo(p, ps.pos)-y0+Math.PI*3) % (Math.PI*2))-Math.PI, -.9, .9);
  const ready = ps.h == j ? 1 : ps.to == j ? ease(clamp(ps.u*2)) : ps.from == j ? 1-ease(clamp(ps.u*1.6)) : 0, thr = ps.from == j ? Math.sin(clamp(ps.u*1.6)*Math.PI) : 0;
  const hs = s => { const idle = [s*.30, .16+.03*Math.sin(t*3+j), .20]; const h = mix3(idle, [s*.125,.355,.37], ready); return add(h, [0, thr*.14, thr*.14]); };
  return person((blk ? BL : WH)[j], { pos: p, yaw: y0, look: [look*(ps.h == j ? .3 : 1), .05], t, id: j*3+(blk ? 1 : 0), walk: run ? t*7+j*1.3+(blk ? .6 : 0) : null, hL: hs(-1), hR: hs(1), wow: o.wow, up: o.jump ? Math.abs(Math.sin(t*7+j))*.13 : 0 }); }
function team(t, o = {}) { const w = whitePass(t), b = blackPass(t); for (let j = 0; j < 3; j++) { player(t, j, 0, w, o); player(t, j, 1, b, o); } bball(w.pos, w.sp); bball(b.pos, b.sp); return w; }
function bearAt(t) { const u = t-K.g0-.7, v = 1.05, c = 3.2/v, S0 = 1.1; if (u < 0 || t > K.ge+.05) return null; const x = u < c ? u*v-3.2 : u < c+S0 ? 0 : (u-c-S0)*v, mid = ease(clamp((u-c+.35)/.35))*(1-ease(clamp((u-c-S0)/.35)));
  return { x, mid, walk: mid > .98 ? null : u*6.2, dance: mid > .9 }; }
function bear(t) { const b = bearAt(t); if (!b) return null; const wv = b.mid; const r = beast({ kind: 'bear', pos: [b.x,0,0], yaw: lerp(Math.PI/2, 0, Math.max(b.mid, .28)), t, walk: b.walk, dance: b.dance, hR: [.42,1.16,.26], hL: wv > .05 ? mix3([-.42,.82,.08], [-.50+.07*Math.sin(t*14),1.62,.12], wv) : null, fruit: 1 }); return { ...b, fruit: pt(r.B, [.44,1.38,.35]), head: r.head }; }
// --- kameralar ---
const WIDE = { eye: [0, 5.35, 9.55], at: [0,.14,0], fov: .66, focus: 10.8, dof: .012 };
const CAM0 = { eye: [-.35,1.62,5.5], at: [-.42,1.20,0], fov: .72, focus: 4.2, dof: .022, shc: [0,1,-1] };
const HP = 1; // öndeki beyaz oyuncu
function opener(t, tb, last) { // tb = 0: top kameranın önünde (ilk ve son kare)
  const p = ppos(K.g0-1, HP, 0), near = [-.16,1.36,4.72], hnd = [p[0],1.13,p[2]+.42], bh = hold(ppos(K.g0-1, BSEQ[0], 1)), side = [p[0]+.36, 0, p[2]+.34];
  for (let j = 0; j < 3; j++) { if (j != HP) player(K.g0-1+t*.001, j, 0, { h: -1, pos: hnd }); player(K.g0-1, j, 1, { h: BSEQ[0], pos: bh }); } bball(bh, 0);
  let bp = hnd, hL = [-.125,.37,.36], hR = [.125,.37,.36], sp = tb*8; const ret = .52, d0 = .85;
  if (tb < ret) { const u = clamp(tb/ret), e = 1-u; bp = mix3(near, hnd, u); bp[1] += .30*4*u*(1-u); hL = add(hL, [-.05*e,.16*e,.12*e]); hR = add(hR, [.05*e,.16*e,.12*e]); }
  else if (!last && tb > d0) { const k = ease(clamp((tb-d0)/.2))*(1-ease(clamp((t-(SC[1]-.45))/.3))), ph = Math.abs(Math.cos((tb-d0)*5.4)); bp = mix3(hnd, [side[0], lerp(BR,.86,Math.pow(ph,.7)), side[2]], k); hR = mix3(hR, [.38,.10+.17*ph,.34], k); hL = mix3(hL, [-.30,.14,.12], k); sp = tb*2; }
  person(WH[HP], { pos: p, yaw: .06, look: [-.02+Math.sin(t*1.3)*.05,.02], t, id: 3, talk: !last && t > .5 && t < SC[1]-.2, hL, hR }); bball(bp, sp); }
function shot(t) { const e = K; world(t > e.rew ? t-e.end : t);
  if (t < SC[1]-.02) { opener(t, t); const u = ease(prog(t, 0, SC[1])); return { cam: { ...CAM0, eye: [CAM0.eye[0]+.22*Math.sin(u*Math.PI), 1.62, lerp(5.5,5.15,u)] }, open: 1 }; }
  if (t < e.rep) { // geniş plan: hazırlık + oyun + cevap
    const k = ease(prog(t, SC[1]-.02, SC[1]+.9)), w = team(t, { jump: t > e.nine-.05 && t < e.nine+.75 }), b = bear(t), z = ease(prog(t, e.g0, e.ge)), pl = [];
    for (let j = 0; j < 3; j++) pl.push(ppos(t, j, 1));
    const cam = camMix({ ...CAM0, eye: [.4,2.6,7.6], at: [0,.8,0], fov: .66 }, WIDE, k); cam.shc = [0,1,-1]; cam.eye[0] += .25*Math.sin((t-SC[1])*.35); cam.eye[2] -= .25*z; return { cam, game: 1, ball: w.pos, pl, bear: b }; }
  if (t < e.har) { // ayının tekrarı: yakın, alçak kamera
    const u = prog(t, e.rep, e.har), c = e.g0+.7+3.2/1.05, gt = lerp(c-1.35, c+.95, u); team(gt); const b = bear(gt), x = b.x;
    return { cam: { eye: [x*.45+lerp(.7,.25,u),lerp(2.25,2.0,u),lerp(6.6,5.0,ease(u))], at: [x*.85,lerp(1.05,1.22,u),0], fov: .62, focus: lerp(6.4,4.9,ease(u)), dof: .03, shc: [0,1,-1] }, rep: 1, bear: b }; }
  if (t < e.view) { // goril kostümü giydirilir
    const tm = at('kostümüyle', 4), up = .72*(1-ease(prog(t, tm-.45, tm+.05))), on = t > tm+.05, z = .9, u = prog(t, e.har, e.view);
    if (up > .12) person({ skin: hex('#e0aa80'), hair: hex('#5a3a20'), top: C.gor, pants: C.gor, shoe: C.gor, h: 1.0 }, { pos: [0,0,z], yaw: 0, t, id: 4, look: [0,-.12*up], hL: [-.2,.1,.05], hR: [.2,.1,.05] });
    const q = t > tm+.3 ? s => [s*.10, 1.17, .30+.13*Math.max(0, s*Math.sin(t*20))] : () => null;
    beast({ kind: 'gor', pos: [0,0,z], t, maskUp: up, hL: q(-1), hR: q(1) });
    [-1,1].forEach((s, i) => { const inner = [-s*.40, .52+up*.42, .18]; person(PSY[i], { pos: [s*.88,0,z-.12], yaw: -s*.38, t, id: 7+i, look: [-s*.35,on ? 0 : -.18], talk: i ? t > e.har+1 && t < e.har+1.8 : t < e.har+.9, hL: s > 0 ? inner : (on ? [-.28,.12,.2] : null), hR: s < 0 ? inner : (on ? [.28,.12,.2] : null), wow: on }); });
    return { cam: { eye: [lerp(-.55,.35,u),1.75,lerp(6.5,5.9,u)], at: [0,1.34,z], fov: .72, focus: 5.2, dof: .03, shc: [0,1,0] }, har: 1 }; }
  if (t < e.gor) { // izleyenlerin yarısı
    const ty = at('yarısı', 4), u = ease(prog(t, e.view, e.gor)), heads = [], sk = ['#e8b48f','#8a5636','#f3c6a4','#c98d64'], hs = ['#2a1d18','#6b2f1c','#c9863a','#141218','#8d8a86'], tops = ['#e2442f','#3f9b5b','#8a4fd0','#2f9c95','#e0528c','#ff7a1a','#f7f2e6','#2f6fd6'];
    const MISS = [1,0,1,0,0,1,0,1]; for (let r = 0; r < 2; r++) box(I(), [0,(.72+r*.66)/2,1.42-r*1.0], [4.2,.72+r*.66,.09], r ? hex('#2f9c95') : C.red, 0, .03);
    for (let i = 0; i < 8; i++) { const r = i >> 2, c = i % 4, miss = MISS[i], tt = ty+(miss ? 0 : .42)+c*.07, on = prog(t, tt, tt+.22), a = on > .4;
      const hd = s => miss && a ? [s*.36,.42,.26] : a ? [s*.32,.92,.2] : [s*.16,.24,.3];
      const p = person({ skin: hex(sk[(i*3)%4]), hair: hex(hs[(i*2)%5]), top: hex(tops[i]), pants: hex('#35507a'), shoe: hex('#f3efe6'), h: .92+.07*rnd(i+2), long: i % 2, glasses: i % 5 == 1, beard: i == 4 || i == 6 }, { pos: [(c-1.5)*.74, r*.66, .95-r*1.0], yaw: 0, t: t+i, id: i, look: [Math.sin(t*2.2+.3)*.32*(1-on), .04], wow: !miss && a, hL: hd(-1), hR: hd(1) }); heads.push([p.head, miss, on]); }
    return { cam: { eye: [lerp(.5,0,u),2.7,lerp(8.6,8.0,u)], at: [0,1.2,.4], fov: .72, focus: 7.4, dof: .02, shc: [0,1,0] }, heads }; }
  if (t < e.ask) { // goril ortada göğsüne vurur → dikkat daralır
    const w = team(e.ta+.25+(t-e.gor)), th = at('göğsüne', 5)-.1, on = t > th, k = ease(prog(t, e.gor, e.spot)), z = ease(prog(t, e.spot-.1, e.spot+.7)), wk = prog(t, e.gor, th);
    beast({ kind: 'gor', pos: [lerp(-.55,0,ease(wk)),0,0], yaw: lerp(.9,0,ease(prog(t, th-.45, th))), t, walk: on ? null : t*6, hL: on ? [-.10,1.18,.29+.14*Math.max(0, Math.sin(t*19.6))] : null, hR: on ? [.10,1.18,.29+.14*Math.max(0, -Math.sin(t*19.6))] : null });
    const near = { eye: [lerp(-.5,.1,k),2.5,lerp(7.2,6.0,k)], at: [0,1.0,0], fov: .62, focus: 6, dof: .02 }; return { cam: { ...camMix(near, { ...WIDE, eye: [0,4.9,8.9] }, z), shc: [0,1,-1] }, ball: w.pos, spot: z, gor: 1 }; }
  if (t < e.rew+.12) { // ellerini arkasına saklayan ayı
    const u = prog(t, e.ask, e.rew), hop = Math.abs(Math.sin(prog(t, e.ask, e.ask+.35)*Math.PI))*.12; for (let j = 0; j < 3; j++) { player(e.g0-1, j, 0, { h: -1, pos: [0,1.2,0] }, { wow: 1 }); player(e.g0-1, j, 1, { h: -1, pos: [0,1.2,0] }); }
    const b = beast({ kind: 'bear', pos: [.05,hop,1.9], yaw: Math.sin(t*2.4)*.10, t, look: Math.sin(t*2.4+.6)*.12, nod: .04, hL: [-.30,.98,-.30], hR: [.30,.98,-.30] });
    return { cam: { eye: [lerp(.25,-.05,u),1.62,lerp(5.9,5.4,u)], at: [.03,1.40,1.9], fov: .66, focus: 3.7, dof: .05, shc: [0,1,0] }, ask: b.head }; }
  opener(t-e.end, clamp(e.end-t), true); return { cam: CAM0, open: 1, rw: 1 };
}
// --- üst katman ---
function overlay(t, s) { const g = G2, e = K, pop = (a, d = .28) => back(clamp(prog(t, a, a+d)));
  if (s.open) { const o = s.rw ? prog(t, e.end-.35, e.end-.08) : 1-prog(t, SC[1]-.22, SC[1]-.04); txt('Kaç pas', W/2, 262, 122, '#fff', { st: 24, a: o }); txt('sayacaksın?', W/2, 392, 122, '#FFC21A', { st: 24, a: o }); }
  if (s.game && t < e.g0) { const tb = at('Siyahları', 1), tw = at('gözünü', 1), k = pop(tb), o = 1-ease(prog(t, tw-.05, tw+.15));
    if (o > 0) for (const p of s.pl) { const q = project([p[0],1.98,p[2]]); g.save(); g.globalAlpha = o; pill('✕', q[0], q[1]-14, 46, '#E2342C', '#fff', k); g.restore(); }
    if (t > tw && t < e.g0-.35) { const q = project(s.ball), r = 74+8*Math.sin(t*9), kk = pop(tw); g.save(); g.lineWidth = 13; g.strokeStyle = '#FFC21A'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 16; g.setLineDash([40, 18]); g.lineDashOffset = -t*90; g.beginPath(); g.arc(q[0], q[1], r*Math.max(.01,kk), 0, 7); g.stroke(); g.restore(); }
    pill('SADECE BEYAZLAR', W/2, 215, 52, '#fff', '#1c1208', pop(tw)); }
  if (s.game && t >= e.g0-.35 && t < e.g0+.75) { const k = clamp(prog(t, e.g0-.35, e.g0-.12)); txt('SAY!', W/2, 760, 260, '#FFC21A', { st: 40, sc: lerp(2, 1, outCubic(k)), a: clamp(k*3)*(1-prog(t, e.g0+.05, e.g0+.3)), rot: -.05 }); }
  if (s.game && t >= e.g0 && t < e.ge+.1) { const u = prog(t, e.g0, e.ge); pill('KAÇ PAS?', W/2, 205, 50, '#fff', '#1c1208'); g.fillStyle = 'rgba(28,18,8,.55)'; g.beginPath(); g.roundRect(W/2-240, 268, 480, 20, 10); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(W/2-240, 268, Math.max(20, 480*(1-u)), 20, 10); g.fill(); }
  if (s.game && t > SC[3]-.05) { const k = clamp(prog(t, e.nine-.04, e.nine+.2)); if (t < e.nine) txt('?', W/2, 330, 300, '#fff', { st: 40, sc: 1+.06*Math.sin(t*20) }); else { txt(String(NP), W/2, 330, 330, '#FFC21A', { st: 42, sc: lerp(2.2, 1, outCubic(k)), a: clamp(k*3), rot: lerp(-.25, -.04, k) }); pill('PAS', W/2+190, 420, 54, '#fff', '#1c1208', pop(e.nine+.1)); } }
  if (s.rep) { if (Math.sin(t*9) > -.4) { g.fillStyle = '#E2342C'; g.beginPath(); g.arc(W/2-168, 250, 17, 0, 7); g.fill(); } txt('TEKRAR', W/2+20, 252, 66, '#fff', { st: 16 });
    const q = project(s.bear.fruit), h = project([s.bear.x,2.15,0]), y = at('ayıyı', 3), r = Math.abs(project(add(s.bear.fruit, [.36,0,0]))[0]-q[0]); g.save(); g.fillStyle = '#1c1208'; g.strokeStyle = '#FFC21A'; g.lineWidth = 10; g.shadowColor = 'rgba(0,0,0,.4)'; g.shadowBlur = 18; g.beginPath(); g.arc(q[0], q[1], r, 0, 7); g.fill(); g.stroke(); g.restore(); txt('?', q[0], q[1]+4, r*1.35, '#FFC21A');
    if (t > y-.05) pill('AYI', clamp(h[0], 160, 920), h[1]-28, 60, '#FFC21A', '#1c1208', pop(y-.05)); }
  if (s.har) { pill('HARVARD, 1999', W/2, 200, 56, '#fff', '#1c1208', pop(e.har+.1)); pill('GERÇEK DENEY', W/2, 306, 44, '#E2342C', '#fff', pop(e.har+.35)); }
  if (s.heads) { for (const [p, miss, on] of s.heads) if (on > 0) { const q = project(p); pill(miss ? '✕' : '!', q[0], q[1]-16, 44, miss ? '#E2342C' : '#27B565', '#fff', back(clamp(on))); } const y = at('yaklaşık', 4); if (t > y-.05) { txt('Yaklaşık yarısı', W/2, 235, 104, '#fff', { st: 24, sc: pop(y-.05) }); txt('GÖRMEDİ', W/2, 350, 76, '#FF5A4E', { st: 20, sc: pop(at('gorili', 4), .25) }); } }
  if (s.spot > 0) { const q = project(s.ball), r = lerp(1500, 165, outCubic(s.spot)); g.save(); const gr = g.createRadialGradient(q[0], q[1], r*.8, q[0], q[1], r*1.25); gr.addColorStop(0, 'rgba(10,8,20,0)'); gr.addColorStop(1, 'rgba(10,8,20,.74)'); g.fillStyle = gr; g.globalAlpha = clamp(s.spot*1.4); g.fillRect(0, 0, W, H); g.restore(); pill('BEYNİNİN İZLEDİĞİ YER', W/2, 250, 52, '#FFC21A', '#1c1208', pop(at('odaklanınca', 5)-.1)); }
  else if (s.gor) pill('TAM ORTADA', W/2, 250, 56, '#fff', '#1c1208', pop(at('tam', 5)-.05));
  if (s.ask) { const a = at('elinde', 6); if (t < a-.05) txt('Son bir soru', W/2, 270, 112, '#fff', { st: 24, sc: pop(at('son', 6)-.05) }); else { txt('Elinde', W/2, 215, 112, '#fff', { st: 24, sc: pop(a-.05) }); txt('ne vardı?', W/2, 335, 124, '#FFC21A', { st: 26, sc: pop(a+.1) }); for (const [x, y, r, d] of [[170,760,-.2,0],[915,700,.2,.13],[930,1040,.12,.26]]) txt('?', x, y+14*Math.sin(t*5+x), 170, '#FFC21A', { st: 28, sc: pop(a+d), rot: r }); } }
  if (t > e.rew-.1) { const k = clamp(prog(t, e.rew-.1, e.rew+.1)); g.save(); g.globalAlpha = (1-prog(t, e.end-.45, e.end-.25))*k; g.translate(W/2-6*Math.sin(t*20), 760); g.fillStyle = '#fff'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 30; for (const x of [-120, 30]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x+140, -105); g.lineTo(x+140, 105); g.closePath(); g.fill(); } g.restore(); }
  captions(t); }
function render(t) {
  const fr = Math.round(t*30); let gli = 0; if (t > K.rep-.1 && t < K.rep+.2) gli = 1-Math.abs(t-K.rep-.05)/.15; if (t > K.rew) gli = Math.max(gli, Math.sin(clamp(prog(t, K.rew, K.end-.3))*Math.PI)); gli = clamp(gli);
  const s = shot(t); draw(s.cam, { fr, glitch: gli }); G2.clearRect(0, 0, W, H); overlay(t, s);
}
