// Story shots: a ray-traced location with real depth, a person lit by that location, and the action around them.
// Every value is a pure function of time. Faces are the untouched photograph; light only multiplies it.
import * as T from 'three';

const SET = { // exposure of the base light (a) and the animated light (b), wet floor, air
  office:   { a: 1.5, b: .55, wet: 1, fog: [.10, .12, .17] },
  garage:   { a: .55, b: .6, wet: 1, fog: [.16, .13, .1] },
  alley:    { a: .8, b: 2.1, wet: 1, fog: [.1, .12, .18] },
  server:   { a: .6, b: .5, wet: 1, fog: [.14, .05, .05] },
  carriage: { a: .5, b: .32, wet: 0, fog: [.12, .1, .08] },
  forest:   { a: .55, b: .6, wet: 0, fog: [.13, .17, .24] },
  fort:     { a: .42, b: .9, wet: 0, fog: [.12, .14, .19] },
  hall:     { a: .62, b: .85, wet: 0, fog: [.13, .13, .14] },
  roof:     { a: .8, b: 0, wet: 1, fog: [.14, .13, .15] },
};
// The lighting plan. L: up to 3 lights [direction, colour, wrap, shadow]. rim [colour, power, x, y]. a/b scale the set. gobo: 1 blinds, 2 leaves, 3 torch beam, 4 slit
const N3 = [1, .95, .88], C3 = [.6, .78, 1], W3 = [1, .62, .3];
const m3 = (c, k) => c.map(v => v * k), flick = (t, s = 1) => .82 + .12 * Math.sin(t * 11 * s) + .1 * Math.sin(t * 23.7 * s + 1) + .06 * Math.sin(t * 5.1);
const LIGHT = {
  venetian:   () => ({ L: [[[-.7, .5, .7], m3([1, .84, .62], 1.5), .15, .4]], amb: m3([1, .88, .74], .8), rim: [C3, .9, 1, .3], gobo: 1 }),
  practicals: t => ({ L: [[[.9, -.1, .45], m3(W3, 1.9 * (.96 + .04 * Math.sin(t * 9))), .3, .5]], amb: m3(C3, .05), rim: [W3, .8, 1, 0] }),
  lowkey:     () => ({ L: [[[-.85, .35, .35], m3(N3, 1.7), .05, .8]], amb: m3(C3, .025), rim: [C3, .7, 1, .4], a: .7 }),
  lightning:  (t, z) => ({ L: [[[.6, .7, .35], m3([.75, .86, 1], .45 + 3 * z), .05, .8]], amb: m3(C3, .09), rim: [C3, .7 + 2 * z, -1, .5], b: z }),
  rim:        () => ({ L: [[[-.2, .9, -.3], m3(C3, .8), .2, .3]], amb: m3(C3, .13), rim: [[.8, .9, 1], 3.2, 1, .6] }),
  gels:       t => ({ L: [[[-.95, .15, .35], [2.9, .14, 1.05], .05, .5], [[.95, .1, .35], [.06, 1.4, 2], .05, .5]], amb: [.03, .02, .06], rim: [[.1, .8, 1], 1.2, 1, .3], b: t % 3.1 < .09 ? .4 : 1 }),
  split:      () => ({ gobo: 4, L: [[[1, .05, .3], m3([1, .9, .8], 2.6), .1, .5]], amb: m3(C3, .015), rim: [[1, .2, .5], 1.2, -1, .1] }),
  hardtop:    () => ({ L: [[[.06, 1, .22], m3([1, .92, .8], 2.6), .02, 1]], amb: m3(N3, .05), rim: [N3, 1, 0, 1] }),
  flash:      (t, z, s) => { const k = s < .0 ? 0 : 1; return { L: [[[.05, .12, 1], m3([1, .99, .97], 1.35 * k + 1.6 * Math.exp(-Math.max(0, s) * 5) * k), .1, .2]], amb: m3(N3, .04), rim: [N3, .1, 1, 0], a: .5, b: .5 }; },
  sodium:     t => ({ L: [[[.45, .8, .4], m3([1, .5, .1], 2.5), .15, .7]], amb: [.05, .028, .012], rim: [[1, .5, .12], 1.3, 1, .7], sat: .55 }),
  streaks:    t => { const p = (t * .85) % 1, k = Math.sin(p * Math.PI) ** 2; return { L: [[[Math.cos(p * 3.1) * 1.1, .45, .5], m3([1, .55, .16], .25 + 2.7 * k), .1, .6]], amb: [.07, .06, .055], rim: [[1, .6, .25], 1.4 * k + .2, Math.cos(p * 3.1) > 0 ? -1 : 1, .2], b: .25 + 1.5 * k }; },
  red:        t => { const k = .5 + .5 * Math.sin(t * 5.2); return { L: [[[.55, .6, .5], [2.9 * (.18 + k), .07 * k, .05 * k], .15, .7]], amb: [.05, .012, .012], rim: [[.3, 1, .8], .5, -1, .1], b: .2 + 1.3 * k, a: .8, sat: .5 }; },
  fluorescent: t => { const k = (t < 1.1 && Math.sin(t * 61) + Math.sin(t * 37) < .1) || (t % 2.7 > 2.6) ? .15 : 1; return { L: [[[-.1, .95, .5], m3([.8, 1, .9], 1.75 * k), .3, .5]], amb: m3([.7, 1, .9], .07 * k), rim: [[.7, 1, .9], .7 * k, 1, .6], a: .4 + .6 * k, b: .06, sat: .7 }; },
  moonlight:  () => ({ L: [[[-.55, .75, .4], m3([.5, .68, 1], 1.7), .15, .7]], amb: m3([.4, .6, 1], .05), rim: [[.6, .78, 1], 1.8, 1, .5], b: .35, sat: .5 }),
  torch:      (t, z, s) => ({ L: [[[Math.sin(t * 1.4) * .4, -.05, 1], m3([1, .96, .86], 1.7), .05, .8]], amb: m3(C3, .03), rim: [C3, .8, 1, .4], gobo: 3, a: .6, b: .3 }),
  fire:       t => ({ L: [[[-.6, -.15, .65], m3([1, .42, .1], 2.5 * flick(t)), .25, .6], [[.7, .1, .3], m3([1, .35, .07], 1.1 * flick(t + 3, 1.2)), .1, .5]], amb: m3(C3, .035), rim: [[1, .5, .15], 1.4 * flick(t), 1, .3], b: flick(t) }),
  silhouette: (t, z, s) => { const k = Math.min(1, Math.max(0, (s - .1) / .8)); return { L: [[[-.6, .35, .6], m3([1, .6, .28], 1.7 * k), .2, .6]], amb: m3(C3, .012 + .02 * k), rim: [[.75, .88, 1], 3.4, 1, .5], a: 1.3, b: .3 + .7 * k }; },
  candle:     t => ({ L: [[[.35, -.35, .8], m3([1, .5, .16], 1.9 * flick(t, .7)), .35, .4]], amb: [.03, .018, .01], rim: [[.6, .78, 1], .9, -1, .6], b: flick(t, .7) }),
  under:      t => ({ L: [[[.05, -.95, .45], m3([1, .5, .14], 3 * flick(t, .5)), .12, .5]], amb: m3(C3, .035), rim: [[.7, .84, 1], 1.8, 1, .7], b: flick(t) }),
  rembrandt:  () => ({ L: [[[-.62, .62, .5], m3([1, .82, .62], 2.3), .06, 1]], amb: m3([1, .88, .76], .42), rim: [N3, 1.1, 1, .5] }),
  // daylight looks, for the morning after
  golden:     () => ({ L: [[[.8, .28, .45], m3([1, .66, .32], 2.2), .3, .4]], amb: [.17, .15, .17], rim: [[1, .72, .35], 2.4, 1, .3], a: 2.2, b: 1.2, tint: [1.15, .92, .7] }),
  overcast:   () => ({ L: [[[0, .8, .7], m3([.92, .97, 1], .95), .7, .2]], amb: [.22, .235, .25], rim: [[.9, .95, 1], .5, 1, .8], a: 2.1, b: 1, tint: [.9, 1, 1.1] }),
  highkey:    () => ({ L: [[[-.35, .4, .9], m3([1, .99, .97], .85), .6, .1], [[.5, .3, .8], m3([1, 1, 1], .5), .6, 0]], amb: [.34, .34, .34], rim: [[1, 1, 1], 1.4, 1, .5], a: 3.2, b: 1.6, tint: [1.05, 1.02, 1] }),
  clamshell:  () => ({ L: [[[0, .65, .75], m3([1, .97, .93], 1.15), .3, .4], [[0, -.6, .75], m3([1, .95, .9], .5), .5, 0]], amb: [.09, .09, .1], rim: [[1, .95, .9], 1.5, 1, .4], a: 1.5, b: 1 }),
  dappled:    () => ({ L: [[[-.35, .85, .45], m3([1, .9, .66], 2.6), .2, .5]], amb: [.1, .13, .1], rim: [[1, .95, .7], 1.5, 1, .6], gobo: 2, a: 2.4, b: .8, tint: [1.08, 1.04, .8] }),
};
const TONE = `vec3 tone(vec3 x){x=max(x,0.)*.8;x=clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);return pow(x,vec3(1./2.2));}`;

export function makeShots({ R, W, H, plan, tex, img, NOISE, text, g, ss, out, mix, clamp, rnd, wob, dust, ACC, U: P, canvasTex, board2 }) {
  const cache = new Map(), VS2 = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const mat = (vs, fs, un, o = {}) => new T.ShaderMaterial({ vertexShader: vs, fragmentShader: 'varying vec2 u;' + NOISE + TONE + fs, uniforms: Object.fromEntries(Object.entries(un).map(([k, v]) => [k, { value: v }])), transparent: true, depthWrite: false, ...o });
  const OV = 1.09, VIS = .764;
  const DAY = { golden: 1, overcast: 1, highkey: 1, dappled: 1, clamshell: 1, rembrandt: 0 };
  const tx = async u => { const t = await img(u); t.wrapS = t.wrapT = T.MirroredRepeatWrapping; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; return t; };
  const loads = new Map(), load = (k, f) => { if (!loads.has(k)) loads.set(k, f()); return loads.get(k); };

  // ---- a location: two light layers over geometry rebuilt from the ray tracer's depth, so camera moves have true parallax
  const location = (name, cam, day) => load(name + cam + (day ? 'd' : ''), async () => {
    const b = `/build/plates/${name}_${cam}`, [A, B, z, info] = await Promise.all([tx(b + (day ? '_C.jpg' : '_A.jpg')), tx(b + '_B.jpg'), img(b + '_z.png'), fetch(b + '.json').then(r => r.json())]);
    const c = document.createElement('canvas'), zi = z.image; c.width = zi.width; c.height = zi.height; const q = c.getContext('2d', { willReadFrequently: true }); q.drawImage(zi, 0, 0); const d = q.getImageData(0, 0, c.width, c.height).data; z.dispose();
    const hx = 18 / info.lens, hy = hx * c.height / c.width, nx = 420, ny = 180, E = .06, pos = new Float32Array((nx + 1) * (ny + 1) * 3), uv = new Float32Array((nx + 1) * (ny + 1) * 2), idx = [];
    const depth = (u, v) => { u = u < 0 ? -u : u > 1 ? 2 - u : u; v = v < 0 ? -v : v > 1 ? 2 - v : v; const x = Math.min(c.width - 1, u * c.width | 0), y = Math.min(c.height - 1, (1 - v) * c.height | 0), i = (y * c.width + x) * 4; return name === "city" ? 71 : Math.min(140, 1.2 / Math.max(.004, 1 - (d[i] * 256 + d[i + 1]) / 65535)); };
    const NX = nx + 1; let inv = new Float32Array(NX * (ny + 1)); for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const u = -E + (1 + 2 * E) * i / nx, v = -E + (1 + 2 * E) * j / ny; let k = depth(u, v); for (const [a, e] of [[3, 0], [-3, 0], [0, 3], [0, -3]]) k = Math.min(k, depth(u + a / c.width, v + e / c.height)); inv[j * NX + i] = 1 / k; }
    for (let q = 0; q < 2; q++) { const o = inv.slice(); for (let j = 1; j < ny; j++) for (let i = 1; i < nx; i++) { const n = j * NX + i; o[n] = (inv[n] * 4 + (inv[n - 1] + inv[n + 1] + inv[n - NX] + inv[n + NX]) * 2 + inv[n - NX - 1] + inv[n - NX + 1] + inv[n + NX - 1] + inv[n + NX + 1]) / 16; } inv = o; }
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const n = j * (nx + 1) + i, u = -E + (1 + 2 * E) * i / nx, v = -E + (1 + 2 * E) * j / ny, k = 1 / inv[n]; pos.set([(2 * u - 1) * hx * k, (2 * v - 1) * hy * k, -k], n * 3); uv.set([u, v], n * 2); if (i < nx && j < ny) idx.push(n, n + 1, n + nx + 2, n, n + nx + 2, n + nx + 1); }
    const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(pos, 3)); geo.setAttribute('uv', new T.BufferAttribute(uv, 2)); geo.setIndex(idx);
    // Blender world -> camera space, for the rigged figures, flames and sparks
    const L = new T.Vector3(...info.loc), f = new T.Vector3(...info.at).sub(L).normalize(), r = f.clone().cross(new T.Vector3(0, 0, 1)).normalize(), up = r.clone().cross(f), V = new T.Matrix4().set(r.x, r.y, r.z, -r.dot(L), up.x, up.y, up.z, -up.dot(L), -f.x, -f.y, -f.z, f.dot(L), 0, 0, 0, 1);
    return { A, B, geo, info, hx, hy, V };
  });

  // ---- the person
  function person(p, S, D, face, sx, sy) {
    const m = p.img, hv = S.hx / OV * 9 / 16 * VIS, below = (m.h - m.face[1] - m.face[3] / 2) / m.face[3], fh = Math.max(face * 2 * hv * D, (sy + 1.12) * hv * D / below), k = fh / m.face[3], w = m.w * k, h = m.h * k;
    const M = mat('varying vec2 u;varying vec4 sp;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);sp=gl_Position;}', `
uniform sampler2D c,nm,A,B;uniform vec3 Ld[4],Lc[4],amb,rim,tint;uniform vec4 Lp[4];uniform vec2 rd,fu,fc;uniform float gn,ka,kb,t,coc,gob,sat,rk,asp,scan,ex;varying vec4 sp;
vec4 ph(vec2 q){return texture2D(c,q)*step(0.,q.x)*step(q.x,1.)*step(0.,q.y)*step(q.y,1.);}
void main(){vec4 s=ph(u);if(coc>.002){vec4 a=vec4(s.rgb*s.a,s.a);float n=1.;for(int i=1;i<22;i++){float f=float(i),r=sqrt(f/22.)*coc;vec2 q=u+vec2(cos(f*2.4),sin(f*2.4)*asp)*r;vec4 e=ph(q);a+=vec4(e.rgb*e.a,e.a);n++;}s=vec4(a.rgb/max(a.a,.001),a.a/n);}
if(s.a<.01)discard;vec3 m=texture2D(nm,u).rgb;vec2 nx=m.rg*2.-1.;vec3 N=normalize(vec3(nx,sqrt(max(.03,1.-dot(nx,nx)))));float ao=clamp(1.-(textureLod(nm,u,5.).b-m.b)*1.6,.5,1.);
s.a=smoothstep(.3,.97,s.a);vec3 al=pow(s.rgb,vec3(2.2))*gn;vec3 L=amb*ao;vec2 fp=(u-fc)/fu;
for(int i=0;i<4;i++){if(dot(Lc[i],vec3(1.))<.003)continue;vec3 d=normalize(Ld[i]);float w=Lp[i].x,k=clamp((dot(N,d)+w)/(1.+w),0.,1.);
if(Lp[i].y>0.&&d.z<.9){float oc=0.,hz=d.z/max(.15,length(d.xy));vec2 dir=d.xy/max(.15,length(d.xy))*fu;for(int j=1;j<13;j++){float f=float(j)*.055;vec2 q=u+dir*f;float hh=texture2D(nm,q).b*ph(q).a;oc=max(oc,smoothstep(.0,.05+f*.09,hh-(m.b+.02+hz*f/1.6)));}k*=1.-oc*Lp[i].y;}
if(i==0){if(gob==1.){float b=fract(fp.y*2.6+N.x*.22+fp.x*.12+sin(t*.4)*.12);k*=.06+.94*smoothstep(.0,.14,b)*smoothstep(.62,.48,b);}if(gob==2.){float b=fbm(fp*1.5+vec2(sin(t*.7)*.18,t*.05))*.6+fbm(fp*3.7-t*.06)*.4;k*=.42+.75*smoothstep(.34,.6,b);}if(gob==4.)k*=smoothstep(-.1,.1,fp.x*sign(Ld[0].x)-.03);if(gob==3.){vec2 q=fp-vec2(sin(t*1.4)*.22,.05+sin(t*2.1)*.08);float r=length(q*vec2(1.,.9));k*=smoothstep(1.35,.75,r)*(.72+.28*smoothstep(.5,.1,r))+.25*smoothstep(.12,.0,abs(r-1.02))+.02;}}
L+=Lc[i]*k;}
float e=0.;for(int i=1;i<=7;i++)e+=max(0.,s.a-ph(u+rd*fu*.016*float(i)).a)/7.;e*=smoothstep(-.35,.5,dot(N.xy,normalize(rd+1e-4)));float lum=dot(al,vec3(.3,.59,.11));
vec2 suv=(sp.xy/sp.w)*vec2(.5,${(.5 * 9 / 16).toFixed(5)}*ex)/${OV}+.5;vec3 a=textureLod(A,suv,5.5).rgb,b=textureLod(B,suv,5.5).rgb;vec3 bg=a*a*4.*ka+b*b*4.*kb;float eg=0.;for(int i=0;i<8;i++){float f=float(i)*.785;eg+=1.-ph(u+vec2(cos(f),sin(f))*fu*.07).a;}eg/=8.;
al=mix(vec3(lum),al,sat);vec3 o=al*L*tint+rim*rk*e*e*(.25+lum*1.6)+bg*eg*(.1+al*1.4);o=tone(o);
if(scan>0.){vec2 gq=fract(fp*26.);float y=fp.y*.25+.6,wf=scan*1.5-.2,on=smoothstep(wf,wf-.02,1.-y);float ln=max(step(.9,gq.x),step(.9,gq.y));vec3 pc=vec3(.25,.85,1.)*(ln*.5+step(length(gq-.5),.2))*(.15+m.b)*.8;o=mix(pc,o,on)+vec3(.4,.95,1.)*exp(-abs(wf-1.+y)*60.)*.9;}
gl_FragColor=vec4(o,s.a);}`, { c: tex[m.key].cut, nm: tex[m.key].nrm, A: S.A, B: S.B, Ld: [0, 1, 2, 3].map(() => new T.Vector3(0, 0, 1)), Lc: [0, 1, 2, 3].map(() => new T.Vector3()), Lp: [0, 1, 2, 3].map(() => new T.Vector4()), amb: new T.Vector3(), rim: new T.Vector3(), tint: new T.Vector3(1, 1, 1), rd: new T.Vector2(1, 0), fu: new T.Vector2(m.face[2] / m.w, m.face[2] / m.h), fc: new T.Vector2((m.face[0] + m.face[2] / 2) / m.w, 1 - (m.face[1] + m.face[3] / 2) / m.h), gn: m.gain || 1, ka: 1, kb: 1, t: 0, coc: 0, gob: 0, sat: 1, rk: 1, asp: m.w / m.h, scan: 0, ex: S.hx / S.hy });
    const q = new T.Mesh(new T.PlaneGeometry(w, h), M); q.geometry.translate(w / 2 - (m.face[0] + m.face[2] / 2) * k, -h / 2 + (m.face[1] + m.face[3] / 2) * k, 0); q.renderOrder = 20; q.home = new T.Vector3(sx * S.hx / OV * D, sy * hv * D, -D); q.fh = fh; return q;
  }

  // ---- a jointed stunt figure: always a faceless silhouette, never one of the real people
  let FIG; const figure = async () => { const d = await fetch('/build/figure.json').then(r => r.json()), ge = new T.BufferGeometry(); for (const [k, n, C] of [['position', 'pos', Float32Array], ['normal', 'nrm', Float32Array], ['skinWeight', 'sw', Float32Array], ['skinIndex', 'si', Uint16Array]]) ge.setAttribute(k, new T.BufferAttribute(new C(d[n]), k[0] === 's' ? 4 : 3)); ge.setIndex(d.idx); FIG = { ge, d }; };
  function rig(col) {
    const M = mat('#include <skinning_pars_vertex>\nvarying vec3 nn,pp,on;void main(){\n#include <skinbase_vertex>\n#include <beginnormal_vertex>\n#include <skinnormal_vertex>\n#include <begin_vertex>\n#include <skinning_vertex>\nnn=normalize(normalMatrix*objectNormal);pp=position;on=normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(transformed,1.);}', `uniform vec3 c;uniform vec2 s;uniform float o,k,st;varying vec3 nn,pp,on;
void main(){vec3 n0=normalize(nn);float w=fbm(pp.xy*vec2(26.,9.)+pp.z*14.);n0=normalize(n0+vec3(w-.47,.5*(fbm(pp.yz*vec2(12.,30.))-.47),0.)*.7);vec3 L=normalize(vec3(s,.12));float f=pow(1.-abs(n0.z),1.9)*smoothstep(-.3,.9,dot(normalize(n0.xy+1e-4),normalize(s))),d=max(0.,dot(n0,L));vec3 al=vec3(.055,.06,.072)*(.6+w*.9);
vec3 q=al*c*(.12+d*1.5)*k+c*k*f*.95;float e=length(pp-vec3(0.,1.24,.2));q+=vec3(1.,.42,.1)*st*exp(-e*e*13.)*smoothstep(-.35,.7,on.z)*.8;gl_FragColor=vec4(vec3(.006,.008,.011)+q,o);}`, { c: new T.Color(col), s: new T.Vector2(1, .6), o: 1, k: .9, st: 0 }, { depthWrite: true, side: T.DoubleSide });
    const root = new T.Group(), J = {}, bone = (n, to, x, y) => { const q = new T.Bone(); q.position.set(x, y, 0); to.add(q); return J[n] = q; };
    const hip = bone('hip', root, 0, .95), sp = bone('spine', hip, 0, .02); bone('head', sp, 0, .6); J.tail = new T.Object3D();
    for (const s of [-1, 1]) { const a = bone('arm' + s, sp, s * .21, .5); a.rotation.z = s * FIG.d.arm; bone('elb' + s, a, 0, -.29); const l = bone('leg' + s, hip, s * .09, -.03); l.rotation.z = s * FIG.d.leg; bone('kne' + s, l, 0, -.44); }
    const body = new T.SkinnedMesh(FIG.ge, M); body.frustumCulled = false; root.add(body); root.updateMatrixWorld(true); body.bind(new T.Skeleton(FIG.d.bones.map(n => J[n]))); for (const s of [-1, 1]) J['leg' + s].rotation.z = 0;
    const glow = new T.Sprite(new T.SpriteMaterial({ map: P.glowTex, color: new T.Color(1, .5, .14), blending: T.AdditiveBlending, depthWrite: false, transparent: true })); glow.scale.setScalar(.75); glow.position.set(.0, .3, .2); sp.add(glow); J.glow = glow;
    root.pose = (kind, p) => { for (const s of [-1, 1]) { const q = p + (s > 0 ? 0 : Math.PI), run = kind === 'run', A = run ? .95 : .42; J['leg' + s].rotation.x = -(Math.sin(q) * A + (run ? .28 : .05)); J['kne' + s].rotation.x = Math.max(.08, Math.sin(q - 2.0) * (run ? 1.7 : .7) + (run ? .5 : .15)); J['arm' + s].rotation.x = Math.sin(q) * A * .9 + .1; J['elb' + s].rotation.x = run ? -1.55 : -.45; J['arm' + s].rotation.z = s * .12; }
      J.spine.rotation.x = kind === 'run' ? .28 : .06; J.spine.rotation.y = Math.sin(p) * .16; hip.position.y = .93 + Math.abs(Math.cos(p)) * (kind === 'run' ? .07 : .02); J.tail.rotation.x = kind === 'run' ? .5 + Math.sin(p * 2) * .15 : .05;
      if (kind === 'jump') { J['leg1'].rotation.x = -1.35; J['kne1'].rotation.x = .7; J['leg-1'].rotation.x = .75; J['kne-1'].rotation.x = .9; J['arm1'].rotation.x = .9; J['arm-1'].rotation.x = -2.1; J['elb1'].rotation.x = J['elb-1'].rotation.x = -.6; J.spine.rotation.x = .35; } };
    root.M = M; root.J = J; return root;
  }

  // ---- weather, fire, particles
  const rain = () => { const q = new T.Mesh(new T.PlaneGeometry(2, 2), mat(VS2, 'uniform float t,o;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){float s=1.+float(i)*.75;vec2 p=u*vec2(46.,3.2)*s;p.x+=p.y*.35;p.y+=t*(5.5+float(i));vec2 d=floor(p);float r=h(d+float(i)*17.);vec2 f=fract(p);c+=vec3(.55,.68,.85)*step(.72,r)*smoothstep(.09,.0,abs(f.x-.5))*smoothstep(0.,.5,f.y)*smoothstep(1.,.6,f.y)*.42/s;}gl_FragColor=vec4(c*o,1.);}', { t: 0, o: 1 }, { blending: T.AdditiveBlending, depthTest: false })); q.frustumCulled = false; q.renderOrder = 30; return q; };
  const flame = () => { const q = new T.Mesh(new T.PlaneGeometry(1, 1.7), mat('varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', 'uniform float t,o;void main(){vec2 p=(u-vec2(.5,.08))*vec2(2.,1.5);p.x+=(fbm(vec2(p.x*2.,p.y*2.2-t*2.4))-.47)*p.y*1.25;p.x+=(fbm(vec2(p.x*6.,p.y*5.-t*4.))-.47)*p.y*.5;float w=.34*sqrt(max(p.y+.06,0.))*(1.1-p.y);float d=1.-abs(p.x)/max(w,.001);float f=smoothstep(0.,.75,d)*smoothstep(-.06,.05,p.y)*smoothstep(1.1,.35,p.y+.35*fbm(vec2(p.x*4.,p.y*3.-t*3.)));gl_FragColor=vec4(mix(vec3(1.,.16,.015),vec3(1.,.72,.3),f*f)*f*1.5*o,1.);}', { t: 0, o: 1 }, { blending: T.AdditiveBlending })); q.renderOrder = 5; return q; };
  const burst = (n, seed, size = 9) => { const p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = rnd(i + seed) * 6.283, z = rnd(i + seed + 500) * 2 - 1, r = Math.sqrt(1 - z * z), v = .55 + .45 * rnd(i + seed + 900); p.set([Math.cos(a) * r * v, z * v, Math.sin(a) * r * v], i * 3); } const ge = new T.BufferGeometry(); ge.setAttribute('position', new T.BufferAttribute(p, 3)); const q = new T.Points(ge, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { q: { value: 0 }, sp: { value: 1 }, gr: { value: 1 }, li: { value: 1 }, c: { value: new T.Color() }, s: { value: size * W / 960 } }, vertexShader: 'uniform float q,sp,gr,li,s;varying float k;void main(){float e=(1.-exp(-q*2.2))/2.2;vec3 p=position*sp*e;p.y-=gr*q*q*.5;vec4 m=modelViewMatrix*vec4(p,1.);float r=fract(position.x*91.7);k=clamp(1.-q/li*(.7+r*.6),0.,1.)*step(0.,q);k*=mix(1.,step(.35,fract(q*9.+r*7.)),smoothstep(.45,.9,q/li));gl_Position=projectionMatrix*m;gl_PointSize=clamp(s*k*6./-m.z,0.,16.);}', fragmentShader: 'uniform vec3 c;varying float k;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4((c+vec3(1.)*pow(k,6.))*smoothstep(.5,.0,d)*k*1.8,1.);}' })); q.frustumCulled = false; q.renderOrder = 25; return q; };
  const leaves = n => { const ge = new T.PlaneGeometry(.09, .05), m = mat('varying vec2 u;attribute float k;varying float q;void main(){u=uv;q=k;gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.);}', 'uniform vec3 c;varying float q;void main(){vec2 p=(u-.5)*2.;if(length(p*vec2(1.,1.+abs(p.x)*.9))>.85)discard;gl_FragColor=vec4(c*(.4+q),1.);}', { c: new T.Color(.1, .1, .09) }, { side: T.DoubleSide, depthWrite: true }), i = new T.InstancedMesh(ge, m, n); ge.setAttribute('k', new T.InstancedBufferAttribute(new Float32Array(n).map((_, j) => rnd(j)), 1)); i.frustumCulled = false; const M = new T.Matrix4(), E = new T.Euler(), Q = new T.Quaternion(), S = new T.Vector3(1, 1, 1), V = new T.Vector3(); i.tick = t => { for (let j = 0; j < n; j++) { const sp = .5 + rnd(j + 40) * .5, y = 2.4 - ((t * sp + rnd(j) * 5) % 5); V.set((rnd(j + 80) - .5) * 7 + Math.sin(t * 1.3 + j) * .4 - t * .25, y, -1.3 - rnd(j + 120) * 6); E.set(t * 2.2 + j, t * 1.7 * sp + j, j); M.compose(V, Q.setFromEuler(E), S); i.setMatrixAt(j, M); } i.instanceMatrix.needsUpdate = true; }; i.renderOrder = 22; return i; };

  const MOVE = { // [x, y, z, yaw, pitch, roll] offsets over k = 0..1
    push: k => [0, 0, -.42 * k, 0, 0, 0], pull: k => [0, 0, -.4 + .4 * k, 0, 0, 0], left: k => [.16 - .32 * k, 0, -.14, .03 - .06 * k, 0, 0], right: k => [-.16 + .32 * k, 0, -.14, -.03 + .06 * k, 0, 0],
    rise: k => [0, -.14 + .26 * k, -.12, 0, .025 - .05 * k, 0], tilt: k => [0, 0, -.1 - .14 * k, 0, 0, .05 - .1 * k], hold: () => [0, 0, -.12, 0, 0, 0], hand: k => [0, 0, -.16 - .1 * k, 0, 0, .012] };

  async function shot(s, t, extra) {
    if (s.run && !FIG) await figure(); const day = !!s.day, S = await location(s.set, s.cam || 0, day), X = SET[s.set], D = 2.4, p = s.person, id = 'shot' + s.start;
    if (!cache.has(id)) {
      const sc = new T.Scene(), c = new T.PerspectiveCamera(2 * Math.atan(S.hx / OV * .84 * 9 / 16) * 180 / Math.PI, 16 / 9, .05, 400), o = { sc, c, runs: [], fires: [] };
      o.plate = new T.Mesh(S.geo, mat('varying vec2 u;varying float z;void main(){u=uv;z=-position.z;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', `
uniform sampler2D A,B;uniform vec3 fogc,tint;uniform float ka,kb,foc,ap,t,wf,fog;varying float z;
vec3 sm(vec2 q,float l){vec3 a=textureLod(A,q,l).rgb,b=textureLod(B,q,l).rgb;return a*a*4.*ka+b*b*4.*kb;}
void main(){float co=min(.02,abs(1./z-1./foc)*ap);vec3 c;if(co<.0012)c=texture2D(A,u).rgb,c=c*c*4.*ka+pow(texture2D(B,u).rgb,vec3(2.))*4.*kb;else{float l=max(0.,log2(co*1600.*.34));c=sm(u,l);float n=1.;for(int i=1;i<24;i++){float f=float(i),r=sqrt(f/24.)*co;vec3 e=sm(u+vec2(cos(f*2.4),sin(f*2.4)*2.35)*r,l);float w=1.+dot(e,vec3(.6));c+=e*w;n+=w;}c/=n;}
vec2 q=u*vec2(7.,3.),fl=vec2(fbm(q*.8+3.),fbm(q*.8+9.))-.47;float a=fract(t*.13),b=fract(t*.13+.5);float f=mix(fbm(q-fl*a*3.-t*.05),fbm(q-fl*b*3.-t*.05+5.),abs(a-.5)*2.);
c+=fogc*smoothstep(.35,.85,f)*smoothstep(2.5,14.,z)*smoothstep(.95,.15,u.y)*fog*(.4+ka*.6);c*=tint;c=tone(c);
if(wf>0.){float d=z-wf;if(d>0.)discard;vec2 gq=fract(u*vec2(150.,64.));float ln=max(step(.93,gq.x),step(.93,gq.y));float e=exp(d*.9);c=mix(c,vec3(.12,.5,.62)*ln+c*.25,e)+vec3(.35,.9,1.)*exp(d*7.);}
gl_FragColor=vec4(c,1.);}`, { A: S.A, B: S.B, fogc: new T.Vector3(...X.fog), tint: new T.Vector3(1, 1, 1), ka: 1, kb: 1, foc: 8, ap: .03, t: 0, wf: 0, fog: 1 }, { transparent: false, depthWrite: true })); o.plate.frustumCulled = false; sc.add(o.plate);
      if (s.scan) { const pt = new T.Points(S.geo, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { A: { value: S.A }, t: { value: 0 }, wf: { value: 0 }, s: { value: W / 960 } }, vertexShader: 'uniform sampler2D A;uniform float t,wf,s;varying vec3 c;float r(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}void main(){vec3 a=texture2D(A,uv).rgb;float z=-position.z,q=r(uv);vec3 p=position;float loose=smoothstep(0.,1.4,z-wf-q*1.5);p+=vec3(sin(t*2.+q*40.),cos(t*1.7+q*70.),sin(t+q*9.))*.05*loose*(1.+z*.1);float lm=dot(a,vec3(.3,.59,.11));c=mix(vec3(.1,.45,.6),vec3(.5,1.,1.1),lm)*pow(lm*1.9,2.4)*step(wf,z)*smoothstep(0.,.25+q*.9,t)*step(.35,q)*.8;vec4 m=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;gl_PointSize=s*(1.1+q*1.2);}', fragmentShader: 'varying vec3 c;void main(){gl_FragColor=vec4(c,1.);}' })); pt.frustumCulled = false; o.pts = pt; sc.add(pt); }
      o.w = new T.Group(); o.w.matrixAutoUpdate = false; o.w.matrix.copy(S.V); sc.add(o.w);
      for (const f of S.info.fires || []) { const q = flame(); q.position.set(f[0], f[1], f[2]).applyMatrix4(S.V); q.position.y += f[3] * .45; q.scale.setScalar(f[3] * 1.25); q.seed = rnd(f[0] * 7 + f[1]) * 20; o.fires.push(q); sc.add(q); }
      for (const r of s.run || []) { const f = rig(r.rim || '#8fb4e6'), hold = new T.Group(); hold.rotation.x = Math.PI / 2; hold.add(f); f.J.glow.visible = !!r.stone; f.M.uniforms.st.value = r.stone ? 1 : 0; const sh = new T.Mesh(new T.PlaneGeometry(1.5, 1.1), new T.MeshBasicMaterial({ map: P.glowTex, color: 0, transparent: true, opacity: .75, depthWrite: false, blending: T.CustomBlending, blendSrc: T.ZeroFactor, blendDst: T.OneMinusSrcAlphaFactor })); sh.renderOrder = 2; o.w.add(sh); o.w.add(hold); let mir; if (X.wet) { mir = rig(r.rim || '#8fb4e6'); mir.J.glow.visible = !!r.stone; mir.M.uniforms.o.value = .3; mir.M.depthTest = false; mir.M.depthWrite = false; const h2 = new T.Group(); h2.rotation.x = Math.PI / 2; h2.scale.z = 1; h2.add(mir); o.w.add(h2); mir.traverse(q => q.renderOrder = 1); } f.traverse(q => q.renderOrder = 10); o.runs.push({ r, f, hold, mir, sh }); }
      if (p) { const sx = s.x ?? .3; o.p = person(p, S, D, s.face || .36, sx, s.y ?? .16); sc.add(o.p); if (s.stone) { const g1 = new T.Sprite(new T.SpriteMaterial({ map: P.glowTex, color: new T.Color(1, .42, .1), blending: T.AdditiveBlending, depthWrite: false, depthTest: false, transparent: true })); g1.renderOrder = 24; o.glow = g1; sc.add(g1); } }
      if (s.rain) sc.add(o.rain = rain()); if (s.leaves) sc.add(o.leaf = leaves(46));
      o.sparks = (s.sparks || []).map((q, i) => { const b = burst(260, i * 77 + 5, 7); b.position.set(...q.at).applyMatrix4(S.V); b.material.uniforms.c.value.set(1, .5, .14); b.material.uniforms.sp.value = q.speed || 6; b.material.uniforms.gr.value = 7; b.material.uniforms.li.value = q.life || .9; sc.add(b); return [b, q]; });
      o.dust = dust(170, 7, 4, 7, new T.Color(...(s.embers ? [1, .42, .1] : m3(X.fog, 3.4))), s.embers ? 22 : 13); o.dust.position.z = -4.6; o.dust.renderOrder = 23; sc.add(o.dust); cache.set(id, o);
    }
    const o = cache.get(id), k = t / s.dur, e = ss(-.15, 1.1, k), M = MOVE[s.move || 'push'](e), hh = s.move === 'hand' || s.run ? 1 : .45, sk = (s.shake || 0) * Math.exp(-Math.max(0, t - (s.hit ?? 0)) * 2.4) * (t >= (s.hit ?? 0) ? 1 : 0);
    const wh = s.enter === 'whip' ? Math.exp(-t * 7) : 0, wo = s.exit === 'whip' ? Math.exp(-(s.dur - t) * 9) : 0;
    o.c.position.set(M[0] + wob(t, 1) * .012 * hh, M[1] + wob(t, 4) * .009 * hh, M[2]); o.c.rotation.set(M[4] + wob(t, 7) * .0035 * hh + Math.sin(t * 61) * .012 * sk, M[3] + wob(t, 11) * .004 * hh + Math.sin(t * 53) * .012 * sk + (wh - wo) * .16, M[5] + wob(t, 3) * .003 * hh);
    // lightning: a double strike shared by the set and the face
    const st = s.strikes || (s.light === 'lightning' ? [.9, 2.9] : []), z = Math.max(0, ...st.map(q => { const d = t - q; return d < 0 ? 0 : Math.exp(-d * 9) + (d > .16 ? .75 * Math.exp(-(d - .16) * 5) : 0); }));
    const ti = s.at ?? .9, LT = LIGHT[s.light || 'practicals'](t, z, t - ti + .25), ka = day ? 1.0 * (s.bright || 1) : X.a * (LT.a ?? 1) * (s.bright || 1), kb = day ? 0 : X.b * (LT.b ?? 1) + (s.set === 'roof' ? z * .8 : 0);
    const U = o.plate.material.uniforms; U.ka.value = ka; U.kb.value = kb; U.t.value = t; U.tint.value.set(...(LT.tint || [1, 1, 1]).map(v => v * (s.set === 'roof' && !LT.tint ? 1 : 1))); U.fog.value = s.fog ?? (day ? .3 : 1);
    const near = p ? ss(ti - .55, ti, t) : 0, foc = p && s.enter === 'rack' ? mix(9, D, near) : p ? D : s.focus || 9; U.foc.value = 1 / mix(1 / (p && s.enter === 'rack' ? 9 : foc), 1 / foc, 1); U.ap.value = p ? .028 : .012;
    if (s.scan) { const w = 1.6 + ss(.18, .8, k) * 34 * ss(.18, .95, k); U.wf.value = w > 33 ? 0 : w; o.pts.visible = w <= 33; o.pts.material.uniforms.wf.value = w; o.pts.material.uniforms.t.value = t; }
    o.fires.forEach(q => { q.visible = !day; q.material.uniforms.t.value = t + q.seed; q.material.uniforms.o.value = Math.min(1.1, .35 + .75 * (LT.b ?? 1)) * (U.wf.value ? 0 : 1); });
    for (const { r, f, hold, mir, sh } of o.runs) { const q = clamp((t - (r.t || 0)) / (r.dur || s.dur)), a = r.from, b = r.to, P3 = a.map((v, i) => mix(v, b[i], q)), J = r.jump && q > r.jump[0] && q < r.jump[1], jq = J ? (q - r.jump[0]) / (r.jump[1] - r.jump[0]) : 0, up = J ? Math.sin(jq * Math.PI) * (r.jump[2] || 1) : 0, yaw = r.yaw ?? Math.atan2(b[0] - a[0], -(b[1] - a[1])), dist = Math.hypot(b[0] - a[0], b[1] - a[1]) * q; f.pose(J ? 'jump' : r.kind || 'run', dist * (r.kind === 'walk' ? 4.2 : 2.5)); hold.position.set(P3[0], P3[1], P3[2] + up); f.rotation.y = yaw; f.M.uniforms.k.value = .55 + z * 2.5; f.J.glow.scale.setScalar(.7 + .1 * Math.sin(t * 9)); sh.position.set(P3[0], P3[1], P3[2] + .03); if (mir) { mir.pose(J ? 'jump' : r.kind || 'run', dist * (r.kind === 'walk' ? 4.2 : 2.5)); mir.rotation.y = yaw; mir.parent.position.set(P3[0], P3[1], P3[2] - up); mir.parent.scale.y = -1; } }
    let caption = 0, glowPos;
    if (p) {
      const q = o.p, m = q.material.uniforms, en = s.enter || 'rack', a = out((t - .1) / (ti + .1)); q.position.copy(q.home); const side = Math.sign(q.home.x) || 1;
      if (en === 'left') q.position.x += -(1 - a) * 2.1; if (en === 'right') q.position.x += (1 - a) * 2.1; if (en === 'rise') q.position.y -= (1 - a) * 1.3; if (en === 'walk') { const b = ss(0, ti + .5, t); q.position.z -= (1 - b) * 1.5; q.position.y += Math.abs(Math.sin(t * 5.2)) * .022 * (1 - b); q.position.x += Math.sin(t * 5.2) * .014 * (1 - b); }
      q.position.x += wob(t * .8, 21) * .006; q.position.y += Math.sin(t * 1.5) * .004; q.rotation.z = wob(t * .5, 9) * .004;
      m.coc.value = en === 'rack' ? (1 - near) * .035 : en === 'walk' ? (1 - ss(.2, ti + .2, t)) * .03 : 0; m.t.value = t; m.ka.value = ka; m.kb.value = kb; m.gob.value = LT.gobo || 0; m.sat.value = LT.sat ?? 1; m.amb.value.set(...LT.amb); m.tint.value.set(1, 1, 1); m.rim.value.set(...LT.rim[0]); m.rk.value = LT.rim[1]; m.rd.value.set(LT.rim[2] * side || 0, LT.rim[3]); m.scan.value = s.facescan ? clamp((t - .15) / 1.5) : 0; if (m.scan.value >= 1) m.scan.value = 0;
      const mir = s.flip ? -1 : 1, sto = s.stone ? (.75 + .15 * Math.sin(t * 7) + .1 * Math.sin(t * 17)) * ss(ti - .4, ti + .3, t) : 0; for (let i = 0; i < 4; i++) { const L = i < 3 ? LT.L[i] : [[.1, -.9, .55], [1.25 * sto, .5 * sto, .13 * sto], .2, .4]; if (!L) { m.Lc.value[i].set(0, 0, 0); continue; } m.Ld.value[i].set(L[0][0] * mir, L[0][1], L[0][2]); m.Lc.value[i].set(...L[1]); m.Lp.value[i].set(L[2], L[3], 0, 0); }
      if (o.glow) { o.glow.position.set(q.position.x - side * .12, -S.hx / OV * 9 / 16 * VIS * 1.02 * D, q.position.z + .1); o.glow.scale.setScalar(1.5 * (.4 + sto)); o.glow.material.opacity = sto * .8; }
      if (s.credit !== false) { // name and role, on the image, while the story keeps moving
        const x0 = side > 0 ? 170 : 1750, al = side > 0 ? 'left' : 'right', c = t - (s.credit || ti + .15), i = out(c / .45), ou = 1 - ss(s.dur - .3, s.dur - .05, t), y = 800, dx = (1 - i) * -36 * side - c * 3 * side;
        { const v = clamp(c / .2) * ou, q = g.createRadialGradient(0, 0, 0, 0, 0, 1); for (const [k, z] of [[0, .85], [.5, .62], [1, 0]]) q.addColorStop(k, `rgba(4,6,14,${z * v})`); g.save(); g.translate(x0 + dx + side * 230, y + 5); g.scale(520, 200); g.fillStyle = q; g.fillRect(-1, -1, 2, 2); g.restore(); } // soft shade, so flames never eat the words
        g.save(); g.globalAlpha = clamp(c / .2) * ou; g.fillStyle = P.accent; g.fillRect(side > 0 ? x0 + dx : x0 + dx - 92 * i, y - 96, 92 * i, 5); g.restore();
        text(p.name, x0 + dx, y, 88, { font: 'Anton', al, a: clamp(c / .18) * ou, sp: 2, max: 860 }); g.save(); g.shadowColor = 'rgba(0,0,0,.9)'; g.shadowBlur = 18; text(p.role, x0 + dx, y + 62, 50, { col: '#ffe3ae', al, a: clamp((c - .22) / .25) * ou, sp: 1, max: 860 }); g.restore();
      }
    }
    if (o.rain) o.rain.material.uniforms.t.value = t, o.rain.material.uniforms.o.value = .35 + z * .8; if (o.leaf) o.leaf.tick(t + 3); o.sparks.forEach(([b, q]) => b.material.uniforms.q.value = t - (q.t || 0)); o.dust.material.uniforms.t.value = t * (s.embers ? 3 : 1);
    P.post.uniforms.wb.value = (wh + wo) * .09; if (s.ray) { const v = new T.Vector3(...s.ray).applyMatrix4(S.V); o.c.updateMatrixWorld(); v.project(o.c); P.post.uniforms.gr.value.set(v.x * .5 + .5, v.y * .5 + .5, s.rayk || .5); }
    const fl = s.light === 'flash' ? Math.max(0, .6 * Math.exp(-Math.abs(t - ti + .25) * 14)) : 0; return [o, (s.fadein ? ss(0, s.fadein, t) : 1) * (s.fadeout ? 1 - ss(s.dur - s.fadeout, s.dur, t) : 1), fl + z * .05 + (s.hot ? .5 * Math.exp(-t * 7) : 0)];
  }

  // ---- ray-traced animation (rigid bodies, chase, train), forwards or in reverse
  const ASP = (9 / 16 / (436 / 1024)).toFixed(5), blank = new T.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); blank.needsUpdate = true;
  const SQ = (() => { const sc = new T.Scene(), c = new T.PerspectiveCamera(30, 16 / 9, .1, 10), m = mat(VS2, `uniform sampler2D a,p0,p1,m0,m1;uniform float z,k,t;uniform vec2 o;uniform mat3 h0,h1;uniform vec4 s0,s1;
// a display inside the shot: the picture is laid onto the tracked surface, behind whatever passes in front of it. s = brightness, LED rows, style, focus
vec3 disp(vec3 c,vec2 q,mat3 H,sampler2D p,sampler2D m,vec4 s){vec3 w=H*vec3(q,1.);if(w.z<=0.||s.x<=0.)return c;vec2 v=w.xy/w.z;if(v.x<0.||v.y<0.||v.x>1.||v.y>1.)return c;float e=smoothstep(0.,.006,min(min(v.x,1.-v.x),min(v.y,1.-v.y)));float a=smoothstep(.25,.75,texture2D(m,v).r)*e;vec3 g=vec3(0.);for(int i=0;i<5;i++){vec2 d=vec2(float(i-2))*s.w*.004;g+=texture2D(p,v+d).rgb;}g/=5.;
if(s.z>1.5){vec2 n=vec2(130.,130.*s.y),f=fract(v*n)-.5;vec3 q=texture2D(p,(floor(v*n)+.5)/n).rgb;return mix(c,c*.25+(q*q*1.55+q*.1)*smoothstep(.62,.2,length(f))*s.x,a);}
if(s.z>.5){return mix(c,g*(.16+dot(c,vec3(.33))*3.2)*s.x+c*.25,a);}
float r=.86+.14*step(.35,fract(v.y*s.y));return mix(c,c*.5+g*r*s.x,a);}
void main(){vec2 q=(u-.5)*vec2(1.,${ASP})/z+.5+o;vec3 c=texture2D(a,q).rgb;vec2 y=vec2(q.x,1.-q.y);c=disp(c,y,h0,p0,m0,s0);c=disp(c,y,h1,p1,m1,s1);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.28);c=pow(max(c,0.),vec3(1.1));gl_FragColor=vec4(c*k,1.);}`, { a: null, z: 1, k: 1, t: 0, o: new T.Vector2(), h0: new T.Matrix3(), h1: new T.Matrix3(), p0: blank, p1: blank, m0: blank, m1: blank, s0: new T.Vector4(), s1: new T.Vector4() }, { transparent: false, depthTest: false }), q = new T.Mesh(new T.PlaneGeometry(2, 2), m); q.frustumCulled = false; sc.add(q); return { sc, c, m }; })();
  // Four tracked corners (TL, BL, BR, TR; y down) -> the matrix that takes a point of the picture to a point of the display (v up)
  function homography(p) {
    const [x0, y0] = p[1], [x1, y1] = p[2], [x2, y2] = p[3], [x3, y3] = p[0], dx1 = x1 - x2, dx2 = x3 - x2, dx3 = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, dy3 = y0 - y1 + y2 - y3, d = dx1 * dy2 - dx2 * dy1, g_ = (dx3 * dy2 - dx2 * dy3) / d, h_ = (dx1 * dy3 - dx3 * dy1) / d;
    const M = new T.Matrix3().set(x1 - x0 + g_ * x1, x3 - x0 + h_ * x3, x0, y1 - y0 + g_ * y1, y3 - y0 + h_ * y3, y0, g_, h_, 1); M.invert(); return M;
  }
  const tracks = {}, masks = new Map(); let cur;
  const mask = async u => { if (!masks.has(u)) { if (masks.size > 24) { const [k, v] = masks.entries().next().value; v.dispose(); masks.delete(k); } masks.set(u, await img(u).catch(() => blank)); } return masks.get(u); };
  async function seq(s, t) {
    const n = s.to - s.from, sm = s.smooth || 1, q = clamp(t * 24 * (s.speed || 1) / n), fx = s.reverse ? s.to - q * n : s.from + q * n, f = Math.round(fx), url = sm > 1 ? `/build/seq/${s.name}/x${sm}/${String(Math.round((fx - 1) * sm) + 1).padStart(4, '0')}.jpg` : `/build/seq/${s.name}/${String(f).padStart(4, '0')}.jpg`;
    if (cur?.url !== url) { cur?.t.dispose(); cur = { url, t: await img(url) }; } const sk = (s.shake || 0) * (t >= (s.hit || 0) ? Math.exp(-(t - (s.hit || 0)) * 2.2) : 0), U = SQ.m.uniforms; U.a.value = cur.t; U.z.value = 1.03 + (s.zoom ?? .06) * t / s.dur; U.o.value.set((Math.sin(t * 71) * .012 + Math.sin(t * 43) * .008) * sk, Math.sin(t * 59) * .014 * sk); U.k.value = s.gain || 1; U.t.value = t;
    U.s0.value.x = U.s1.value.x = 0; const p = s.person, z = U.z.value;
    if (p || s.faces) {
      const T_ = tracks[s.name] ??= await (await fetch(`/build/seq/${s.name}/track.json`)).json(), at = (A, x) => { const i = clamp(Math.floor(x) - 1, 0, A.length - 1), j = Math.min(i + 1, A.length - 1), k = x - Math.floor(x); return [A[i], A[j], k]; };
      for (const [i, [who, asp, style = 0, on = .15]] of (s.faces || []).entries()) { // the photograph, switched on where the scene has a display
        const S_ = T_.screens[s.slot ?? i]; if (!S_ || !S_.length) continue; const [A, B, k] = at(S_, fx); if (!A[4] || A.slice(0, 4).some(c => c[2] < .1) || B.slice(0, 4).some(c => c[2] < .1)) continue;
        const P4 = A.slice(0, 4).map((c, j) => [c[0] + (B[j][0] - c[0]) * k, c[1] + (B[j][1] - c[1]) * k]), e = t - on, pw = e < 0 ? 0 : style === 1 ? 1 : e < .3 ? (rnd(Math.floor(e * 24) + i * 7) > .5 ? 1.2 : .12) : 1;
        const who_ = who[0] === 'o' ? plan.owners[+who.slice(1) - 1] : plan.players[+who.slice(1) - 1]; U['h' + i].value.copy(homography(P4)); U['p' + i].value = board2(who_, asp, who[0] !== 'o'); U['s' + i].value.set((style === 1 ? 1 : .92) * pw * (s.lum || 1), style === 2 ? 1 / asp : 150, style, 0);
        U['m' + i].value = s.nomask ? blank : await mask(`/build/seq/${s.name}/m${s.slot ?? i}_${String(f).padStart(4, '0')}.png`);
      }
      if (p) { // the name rides with the action, then lets it go
        g.font = '96px Anton'; const wn = g.measureText(p.name).width; g.font = '52px Barlow'; const wd = clamp(Math.max(wn, g.measureText(p.role).width) * 1.06, 420, 900), W_ = T_.who, g_ = s.tag || {}, t0 = g_.at ?? s.dur * .24, len = g_.len ?? Math.min(2.5, s.dur * .52), c = t - t0;
        if (c > 0 && c < len) { let sx = 0, sy = 0, sw = 0; for (let j = -7; j <= 7; j++) { const w = 1 - Math.abs(j) / 8, v = W_[clamp(Math.round(fx + j) - 1, 0, W_.length - 1)]; sx += v[0] * w; sy += v[1] * w; sw += w; } sx = (sx / sw - .5) * z + .5; sy = (sy / sw - .5) * z / ASP + .5;
          const m = W_[clamp(Math.round(s.from + (t0 + len / 2) * 24 * (s.speed || 1)) - 1, 0, W_.length - 1)], side = g_.side || (m[0] > .5 ? -1 : 1), al = side > 0 ? 'left' : 'right', i = out(c / .3), o = clamp((len - c) / .22), slide = (1 - i) * -130 * side + (1 - o) * 190 * side, x = clamp(sx * 1920 + side * (g_.dx ?? 330), side > 0 ? 130 : 130 + wd, side > 0 ? 1790 - wd : 1790) + slide, y = clamp(sy * 1080 + (g_.dy ?? 90), 330, 800), A = clamp(c / .12) * o;
          g.save(); { const cx = x + side * 240, q = g.createRadialGradient(0, 0, 0, 0, 0, 1); q.addColorStop(0, `rgba(4,6,14,${.62 * A})`); q.addColorStop(.55, `rgba(4,6,14,${.36 * A})`); q.addColorStop(1, 'rgba(4,6,14,0)'); g.save(); g.translate(cx, y - 4); g.scale(470, 175); g.fillStyle = q; g.fillRect(-1, -1, 2, 2); g.restore(); } g.shadowColor = 'rgba(0,0,0,.85)'; g.shadowBlur = 18; for (let b = 3; b >= 0; b--) { const v = Math.max(1 - i, 1 - o); if (b && v < .02) continue; const a = A * (b ? .22 * v : 1), X = x - b * side * 26 * v; text(p.name, X, y, 96, { font: 'Anton', al, a, sp: 1, max: 900 }); text(p.role, X, y + 66, 52, { col: '#ffe3ae', al, a, sp: 1, max: 900 }); } g.fillStyle = P.accent; g.globalAlpha = A; g.fillRect(side > 0 ? x : x - 120 * i, y - 104, 120 * i, 6); g.restore(); }
      }
    }
    if (s.label) { const c = t - (s.label_at ?? .8), a = ss(0, .35, c) * (1 - ss(2.4, 2.8, c)); if (a > 0) { text(s.label, 960, 700, 128, { font: 'Anton', al: 'center', a, max: 1500 }); if (s.sublabel) text(s.sublabel, 960, 768, 42, { col: P.accent, al: 'center', a, sp: 6 }); } }
    if (s.rayk) P.post.uniforms.gr.value.set(.5, .52, s.rayk); if (s.whip) P.post.uniforms.wb.value = Math.exp(-t * 8) * .08; const eo = s.exit === 'whip' ? ss(s.dur - .2, s.dur, t) : 0; if (eo) P.post.uniforms.wb.value = eo * .09;
    return [SQ, (s.fadein ? ss(0, s.fadein, t) : 1) * (s.fadeout ? 1 - ss(s.dur - s.fadeout, s.dur, t) : 1), s.hit && t >= s.hit ? (s.flash ?? .55) * Math.exp(-(t - s.hit) * 6) : 0];
  }
  // ---- the city across the river: districts switch off or on, screens carry a voice or eighteen faces, fireworks burst twice, once in the water
  async function city(s, t, poster) {
    const fin = s.mode === 'on', id = 'city' + s.mode, S = await location('city', fin ? 1 : 0, false);
    if (!cache.has(id)) {
      const sc = new T.Scene(), c = new T.PerspectiveCamera(2 * Math.atan(S.hx / OV * .84 * 9 / 16) * 180 / Math.PI, 16 / 9, .5, 900), o = { sc, c };
      o.plate = new T.Mesh(S.geo, mat('varying vec2 u;varying float z;void main(){u=uv;z=-position.z;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', `uniform sampler2D A,B;uniform float t,w,ka,kb,fin,wl;uniform vec3 fl;varying float z;
void main(){float wat=smoothstep(wl,wl-.012,u.y);vec2 q=u;q.x+=wat*(n(vec2(u.x*30.,u.y*340.+t*2.6))-.5)*.0035;q.y+=wat*(n(vec2(u.x*22.+9.,u.y*260.-t*2.2))-.5)*.004;
float b=floor(q.x*34.+floor(h(vec2(floor(q.x*9.),3.))*3.)*.33),d=(fin>.5?abs(q.x-.5)*1.5:(.5-abs(q.x-.5))*1.5)+h(vec2(b,7.))*.35;float P=smoothstep(d-.01,d+.01,w),e=P*(1.-smoothstep(d+.05,d+.09,w));P=mix(P,step(.5,h(vec2(floor(t*21.),b))),e);if(fin<.5)P=1.-P;
vec3 a=texture2D(A,q).rgb,g=texture2D(B,q).rgb;a*=a*4.;g*=g*4.;float tw=.88+.12*sin(t*3.+h(floor(q*vec2(420.,180.)))*40.);vec3 c=a*vec3(.62,.78,1.15)*(ka+dot(fl,vec3(.33))*.4)+a*fl*1.4+g*kb*P*tw+textureLod(B,q,6.).rgb*P*kb*.05;
c+=vec3(.09,.1,.13)*fbm(q*vec2(5.,2.)+t*.03)*smoothstep(wl,wl+.2,u.y)*.4;gl_FragColor=vec4(tone(c),1.);}`, { A: S.A, B: S.B, t: 0, w: 0, ka: .5, kb: 1, fin: fin ? 1 : 0, wl: (() => { const v = new T.Vector3(0, 64, 0).applyMatrix4(S.V); return (v.y / -v.z / S.hy + 1) / 2; })(), fl: new T.Vector3() }, { transparent: false, depthWrite: true })); o.plate.frustumCulled = false; sc.add(o.plate);
      const w = new T.Group(); w.matrixAutoUpdate = false; w.matrix.copy(S.V); sc.add(w); o.scr = [];
      const all = fin ? [...plan.players, ...plan.owners] : Array(6).fill(null), put = (m, x, y, z, a, b, flip) => { const q = new T.Mesh(new T.PlaneGeometry(a, b), m); q.position.set(x, y, flip ? .4 - z : z); q.rotation.x = Math.PI / 2; if (flip) q.scale.y = -1; q.renderOrder = flip ? 3 : 4; w.add(q); };
      const FS = fin ? 'uniform sampler2D a;uniform float i,t,r;void main(){vec2 q=u;q.x+=r*(n(vec2(u.x*5.,u.y*46.+t*3.))-.5)*.09;vec3 c=texture2D(a,q).rgb;c*=c;float g=.88+.12*step(.3,fract(u.y*170.));vec2 b=min(u,1.-u);c=c*g*1.5+vec3(.9,.95,1.)*smoothstep(.014,.004,min(b.x,b.y))*.5;gl_FragColor=vec4(c*i*mix(1.,.75*(.4+.6*n(vec2(u.x*7.,u.y*60.+t*3.))),r),1.);}'
        : 'uniform float i,t,r,k;void main(){vec2 q=u;q.x+=r*(n(vec2(u.x*5.,u.y*90.+t*3.))-.5)*.08;float x=q.x+k,y=(q.y-.55)*7.,am=.12+.88*abs(sin(t*7.3)*sin(t*3.1+1.)),v=0.;float bar=floor(x*22.),hh=(.15+.85*h(vec2(bar,floor(t*14.))))*am*(1.-pow(abs(x/6.-.5)*2.,2.));v=step(abs(y),hh*1.7)*step(.25,fract(x*22.));vec3 c=vec3(1.,.05,.03)*(v*1.7+.10+.10*step(.5,fract(q.y*150.)))*(.9+.1*h(vec2(floor(t*24.),1.)));vec2 b=min(u,1.-u);c*=smoothstep(.0,.03,b.x);gl_FragColor=vec4(c*i*mix(1.,1.1*(.4+.6*n(vec2(u.x*7.,u.y*120.+t*3.))),r),1.);}';
      for (let i = 0; i < all.length; i++) { const x0 = i % 6, x = (x0 - 2.5) * 7.4, y = 67.7 + Math.abs(x0 - 2.5) * 1.1, row = Math.floor(i / 6); for (const r of [1, 0]) { const m = mat('varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', FS, { a: fin ? poster(all[i], i >= plan.players.length) : null, i: 0, t: 0, r, k: x0 }, { blending: r ? T.AdditiveBlending : T.NormalBlending, depthTest: false, transparent: true }); o.scr.push([m, i]); fin ? put(m, x, y, 5.9 + row * 8.6, 5.5, 8.25, r) : put(m, x, y, 13.4, 6.3, 23.5, r); } }
      if (fin) o.fw = Array.from({ length: 30 }, (_, i) => { const g0 = new T.Group(), C = [[1, .55, .15], [1, .12, .18], [.35, .65, 1], [1, .85, .5], [.3, 1, .6]][i % 5], x = (i % 2 ? 1 : -1) * (17 + rnd(i + 9) * 24), z = 13 + rnd(i + 21) * 11, y = 59 + rnd(i + 31) * 8, mk = (n, k) => { const b = burst(n, i * 131, 30 * k), v = b.material.uniforms; v.c.value.set(...C); v.sp.value = 13 + rnd(i + 3) * 10; v.gr.value = 2.6; v.li.value = 2.4; b.rotation.x = Math.PI / 2; return b; }, up = mk(520, 1), dn = mk(300, .8), D = new T.Group(); up.position.set(x, y, z); D.scale.z = -1; dn.position.set(x, y, z); dn.material.depthTest = up.material.depthTest = false; D.add(dn); g0.add(up, D); w.add(g0); return { t: 3.6 + i * .42 + rnd(i) * .3, C, g0, b: [up, dn] }; });
      o.dust = dust(150, 60, 30, 40, fin ? ACC : new T.Color(.3, .4, .6), fin ? 170 : 90); o.dust.position.z = -45; sc.add(o.dust); cache.set(id, o);
    }
    const o = cache.get(id), k = t / s.dur, e = ss(0, 1, k), U = o.plate.material.uniforms, F = U.fl.value.set(0, 0, 0); let fl = 0;
    U.t.value = t; o.dust.material.uniforms.t.value = t; o.c.position.set(fin ? mix(-3.5, 1.5, e) : mix(4, -2, e), fin ? mix(-.4, 1.4, e) : mix(2, .2, e), fin ? mix(0, -10, e) : mix(0, -11, k)); o.c.rotation.set(wob(t, 7) * .002, wob(t, 11) * .003 + (fin ? mix(.03, -.015, e) : mix(-.035, .02, e)), fin ? 0 : Math.sin(t * .4) * .012);
    if (fin) { U.w.value = ss(1, 4.2, t) * 1.25; U.ka.value = .4; U.kb.value = 1.25; for (const [m, i] of o.scr) { const q = t - 1.9 - i * .2; m.uniforms.t.value = t; m.uniforms.i.value = q < 0 ? 0 : q < .22 ? (rnd(Math.floor(q * 24) + i) > .5 ? 1.2 : .15) : 1; }
      for (const f of o.fw) { const q = t - f.t; f.g0.visible = q > 0 && q < 3; for (const b of f.b) b.material.uniforms.q.value = q; if (q > 0 && q < 3) { const a = Math.exp(-q * 2.6) * 1.1; F.x += f.C[0] * a; F.y += f.C[1] * a; F.z += f.C[2] * a; } } fl = t > 1 ? Math.exp(-(t - 1) * 5) * .22 : 0; }
    else { U.w.value = clamp((t - s.dur * .4) / (s.dur * .48)) * 1.2; U.ka.value = .36; U.kb.value = 1.2; for (const [m] of o.scr) { m.uniforms.t.value = t; const q = t - .35, off = t - s.dur * .93; m.uniforms.i.value = q < 0 ? 0 : off > 0 ? 0 : q < .3 ? (rnd(Math.floor(q * 24)) > .5 ? 1 : .1) : 1; } }
    return [o, ss(0, .6, t) * (s.fadeout ? 1 - ss(s.dur - s.fadeout, s.dur, t) : 1), fl];
  }
  return { shot, seq, burst, city };
}
