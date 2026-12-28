import * as T from 'three';
const W = +new URLSearchParams(location.search).get('w') || 960, H = W * 9 / 16;
const plan = await (await fetch('/build/plan.json')).json(), team = plan.team;
await Promise.all(['100px Anton', '600 100px Cinzel', '100px Barlow'].map(f => document.fonts.load(f)));
T.ColorManagement.enabled = false;
const PRI = new T.Color(team.colors.primary), ACC = new T.Color(team.colors.accent), COLD = new T.Color('#5f86a8');
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, out = x => 1 - (1 - clamp(x)) ** 4;
const rnd = n => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
const wob = (t, s) => Math.sin(t * 1.1 + s) * .5 + Math.sin(t * 2.3 + s * 2.1) * .3 + Math.sin(t * .53 + s * 5) * .6;

const R = new T.WebGLRenderer({ preserveDrawingBuffer: true, antialias: false }); R.setSize(W, H, false); R.outputColorSpace = T.LinearSRGBColorSpace; document.body.append(R.domElement);
const loader = new T.TextureLoader(), img = u => loader.loadAsync(u).then(t => (t.anisotropy = 8, t));
const people = [...plan.players, ...plan.owners], tex = {};
await Promise.all(people.map(async p => { tex[p.img.key] = { cut: await img(`/build/cast/${p.img.key}_cut.png`), photo: await img(`/build/cast/${p.img.key}_photo.jpg`) }; }));
const logo = team.logo ? await img('/' + team.logo) : null;

const NOISE = `float h(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.345);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}`;
const VS = 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
const shader = (fs, un, o = {}) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 u;' + NOISE + fs, uniforms: Object.fromEntries(Object.entries(un).map(([k, v]) => [k, { value: v }])), transparent: true, depthWrite: false, ...o });
const plane = (w, h, m) => new T.Mesh(new T.PlaneGeometry(w, h), m);
function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.anisotropy = 8; return t; }
function fit(g, s, font, size, max) { do { g.font = font.replace('$', size); if (g.measureText(s).width <= max) break; size -= 2; } while (size > 10); return size; }

// ---- post: bloom, split-tone grade, vignette, grain, scope bars, titles
const rt = new T.WebGLRenderTarget(W, H, { samples: 4, type: T.HalfFloatType }), b1 = new T.WebGLRenderTarget(W / 6, H / 6, { type: T.HalfFloatType }), b2 = b1.clone();
const ui = document.createElement('canvas'); ui.width = W; ui.height = H; const g = ui.getContext('2d'), uiT = new T.CanvasTexture(ui); uiT.premultiplyAlpha = true;
const quad = plane(2, 2, null), qs = new T.Scene(), qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false; qs.add(quad);
const bright = shader('uniform sampler2D a;void main(){vec3 c=texture2D(a,u).rgb;gl_FragColor=vec4(max(c-.62,0.)*1.5,1.);}', { a: rt.texture });
const blur = shader('uniform sampler2D a;uniform vec2 d;void main(){vec3 s=vec3(0);float w=0.;for(int i=-6;i<=6;i++){float k=exp(-float(i*i)/14.);s+=texture2D(a,u+d*float(i)).rgb*k;w+=k;}gl_FragColor=vec4(s/w,1.);}', { a: null, d: new T.Vector2() });
const post = shader(`uniform sampler2D a,b,x;uniform float t,fade,flash;
void main(){vec2 q=u-.5;float ca=dot(q,q)*.004;vec3 c=vec3(texture2D(a,u+q*ca).r,texture2D(a,u).g,texture2D(a,u-q*ca).b)+texture2D(b,u).rgb*.75;
c=mix(c,c*c*(3.-2.*clamp(c,0.,1.)),.3);float l=dot(c,vec3(.3,.59,.11));c+=mix(vec3(-.004,.006,.014),vec3(.014,.004,-.01),smoothstep(0.,.7,l));
c*=1.-dot(q,q)*1.05;c+=flash;c+=(h(u*vec2(917.,613.)+fract(t*7.13)*91.)-.5)*.045;c*=fade;
float y=abs(q.y);c*=1.-smoothstep(.3815,.3825,y);vec4 o=texture2D(x,u);c=c*(1.-o.a)+o.rgb;gl_FragColor=vec4(c,1.);}`, { a: rt.texture, b: b1.texture, x: uiT, t: 0, fade: 1, flash: 0 });
[bright, blur, post].forEach(m => { m.depthTest = false; m.blending = T.NoBlending; });
const pass = (m, to) => { quad.material = m; R.setRenderTarget(to); R.render(qs, qc); };

// ---- titles (coordinates in a 1920x1080 space)
function text(s, x, y, size, { font = 'Barlow', col = '#fff', a = 1, sp = 0, al = 'left', max = 1700, w = '' } = {}) {
  if (a <= 0 || !s) return; g.save(); g.globalAlpha = clamp(a); g.letterSpacing = sp + 'px'; g.textAlign = al; g.fillStyle = col; fit(g, s, `${w} $px ${font}`, size, max); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 14; g.fillText(s, x, y); g.restore();
}
const typed = (s, k) => s.slice(0, Math.round(s.length * clamp(k)));

// ---- shared set pieces
const smoke = (col, o) => shader('uniform float t,o;uniform vec3 c;void main(){vec2 p=u*vec2(3.2,2.);float f=fbm(p+vec2(t*.09,-t*.05)+fbm(p*1.4-t*.06));float e=smoothstep(0.,.3,u.x)*smoothstep(1.,.7,u.x)*smoothstep(0.,.25,u.y)*smoothstep(1.,.6,u.y);gl_FragColor=vec4(c*smoothstep(.3,.95,f)*e*o,1.);}', { t: 0, o, c: col }, { blending: T.AdditiveBlending });
const beam = (col, o) => shader('uniform float o;uniform vec3 c;void main(){float w=mix(.06,.5,1.-u.y);float s=smoothstep(w,0.,abs(u.x-.5));gl_FragColor=vec4(c*s*s*pow(u.y,1.6)*o,1.);}', { o, c: col }, { blending: T.AdditiveBlending, side: T.DoubleSide });
function dust(n, sx, sy, sz, col, size) {
  const a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = (rnd(i) - .5) * sx; a[i * 3 + 1] = (rnd(i + 999) - .5) * sy; a[i * 3 + 2] = (rnd(i + 1999) - .5) * sz; }
  const ge = new T.BufferGeometry(); ge.setAttribute('position', new T.BufferAttribute(a, 3));
  return new T.Points(ge, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { t: { value: 0 }, c: { value: col }, s: { value: size * W / 960 }, hy: { value: sy } },
    vertexShader: 'uniform float t,s,hy;varying float k;void main(){vec3 p=position;p.y=mod(p.y+t*(.12+fract(p.x*9.)*.25)+hy*.5,hy)-hy*.5;p.x+=sin(t*.6+p.z*7.)*.12;vec4 m=modelViewMatrix*vec4(p,1.);k=.35+.65*fract(p.z*13.);gl_Position=projectionMatrix*m;gl_PointSize=clamp(s*k/-m.z,1.,26.);}',
    fragmentShader: 'uniform vec3 c;varying float k;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(c*smoothstep(.5,0.,d)*k,1.);}' }));
}
// The person: the photograph itself. Light only scales brightness; nothing redraws the face.
function figure(p, faceH) {
  const m = p.img, k = faceH / m.face[3], w = m.w * k, h = m.h * k;
  const mat = shader(`uniform sampler2D a;uniform float sd,amb,key,x,wd,rimk,bl;uniform vec3 rim;uniform vec2 px;
void main(){vec4 c=texture2D(a,u);if(c.a<.01)discard;float L=amb+key*smoothstep(wd,0.,abs(u.x-x+(.5-u.y)*.25));
if(bl>0.)L*=mix(1.,.35+.65*smoothstep(.36,.5,abs(fract((u.y+u.x*.12)*bl)-.5)+.12),.75);
float e=0.;for(int i=1;i<=6;i++)e+=(c.a-texture2D(a,u+vec2(px.x*sd,px.y*.5)*float(i)).a)/6.;e=e*e*(.35+dot(c.rgb,vec3(1.)));
gl_FragColor=vec4(c.rgb*L+rim*clamp(e,0.,1.)*rimk,c.a*smoothstep(0.,.2,u.y));}`, { a: tex[m.key].cut, sd: 1, amb: .1, key: 1, x: .5, wd: .6, rimk: .8, bl: 0, rim: PRI, px: new T.Vector2(m.face[2] * .012 / m.w, m.face[2] * .012 / m.h) });
  const mesh = plane(w, h, mat); // origin = centre of face
  mesh.geometry.translate(w / 2 - (m.face[0] + m.face[2] / 2) * k, -h / 2 + (m.face[1] + m.face[3] / 2) * k, 0); return mesh;
}
const cache = new Map(), once = (k, f) => { if (!cache.has(k)) cache.set(k, f()); return cache.get(k); };
const newCam = () => new T.PerspectiveCamera(32, 16 / 9, .05, 200);

// ---- COLD OPEN: rain on glass
function cold(s, t) {
  const o = once('cold', () => { const sc = new T.Scene(), m = shader(`uniform float t,lt;uniform vec3 p;
void main(){vec2 q=u*vec2(16.,9.);vec2 off=vec2(0.);float wet=0.;for(int i=0;i<3;i++){float z=1.1+float(i)*.8;vec2 g=q*vec2(z,z*.32);float col=floor(g.x);g.y+=t*(.16+h(vec2(col,float(i)))*.5)+h(vec2(col,3.))*9.;vec2 f=fract(g)-.5;f.x+=(h(floor(g))-.5)*.6;float d=smoothstep(.13,.02,length(f*vec2(1.,3.2)));float tr=smoothstep(.06,.0,abs(f.x))*smoothstep(-.1,.5,f.y)*.35;off+=f*d*2.5;wet+=d*.5+tr*.25;}
vec2 v=u+off*.09;vec3 c=mix(vec3(.012,.022,.034),vec3(.035,.062,.09),v.y);
for(int i=0;i<44;i++){float k=float(i);vec2 c0=vec2(h(vec2(k,1.)),.12+h(vec2(k,2.))*.42);float r=.012+h(vec2(k,4.))*.03;float d=length((v-c0)*vec2(1.78,1.));vec3 cc=mix(vec3(1.,.55,.22),k<7.?p*1.4:vec3(.35,.55,.8),step(.55,h(vec2(k,5.))));c+=cc*smoothstep(r,r*.75,d)*(.34+.1*sin(t*.7+k*3.));}
c+=wet*vec3(.13,.17,.21)+lt*vec3(.4,.5,.62)*(.25+fbm(v*4.));gl_FragColor=vec4(c,1.);}`, { t: 0, lt: 0, p: PRI }); const q = plane(2, 2, m); q.frustumCulled = false; m.vertexShader = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}'; sc.add(q); return { sc, m, c: newCam() }; });
  o.m.uniforms.t.value = t; const l = t - 1.5; o.m.uniforms.lt.value = l > 0 ? Math.exp(-l * 5) * (l > .12 && l < .2 ? .2 : 1) : 0;
  text(typed('11:47 PM', (t - .5) / .8), 150, 800, 74, { font: 'Anton', a: ss(.4, .6, t) }); text(typed('THE NIGHT BEFORE THE SEASON', (t - 1.4) / 1.1), 152, 850, 34, { sp: 7, col: '#b9c4cc' });
  return [o, ss(0, 1.2, t)];
}
// ---- EVIDENCE BOARD
function board() {
  return once('board', () => {
    const sc = new T.Scene(), c = newCam(), lit = { x: { value: new T.Vector2() }, r: { value: 2 }, i: { value: 1 } }, parts = [];
    const lm = (map, o = {}) => { const m = shader('uniform sampler2D a;uniform vec2 x;uniform float r,i;varying vec3 wp;void main(){vec4 c=texture2D(a,u);float d=length(wp.xy-x);gl_FragColor=vec4(c.rgb*vec3(1.,.9,.76)*(.035+i*1.15*exp(-d*d/(r*r))),c.a);}', { a: map }, o); Object.assign(m.uniforms, lit); m.vertexShader = 'varying vec2 u;varying vec3 wp;void main(){u=uv;vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}'; return m; };
    sc.add(plane(26, 15, lm(canvasTex(2048, 1182, (g, w, h) => { g.fillStyle = '#4a3323'; g.fillRect(0, 0, w, h); for (let i = 0; i < 60000; i++) { g.fillStyle = `rgba(${rnd(i) > .5 ? '150,105,66' : '20,12,8'},${.1 + rnd(i + 5) * .25})`; g.fillRect(rnd(i + .3) * w, rnd(i + .7) * h, 2 + rnd(i) * 3, 2 + rnd(i + 2) * 3); } }))));
    let ord = 1; sc.children[0].renderOrder = 0;
    const P = plan.players, n = P.length, pos = P.map((_, i) => { const a = i / n * 6.283 + .5, big = n > 13, rx = big ? (i % 2 ? 4.5 : 7.4) : 5.6, ry = big ? (i % 2 ? 1.8 : 3.35) : 2.75; return new T.Vector2(Math.cos(a) * rx, Math.sin(a) * ry); });
    const shadow = canvasTex(128, 128, (g, w) => { g.filter = 'blur(9px)'; g.fillStyle = 'rgba(0,0,0,.8)'; g.fillRect(22, 22, w - 44, w - 44); });
    const card = (x, y, w, h, rot, map, z = .05) => { const q = plane(w, h, lm(map)), s = plane(w * 1.45, h * 1.4, new T.MeshBasicMaterial({ map: shadow, transparent: true, depthWrite: false })); s.position.set(x + .07, y - .09, z - .02); q.position.set(x, y, z); s.rotation.z = q.rotation.z = rot; s.renderOrder = ord++; q.renderOrder = ord++; sc.add(s, q); };
    const sz = n > 13 ? .72 : 1;
    P.forEach((p, i) => {
      const map = canvasTex(620, 800, (g, w, h) => { g.fillStyle = '#e4ddd0'; g.fillRect(0, 0, w, h); const im = tex[p.img.key].photo.image, f = p.img, fk = f.pw / im.width || 1; const ar = 560 / 590, iw = Math.min(im.width, im.height * ar), ih = iw / ar; g.drawImage(im, (im.width - iw) / 2, 0, iw, ih, 30, 30, 560, 590); g.fillStyle = '#1b1a18'; g.textAlign = 'center'; fit(g, p.name, '$px Anton', 62, 540); g.fillText(p.name, w / 2, 700); g.font = '34px Barlow'; g.fillStyle = '#a01c1c'; g.fillText(`LAST SEEN: ${p.city || 'UNKNOWN'}`, w / 2, 758); });
      card(pos[i].x, pos[i].y, 1.55 * sz, 2 * sz, (rnd(i + 40) - .5) * .22, map, .06 + i * .002);
      const pin = new T.Mesh(new T.SphereGeometry(.055, 12, 10), new T.MeshBasicMaterial({ color: '#b3161a' })); pin.position.set(pos[i].x, pos[i].y + .9 * sz, .16); sc.add(pin);
      const A = new T.Vector3(pos[i].x, pos[i].y + .9 * sz, .17), B = new T.Vector3(0, 0, .09), M = A.clone().lerp(B, .5); M.y -= .16;
      const str = new T.Mesh(new T.TubeGeometry(new T.QuadraticBezierCurve3(A, M, B), 24, .012, 5), new T.MeshBasicMaterial({ color: '#c11a1f' })); str.userData.i = i; parts.push(str); str.renderOrder = pin.renderOrder = 500; sc.add(str);
      if (n > 13) return; const q = i + .5, a = q / n * 6.283 + .5; card(Math.cos(a) * 3.1, Math.sin(a) * 1.55, 1.05, .62, (rnd(i + 80) - .5) * .5, canvasTex(420, 248, (g, w, h) => { g.fillStyle = i % 3 ? '#cfc6b2' : '#c9b458'; g.fillRect(0, 0, w, h); g.fillStyle = '#22201c'; fit(g, p.clue || 'NO WITNESSES', '$px Barlow', 52, 370); g.fillText(p.clue || 'NO WITNESSES', 24, 90); g.font = '32px Barlow'; g.fillText(`FILE ${String(i + 1).padStart(3, '0')}`, 24, 160); g.fillStyle = '#111'; g.fillRect(24, 190, 250, 22); }), .03);
    });
    ord = 600; card(0, 0, 1.9, .95, -.03, canvasTex(800, 400, (g, w, h) => { g.fillStyle = '#d8d0bf'; g.fillRect(0, 0, w, h); g.fillStyle = '#8d1616'; g.textAlign = 'center'; g.font = '58px Barlow'; g.fillText('ALL CALLS FROM', w / 2, 130); g.fillStyle = '#17150f'; g.font = '128px Anton'; g.fillText('ONE NUMBER', w / 2, 285); }), .12);
    const d = dust(160, 14, 8, 5, new T.Color('#8a6a44'), 26); d.position.z = 2.5; d.renderOrder = 900; sc.add(d);
    return { sc, c, lit, parts, pos, d };
  });
}
function boardScene(s, t) {
  const o = board(), k = t / s.dur, e = ss(0, 1, k), P = o.pos, w = wob(t, 1) * .03; let look, z, li = 1;
  if (s.type === 'turn') { z = mix(3.4, 20.5, ss(.22, .8, k)); look = new T.Vector2(0, 0); o.lit.r.value = mix(1.3, 9, ss(.22, .8, k)); li = mix(.95, 1.1, k); }
  else { const n = P.length, a = P[s.move * 2 % n], b = P[(s.move * 2 + 1) % n], q = ss(.44, .56, k); look = a.clone().lerp(b, q); z = 5.2 - .8 * e + Math.sin(q * Math.PI) * 2.5; o.lit.r.value = 2.3; }
  li *= t < .5 ? (Math.sin(t * 90) > .1 ? .9 : .15) : 1 - .1 * (rnd(Math.floor(t * 12)) > .93);
  o.lit.x.value.set(look.x + Math.sin(t * 1.4) * .35, look.y + .1); o.lit.i.value = li; o.d.material.uniforms.t.value = t;
  o.parts.forEach(p => { const v = s.type === 'turn' ? ss(.25 + p.userData.i / P.length * .4, .4 + p.userData.i / P.length * .4, k) : p.userData.i <= s.move * 3 ? 1 : 0; p.visible = v > 0; p.geometry.setDrawRange(0, Math.floor(24 * v) * 30); });
  o.c.position.set(look.x + .9 - e * 1.5 + w, look.y - .5 + w, z); o.c.lookAt(look.x + w, look.y, 0); o.c.rotateZ(-.03 + e * .04);
  return [o, 1];
}
// ---- SOLO REVEAL: shared stage, five lighting/lens setups
function stage(p, i, gold) {
  return once('st' + p.img.key, () => {
    const sc = new T.Scene(), c = newCam(), rim = gold ? ACC : PRI, fig = figure(p, 1), v = i % 5; fig.material.uniforms.rim.value = rim;
    const back = smoke(rim.clone().multiplyScalar(gold ? .3 : .45), 1), bk = plane(16, 9, back); bk.position.z = -4; sc.add(bk);
    const last = p.name.split(' ').at(-1), tw = 2048, big = plane(8.2, 2.7, new T.MeshBasicMaterial({ transparent: true, depthWrite: false, color: rim, map: canvasTex(tw, 774, (g, w, h) => { g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, last, '$px Anton', 640, w * .96); g.fillText(last, w / 2, h / 2 + 20); }) })); big.position.set(0, -.32, -2.2); sc.add(big);
    const beams = [0, 1, 2].map(j => { const b = plane(3.2, 9, beam(j === 1 ? rim : COLD, .6)); b.position.set((j - 1) * 2.6, -.6, -3); b.rotation.z = (j - 1) * -.28; sc.add(b); return b; });
    sc.add(fig); const front = smoke(rim.clone().lerp(COLD, .5).multiplyScalar(.2), 1), fr = plane(7, 3.2, front); fr.position.set(0, -1.7, .7); sc.add(fr);
    const d = dust(140, 8, 5, 5, gold ? ACC : rim.clone().lerp(new T.Color('#ffb070'), .5), 24); d.position.z = -2.7; sc.add(d);
    return { sc, c, fig, big, back, front, beams, d, v };
  });
}
const lower = (p, t, side, gold) => { const x = side > 0 ? 1770 : 150, al = side > 0 ? 'right' : 'left', k = out(t / .5), dx = (1 - k) * 60 * side; text(p.role, x + dx, 752, 38, { sp: 9, al, a: k, col: gold ? team.colors.accent : '#dfe4e8' }); text(p.name, x + dx * 2, 858, 112, { font: 'Anton', al, a: k, max: 820 }); };
// Real footage of the player (their own performance), used full-frame in place of the photo close-up
const clipScene = () => once('clip', () => { const sc = new T.Scene(), m = shader('uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(texture2D(a,u).rgb*k,1.);}', { a: null, k: 1 }); m.vertexShader = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}'; const q = plane(2, 2, m); q.frustumCulled = false; sc.add(q); return { sc, m, c: newCam() }; });
async function footage(s, t) {
  const o = clipScene(), n = Math.min(s.person.clipFrames, Math.floor(t * plan.fps) + 1); o.m.uniforms.a.value?.dispose(); o.m.uniforms.a.value = await img(`/build/clips/${s.person.img.key}/${String(n).padStart(4, '0')}.jpg`);
  o.m.uniforms.k.value = .92; text(typed(s.type === 'owner' ? 'THE CALLER' : `FILE ${String(s.idx + 1).padStart(3, '0')}`, t / .4), 150, 300, 62, { font: 'Anton' }); return [o, ss(0, .15, t)];
}
function solo(s, t) {
  if (s.person.clipFrames && t < s.cut) return footage(s, t);
  const p = s.person, gold = s.type === 'owner', o = stage(p, s.idx, gold), U = o.fig.material.uniforms, cut = s.cut, side = s.idx % 2 ? 1 : -1; let flash = 0; U.sd.value = side;
  for (const m of [o.back, o.front, o.d.material]) m.uniforms.t.value = t + s.idx * 7;
  o.fig.position.set(0, 0, 0); U.bl.value = gold ? 14 : 0;
  if (t < cut) { // close-up: half light, slow creep
    const k = t / cut, r = side * (.56 - .08 * k); o.big.visible = false; o.beams.forEach(b => b.visible = false); o.back.uniforms.o.value = .35; o.front.uniforms.o.value = .3;
    const fl = o.v === 1 ? (rnd(Math.floor(t * 14)) > .82 ? .35 : 1) : 1, sw = o.v === 0 ? Math.sin(t * 2.1) * .17 : 0;
    U.amb.value = .05 * fl; U.key.value = mix(.35, .85, ss(0, .9, k)) * fl; U.x.value = (p.img.face[0] + p.img.face[2] / 2) / p.img.w + [sw, 0, mix(-.4, .1, k), .12, mix(.35, -.05, k)][o.v]; U.wd.value = .3; U.rimk.value = .5;
    o.c.position.set(r + wob(t, 2) * .008, [0, -.12, .12, 0, -.05][o.v] + wob(t, 7) * .008, mix(3.5, 2.9, k)); o.c.lookAt(r, -.03, 0); o.c.rotateZ([0, .05, 0, -.06, 0][o.v]);
    const x = side < 0 ? 150 : 1770, al = side < 0 ? 'left' : 'right';
    if (!gold) { text(typed(`FILE ${String(s.idx + 1).padStart(3, '0')}`, t / .4), x, 300, 62, { font: 'Anton', al, col: team.colors.primary }); text(typed(`LAST SEEN: ${p.city || 'UNKNOWN'}`, (t - .4) / .6), x, 352, 34, { sp: 4, al }); text(typed(p.clue || '', (t - .9) / .6), x, 396, 34, { sp: 4, al, col: '#9aa5ad' }); }
    else text(typed(s.idx ? 'AND BESIDE THEM' : 'THE CALLER', t / .7), x, 330, 46, { font: 'Cinzel', w: 600, al, col: team.colors.accent });
  } else { // reveal: snap out, name fills the frame behind them
    const q = t - cut, k = q / (s.dur - cut), e = out(q / .9); flash = Math.exp(-q * 9) * .7; o.big.visible = true;
    o.big.material.opacity = .9 * out(q / .25); o.big.position.x = side * mix(.9, .1, e) - side * k * .25; o.back.uniforms.o.value = 1; o.front.uniforms.o.value = .9;
    o.beams.forEach((b, j) => { b.visible = true; b.rotation.z = (j - 1) * -.28 + Math.sin(q * .8 + j * 2) * .12; });
    U.amb.value = .42; U.key.value = .5; U.x.value = mix(.1, .6, e); U.wd.value = .7; U.rimk.value = 1.1; U.bl.value = 0; o.fig.position.x = side * -.75;
    o.c.position.set(side * mix(.7, -.25, k) + wob(t, 3) * .012, mix(-.6, -.24, e) + wob(t, 9) * .012, mix(4.8, 6.9, e) - k * .5); o.c.lookAt(0, -.36, 0); o.c.rotateZ(side * mix(.09, .015, e));
    lower(p, q - .15, side, gold); if (p.number && !gold) text(String(p.number), side > 0 ? 150 : 1770, 330, 170, { font: 'Anton', al: side > 0 ? 'left' : 'right', a: out((q - .3) / .4) * .9, col: team.colors.accent });
  }
  return [o, 1, flash];
}
function squad(s, t) {
  const p = s.person, o = stage(p, s.idx, false), U = o.fig.material.uniforms, k = t / s.dur, side = s.idx % 2 ? 1 : -1, e = out(t / .45);
  for (const m of [o.back, o.front, o.d.material]) m.uniforms.t.value = t + s.idx * 5; o.big.visible = true; o.big.material.opacity = .85; o.big.position.x = side * mix(3, 0, e); o.back.uniforms.o.value = .9; o.front.uniforms.o.value = .6;
  U.sd.value = side; U.amb.value = .42; U.key.value = .5; U.x.value = .5; U.wd.value = .7; U.rimk.value = 1.1; o.fig.position.x = side * mix(-2.6, -.7, e);
  o.c.position.set(side * .3 * (1 - k), -.3, 6.2 - k * .5); o.c.lookAt(0, -.3, 0); o.c.rotateZ(side * .05 * (1 - e)); lower(p, t - .1, side);
  return [o, 1, Math.exp(-t * 10) * .5];
}
function chosen(s, t) {
  const o = once('black', () => ({ sc: new T.Scene(), c: newCam() }));
  s.caps.forEach((c, i) => text(c[2].toUpperCase(), 960, 560, i ? 104 : 74, { font: 'Cinzel', w: 600, al: 'center', sp: 8, a: ss(c[0], c[0] + .3, t) * (i < s.caps.length - 1 ? 1 - ss(c[1] + .15, c[1] + .4, t) : 1), col: i ? team.colors.accent : '#fff' })); return [o, 1];
}
// ---- STADIUM: an imagined arena; the squad hangs as photographic banners
function stadium(s, t) {
  const o = once('stad', () => {
    const sc = new T.Scene(), c = newCam(), on = [], ban = []; sc.fog = new T.FogExp2('#05070b', .012);
    const gr = plane(160, 160, shader('uniform float i;uniform vec3 p;void main(){vec2 q=(u-.5)*160.;float r=length(q*vec2(1.,.85));float st=.8+.2*step(.5,fract(q.y/9.));vec3 c=vec3(.035,.13,.05)*st*(.7+.5*n(q*3.));c+=vec3(.5)*smoothstep(.25,.0,abs(r-46.));c*=smoothstep(75.,10.,r)*i;gl_FragColor=vec4(c,1.);}', { i: 0, p: PRI })); gr.rotation.x = -Math.PI / 2; sc.add(gr);
    const st = new T.Mesh(new T.CylinderGeometry(78, 54, 24, 96, 1, true), shader('uniform float i,t;uniform vec3 p;void main(){vec2 g=u*vec2(900.,46.);float r=h(floor(g));float d=smoothstep(.55,.1,length(fract(g)-.5));float tw=step(.988,h(floor(g)+floor(t*9.)));vec3 c=mix(vec3(.08,.09,.11),p*.5,step(.45,r))*d*(.3+r)*i+tw*i*d*.9;c*=step(.05,fract(u.y*3.));gl_FragColor=vec4(c,1.);}', { i: 0, t: 0, p: PRI }, { side: T.BackSide, transparent: false, depthWrite: true })); st.position.y = 13; sc.add(st);
    for (let j = 0; j < 6; j++) { const a = (j + .5) / 6 * Math.PI * 1.1 + Math.PI * .95, x = Math.cos(a) * 66, z = Math.sin(a) * 66, G = new T.Group(); G.position.set(x, 38, z); G.lookAt(0, 6, 40);
      const lamp = plane(11, 6, shader('uniform float i;void main(){vec2 g=fract(u*vec2(8.,4.))-.5;float d=smoothstep(.46,.2,length(g));gl_FragColor=vec4(vec3(1.,.96,.88)*d*(.03+i*2.6),1.);}', { i: 0 }, { side: T.DoubleSide })); G.add(lamp);
      const hz = plane(46, 46, shader('uniform float i;void main(){float d=length(u-.5)*2.;gl_FragColor=vec4(vec3(.75,.85,1.)*pow(max(0.,1.-d),2.4)*i*.55,1.);}', { i: 0 }, { blending: T.AdditiveBlending })); hz.position.z = 1; G.add(hz);
      const mast = new T.Mesh(new T.CylinderGeometry(.5, .8, 38, 8), new T.MeshBasicMaterial({ color: '#090b0f' })); mast.position.set(x, 19, z); sc.add(G, mast); on.push([lamp, hz]); }
    const all = [...plan.players, ...plan.owners], n = all.length, rows = n > 12 ? 2 : 1, per = Math.ceil(n / rows), bw = Math.min(9, 60 / per);
    all.forEach((p, i) => { const own = i >= plan.players.length, row = Math.floor(i / per), cnt = row < rows - 1 ? per : n - per * (rows - 1), a = (i % per - (cnt - 1) / 2) * (bw * 1.1) / 42; const map = canvasTex(700, 1050, (g, w, h) => { const gd = g.createLinearGradient(0, 0, 0, h); gd.addColorStop(0, '#0b0d12'); gd.addColorStop(1, own ? team.colors.accent : team.colors.primary); g.fillStyle = gd; g.fillRect(0, 0, w, h); const im = tex[p.img.key].cut.image, f = p.img.face, k = 260 / f[3]; g.drawImage(im, w / 2 - (f[0] + f[2] / 2) * k, 300 - (f[1] + f[3] / 2) * k, im.width * k, im.height * k); const f2 = g.createLinearGradient(0, h * .62, 0, h); f2.addColorStop(0, 'rgba(0,0,0,0)'); f2.addColorStop(.5, 'rgba(0,0,0,.85)'); f2.addColorStop(1, '#000'); g.fillStyle = f2; g.fillRect(0, h * .6, w, h * .4); g.textAlign = 'center'; g.fillStyle = '#fff'; fit(g, p.name, '$px Anton', 120, w * .9); g.fillText(p.name, w / 2, 960); g.fillStyle = team.colors.accent; g.fillRect(w / 2 - 70, 995, 140, 8); });
      const m = shader('uniform sampler2D a;uniform float i,t;void main(){vec3 c=texture2D(a,u).rgb;gl_FragColor=vec4(c*(.02+i*(1.+.05*sin(u.x*7.+t*2.))),1.);}', { a: map, i: 0, t: 0 }, { side: T.DoubleSide, transparent: false, depthWrite: true }); const b = plane(bw, bw * 1.5, m); b.position.set(Math.sin(a) * 42, 1.5 + bw * .75 + row * bw * 1.6, -Math.cos(a) * 42 + 8); b.rotation.y = -a; sc.add(b); ban.push(m); });
    const d = dust(400, 90, 40, 70, ACC, 330); d.position.y = 18; sc.add(d); return { sc, c, on, ban, gr, st, d };
  });
  let sum = 0; o.on.forEach((l, j) => { const q = t - [0, .5, 1, 1.5, 1.5, 2][j], v = q < 0 ? 0 : q < .25 ? (rnd(Math.floor(q * 24) + j) > .4 ? 1 : .2) : 1; l.forEach(m => m.material.uniforms.i.value = v); sum += v / 6; });
  o.gr.material.uniforms.i.value = o.st.material.uniforms.i.value = sum; o.st.material.uniforms.t.value = o.d.material.uniforms.t.value = t; o.d.visible = t > 2; o.ban.forEach(m => { m.uniforms.i.value = sum; m.uniforms.t.value = t; });
  const e = ss(0, s.dur, t); o.c.fov = 46; o.c.updateProjectionMatrix(); o.c.position.set(mix(-16, 5, e), mix(2.2, 9, e), mix(16, 27, e)); o.c.lookAt(0, mix(12, 9.5, e), -30); return [o, 1, t > 2 && t < 2.6 ? Math.exp(-(t - 2) * 8) * .35 : 0];
}
function title(s, t) {
  const o = once('title', () => { const sc = new T.Scene(), c = newCam(), b = smoke(PRI.clone().multiplyScalar(.5), 1), q = plane(16, 9, b); q.position.z = -5; sc.add(q); const d = dust(260, 12, 7, 6, ACC, 26); sc.add(d); c.position.z = 6; let L = null; if (logo) { const r = logo.image.width / logo.image.height; L = plane(1.5 * r, 1.5, new T.MeshBasicMaterial({ map: logo, transparent: true })); L.position.y = .55; sc.add(L); } return { sc, c, b, d, L }; });
  o.b.uniforms.t.value = o.d.material.uniforms.t.value = t; o.c.position.z = 6 - t * .08; const y = logo ? 720 : 570;
  text(team.name, 960, y, logo ? 120 : 210, { font: 'Cinzel', w: 700, al: 'center', sp: mix(30, 14, out(t / 3)), max: 1500, a: ss(0, .3, t) }); text(team.tagline, 960, y + 90, 46, { al: 'center', sp: 14, col: team.colors.accent, a: ss(1, 1.7, t) }); text(team.season, 960, y + 145, 32, { al: 'center', sp: 10, col: '#c4cbd1', a: ss(1.8, 2.4, t) });
  return [o, 1 - ss(s.dur - .5, s.dur, t), Math.exp(-t * 7) * .6];
}
function stinger(s, t) {
  const o = once('black', () => ({ sc: new T.Scene(), c: newCam() })), sh = ((t > .6 && t < 1.5) || (t > 2 && t < 2.9)) ? Math.sin(t * 90) * 4 : 0;
  if (t < 3.2) { text('INCOMING CALL', 960 + sh, 520, 60, { al: 'center', sp: 14, a: ss(.5, .6, t) }); text('ONE NUMBER', 960 + sh, 590, 40, { al: 'center', sp: 8, col: team.colors.primary, a: ss(.5, .6, t) }); } else text("YOU'RE NEXT.", 960, 580, 130, { font: 'Cinzel', w: 700, al: 'center', sp: 10, a: 1 - ss(s.dur - 1, s.dur - .2, t) });
  return [o, 1];
}
const kinds = { cold, board: boardScene, turn: boardScene, hero: solo, owner: solo, squad, chosen, stadium, title, stinger };
window.frame = async time => {
  const s = plan.scenes.findLast(s => time >= s.start - 1e-6), t = Math.max(0, time - s.start); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); g.setTransform(W / 1920, 0, 0, W / 1920, 0, 0);
  const [o, fade = 1, flash = 0] = await kinds[s.type](s, t);
  if (s.type !== 'chosen') for (const [a, b, c] of s.caps) if (t >= a && t < b + .25) text(c, 960, 1016, 36, { al: 'center', col: '#d9dde0', a: ss(a, a + .15, t) });
  uiT.needsUpdate = true; R.setClearColor('#000'); R.setRenderTarget(rt); R.render(o.sc, o.c);
  pass(bright, b1); for (const r of [1, 2.2]) { blur.uniforms.a.value = b1.texture; blur.uniforms.d.value.set(6 * r / W, 0); pass(blur, b2); blur.uniforms.a.value = b2.texture; blur.uniforms.d.value.set(0, 6 * r / H); pass(blur, b1); }
  post.uniforms.t.value = time; post.uniforms.fade.value = fade; post.uniforms.flash.value = flash; pass(post, null);
  return R.domElement.toDataURL('image/jpeg', .95).split(',')[1];
};
window.ready = true;
