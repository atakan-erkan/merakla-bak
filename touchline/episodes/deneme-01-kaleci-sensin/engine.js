// v5 motoru (v4 + stadyum ışığı, saha çizgisi, doku atlası, kamera hareket bulanıklığı): bağımlılıksız küçük WebGL2 3B motoru (kil maket görünümü)
// gölge haritası + SSAO + alan derinliği + hafif parlama
'use strict';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const mix3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const prog = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const outCubic = k => 1 - Math.pow(1 - k, 3);
const back = k => { const c = 1.9; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const hex = h => [1, 3, 5].map(i => Math.pow(parseInt(h.substr(i, 2), 16) / 255, 2.2));
const rnd = s => { const x = Math.sin(s * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };

// --- matris (sütun öncelikli) ---
const I = () => [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1];
function mul(...ms) { return ms.reduce((a, b) => { const o = new Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c*4+r] = a[r]*b[c*4] + a[4+r]*b[c*4+1] + a[8+r]*b[c*4+2] + a[12+r]*b[c*4+3]; return o; }); }
const T = (x, y, z) => [1,0,0,0, 0,1,0,0, 0,0,1,0, x,y,z,1];
const S = (x, y = x, z = x) => [x,0,0,0, 0,y,0,0, 0,0,z,0, 0,0,0,1];
const RX = a => { const c = Math.cos(a), s = Math.sin(a); return [1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]; };
const RY = a => { const c = Math.cos(a), s = Math.sin(a); return [c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1]; };
const RZ = a => { const c = Math.cos(a), s = Math.sin(a); return [c,s,0,0, -s,c,0,0, 0,0,1,0, 0,0,0,1]; };
const pt = (m, p) => [0,1,2].map(i => m[i]*p[0] + m[4+i]*p[1] + m[8+i]*p[2] + m[12+i]);
const sub = (a, b) => [a[0]-b[0], a[1]-b[1], a[2]-b[2]], add = (a, b) => [a[0]+b[0], a[1]+b[1], a[2]+b[2]];
const scl = (a, k) => [a[0]*k, a[1]*k, a[2]*k], dot = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
const len = a => Math.hypot(...a), norm = a => scl(a, 1 / (len(a) || 1));
function lookAt(e, c, roll = 0) { const f = norm(sub(c, e)); let s = norm(cross(f, [Math.sin(roll), Math.cos(roll), 0])); const u = cross(s, f);
  return [s[0],u[0],-f[0],0, s[1],u[1],-f[1],0, s[2],u[2],-f[2],0, -dot(s,e),-dot(u,e),dot(f,e),1]; }
function persp(fov, asp, n, f) { const t = 1 / Math.tan(fov / 2); return [t/asp,0,0,0, 0,t,0,0, 0,0,(f+n)/(n-f),-1, 0,0,2*f*n/(n-f),0]; }
function ortho(w, h, n, f) { return [1/w,0,0,0, 0,1/h,0,0, 0,0,-2/(f-n),0, 0,0,-(f+n)/(f-n),1]; }

let gl, W = 1080, H = 1920;
const GEO = {}, batches = {};
function mesh(key, build) { if (GEO[key]) return key; const { p, n, i } = build();
  const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
  const vb = (d, loc) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d), gl.STATIC_DRAW); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 3, gl.FLOAT, false, 0, 0); };
  vb(p, 0); vb(n, 1);
  const ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(i), gl.STATIC_DRAW);
  const inst = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, inst);
  for (let k = 0; k < 6; k++) { gl.enableVertexAttribArray(2 + k); gl.vertexAttribPointer(2 + k, 4, gl.FLOAT, false, 96, k * 16); gl.vertexAttribDivisor(2 + k, 1); }
  gl.bindVertexArray(null); GEO[key] = { vao, inst, count: i.length }; return key; }
// mat: 0 kil, 1 çim, 2 taş zemin, 3 tuğla, 4 parlak (göz, cam), 5 kiremit | glow: kendi ışığı
// mat 6 saha (çizgili çim), 8 atlas dokusu (a: satır, b: 0 tüm satır / 1..16 hücre)
function put(key, m, c, mat = 0, glow = 0, a = 0, b = 0) { (batches[key] = batches[key] || []).push(...m, c[0], c[1], c[2], 1, mat, glow, a, b); }

// --- geometri ---
function grid(nu, nv, f) { const p = [], n = [], i = []; for (let v = 0; v <= nv; v++) for (let u = 0; u <= nu; u++) { const [a, b] = f(u / nu, v / nv); p.push(...a); n.push(...b); }
  for (let v = 0; v < nv; v++) for (let u = 0; u < nu; u++) { const a = v*(nu+1)+u, b = a+1, c = a+nu+1, d = c+1; i.push(a, c, b, b, c, d); } return { p, n, i }; }
const sphere = () => mesh('sph', () => grid(28, 18, (u, v) => { const a = u*2*Math.PI, b = v*Math.PI, q = [Math.sin(b)*Math.cos(a), Math.cos(b), Math.sin(b)*Math.sin(a)]; return [q, q]; }));
const lsph = () => mesh('xsph', () => grid(9, 6, (u, v) => { const a = u*2*Math.PI, b = v*Math.PI, q = [Math.sin(b)*Math.cos(a), Math.cos(b), Math.sin(b)*Math.sin(a)]; return [q, q]; }));
const wire = () => mesh('xwire', () => grid(5, 1, (u, v) => { const a = u*2*Math.PI; return [[Math.cos(a), v, Math.sin(a)], [Math.cos(a), 0, Math.sin(a)]]; }));
const quad = () => mesh('xquad', () => grid(1, 1, (u, v) => [[u-.5, v-.5, 0], [0, 0, 1]]));
const patch = () => mesh('xpatch', () => grid(12, 1, (u, v) => { const a = u-.5, k = 1/(2*Math.sin(.5)); return [[Math.sin(a)*k, v-.5, (Math.cos(a)-1)*k], [Math.sin(a), 0, Math.cos(a)]]; }));
function lathe(key, prof, nu = 28) { return mesh('l' + key, () => { const N = prof.length - 1; return grid(nu, N, (u, v) => { const k = Math.round(v * N), a = u*2*Math.PI, [r, y] = prof[k], q0 = prof[Math.max(0, k-1)], q1 = prof[Math.min(N, k+1)];
  let nr = -(q1[1]-q0[1]), ny = (q1[0]-q0[0]); const L = Math.hypot(nr, ny) || 1; nr /= L; ny /= L; return [[r*Math.cos(a), y, r*Math.sin(a)], [nr*Math.cos(a), ny, nr*Math.sin(a)]]; }); }); }
// profil yukarıdan aşağıya verilir; keskin kenar için nokta tekrarı
const cyl = (ratio = 1) => { const r = Math.round(ratio * 50) / 50; return mesh('c' + r, () => { const s = lathePts([[0,1],[r*.98,1]], [[r,1],[1,0]], [[.98,0],[0,0]]); return s; }); };
function lathePts(...parts) { const P = { p: [], n: [], i: [] }; for (const pr of parts) { const [a, b] = pr; let nr = -(b[1]-a[1]), ny = b[0]-a[0]; const L = Math.hypot(nr, ny); nr /= L; ny /= L; const g = grid(22, 1, (u, v) => { const an = u*2*Math.PI, q = v ? b : a; return [[q[0]*Math.cos(an), q[1], q[0]*Math.sin(an)], [nr*Math.cos(an), ny, nr*Math.sin(an)]]; }); const o = P.p.length / 3; P.p.push(...g.p); P.n.push(...g.n); P.i.push(...g.i.map(x => x + o)); } return P; }
function rbox(w, h, d, r = .03) { r = Math.min(r, w/2, h/2, d/2); return mesh(`b${w.toFixed(3)},${h.toFixed(3)},${d.toFixed(3)},${r}`, () => { const P = { p: [], n: [], i: [] }, half = [w/2, h/2, d/2], K = 4;
  for (let ax = 0; ax < 3; ax++) for (const sg of [-1, 1]) { const u = (ax+1)%3, v = (ax+2)%3, o = P.p.length/3; const cs = L => { const a = []; for (let k = 0; k <= K; k++) a.push(-L + r - r*Math.cos(k/K*Math.PI/2)); for (let k = 0; k <= K; k++) a.push(L - r + r*Math.sin(k/K*Math.PI/2)); return a; };
    const cu = cs(half[u]), cv = cs(half[v]); for (const b of cv) for (const a of cu) { const q = [0,0,0]; q[ax] = sg*half[ax]; q[u] = a; q[v] = b; const inn = q.map((x, k) => clamp(x, -half[k]+r, half[k]-r)); let nn = sub(q, inn); nn = len(nn) < 1e-9 ? [0,0,0].map((_, k) => k == ax ? sg : 0) : norm(nn); P.p.push(...add(inn, scl(nn, r))); P.n.push(...nn); }
    const m = cu.length; for (let y = 0; y < cv.length-1; y++) for (let x = 0; x < m-1; x++) { const a = o+y*m+x; sg > 0 ? P.i.push(a, a+1, a+m, a+1, a+m+1, a+m) : P.i.push(a, a+m, a+1, a+1, a+m, a+m+1); } } return P; }); }
const torus = r => mesh('t' + r, () => grid(40, 10, (u, v) => { const a = u*2*Math.PI, b = v*2*Math.PI, n = [Math.cos(b)*Math.cos(a), Math.cos(b)*Math.sin(a), Math.sin(b)]; return [[Math.cos(a)*(1+r*Math.cos(b)), Math.sin(a)*(1+r*Math.cos(b)), r*Math.sin(b)], n]; }));
const blob = s => mesh('bl' + s, () => { const f = q => 1 + .1*Math.sin(q[0]*5+s*3)*Math.sin(q[1]*6+s)+.07*Math.sin(q[2]*9+s*5)*Math.cos(q[0]*8); const P = (u, v) => { const a = u*2*Math.PI, b = clamp(v, .001, .999)*Math.PI, q = [Math.sin(b)*Math.cos(a), Math.cos(b), Math.sin(b)*Math.sin(a)]; return scl(q, f(q)); };
  return grid(32, 20, (u, v) => { const e = .01, a = P(u, v); let n = norm(cross(sub(P(u, v+e), P(u, v-e)), sub(P(u+e, v), P(u-e, v)))); if (dot(n, a) < 0) n = scl(n, -1); return [a, n]; }); });
const prism = () => mesh('pr', () => { const P = { p: [], n: [], i: [] }; const quad = (a, b, c, d) => { const n = norm(cross(sub(b, a), sub(d, a))), o = P.p.length/3; for (const q of [a,b,c,d]) { P.p.push(...q); P.n.push(...n); } P.i.push(o,o+1,o+2,o,o+2,o+3); };
  const L = [-.5,0,.5], R = [.5,0,.5], U = [0,1,.5], l = [-.5,0,-.5], r = [.5,0,-.5], u = [0,1,-.5]; quad(L,R,U,U); quad(r,l,u,u); quad(R,r,u,U); quad(l,L,U,u); quad(l,r,R,L); return P; });

function limb(M, a, b, r0, r1, c, mat = 0) { const d = sub(b, a), L = len(d), y = scl(d, 1/L); const x = norm(Math.abs(y[1]) > .95 ? cross(y, [0,0,1]) : cross(y, [0,1,0])), z = cross(x, y);
  put(cyl(r1/r0), mul(M, [...scl(x, r0),0, ...scl(y, L),0, ...scl(z, r0),0, ...a,1]), c, mat); }
const ball = (M, p, r, c, mat = 0, g = 0) => { const q = Array.isArray(r) ? r : [r,r,r]; put(sphere(), mul(M, T(...p), S(...q)), c, mat, g); };
const box = (M, p, s, c, mat = 0, r = .03, g = 0) => put(rbox(...s, r), mul(M, T(...p)), c, mat, g);
function ik(a, b, l1, l2, pole) { let d = sub(b, a), D = len(d); const m = (l1+l2)*.999; if (D > m) { b = add(a, scl(d, m/D)); D = m; } const u = scl(sub(b, a), 1/D), x = (l1*l1-l2*l2+D*D)/(2*D), h = Math.sqrt(Math.max(0, l1*l1-x*x)); let p = sub(pole, scl(u, dot(pole, u))); return [add(add(a, scl(u, x)), scl(norm(p), h)), b]; }

// --- gölgelendiriciler ---
const VS = `#version 300 es
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 m0; layout(location=3) in vec4 m1; layout(location=4) in vec4 m2; layout(location=5) in vec4 m3; layout(location=6) in vec4 col; layout(location=7) in vec4 mt;
uniform mat4 VP, LP; out vec3 wp, wn, lp; out vec2 q0; flat out vec4 c, m;
void main(){ mat4 M=mat4(m0,m1,m2,m3); vec4 w=M*vec4(p,1.); wp=w.xyz; wn=m0.xyz*(p.x*0.+n.x/dot(m0.xyz,m0.xyz))+m1.xyz*(n.y/dot(m1.xyz,m1.xyz))+m2.xyz*(n.z/dot(m2.xyz,m2.xyz)); q0=p.xy+.5; vec4 l=LP*w; lp=l.xyz*.5+.5; c=col; m=mt; gl_Position=VP*w; }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2DShadow; in vec3 wp, wn, lp; in vec2 q0; flat in vec4 c, m; out vec4 o; uniform vec3 eye, sun; uniform sampler2D atl;
float ln(float d,float w){ float e=fwidth(d)+.004; return 1.-smoothstep(w-e,w+e,abs(d)); } uniform sampler2DShadow sh;
float h3(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float ns(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
void main(){ vec3 N=normalize(wn), V=normalize(eye-wp); if(dot(N,V)<0.) N=-N; vec3 a=c.rgb; float mat=m.x, gloss=.12, pw=18.;
 float nz=ns(wp*9.);
 if(mat<.5){ a*=.93+.14*nz; N=normalize(N+.10*(vec3(ns(wp*26.),ns(wp*26.+7.),ns(wp*26.+13.))-.5)); }
 else if(mat<1.5){ a*=.72+.32*ns(wp*1.3)+.24*ns(wp*14.); }
 else if(mat<2.5){ vec2 q=wp.xz*2.2; float r=floor(q.y); q.x+=mod(r,2.)*.5; vec2 f=fract(q); float e=smoothstep(0.,.05,min(min(f.x,1.-f.x),min(f.y,1.-f.y))); a*=mix(.62,1.,e)*(.84+.3*h3(vec3(floor(q.x),r,1.))); }
 else if(mat<3.5){ float u=abs(N.x)>.5?wp.z:wp.x; vec2 q=vec2(u*1.7,wp.y*4.2); float r=floor(q.y); q.x+=mod(r,2.)*.5; vec2 f=fract(q); float e=smoothstep(0.,.10,min(min(f.x,1.-f.x)*2.,min(f.y,1.-f.y))); a*=mix(.74,1.,e)*(.86+.26*h3(vec3(floor(q.x),r,3.))); }
 else if(mat<4.5){ gloss=.9; pw=90.; }
 else if(mat>5.5&&mat<6.5){ vec2 q=wp.xz; float st=smoothstep(-.03,.03,sin((q.y+.95)*3.14159/1.9)); a*=mix(.74,1.12,st)*(.80+.24*ns(wp*1.6)+.20*ns(vec3(q.x*42.,1.,q.y*13.))); gloss=.04;
  float x=abs(q.x), z=q.y, L=ln(z,.055)*step(x,14.); L=max(L,ln(x-4.3,.05)*step(0.,z)*step(z,3.3)); L=max(L,ln(z-3.3,.05)*step(x,4.33)); L=max(L,ln(x-8.6,.05)*step(0.,z)*step(z,10.4)); L=max(L,ln(z-10.4,.05)*step(x,8.63)); float rr=length(q-vec2(0.,7.6)); L=max(L,ln(rr-4.6,.05)*step(10.4,z)); L=max(L,1.-smoothstep(.10,.12,rr));
  a=mix(a,vec3(.92,.95,.92)*(.86+.2*ns(wp*30.)),L*.93); }
 else if(mat>7.5){ vec2 q=q0; float al; if(m.w<.5) q=vec2(q.x,(m.z+1.-q.y)/8.); else q=vec2((m.w-1.+q.x)/16.,(m.z+1.-q.y)/8.); vec4 tx=texture(atl,q); if(tx.a<.5) discard; a=pow(tx.rgb,vec3(2.2))*c.rgb; }
 else { float u=abs(N.x)>.5?wp.z:wp.x; vec2 q=vec2(u*2.6,wp.y*3.4); float r=floor(q.y); q.x+=mod(r,2.)*.5; vec2 f=fract(q); a*=(.68+.42*smoothstep(0.,.8,f.y))*(.88+.2*h3(vec3(floor(q.x),r,5.)))*mix(.8,1.,smoothstep(0.,.08,min(f.x,1.-f.x))); }
 float nl=dot(N,sun), s=0.; vec3 L=lp; L.z-=.0012+.0030*(1.-max(nl,0.));
 for(int i=0;i<9;i++){ vec2 d=vec2(float(i%3)-1.,float(i/3)-1.)*.00075; s+=texture(sh,vec3(L.xy+d,L.z)); } s/=9.; if(L.x<0.||L.x>1.||L.y<0.||L.y>1.) s=1.;
 float wrap=max(0.,(nl+.18)/1.18); vec3 hem=mix(vec3(.20,.27,.24),vec3(.36,.43,.66),N.y*.5+.5);
 vec3 lit=a*(hem*.95+vec3(1.50,1.42,1.25)*wrap*mix(.0,1.,s));
 vec3 Hh=normalize(sun+V); lit+=gloss*pow(max(dot(N,Hh),0.),pw)*s*vec3(1.,.93,.8); lit+=a*.75*pow(1.-max(dot(N,V),0.),3.)*vec3(.7,.9,1.5);
 lit=mix(lit,a*2.2,m.y);
 float fog=1.-exp(-max(0.,length(eye-wp)-15.)*.022); lit=mix(lit,vec3(.07,.12,.27),fog*.75); o=vec4(lit,1.); }`;
const QV = `#version 300 es
out vec2 uv; void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); uv=p; gl_Position=vec4(p*2.-1.,0,1); }`;
const AOF = `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D dp; uniform vec2 pj; const float n=.15,f=60.;
float z(vec2 u){ float d=texture(dp,u).r*2.-1.; return 2.*n*f/(f+n-d*(f-n)); } vec3 P(vec2 u){ float d=z(u); return vec3((u*2.-1.)*pj*d,-d); }
void main(){ vec3 p=P(uv); vec2 e=1./vec2(textureSize(dp,0)); vec3 dx=P(uv+vec2(e.x,0))-p, dx2=p-P(uv-vec2(e.x,0)); if(abs(dx2.z)<abs(dx.z)) dx=dx2; vec3 dy=P(uv+vec2(0,e.y))-p, dy2=p-P(uv-vec2(0,e.y)); if(abs(dy2.z)<abs(dy.z)) dy=dy2; vec3 N=normalize(cross(dx,dy));
 ivec2 ip=ivec2(gl_FragCoord.xy)&3; float bn=float((ip.x*4+ip.y*7+(ip.x^ip.y)*5)&15)/16.; float a0=bn*6.283, occ=0.; float R=.34;
 for(int i=0;i<14;i++){ float k=(float(i)+.5)/14., a=a0+float(i)*2.4; vec2 u=uv+vec2(cos(a),sin(a))*sqrt((float(i)+.3+bn*.7)/14.)*R/(-p.z)/pj*.5; vec3 v=P(u)-p; float d=dot(v,v); occ+=max(0.,dot(v,N)-.012-.004*-p.z)/(d+.03)*(1.-smoothstep(R*R*.4,R*R*1.3,d))*.13; }
 o=vec4(vec3(clamp(1.-occ*.72,0.,1.)),1.); }`;
const CF = `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D cl, dp, ao; uniform float focus, dof, asp, fr, glitch; uniform vec3 lens; uniform mat4 RP; uniform float mb; const float n=.15,f=60.;
float z(vec2 u){ float d=texture(dp,u).r*2.-1.; return 2.*n*f/(f+n-d*(f-n)); }
float aoS(vec2 u){ vec2 e=1./vec2(textureSize(ao,0)); float z0=z(u), s=0., w=0.; for(int x=-2;x<=1;x++) for(int y=-2;y<=1;y++){ vec2 q=u+(vec2(x,y)+.5)*e; float k=1./(1.+abs(z(q)-z0)*9.); s+=texture(ao,q).r*k; w+=k; } return s/w; }
float coc(float d){ return clamp(abs(1./focus-1./d)*dof,0.,.013); }
void main(){ vec2 u=uv; if(lens.z>0.){ vec2 d=(uv-lens.xy)*vec2(1.,1./asp); if(length(d)>lens.z) discard; u=lens.xy+(uv-lens.xy)*(1.-.10*(1.-pow(length(d)/lens.z,4.))); }
 if(glitch>0.){ u.x+=glitch*.05*(fract(sin(floor(u.y*38.)*91.7+fr)*437.5)-.5); }
 float d0=z(u), c0=coc(d0); vec3 s=texture(cl,u).rgb*aoS(u); float w=1.;
 if(d0>58.) s=mix(vec3(.10,.17,.36),vec3(.012,.025,.09),smoothstep(.45,1.,u.y));
 vec4 pc=RP*vec4(u*2.-1.,texture(dp,u).r*2.-1.,1.); vec2 vel=(u-(pc.xy/pc.w*.5+.5))*mb; float vl=length(vel); if(vl>.05) vel*=.05/vl;
 if(vl>.0015){ for(int i=1;i<=12;i++){ vec2 q=u+vel*((float(i)+fract(sin(dot(gl_FragCoord.xy,vec2(12.9,78.2)))*43758.5)-.5)/12.-.5); s+=texture(cl,q).rgb*texture(ao,q).r; w+=1.; } } else if(c0>.0012) for(int i=0;i<26;i++){ float k=sqrt((float(i)+.5)/26.), a=float(i)*2.39996; vec2 q=u+vec2(cos(a),sin(a)*asp)*k*c0; float d=z(q); float cc=d<d0?coc(d):c0; float g=smoothstep(k*c0*.6,k*c0+.0004,cc); s+=textureLod(cl,q,1.).rgb*g*texture(ao,q).r; w+=g; } s/=w;
 vec3 b=textureLod(cl,u,5.).rgb*.5+textureLod(cl,u,6.5).rgb*.5; s+=max(b-.50,0.)*.42;
 if(glitch>0.) s=mix(s,vec3(dot(s,vec3(.33)))*vec3(1.1,1.02,.9),glitch*.7);
 s*=1.04; s=(s*(2.51*s+.03))/(s*(2.43*s+.59)+.14); s=pow(s,vec3(1./2.2)); float l=dot(s,vec3(.3,.59,.11)); s=mix(vec3(l),s,1.14);
 vec2 v=uv-.5; s*=1.-dot(v,v)*.55; s+=(fract(sin(dot(gl_FragCoord.xy+fr,vec2(12.98,78.23)))*43758.5)-.5)*.014; o=vec4(s,1.); }`;
let P1, P0, PA, PC, shTex, shFB, msFB, rsFB, clTex, dpTex, aoTex, aoFB;
function program(v, f) { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); gl.attachShader(p, x); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); return p; }
const SM = 3072;
function initGL(cv) {
  gl = cv.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_color_buffer_half_float'); gl.getExtension('OES_texture_float_linear');
  P1 = program(VS, FS); P0 = program(VS, `#version 300 es
precision highp float; void main(){}`); PA = program(QV, AOF); PC = program(QV, CF);
  const tex = (w, h, ifmt, fmt, ty, flt, lv = 1) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, lv, ifmt, w, h); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, lv > 1 ? gl.LINEAR_MIPMAP_LINEAR : flt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, flt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; };
  shTex = tex(SM, SM, gl.DEPTH_COMPONENT24, 0, 0, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
  shFB = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, shFB); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shTex, 0); gl.drawBuffers([gl.NONE]);
  msFB = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, msFB); for (const [f, a] of [[gl.RGBA16F, gl.COLOR_ATTACHMENT0], [gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT]]) { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, 4, f, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, a, gl.RENDERBUFFER, r); }
  clTex = tex(W, H, gl.RGBA16F, 0, 0, gl.LINEAR, 9); dpTex = tex(W, H, gl.DEPTH_COMPONENT24, 0, 0, gl.NEAREST);
  rsFB = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, rsFB); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, clTex, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, dpTex, 0);
  aoTex = tex(W/2, H/2, gl.RGBA8, 0, 0, gl.LINEAR); aoFB = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, aoFB); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, aoTex, 0);
}
let SUN = norm([-.62, .80, .58]);
let camVP = I(), atTex;
function inv4(m) { const a = []; for (let r = 0; r < 4; r++) { a.push([m[r], m[4+r], m[8+r], m[12+r], ...[0,1,2,3].map(c => +(c == r))]); } for (let c = 0; c < 4; c++) { let p = c; for (let r = c; r < 4; r++) if (Math.abs(a[r][c]) > Math.abs(a[p][c])) p = r; [a[c], a[p]] = [a[p], a[c]]; const d = a[c][c]; for (let k = 0; k < 8; k++) a[c][k] /= d; for (let r = 0; r < 4; r++) if (r != c) { const f = a[r][c]; for (let k = 0; k < 8; k++) a[r][k] -= f*a[c][k]; } } const o = []; for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o.push(a[r][4+c]); return o; }
// 2048x1024 atlas: 8 satır; satır başına tam şerit ya da 16 hücre (128 px)
function atlas(paint) { const c = document.createElement('canvas'); c.width = 2048; c.height = 1024; paint(c.getContext('2d')); atTex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, atTex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
function project(p) { const c = [0,1,3].map(i => camVP[i]*p[0]+camVP[4+i]*p[1]+camVP[8+i]*p[2]+camVP[12+i]); return [(c[0]/c[2]*.5+.5)*W, (.5-c[1]/c[2]*.5)*H]; }
// cam: {eye, at, fov, focus, dof, roll} ; lens: [x,y,r] piksel ya da null
function draw(cam, { lens = null, fr = 0, glitch = 0 } = {}) {
  if (cam.sun) SUN = norm(cam.sun);
  const asp = W/H, pr = persp(cam.fov, asp, .15, 60); camVP = mul(pr, lookAt(cam.eye, cam.at, cam.roll || 0)); const pc = cam.prev || cam, RP = mul(persp(pc.fov, asp, .15, 60), lookAt(pc.eye, pc.at, pc.roll || 0), inv4(camVP));
  const c = cam.shc || [0, 1, -3], LP = mul(ortho(13, 13, 1, 50), lookAt(add(c, scl(SUN, 25)), c));
  const U = (p, n) => gl.getUniformLocation(p, n);
  for (const k in batches) { const g = GEO[k]; g.n = batches[k].length / 24; gl.bindBuffer(gl.ARRAY_BUFFER, g.inst); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(batches[k]), gl.DYNAMIC_DRAW); }
  const all = (sh) => { for (const k in batches) { if (sh && k[0] == 'x' && k != 'xwire2') continue; const g = GEO[k]; gl.bindVertexArray(g.vao); gl.drawElementsInstanced(gl.TRIANGLES, g.count, gl.UNSIGNED_INT, 0, g.n); } gl.bindVertexArray(null); };
  gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.CULL_FACE);
  gl.bindFramebuffer(gl.FRAMEBUFFER, shFB); gl.viewport(0, 0, SM, SM); gl.clear(gl.DEPTH_BUFFER_BIT); gl.useProgram(P0); gl.uniformMatrix4fv(U(P0, 'VP'), false, LP); gl.uniformMatrix4fv(U(P0, 'LP'), false, LP); all(true);
  gl.bindFramebuffer(gl.FRAMEBUFFER, msFB); gl.viewport(0, 0, W, H); gl.clearColor(.035, .07, .19, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.useProgram(P1); gl.uniformMatrix4fv(U(P1, 'VP'), false, camVP); gl.uniformMatrix4fv(U(P1, 'LP'), false, LP); gl.uniform3fv(U(P1, 'eye'), cam.eye); gl.uniform3fv(U(P1, 'sun'), SUN); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, shTex); gl.uniform1i(U(P1, 'sh'), 0); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, atTex); gl.uniform1i(U(P1, 'atl'), 1); gl.activeTexture(gl.TEXTURE0); all();
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER, msFB); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, rsFB); gl.blitFramebuffer(0,0,W,H,0,0,W,H, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.blitFramebuffer(0,0,W,H,0,0,W,H, gl.DEPTH_BUFFER_BIT, gl.NEAREST);
  gl.bindTexture(gl.TEXTURE_2D, clTex); gl.generateMipmap(gl.TEXTURE_2D);
  gl.disable(gl.DEPTH_TEST); const tn = Math.tan(cam.fov/2);
  gl.bindFramebuffer(gl.FRAMEBUFFER, aoFB); gl.viewport(0, 0, W/2, H/2); gl.useProgram(PA); gl.bindTexture(gl.TEXTURE_2D, dpTex); gl.uniform1i(U(PA, 'dp'), 0); gl.uniform2f(U(PA, 'pj'), tn*asp, tn); gl.drawArrays(gl.TRIANGLES, 0, 3);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.useProgram(PC);
  [[clTex, 'cl'], [dpTex, 'dp'], [aoTex, 'ao']].forEach(([t, n], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(U(PC, n), i); }); gl.activeTexture(gl.TEXTURE0);
  gl.uniform1f(U(PC, 'focus'), cam.focus || 6); gl.uniform1f(U(PC, 'dof'), cam.dof ?? .03); gl.uniform1f(U(PC, 'asp'), asp); gl.uniform1f(U(PC, 'fr'), fr % 97); gl.uniform1f(U(PC, 'glitch'), glitch); gl.uniformMatrix4fv(U(PC, 'RP'), false, RP); gl.uniform1f(U(PC, 'mb'), cam.mb ?? .6);
  gl.uniform3f(U(PC, 'lens'), lens ? lens[0]/W : 0, lens ? 1-lens[1]/H : 0, lens ? lens[2]/W : 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
  for (const k in batches) delete batches[k];
}
