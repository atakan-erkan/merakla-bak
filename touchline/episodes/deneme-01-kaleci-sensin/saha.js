// Stadyum kiti: poz verilebilen futbolcu, kale + esneyen file, tribün, top, eldiven, parçacık
'use strict';
const wr = (a, b, r, c, g = 0) => { const d = sub(b, a), L = len(d); if (L < 1e-5) return; const y = scl(d, 1/L), x = norm(Math.abs(y[1]) > .95 ? cross(y, [0,0,1]) : cross(y, [0,1,0])), z = cross(x, y); put(wire(), [...scl(x, r),0, ...d,0, ...scl(z, r),0, ...a,1], c, 0, g); };
const GW = 2.7, GH = 2.35, GD = 1.5, Z0 = 7.6;
const WHITE = hex('#ffffff'), RB = .125;
// ---- futbolcu: her şey poz ile ----
// q: M (kök), hip [x,y,z], lean/roll/twist, feet [sol,sağ] (kök uzayı), fy (ayak yönü), fp (ayak eğimi), hands [sol,sağ] (gövde uzayı), look, tilt, face
const hump = (t, a, b) => { const k = clamp((t-a)/(b-a)); return Math.sin(k*Math.PI); };
function player(o, q) {
  const t = q.t || 0, id = q.id || 0, M = q.M, hip = q.hip || [0,.78,0], br = Math.sin(t*2.4+id)*.006;
  const B = mul(M, T(hip[0], hip[1]-.04+br, hip[2]), RY(q.twist || 0), RX(q.lean || 0), RZ(q.roll || 0));
  const feet = q.feet || [[-.13,.05,0],[.13,.05,0]], fy = q.fy || [0,0], fp = q.fp || [0,0], P = mul(M, T(...hip), RY(q.pel || 0), T(...scl(hip, -1)));
  put(sphere(), mul(P, T(hip[0], hip[1]-.05, hip[2]), S(.195,.11,.165)), o.shorts);
  for (const i of [0,1]) { const s = i ? 1 : -1, hp = pt(mul(T(...hip), RY(q.pel || 0)), [s*.105,.0,0]), ank = [feet[i][0], feet[i][1]+.06, feet[i][2]], kd = [Math.sin(fy[i])*.9+s*.08, .15, Math.cos(fy[i])];
    const [kn, ft] = ik(hp, ank, .37, .37, q.kn ? q.kn[i] : kd); const mid = add(hp, scl(sub(kn, hp), .72));
    limb(M, hp, mid, .118, .122, o.shorts); limb(M, hp, kn, .085, .070, o.skin); ball(M, kn, .070, o.skin); const c0 = add(kn, scl(sub(ft, kn), .22)); limb(M, c0, ft, .078, .056, o.sock); put(torus(.22), mul(M, frame(c0, sub(ft, kn)), S(.074)), o.trim || WHITE);
    const F = mul(M, T(...ft), RY(fy[i]), RX(fp[i])); ball(F, [0,-.025,.045], [.070,.055,.135], o.boot); ball(F, [0,-.03,.12], [.062,.045,.06], o.boot); box(F, [0,-.066,.045], [.125,.022,.25], WHITE, 0, .01); for (const z of [-.04,.05,.13]) for (const x of [-.035,.035]) box(F, [x,-.083,z], [.02,.02,.02], COL.dark, 0, .005); for (let k = 0; k < 3; k++) box(F, [0,.024-.005*k,.03+k*.028], [.06,.01,.012], WHITE, 0, .004); }
  put(lathe('torso', TORSO), mul(B, S(1.07,1,.84)), o.top); put(torus(.05), mul(B, T(0,-.0,0), S(1.05,1,.82), RX(Math.PI/2), S(.215)), o.trim || scl(o.top,.7));
  put(torus(.26), mul(B, T(0,.60,0), RX(Math.PI/2-.12), S(.088,.088,.1)), o.trim || WHITE); limb(B, [0,.58,0], [0,.70,.01], .062, .058, o.skin);
  if (o.num) { put(patch(), mul(B, T(0,.31,-.186), RY(Math.PI), S(.30,.32,.20)), WHITE, 8, .1, o.row ?? 1, o.num); put(patch(), mul(B, T(0,.36,.186), S(.15,.16,.1)), WHITE, 8, .1, o.row ?? 1, o.num); }
  for (const i of [0,1]) { const s = i ? 1 : -1, sh = [s*.215,.50,0], tg = (q.hands && q.hands[i]) || [s*.30,.02,.06], [el, hd] = ik(sh, tg, .27, .26, q.el ? q.el[i] : [s*.6,-.6,-.6]); ball(B, sh, .083, o.top); const long = o.glove, cut = add(sh, scl(sub(el, sh), long ? 1 : .68));
    limb(B, sh, cut, .082, .076, o.top); if (long) { ball(B, el, .064, o.top); limb(B, el, hd, .064, .050, o.top); } else { put(torus(.16), mul(B, frame(cut, sub(el, sh)), S(.072)), o.trim || WHITE); limb(B, sh, el, .056, .05, o.skin); ball(B, el, .05, o.skin); limb(B, el, hd, .05, .038, o.skin); }
    const dv = norm(sub(hd, el)); if (o.glove) { const G = mul(B, frame(hd, dv)); glove(G, o.glove, s, .62); } else { ball(B, hd, [.052,.056,.052], o.skin); ball(B, add(hd, scl(dv, .045)), [.045,.04,.04], o.skin); } }
  head(o, q, B, t, id); return { M, B, head: pt(B, [0,1.12,0]), chest: pt(B, [0,.4,.2]) };
}
// y ekseni d yönüne bakan, p'de duran çerçeve (halkalar z eksenine göre: RX ile çevrilir)
function frame(p, d) { const y = norm(d), x = norm(Math.abs(y[1]) > .95 ? cross(y, [0,0,1]) : cross(y, [0,1,0])), z = cross(x, y); return mul([...x,0, ...y,0, ...z,0, ...p,1], RX(Math.PI/2)); }
function glove(G, c, s, k = 1) { // G: z ekseni = -parmak yönü
  const M = mul(G, RX(-Math.PI/2), S(k)); box(M, [0,.055,0], [.17,.17,.085], c, 0, .04); box(M, [0,.05,.036], [.13,.12,.03], WHITE, 0, .015); for (let i = 0; i < 4; i++) { const x = (i-1.5)*.044; limb(M, [x,.12,0], [x*1.25,.24-.012*Math.abs(i-1.5),.012], .025, .023, c); ball(M, [x*1.25,.243-.012*Math.abs(i-1.5),.012], .0235, WHITE); } limb(M, [-s*.07,.03,.01], [-s*.135,.12,.03], .028, .024, c); ball(M, [-s*.137,.125,.03], .025, WHITE); box(M, [0,-.045,0], [.135,.055,.085], COL.dark, 0, .02); }
function head(o, q, B, t, id) { const lk = q.look || [0,0], Hd = mul(B, T(0,.845,.015), RY(lk[0]), RX(lk[1]), RZ(q.tilt || 0)), R = .2, f = q.face || 'n';
  ball(Hd, [0,0,0], [R*.95,R*1.03,R*.96], o.skin); ball(Hd, [0,-.07,.025], [.155,.125,.15], o.skin); for (const s of [-1,1]) ball(Hd, [s*.19,-.01,-.005], [.03,.045,.035], scl(o.skin,.93));
  const bl = (((t*.37+id*.31) % 1) < .035) || f == 'joy' ? .16 : f == 'focus' ? .66 : 1, eo = f == 'wow' ? 1.32 : 1, ex = q.ex || 0, ey = q.ey || 0;
  for (const s of [-1,1]) { ball(Hd, [s*.072,.012,.172], [.037*eo,.045*bl*eo,.022], WHITE, 4); ball(Hd, [s*.070+ex*.014,.012+ey*.014,.189], [.021,.029*bl,.012], hex('#1b1414'), 4); ball(Hd, [s*.070+ex*.014+.007,.023+ey*.014,.2005], .0065*bl, WHITE, 4, .7);
    const br = f == 'sad' ? .42 : f == 'focus' || f == 'angry' ? -.42 : -.12; put(rbox(.078,.021,.02,.008), mul(Hd, T(s*.073,.082+(f == 'wow' ? .03 : f == 'focus' || f == 'angry' ? -.014 : 0),.183), RZ(-s*(br+0)), RY(s*.35)), o.hair); ball(Hd, [s*.112,-.05,.148], [.036,.024,.014], mix3(o.skin, hex('#e8483a'), f == 'sad' ? .7 : .32)); }
  ball(Hd, [0,-.028,.198], [.026,.024,.028], mix3(o.skin, hex('#d8705a'), .25)); const Mo = hex('#6e1f22');
  if (f == 'joy') { ball(Hd, [0,-.09,.160], [.066,.040,.022], Mo); ball(Hd, [0,-.072,.176], [.052,.013,.012], WHITE, 4); }
  else if (f == 'sad') { for (let k = -3; k <= 3; k++) ball(Hd, [k*.012,-.098-.0021*k*k,.176-.0008*k*k], .0095, Mo); }
  else { const mo = f == 'wow' ? 1.25 : f == 'angry' ? .5+.6*Math.abs(Math.sin(t*12+id)) : q.talk ? .3+.8*Math.abs(Math.sin(t*11+id)) : f == 'focus' ? .02 : .15; ball(Hd, [0,-.094,.170], [f == 'focus' ? .042 : .034,.007+.024*mo,.016], Mo); }
  if (o.beard) { put(sphere(), mul(Hd, T(0,-.118,.018), S(.162,.088,.152)), o.hair); }
  put(lathe('hair', HAIRCAP), mul(Hd, T(0,.035,-.018), RX(-.42), S(.212,.205,.212)), o.hair); for (let k = 0; k < 6; k++) ball(Hd, [-.1+k*.042,.165+.018*Math.sin(k*2),.10-.01*Math.abs(k-2.5)], [.042,.045,.06], o.hair);
  if (q.sweat) { const u = (t*1.1) % 1; ball(Hd, [.17,.09-.13*u,.13], [.017,.026,.017], hex('#7fd0ff'), 4, .5); }
}
// ---- top: beşgen lekeli ----
const G5 = (1+Math.sqrt(5))/2, ICO = []; for (const a of [-1,1]) for (const b of [-G5,G5]) ICO.push(norm([0,a,b]), norm([a,b,0]), norm([b,0,a]));
function fball(p, rot = [0,0], r = RB) { const M = mul(T(...p), RX(rot[0]), RZ(rot[1]), S(r)); put(sphere(), M, hex('#fbfbf7'), 0, .06); for (const v of ICO) put(sphere(), mul(M, frame(scl(v,.90), v), S(.36,.36,.125)), hex('#20222c')); }
// ---- kale: p = vuruş noktası (z düzleminde) ve k = esneme ----
function goal(hit, k = 0, x0 = 0, sc = 1, simple = false) { const M = mul(T(x0[0] || 0, 0, x0[1] || 0), S(sc)), w = (a, b, r, c) => limb(M, a, b, r, r, c); const P = [[-GW,0,0],[-GW,GH,0],[GW,GH,0],[GW,0,0]];
  for (let i = 0; i < 3; i++) { w(P[i], P[i+1], simple ? .09 : .065, WHITE); ball(M, P[i+1], simple ? .09 : .065, WHITE); } if (simple) return;
  const B0 = .95, nd = (x, y, z) => { const p = [x,y,z]; if (hit && k) { const d2 = (x-hit[0])**2+(y-hit[1])**2+(z-hit[2])**2*.6, g = Math.exp(-d2/.42)*k; p[2] -= g; p[1] += g*.12*Math.sin(x*4); } return p; };
  const back_ = (u, v) => { const x = lerp(-GW, GW, u); return v < .3 ? nd(x, GH-.10*Math.sin(v/.3*Math.PI), -lerp(0, B0, v/.3)) : nd(x, lerp(GH, 0, (v-.3)/.7), -lerp(B0, GD, Math.sqrt((v-.3)/.7))); }; const nc = hex('#dfe9ff');
  const U = 27, V = 17, g = []; for (let v = 0; v <= V; v++) { g.push([]); for (let u = 0; u <= U; u++) g[v].push(back_(u/U, v/V)); } for (let v = 0; v <= V; v++) for (let u = 0; u <= U; u++) { if (u < U) wr(g[v][u], g[v][u+1], .0085, nc, .12); if (v < V) wr(g[v][u], g[v+1][u], .0085, nc, .12); }
  for (const s of [-1,1]) { for (let i = 1; i < 11; i++) { const y = GH*i/11, z = -lerp(B0, GD, Math.sqrt(1-y/GH)); wr([s*GW,y,0], [s*GW,y,z], .0085, nc, .12); } for (let i = 1; i < 7; i++) { const z = -GD*i/7, y = z > -B0 ? GH : GH*(1-((-z-B0)/(GD-B0))**2); wr([s*GW,0,z], [s*GW,y,z], .0085, nc, .12); } limb(I(), [s*GW,0,-GD], [s*GW,0,0], .025, .025, WHITE); } limb(I(), [-GW,0,-GD], [GW,0,-GD], .025, .025, WHITE); }
// ---- stadyum ----
const DM = c => scl(c, .50); const FANC = ['#e8b41f','#e0e4ee','#c22f3c','#2d62c8','#e8b41f','#f4f4f4','#1d8f6a'].map(h => DM(hex(h))), SKC = ['#e8b48f','#c98d64','#8a5636','#f3c6a4'].map(h => DM(hex(h)));
function stand(z0, dir, t, ex, wide = 9.6) { const n = wide > 10 ? 44 : 34; // dir: +1 → +z'ye doğru yükselir
  const M = mul(T(0,0,z0), RY(dir > 0 ? 0 : Math.PI)); box(M, [0,.75,.3], [34,1.5,.4], hex('#1a2a4e'), 0, .05);
  for (let i = -4; i <= 4; i++) { put(quad(), mul(M, T(i*3.7,.55,-.45), RY(Math.PI), S(3.62,.86,1)), WHITE, 8, .62, 2+((i+40+Math.floor(t*.35)) % 3)); box(M, [i*3.7,.55,-.38], [3.68,.94,.08], hex('#0a1020')); }
  for (let r = 0; r < 9; r++) { const y = 1.35+r*.52, z = .9+r*.85; box(M, [0,y-.6,z], [34,1.2,.86], hex('#22345f'), 0, .03);
    for (let i = 0; i < n; i++) { const s = r*37+i+(dir > 0 ? 0 : 500); if (rnd(s) < .07) continue; const x = (i-n/2+.5)*.62+(r % 2)*.3+(rnd(s+5)-.5)*.16; if (Math.abs(x) > wide) continue; const j = Math.max(0, Math.sin(t*(5.2+rnd(s)*2.4)+rnd(s+9)*6.3))*(.05+.26*ex*rnd(s+2)), c = FANC[Math.floor(rnd(s+1)*7)], sk = SKC[Math.floor(rnd(s+3)*4)];
      put(lsph(), mul(M, T(x,y+.26+j,z-.05), S(.20,.30,.15)), c); put(lsph(), mul(M, T(x,y+.64+j,z-.05), S(.125,.14,.125)), sk); put(lsph(), mul(M, T(x,y+.70+j,z-.02), S(.13,.11,.13)), scl(hex('#3a2a22'), .5+rnd(s+4)));
      if (rnd(s+6) < .25+.6*ex) for (const e of [-1,1]) wr(pt(M, [x+e*.17,y+.42+j,z-.08]), pt(M, [x+e*(.24+.05*Math.sin(t*7+s)),y+.86+j,z-.12]), .045, sk);
      if (rnd(s*1.7+Math.floor(t*11)) > .9965) ball(M, [x,y+.6,z-.3], .11, WHITE, 0, 3); } }
  for (const x of [-7.5,7.5]) { limb(M, [x,3,10.5], [x,11.2,10.5], .16,.12, hex('#4a5878')); box(M, [x,11.6,10.2], [3.4,1.7,.3], hex('#2a3450')); for (let a = 0; a < 5; a++) for (let b = 0; b < 3; b++) put(lsph(), mul(M, T(x+(a-2)*.62,11.08+b*.52,9.98), S(.23,.21,.1)), hex('#fff6dc'), 0, 2.2); }
}
function pitch() { put(cyl(1), mul(T(0,-.3,4), S(34,.3,34)), hex('#37833a'), 6); }
const TUFT = []; for (let i = 0; i < 420; i++) { const a = rnd(i)*6.283, r = .25+2.6*Math.sqrt(rnd(i+800)); TUFT.push([Math.cos(a)*r, Z0+Math.sin(a)*r, i]); }
function tufts(t) { for (const [x, z, i] of TUFT) for (let k = 0; k < 3; k++) wr([x+(k-1)*.02,0,z], [x+(k-1)*.045+.01*Math.sin(t*2+x*3),.045+.04*rnd(i+k),z+.01], .007, scl(hex('#4fae45'), .7+.6*rnd(i*3+k))); }
// kopan çimler: s0 anından beri u sn
function divots(p, u, dir, n = 34) { if (u <= 0 || u > 1.6) return; for (let i = 0; i < n; i++) { const a = rnd(i+3)*6.28, v = .5+1.9*rnd(i+9), q = [p[0]+(Math.cos(a)*.5*v+dir[0]*v)*u, .03+(1.2+2.4*rnd(i+17))*u-4.4*u*u, p[2]+(Math.sin(a)*.5*v+dir[2]*v)*u]; if (q[1] < 0) continue; put(rbox(.012,.07,.012,.004), mul(T(...q), RX(u*9+i), RZ(i+u*7)), scl(hex(i % 5 ? '#4fae45' : '#6b4a2a'), .8+.5*rnd(i))); } }
function confetti(t, u, zc = 0) { if (u < 0) return; for (let i = 0; i < 90; i++) { const x = (rnd(i)-.5)*6, y = 4.6+rnd(i+40)*2.6-u*(1.1+.7*rnd(i+7)); if (y < 0.02 || y > 5.6) continue; put(rbox(.07,.045,.006,.002), mul(T(x+.15*Math.sin(t*3+i), y, zc+(rnd(i+90)-.5)*3), RX(t*5+i), RY(t*3+i*2)), [hex('#f2b41f'), WHITE, hex('#ff6a1f'), hex('#35b5ff')][i % 4], 0, .25); } }
