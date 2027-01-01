{
const $ = id => document.getElementById(id);

/* ---------- Chizmalar va yer balansi ---------- */
function plan(svg, f) {
  const X0 = -10.6, W = f === 1 ? 23.4 : 17.4, Z0 = f === 1 ? -15.6 : -12.6, H = f === 1 ? 16.4 : 16.4;
  svg.setAttribute('viewBox', `${X0} ${Z0} ${W} ${H}`);
  svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', f + '-qavat rejasi');
  const wet = /Hammom|Texnik/, big = /Mehmon|Yashash|Oshxona|otoq|Bolalar|Kabinet|Kutub/;
  let s = '';
  if (f === 2) s += `<path d="M2-12H6V0H2zM-10 1H2V2.5H-10z" fill="none" stroke="var(--mute)" stroke-width=".06" stroke-dasharray=".3 .2"/><text x="4" y="-6">Ochiq</text><text x="4" y="-5.4">terrasa</text><text class="a" x="4" y="-4.8">48 m²</text><text x="-4" y="1.95">Balkon</text>`;
  for (const r of ROOMS[f]) s += `<rect x="${r[1]}" y="${r[2]}" width="${r[3]-r[1]}" height="${r[4]-r[2]}" fill="${wet.test(r[0]) ? '#0b9aa64d' : big.test(r[0]) ? '#e0b0703d' : '#8fa5a52e'}"/>`;
  for (const [x1,z1,x2,z2,t,o] of WALLS[f]) {
    const h = z1 === z2, L = h ? x2-x1 : z2-z1, a = h ? x1 : z1, w = t === 'i' ? .15 : .3;
    const seg = (p, q, c, k) => s += h ? `<line x1="${a+p}" x2="${a+q}" y1="${z1}" y2="${z1}" stroke="${c}" stroke-width="${k}"/>` : `<line y1="${a+p}" y2="${a+q}" x1="${x1}" x2="${x1}" stroke="${c}" stroke-width="${k}"/>`;
    let p = -w/2;
    for (const q of o) { seg(p, q[0]-q[1]/2, 'var(--ink)', w); if (/[wsG]/.test(q[4])) seg(q[0]-q[1]/2, q[0]+q[1]/2, 'var(--tealtx)', .12); p = q[0]+q[1]/2; }
    seg(p, L+w/2, 'var(--ink)', w);
  }
  for (let i = 0; i <= 20; i++) { const z = STAIR.z0 + i*(STAIR.z2-STAIR.z0)/20; if (f === 2 && z < STAIR.z1) continue; s += `<line x1="${STAIR.x1}" x2="${STAIR.x2}" y1="${z}" y2="${z}" stroke="var(--mute)" stroke-width=".04"/>`; }
  for (const r of ROOMS[f]) {
    const hall = /^Hol/.test(r[0]), x = hall ? (f === 1 ? -.02 : -3.1) : (r[1]+r[3])/2, y = hall ? (f === 1 ? -8 : -4) : (r[2]+r[4])/2;
    const words = r[0].length > 9 && r[3]-r[1] < 3.5 ? r[0].split(' ') : [hall ? 'Hol' : r[0]];
    words.forEach((w, i) => s += `<text x="${x}" y="${y - .05 + i*.5 - (words.length-1)*.5}">${w}</text>`);
    s += `<text class="a" x="${x}" y="${y+.5}">${uz(area(r))} m²</text>`;
  }
  svg.innerHTML = s;
}
plan($('p1'), 1); plan($('p2'), 2);
$('bars').innerHTML = LAND.map(([n,a,c]) => `<div><span>${n}</span><span class="t"><i style="width:${a/LAND[0][1]*100}%;background:${c}"></i></span><b>${uz(a)} m²</b></div>`).join('');

/* ---------- Teksturalar ---------- */
let seed = 7; const rnd = () => (seed = (seed*16807) % 2147483647) / 2147483647, rr = (a, b) => a + rnd()*(b-a);
function tex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; }
const noise = (g, w, h, n, cols, s) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[rnd()*cols.length|0]; g.fillRect(rnd()*w, rnd()*h, s*rr(.5,1.5), s*rr(.5,1.5)); } };
const cBrick = tex(512, 512, (g, w, h) => { g.fillStyle = '#cbb896'; g.fillRect(0,0,w,h); const bh = 32, bw = 128;
  for (let r = 0; r < 16; r++) for (let i = -1; i < 5; i++) { g.fillStyle = `hsl(${rr(30,37)},${rr(38,50)}%,${rr(57,70)}%)`; const x = i*bw + (r%2)*64; g.fillRect(x+2, r*bh+2, bw-4, bh-4); if (x < 0) g.fillRect(x+w+2, r*bh+2, bw-4, bh-4); }
  noise(g,w,h,2500,['#7a583018','#ffffff22'],3); });
const cWood = tex(512, 512, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = `hsl(${rr(23,29)},${rr(42,52)}%,${rr(36,46)}%)`; g.fillRect(i*64,0,64,h); for (let k = 0; k < 16; k++) { g.fillStyle = rnd() > .5 ? '#3a1c0822' : '#ffd9a81a'; g.fillRect(i*64+rnd()*60,0,rr(1,4),h); } g.fillStyle = '#2a1408'; g.fillRect(i*64,0,4,h); } });
const cDeck = tex(512, 512, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = `hsl(${rr(27,33)},${rr(28,36)}%,${rr(54,62)}%)`; g.fillRect(0,i*64,w,64); for (let k = 0; k < 14; k++) { g.fillStyle = '#5a341422'; g.fillRect(0,i*64+rnd()*60,w,rr(1,3)); } g.fillStyle = '#5b4028'; g.fillRect(0,i*64,w,3); } });
const cPave = tex(512, 512, (g, w, h) => { g.fillStyle = '#9c9a92'; g.fillRect(0,0,w,h); for (let y = 0; y < 4; y++) for (let x = -1; x < 3; x++) { const l = rr(77,85); g.fillStyle = `hsl(42,12%,${l}%)`; g.fillRect(x*256+(y%2)*128+2, y*128+2, 252, 124); } noise(g,w,h,3000,['#00000010','#ffffff26'],3); });
const cGrass = tex(512, 512, (g, w, h) => { g.fillStyle = '#6f9a3f'; g.fillRect(0,0,w,h); noise(g,w,h,22000,['#5b8833','#80ab4a','#4f7a2e','#8cb655','#6f9a3f'],4); });
const cPlaster = tex(256, 256, (g, w, h) => { g.fillStyle = '#f4f1ea'; g.fillRect(0,0,w,h); noise(g,w,h,5000,['#e9e5db55','#ffffff66'],3); });
function star(g, x, y, r) { g.beginPath(); for (let i = 0; i < 16; i++) { const a = i*Math.PI/8, k = i%2 ? r*.765 : r; g[i ? 'lineTo' : 'moveTo'](x+Math.cos(a)*k, y+Math.sin(a)*k); } g.closePath(); }
const cTile = tex(512, 512, (g, w) => { g.fillStyle = '#0a8b98'; g.fillRect(0,0,w,w); const c = 128;
  for (let j = 0; j <= 4; j++) for (let i = 0; i <= 4; i++) { const x = i*c, y = j*c; star(g,x,y,62); g.fillStyle = (i+j)%2 ? '#0d4f8c' : '#14a9b3'; g.fill(); g.lineWidth = 5; g.strokeStyle = '#f3f0e4'; g.stroke(); star(g,x,y,26); g.fillStyle = '#f3f0e4'; g.fill(); star(g,x,y,12); g.fillStyle = '#e3a72f'; g.fill(); }
  g.strokeStyle = '#f3f0e4'; g.lineWidth = 3; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const x = i*c+64, y = j*c+64; g.strokeRect(x-15,y-15,30,30); } });
const cLattice = tex(512, 512, (g, w) => { const c = 128; g.strokeStyle = '#7b4a22'; g.lineWidth = 15; for (let j = 0; j <= 4; j++) for (let i = 0; i <= 4; i++) { star(g,i*c,j*c,60); g.stroke(); } g.lineWidth = 11; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(i*c+40,j*c+64); g.lineTo(i*c+88,j*c+64); g.moveTo(i*c+64,j*c+40); g.lineTo(i*c+64,j*c+88); g.stroke(); } });

$('mat').innerHTML = [['Sariq g‘isht','1-qavat va devor asosi. Issiqni yaxshi ushlaydi.'],['Oq suvoq','2-qavat. Yozgi quyoshni qaytaradi.'],['Issiq yog‘och','Peshayvon osti, panjara va darvoza.'],['Feruza koshin','Hovuz va yozgi oshxona. Sakkiz qirrali yulduz naqshi.']]
  .map(([a,b]) => `<div><canvas width="600" height="300"></canvas><h3>${a}</h3><p>${b}</p></div>`).join('');
document.querySelectorAll('#mat canvas').forEach((c, i) => { const g = c.getContext('2d'), p = g.createPattern([cBrick,cPlaster,cWood,cTile][i], 'repeat'); g.fillStyle = p; g.fillRect(0,0,600,300); });

/* ---------- Sahna ---------- */
const stage = $('stage'), still = matchMedia('(prefers-reduced-motion:reduce)').matches;
let R; try { R = new THREE.WebGLRenderer({antialias:true, alpha:true}); } catch (e) { $('load').textContent = '3D ko‘rinish bu qurilmada ochilmadi. Rejalar quyida.'; }
if (R) {
const T = THREE; T.ColorManagement.legacyMode = false; const scene = new T.Scene(), cam = new T.PerspectiveCamera(30, 1, 1, 400);
R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; R.shadowMap.autoUpdate = false;
R.outputEncoding = T.sRGBEncoding; R.toneMapping = T.ACESFilmicToneMapping; R.physicallyCorrectLights = false;
stage.insertBefore(R.domElement, $('labs'));
const map = (c, m) => { const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(1/m, 1/m); t.encoding = T.sRGBEncoding; t.anisotropy = 8; return t; };
const M = (color, o = {}) => new T.MeshStandardMaterial({color, roughness:.85, ...o});
const mat = {
  brick:M('#fff',{map:map(cBrick,1.9)}), white:M('#fff',{map:map(cPlaster,3)}), wood:M('#fff',{map:map(cWood,1.1),roughness:.65}), deck:M('#fff',{map:map(cDeck,1.2),roughness:.8}),
  pave:M('#fff',{map:map(cPave,2)}), grass:M('#fff',{map:map(cGrass,5),roughness:1}), tile:M('#fff',{map:map(cTile,1.6),roughness:.3}),
  lattice:M('#fff',{map:map(cLattice,1.3),alphaTest:.5,side:T.DoubleSide}), frame:M('#23292b',{roughness:.5,metalness:.3}), stone:M('#d8d3c6'), dark:M('#3b4245'),
  oak:M('#c99b66',{roughness:.6}), inner:M('#f3eee4'), floorT:M('#b9d3d3',{roughness:.5}), soil:M('#5d4029',{roughness:1}), base:M('#3a2417',{roughness:.45}), asphalt:M('#55595b'), line:M('#f2f0e8'),
  teal:M('#118a95'), cream:M('#efe6d4'), sand:M('#d9c29a'), red:M('#b23a32'), blue:M('#2f5f8f'), clay:M('#c48a56'), leaf2:M('#47752f'), steel:M('#c7ced0',{metalness:.7,roughness:.35}), car:M('#f4f6f6',{roughness:.25,metalness:.2}), car2:M('#0e5f74',{roughness:.25,metalness:.3}), tyre:M('#1b1d1e'),
  solar:M('#14294a',{roughness:.2,metalness:.5}),
  glass:M('#a9cdd6',{transparent:true,opacity:.34,roughness:.06,metalness:.5,emissive:'#ffb65c',emissiveIntensity:0,depthWrite:false}),
  rail:M('#cfe6ea',{transparent:true,opacity:.28,roughness:.05,metalness:.3,depthWrite:false}),
  water:M('#19b2c0',{transparent:true,opacity:.84,roughness:.08,metalness:.1,emissive:'#12b7c9',emissiveIntensity:0}),
  lamp:M('#fff3d6',{emissive:'#ffc873',emissiveIntensity:0})
};
// Bir guruhdagi bir xil materialli shakllar bitta mesh'ga yig'iladi; UV metrda hisoblanadi.
class Part {
  constructor() { this.g = new T.Group(); this.m = new Map(); scene.add(this.g); }
  add(geo, m, x, y, z, ry = 0, rx = 0, rz = 0) { geo = geo.index ? geo.toNonIndexed() : geo; geo.applyMatrix4(new T.Matrix4().compose(new T.Vector3(x,y,z), new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz)), new T.Vector3(1,1,1))); if (!this.m.has(m)) this.m.set(m, []); this.m.get(m).push(geo); return this; }
  // x1..x2, y1..y2, z1..z2
  box(m, x1, x2, y1, y2, z1, z2) { if (x2-x1 > 1e-3 && y2-y1 > 1e-3 && z2-z1 > 1e-3) this.add(new T.BoxGeometry(x2-x1,y2-y1,z2-z1), m, (x1+x2)/2, (y1+y2)/2, (z1+z2)/2); return this; }
  cyl(m, x, y1, y2, z, r, r2 = r, n = 20) { return this.add(new T.CylinderGeometry(r2,r,y2-y1,n), m, x, (y1+y2)/2, z); }
  done() { for (const [k, list] of this.m) { let n = 0; for (const g of list) n += g.attributes.position.count; const P = new Float32Array(n*3), N = new Float32Array(n*3), U = new Float32Array(n*2); let o = 0;
      for (const g of list) { P.set(g.attributes.position.array, o*3); N.set(g.attributes.normal.array, o*3); o += g.attributes.position.count; }
      for (let i = 0; i < n; i++) { const [x,y,z] = [P[i*3],P[i*3+1],P[i*3+2]], ax = Math.abs(N[i*3]), ay = Math.abs(N[i*3+1]), az = Math.abs(N[i*3+2]); if (ay > ax && ay > az) { U[i*2] = x; U[i*2+1] = z; } else if (ax > az) { U[i*2] = z; U[i*2+1] = y; } else { U[i*2] = x; U[i*2+1] = y; } }
      const b = new T.BufferGeometry(); b.setAttribute('position', new T.BufferAttribute(P,3)); b.setAttribute('normal', new T.BufferAttribute(N,3)); b.setAttribute('uv', new T.BufferAttribute(U,2));
      const me = new T.Mesh(b, mat[k]); me.castShadow = !/glass|rail|water/.test(k); me.receiveShadow = true; this.g.add(me); } return this; }
}
const F1 = .45, H1 = 3.2, F2 = 3.95, H2 = 3, TOP = F2+H2;

function walls(p, f, y0, H, cut) {
  for (const [x1,z1,x2,z2,t,ops] of WALLS[f]) {
    const h = z1 === z2, L = h ? x2-x1 : z2-z1, w = t === 'i' ? .15 : .3, m = t === 'i' ? 'inner' : f === 1 ? 'brick' : 'white';
    const b = (k, a, c, lo, hi, d = w, off = 0) => { hi = Math.min(hi, cut); if (hi <= lo) return; h ? p.box(k, x1+a, x1+c, y0+lo, y0+hi, z1-d/2+off, z1+d/2+off) : p.box(k, x1-d/2+off, x1+d/2+off, y0+lo, y0+hi, z1+a, z1+c); };
    const end = t === 'i' ? 0 : h ? w/2 : -w/2; let s = -end;
    for (const [at,ow,lo,hi,k] of ops) { const a = at-ow/2, c = at+ow/2; b(m, s, a, 0, H); b(m, a, c, 0, lo); b(m, a, c, hi, H); s = c;
      if (/[ws]/.test(k)) { b('glass', a, c, lo, hi, .03); const d = .12, e = .06; b('frame', a, c, lo, lo+e, d); b('frame', a, c, hi-e, hi, d); const n = Math.max(1, Math.round(ow/(k === 's' ? 1.6 : 1.1))); for (let i = 0; i <= n; i++) { const u = a + i*(ow-e)/n; b('frame', u, u+e, lo, hi, d); } if (k === 'w' && t !== 'i') b('stone', a-.08, c+.08, lo-.07, lo, .46); }
      if (k === 'd' && t !== 'i') { b('wood', a, c, 0, hi, .09); b('steel', c-.22, c-.17, .8, 1.3, .2); }
      if (k === 'G') { b('wood', a, c, 0, hi, .1); for (let i = 1; i < 5; i++) b('frame', a, c, i*.52-.02, i*.52+.02, .13); } }
    b(m, s, L + end, 0, H);
  }
}
const f1 = new Part(), f1c = new Part(), in1 = new Part(), f2 = new Part(), f2c = new Part(), sl = new Part(), in2 = new Part(), roof = new Part(), yard = new Part(), shade = new Part();
walls(f1, 1, F1, H1, 99); walls(f1c, 1, F1, H1, 1.25); walls(f2, 2, F2, H2, 99); walls(f2c, 2, F2, H2, 1.25);

/* --- 1-qavat: pol va jihoz --- */
in1.box('stone',-10.25,6.25,0,F1-.02,-12.25,.25).box('stone',6.2,12.2,0,F1-.02,-15.2,-7.8);
for (const [n,x1,z1,x2,z2] of ROOMS[1]) in1.box(/Hammom|Texnik/.test(n) ? 'floorT' : /Garaj/.test(n) ? 'pave' : /Hol|Oshxona/.test(n) ? 'cream' : 'oak', x1,x2,F1-.02,F1,z1,z2);
const bed = (p, x, z, y, w, c, flip) => { const q = flip ? -1 : 1, l = 2.05, a = (z1, z2) => q > 0 ? [z+z1, z+z2] : [z-z2, z-z1]; p.box('wood',x-w/2-.06,x+w/2+.06,y,y+.3,...a(0,l)).box('cream',x-w/2,x+w/2,y+.3,y+.5,...a(.05,l)).box(c,x-w/2-.03,x+w/2+.03,y+.48,y+.56,...a(.75,l+.02)).box('wood',x-w/2-.1,x+w/2+.1,y,y+1,...a(-.08,.02)); p.box('line',x-w/2+.1,w > 1.2 ? x-.06 : x+w/2-.1,y+.5,y+.62,...a(.12,.55)); if (w > 1.2) p.box('line',x+.06,x+w/2-.1,y+.5,y+.62,...a(.12,.55)); };
const sofa = (p, c, x1, x2, z1, z2, y, back) => { p.box(c,x1,x2,y+.08,y+.42,z1,z2); const t = .22; if (back.includes('n')) p.box(c,x1,x2,y+.3,y+.82,z1,z1+t); if (back.includes('s')) p.box(c,x1,x2,y+.3,y+.82,z2-t,z2); if (back.includes('w')) p.box(c,x1,x1+t,y+.3,y+.82,z1,z2); if (back.includes('e')) p.box(c,x2-t,x2,y+.3,y+.82,z1,z2); };
const chair = (p, x, z, y, a, c = 'wood') => { p.add(new T.BoxGeometry(.44,.06,.44), c, x, y+.45, z, a); p.add(new T.BoxGeometry(.44,.5,.05), c, x-Math.sin(a)*.2, y+.7, z-Math.cos(a)*.2, a); for (const i of [-1,1]) for (const j of [-1,1]) p.box(c,x+i*.17-.02,x+i*.17+.02,y,y+.44,z+j*.17-.02,z+j*.17+.02); };
// mehmonxona
in1.box('red',-9,-5,F1,F1+.02,-10.9,-6).box('cream',-8.75,-5.25,F1,F1+.03,-10.65,-6.25).box('teal',-8.5,-5.5,F1,F1+.035,-10.4,-6.5);
in1.box('wood',-7.6,-6.4,F1+.68,F1+.76,-10,-6.9); for (const x of [-7.4,-6.6]) for (const z of [-9.7,-7.2]) in1.box('wood',x-.05,x+.05,F1,F1+.7,z-.05,z+.05);
for (let i = 0; i < 4; i++) { chair(in1,-7.95,-9.6+i*.78,F1,Math.PI/2,'sand'); chair(in1,-6.05,-9.6+i*.78,F1,-Math.PI/2,'sand'); }
sofa(in1,'teal',-9.75,-8.9,-10.6,-6.4,F1,'w'); in1.box('wood',-8.4,-5.2,F1,F1+.9,-11.8,-11.4);
// yashash xonasi, oshxona
in1.box('cream',-8.8,-4.2,F1,F1+.025,-3.7,-1); sofa(in1,'blue',-8.4,-5,-4.2,-3.3,F1,'n'); sofa(in1,'blue',-9.3,-8.4,-4.2,-1.4,F1,'w'); in1.box('wood',-7.2,-5.6,F1+.3,F1+.38,-2.6,-1.8).box('frame',-7,-5.8,F1,F1+.3,-2.4,-2);
sofa(in1,'sand',-4.3,-3.4,-2.9,-1.9,F1,'e');
in1.box('white',1,5.8,F1,F1+.88,-4.35,-3.75).box('stone',1,5.8,F1+.88,F1+.94,-4.4,-3.7).box('steel',5.1,5.8,F1,F1+1.9,-4.35,-3.7).box('frame',2.4,3.1,F1+.94,F1+.96,-4.3,-3.8).box('teal',2,4.6,F1,F1+.88,-2.85,-2).box('stone',1.9,4.7,F1+.88,F1+.95,-2.95,-1.9);
in1.box('wood',-1.4,1,F1+.7,F1+.77,-2.5,-1.4).box('wood',-.5,.1,F1,F1+.7,-2.1,-1.8); for (const x of [-1,-.2,.6]) { chair(in1,x,-2.8,F1,0,'sand'); chair(in1,x,-1.1,F1,Math.PI,'sand'); }
// kabinet, hammom, texnik xona, garaj
in1.box('wood',3.9,5.5,F1+.68,F1+.75,-6.6,-5.9).box('wood',4,4.1,F1,F1+.7,-6.5,-6).box('wood',5.3,5.4,F1,F1+.7,-6.5,-6).box('wood',1.9,5.7,F1,F1+2,-7.85,-7.5); chair(in1,4.7,-5.5,F1,Math.PI,'teal');
in1.box('line',3.8,5.8,F1,F1+.55,-11.75,-10.95).box('water',3.95,5.65,F1+.5,F1+.57,-11.6,-11.1).box('line',2.3,2.7,F1,F1+.42,-11.7,-11.1).box('wood',2.95,3.6,F1,F1+.8,-11.8,-11.3);
in1.box('steel',2.3,3,F1,F1+1.1,-8.75,-8.15).box('line',3.2,3.9,F1,F1+.9,-8.75,-8.15).box('line',4.1,4.8,F1,F1+.9,-8.75,-8.15);
for (let i = 0; i < 20; i++) { const y = F1+(i+1)*(F2-F1)/20, z = STAIR.z0+i*(STAIR.z2-STAIR.z0)/20; in1.box('oak',STAIR.x1,STAIR.x2,y-.07,y,z,z+.27); if (i % 2 === 0) in1.box('frame',STAIR.x1,STAIR.x1+.03,y,y+.9,z+.1,z+.13); }

/* --- 2-qavat plitasi, balkon, terrasa --- */
const slab = (x1,x2,z1,z2) => sl.box('white',x1,x2,F1+H1,F2-.03,z1,z2);
slab(-10.2,STAIR.x1,-12.2,1.2); slab(STAIR.x1,STAIR.x2,-12.2,STAIR.z1); slab(STAIR.x1,STAIR.x2,STAIR.z2,1.2); slab(STAIR.x2,2.2,-12.2,1.2); slab(2.2,6.2,-12.2,.2); slab(6.2,12.2,-15.2,-7.8);
sl.box('white',-10.2,2.2,F1+H1,F2-.03,1.2,2.6).box('wood',-10.1,2.1,F1+H1-.05,F1+H1,.2,2.5);
sl.box('deck',2.2,6.1,F2-.03,F2,-12.1,.1).box('deck',-10.1,2.1,F2-.03,F2,1.1,2.5).box('deck',6.1,12.1,F2-.03,F2,-15.1,-7.9);
const rail = (x1,z1,x2,z2) => { const h = z1 === z2, e = .02; h ? sl.box('rail',x1,x2,F2,F2+1,z1-e,z1+e).box('frame',x1,x2,F2+1,F2+1.05,z1-.03,z1+.03) : sl.box('rail',x1-e,x1+e,F2,F2+1,z1,z2).box('frame',x1-.03,x1+.03,F2+1,F2+1.05,z1,z2); };
rail(-10.1,2.5,2.1,2.5); rail(-10.1,1.2,-10.1,2.5); rail(2.1,1.2,2.1,2.5); rail(2.2,.1,6.1,.1); rail(6.1,-7.9,6.1,.1); rail(6.1,-7.9,12.1,-7.9); rail(12.1,-15.1,12.1,-7.9); rail(6.1,-15.1,12.1,-15.1); rail(6.1,-15.1,6.1,-12.1); rail(2.2,-12.1,6.1,-12.1);
sofa(sl,'sand',7,10,-14.3,-13.4,F2,'n'); sofa(sl,'sand',10,10.9,-14.3,-11.5,F2,'e'); sl.box('wood',7.8,9.2,F2+.3,F2+.36,-12.7,-11.9).box('wood',8.3,8.7,F2,F2+.3,-12.5,-12.1);
for (const [x,z] of [[2.8,-.5],[5.5,-.5],[5.5,-11.5],[11.4,-8.6],[6.8,-8.6]]) sl.cyl('teal',x,F2,F2+.6,z,.24,.34);
/* --- 2-qavat ichi --- */
for (const [n,x1,z1,x2,z2] of ROOMS[2]) { const k = /Hammom/.test(n) ? 'floorT' : 'oak'; if (n === 'Hol') { in2.box(k,x1,STAIR.x1,F2-.03,F2,z1,z2).box(k,STAIR.x1,x2,F2-.03,F2,z1,STAIR.z1).box(k,STAIR.x1,x2,F2-.03,F2,STAIR.z2,z2); } else in2.box(k,x1,x2,F2-.03,F2,z1,z2); }
in2.box('rail',STAIR.x1-.02,STAIR.x1+.02,F2,F2+.95,STAIR.z1,STAIR.z2).box('wood',STAIR.x1-.04,STAIR.x1+.04,F2+.95,F2+1,STAIR.z1,STAIR.z2);
in2.box('cream',-9.2,-4.8,F2,F2+.025,-2.8,.4); bed({box(m,a,b,c,d,e,f) { in2.box(m,-4.18-f,-4.18-e,c,d,a,b); return this; }},-1.2,0,F2,1.9,'teal'); for (const z of [-2.75,-.1]) in2.box('wood',-4.55,-4.1,F2,F2+.45,z,z+.45);
bed(in2,-9.1,-10.7,F2,1.1,'blue'); bed(in2,-7.2,-10.7,F2,1.1,'red'); in2.box('wood',-5.9,-4.3,F2+.68,F2+.74,-10.8,-10.2).box('wood',-9.7,-8,F2,F2+1.9,-7.95,-7.6); chair(in2,-5.1,-9.8,F2,Math.PI);
bed(in2,1,-2.7,F2,1.2,'sand'); in2.box('wood',-3.8,-3.2,F2+.68,F2+.74,-2,-.4).box('teal',-2.4,-.4,F2,F2+.025,-1.8,.2); chair(in2,-2.8,-1.2,F2,-Math.PI/2);
in2.box('wood',-6.8,-4.2,F2,F2+2.1,-7.35,-6.8).box('wood',-6.85,-6.4,F2,F2+2.1,-6.8,-5);
in2.box('line',-9.8,-8,F2,F2+.55,-7.3,-6.5).box('water',-9.65,-8.15,F2+.5,F2+.57,-7.15,-6.65).box('line',-9.7,-9.1,F2,F2+.42,-5.7,-5.3).box('wood',-7.6,-7.15,F2,F2+.8,-6.1,-5);
in2.box('line',1.1,1.8,F2,F2+.55,-5.1,-3.3).box('wood',-.6,.3,F2,F2+.8,-3.5,-3.1).box('wood',-.85,-.5,F2,F2+2.1,-9.7,-5.6); sofa(in2,'teal',.2,1.6,-6.5,-5.6,F2,'s');

/* --- Tom --- */
roof.box('white',-11,3,TOP+.06,TOP+.4,-12,2.9).box('wood',-10.95,2.95,TOP,TOP+.06,-11.95,2.85).box('dark',-10.6,2.6,TOP+.4,TOP+.43,-11.6,2.5);
for (let i = 0; i < 6; i++) for (let j = 0; j < 3; j++) { roof.add(new T.BoxGeometry(1.75,.05,1.15),'solar',-8.9+i*1.82,TOP+.8,-7+j*2.6,0,.3); roof.box('steel',-9+i*1.82,-8.95+i*1.82,TOP+.43,TOP+.92,-7.4+j*2.6,-7.35+j*2.6); }
roof.box('steel',-.2,1,TOP+.43,TOP+1,-10,-9.2);
/* Ko'cha tomondagi yog'och panjara va 2-qavat qoplamasi, ayvon ustunlari */
f2.box('lattice',-3.9,-1.1,F2+.02,F2+2.95,-11.5,-11.47).box('wood',-4,-3.88,F2,TOP,-11.55,-11.15).box('wood',-1.12,-1,F2,TOP,-11.55,-11.15);
f2.box('wood',-4.65,-3.25,F2,TOP,1.15,1.22).box('wood',2.15,2.22,F2,TOP,-6.8,-5.1);
f1.box('tile',-.55,-.1,F1,F1+H1,-12.22,-12.15).box('tile',-2.9,-2.45,F1,F1+H1,-12.22,-12.15);
sl.box('white',-3.4,.4,F1+H1-.12,F1+H1+.05,-14,-12.2); for (const x of [-3.2,.2]) sl.cyl('wood',x,.3,F1+H1-.12,-13.8,.1);
yard.box('stone',-3.4,.4,0,.3,-14,-12.2).box('stone',-3.4,.4,0,.15,-14.4,-14);

/* --- Hovli --- */
yard.box('base',-16,16,-1.3,-.35,-26,21).box('soil',-15.6,15.6,-.35,-.05,-25.6,6.1).box('soil',-15.6,15.6,-.35,-.05,10.3,20.6).box('soil',-15.6,-9.1,-.35,-.05,6.1,10.3).box('soil',1.1,15.6,-.35,-.05,6.1,10.3);
yard.box('asphalt',-15.6,15.6,-.05,0,-25.6,-21.8).box('pave',-15.6,15.6,-.05,.06,-21.7,-20.2); for (let i = 0; i < 8; i++) yard.box('line',-14.6+i*4,-12.8+i*4,0,.01,-23.8,-23.65);
yard.box('grass',-15.6,15.6,-.05,.02,-20.2,5.9).box('grass',-15.6,-9.05,-.05,.02,5.9,10.6).box('grass',1.05,15.6,-.05,.02,5.9,10.6).box('grass',-15.6,15.6,-.05,.02,10.6,20.6);
const pv = (x1,x2,z1,z2,k = 'pave') => yard.box(k,x1,x2,0,.06,z1,z2);
pv(6,12,-20.2,-15); pv(-2.5,-.5,-20.2,-14); pv(6.2,10,-8,5); pv(2,3.5,5,19.5); pv(3.5,14.5,8.7,9.5);
yard.box('deck',-10,6.2,0,.36,.2,5).box('deck',-10,6.2,0,.18,5,5.4);
// hovuz
pv(-10,-9,5.4,11); pv(1,2,5.4,11); pv(-9,1,5.4,6.2); pv(-9,1,10.2,11);
yard.box('tile',-9.05,1.05,-.34,-.3,6.15,10.25).box('tile',-9.1,-9,-.34,.05,6.1,10.3).box('tile',1,1.1,-.34,.05,6.1,10.3).box('tile',-9,1,-.34,.05,6.1,6.2).box('tile',-9,1,-.34,.05,10.2,10.3).box('water',-9,1,-.1,-.06,6.2,10.2);
for (const x of [-8,-6,-1.2]) { yard.add(new T.BoxGeometry(.7,.1,1.3),'cream',x,.42,12.1-.6); yard.add(new T.BoxGeometry(.7,.1,.75),'cream',x,.62,12.45,0,-.6); yard.box('wood',x-.35,x+.35,.06,.36,11,12.4); }
// terrasa stoli, divani
sofa(yard,'cream',-9.4,-6.4,1,1.9,.36,'n'); sofa(yard,'cream',-9.6,-8.7,1.9,4,.36,'w'); yard.box('wood',-8,-6.6,.66,.72,2.6,3.4).box('wood',-7.6,-7,.36,.66,2.8,3.2);
yard.box('wood',1.2,4.4,1.05,1.12,2.1,3.2).box('wood',1.5,1.6,.36,1.05,2.3,3).box('wood',4,4.1,.36,1.05,2.3,3); for (let i = 0; i < 4; i++) { chair(yard,1.7+i*.75,1.8,.36,0,'oak'); chair(yard,1.7+i*.75,3.5,.36,Math.PI,'oak'); }
// tokli ayvon
for (const x of [.3,5.7]) for (const z of [.7,4.7]) shade.box('wood',x-.08,x+.08,.36,3,z-.08,z+.08);
for (const z of [.7,4.7]) shade.box('wood',0,6,3,3.18,z-.07,z+.07); for (let i = 0; i < 13; i++) shade.box('wood',.1+i*.47,.18+i*.47,3.18,3.3,.3,5.1);
// so'ri
const SX = 12.25, SZ = 3.5; yard.box('stone',SX-2.2,SX+2.2,0,.12,SZ-2.4,SZ+2.4); for (const i of [-1,1]) for (const j of [-1,1]) shade.cyl('wood',SX+i*1.7,.12,2.7,SZ+j*1.8,.09); 
yard.box('wood',SX-1.6,SX+1.6,.45,.58,SZ-1.7,SZ+1.7); for (const i of [-1,1]) for (const j of [-1,1]) yard.cyl('wood',SX+i*1.4,.12,.45,SZ+j*1.5,.08);
yard.box('red',SX-1.5,SX+1.5,.58,.68,SZ-1.6,SZ-.9).box('red',SX-1.5,SX+1.5,.58,.68,SZ+.9,SZ+1.6).box('blue',SX+.85,SX+1.5,.58,.68,SZ-.9,SZ+.9).box('wood',SX-.6,SX+.6,.9,.96,SZ-.5,SZ+.5).cyl('wood',SX,.58,.9,SZ,.08); yard.cyl('teal',SX-.2,.96,1.08,SZ,.08).cyl('cream',SX+.2,.96,1,SZ+.15,.16);
yard.box('wood',SX-1.6,SX+1.6,.95,1,SZ-1.72,SZ-1.67).box('wood',SX-1.6,SX+1.6,.95,1,SZ+1.67,SZ+1.72).box('wood',SX+1.55,SX+1.6,.95,1,SZ-1.7,SZ+1.7); for (let i = 0; i < 9; i++) for (const j of [-1,1]) yard.box('wood',SX-1.58+i*.38,SX-1.54+i*.38,.58,.95,SZ+j*1.69-.02,SZ+j*1.69+.02);
shade.add(new T.ConeGeometry(3.35,1.3,4,1),'wood',SX,3.35,SZ,Math.PI/4).box('wood',SX-2.05,SX+2.05,2.66,2.76,SZ-2.05,SZ+2.05);
// yozgi oshxona, tandir
yard.box('pave',10,14.5,0,.08,-6,-1).box('tile',14.3,14.45,.08,2.5,-5.8,-1.2).box('brick',13.5,14.3,.08,.95,-5.6,-2.9).box('stone',13.4,14.3,.95,1.02,-5.7,-2.8).box('frame',13.6,14.1,1.02,1.1,-4.8,-4);
yard.cyl('clay',13.5,.08,1.15,-2,.62,.42).cyl('frame',13.5,1.13,1.16,-2,.3); for (const [x,z] of [[10.3,-5.7],[10.3,-1.3]]) shade.box('wood',x-.08,x+.08,.08,2.6,z-.08,z+.08);
shade.add(new T.BoxGeometry(4.9,.14,5.3),'dark',12.3,2.72,-3.5,0,0,-.05); yard.box('wood',11,11.9,.8,.87,-4.5,-2.5).box('wood',11.35,11.55,.08,.8,-3.7,-3.3); for (const z of [-4.1,-3.5,-2.9]) { chair(yard,10.75,z,.08,Math.PI/2,'oak'); chair(yard,12.2,z,.08,-Math.PI/2,'oak'); }
// tomorqa: egatlar va issiqxona
for (let j = 0; j < 3; j++) for (let i = 0; i < 2; i++) { const x = 4.3+i*2.7, z = 12.9+j*2.2; yard.box('wood',x,x+2.2,0,.38,z,z+1.4).box('soil',x+.06,x+2.14,.1,.4,z+.06,z+1.34); }
yard.box('pave',10.4,14,0,.1,12.9,18.9); { const arch = (z) => yard.add(new T.TorusGeometry(1.7,.04,6,20,Math.PI),'line',12.2,.6,z); for (let i = 0; i < 6; i++) { arch(13.1+i*1.12); for (const s of [-1,1]) yard.box('line',12.2+s*1.7-.04,12.2+s*1.7+.04,0,.6,13.06+i*1.12,13.14+i*1.12); } yard.add(new T.CylinderGeometry(1.7,1.7,5.6,24,1,true,-Math.PI/2,Math.PI),'rail',12.2,.6,15.9,0,-Math.PI/2).box('rail',10.49,10.51,.1,.6,13.1,18.7).box('rail',13.89,13.91,.1,.6,13.1,18.7); for (const x of [11.1,13.1]) yard.box('soil',x-.4,x+.4,.1,.3,13.3,18.5); }
// devor va darvoza
const fence = (x1,x2,z1,z2,h) => yard.box('brick',x1,x2,0,.5,z1,z2).box('white',x1+.04,x2-.04,.5,h,z1+.04,z2-.04).box('dark',x1-.05,x2+.05,h,h+.08,z1-.05,z2+.05);
fence(-15.15,-14.9,-20,20,1.9); fence(14.9,15.15,-20,20,1.9); fence(-15.15,15.15,19.9,20.15,1.9); fence(-15.15,-2.6,-20.15,-19.9,1.9); fence(-.4,5.9,-20.15,-19.9,1.9); fence(12.1,15.15,-20.15,-19.9,1.9);
for (const x of [-2.8,-.2,5.8,12.2]) yard.box('brick',x-.25,x+.25,0,2.4,-20.25,-19.8).box('dark',x-.3,x+.3,2.4,2.5,-20.3,-19.75).box('lamp',x-.1,x+.1,2.5,2.75,-20.12,-19.93);
yard.box('wood',-2.55,-.45,.1,2.1,-20.08,-19.98).box('wood',6.05,11.95,.1,2.2,-20.08,-19.98).box('lattice',6.05,11.95,1.5,2.2,-20.12,-20.11); for (const x of [-12.5,-9.5,-6.5,-4]) yard.box('lattice',x-.7,x+.7,.6,1.8,-20.18,-20.17);
// mashinalar
const car = (p, c, x, z, y, a) => { const s = new T.Shape(); [[-2.2,.3],[-2.25,.75],[-2,.98],[-1.35,1.02],[-.7,1.48],[.75,1.5],[1.45,1.05],[2.1,.92],[2.25,.6],[2.2,.3]].forEach((q,i) => i ? s.lineTo(...q) : s.moveTo(...q)); const g = new T.ExtrudeGeometry(s,{depth:1.56,bevelSize:.1,bevelThickness:.1,bevelSegments:2}); g.translate(0,0,-.78); p.add(g,c,x,y,z,a);
  const w = new T.Shape(); [[-1.2,1.04],[-.66,1.41],[.7,1.43],[1.25,1.06]].forEach((q,i) => i ? w.lineTo(...q) : w.moveTo(...q)); const gw = new T.ExtrudeGeometry(w,{depth:1.8,bevelEnabled:false}); gw.translate(0,0,-.9); p.add(gw,'frame',x,y,z,a);
  for (const i of [-1.4,1.4]) for (const j of [-.8,.8]) { const t = new T.CylinderGeometry(.34,.34,.22,18); t.rotateX(Math.PI/2); t.translate(i,.34,j); p.add(t,'tyre',x,y,z,a); } };
car(yard,'car2',-7,-23,0,0); car(in1,'car',7.7,-11.4,F1,Math.PI/2); car(in1,'car2',10.3,-11.4,F1,Math.PI/2);
// bog' chiroqlari
const lamps = [[-3.1,-16.5],[.1,-16.5],[1.6,12.2],[3.9,11],[-10.6,5.8],[2.5,6.4],[9.6,7.4],[-12.5,-4]]; for (const [x,z] of lamps) yard.cyl('frame',x,0,.75,z,.05).cyl('lamp',x,.75,.95,z,.1);
for (const x of [-9,-6,-3,0]) sl.box('lamp',x-.1,x+.1,F1+H1-.08,F1+H1-.05,1.4,1.6);

/* --- O'simliklar --- */
const leafG = new T.IcosahedronGeometry(1,1); { const p = leafG.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 1+.16*Math.sin(x*9+y*5)*Math.cos(z*8); p.setXYZ(i,x*k,y*k,z*k); } leafG.computeVertexNormals(); }
const blobs = [], grapes = [], pots = [], deco = [];
const leaf = (list, x, y, z, s, h, sa, l, fy = .8) => list.push([x,y,z,s,s*fy,new T.Color().setHSL(h/360,sa/100,l/100,T.SRGBColorSpace)]);
function tree(x, z, h, r, hue, fruit) { yard.cyl('wood',x,0,h*.62,z,.05+r*.06,.04+r*.03,8); for (let i = 0; i < 3; i++) yard.add(new T.CylinderGeometry(.03,.06,r*1.1,6),'wood',x+Math.cos(i*2.1)*r*.3,h*.6,z+Math.sin(i*2.1)*r*.3,-i*2.1,0,-.7);
  const n = 46+r*26|0; for (let i = 0; i < n; i++) { const a = rnd()*6.283, v = rr(-.75,1), q = Math.sqrt(1-v*v)*rr(.62,1), X = x+Math.cos(a)*q*r, Y = h*.72+v*r*.78, Z = z+Math.sin(a)*q*r; leaf(blobs,X,Y,Z,r*rr(.2,.31),hue+rr(-7,7),rr(36,50),26+v*6+rr(0,7)); if (fruit && i%2) deco.push([x+Math.cos(a)*q*r*1.17,Y,z+Math.sin(a)*q*r*1.17,.1,fruit]); } }
const archa = (x, z, h) => { for (let i = 0; i < 26; i++) { const t = i/25, r = .55*Math.sin(Math.PI*(.18+t*.8)), a = i*2.4; leaf(blobs,x+Math.cos(a)*r*.45,.35+t*h,z+Math.sin(a)*r*.45,.14+r*.55,122+rr(-6,6),rr(28,36),rr(19,25),1.3); } };
const bush = (x, z, s, h = 100, l = 30) => { for (let i = 0; i < 5; i++) leaf(blobs,x+rr(-.5,.5)*s,s*rr(.3,.6),z+rr(-.5,.5)*s,s*rr(.38,.55),h+rr(-8,8),42,l+rr(-4,6)); };
const flowers = (x1,x2,z1,z2,n,cs) => { for (let i = 0; i < n; i++) { const x = rr(x1,x2), z = rr(z1,z2), y = rr(.22,.42); leaf(blobs,x,y*.45,z,rr(.11,.18),105,40,31,1.2); deco.push([x,y,z,rr(.055,.1),cs[rnd()*cs.length|0]]); } };
tree(-12.9,-16.6,4.8,1.7,92); tree(-13,2.4,5.2,1.7,98); tree(4.4,-17.9,3.1,.95,84); tree(13.3,8.4,4.4,1.4,90);
const O = '#f59a23', G = '#c3182b', P = '#d6453d'; [[-12.6,14,O],[-8.9,14.2,G],[-5.2,13.9,O],[-1.5,14.1,P],[-12.3,17.8,G],[-8.6,17.9,P],[-4.9,17.7,G],[-1.2,18,O]].forEach(([x,z,c],i) => tree(x+rr(-.2,.2),z,3.2+rr(-.2,.5),1.25+rr(-.1,.15),82+i%3*9,c));
for (const z of [-10,-7.9,-5.8]) archa(-13.6,z,4.2); for (const x of [13.7]) for (const z of [-18,-15.7,-13.4,-11.1]) archa(x,z,3.8); archa(-3.9,-18.8,2.6); archa(.9,-18.8,2.6);
for (let x = -9.4; x < -3.9; x += .62) bush(x,-12.9,.55); for (let z = 5.6; z < 11; z += .6) bush(-13.9,z,.7,108,27); for (let x = -14; x < 14; x += .75) bush(x,19.3,.6,110,26);
for (let z = -18; z < 18; z += 2.2) bush(-14.4,z,.5,96,30);
const red = ['#d8264c','#f2557a','#fff1f1'], mix = ['#ffcf33','#ff7f50','#ffffff','#b060d0']; flowers(-9.6,-3.8,-14.4,-13.4,110,red); flowers(.7,5.6,-14.6,-12.9,110,mix); flowers(-3.4,-2.8,-19.4,-14.6,50,red); flowers(-.2,.4,-19.4,-14.6,50,red); flowers(-11,-10.3,.4,10.8,110,mix); flowers(3.8,9.3,5.5,8.3,130,red.concat(mix)); flowers(-14.4,1.6,12.7,13.2,110,mix); flowers(-11.3,-10.4,-11.8,0,90,red);
for (let j = 0; j < 3; j++) for (let i = 0; i < 2; i++) for (let a = 0; a < 7; a++) for (let b = 0; b < 4; b++) { const x = 4.55+i*2.7+a*.28, z = 13.15+j*2.2+b*.3; leaf(blobs,x,.48,z,.13,[95,80,120][j]+i*12,48,34+i*6,1.1); if (i === j%2) deco.push([x+.06,.6,z,.05,[G,O,'#ffe14d'][j]]); }
for (const x of [11.1,13.1]) for (let z = 13.6; z < 18.4; z += .5) { leaf(blobs,x,.7,z,.27,100,45,32,1.7); deco.push([x+.24,.75,z,.07,G]); }
for (let i = 0; i < 260; i++) leaf(grapes,rr(0,6),3.34+rr(-.06,.16),rr(.3,5.1),rr(.16,.32),92+rr(-9,9),45,rr(27,38),.45); const gr = []; for (let i = 0; i < 46; i++) { const x = rr(.3,5.7), z = rr(.6,4.8); for (let k = 0; k < 9; k++) gr.push([x+rr(-.07,.07)*(1-k/12),3.08-k*.04,z+rr(-.07,.07)*(1-k/12),.05,i%3 ? '#5b2a6e' : '#a8c24a']); }
for (const [x,z] of [[2.8,-.5],[5.5,-.5],[5.5,-11.5],[11.4,-8.6],[6.8,-8.6]]) for (let i = 0; i < 8; i++) leaf(pots,x+rr(-.25,.25),F2+rr(.7,1.2),z+rr(-.25,.25),.2,100,42,31);
const leafM = new T.MeshStandardMaterial({roughness:.95}), decoM = new T.MeshStandardMaterial({roughness:.6}), ballG = new T.IcosahedronGeometry(1,1), D = new T.Object3D();
function inst(list, geo, m, parent) { const I = new T.InstancedMesh(geo, m, list.length); list.forEach((b, i) => { const ball = b.length === 5; D.position.set(b[0],b[1],b[2]); D.scale.set(b[3], ball ? b[3] : b[4], b[3]); D.rotation.set(0, ball ? 0 : i*1.7, 0); D.updateMatrix(); I.setMatrixAt(i, D.matrix); I.setColorAt(i, ball ? new T.Color(b[4]) : b[5].clone()); }); I.castShadow = I.receiveShadow = true; I.frustumCulled = false; parent.add(I); }
inst(blobs,leafG,leafM,yard.g); inst(deco,ballG,decoM,yard.g); inst(grapes,leafG,leafM,shade.g); inst(pots,leafG,leafM,sl.g); inst(gr,ballG,decoM,shade.g);
for (const p of [f1,f1c,in1,f2,f2c,sl,in2,roof,yard,shade]) p.done();
const table = new T.Mesh(new T.PlaneGeometry(160,160), new T.ShadowMaterial({opacity:.22})); table.rotation.x = -Math.PI/2; table.position.y = -1.31; table.receiveShadow = true; scene.add(table);

/* ---------- Yorug'lik ---------- */
const sun = new T.DirectionalLight('#fff',3); sun.castShadow = true; sun.shadow.mapSize.set(matchMedia('(max-width:760px)').matches ? 2048 : 4096, matchMedia('(max-width:760px)').matches ? 2048 : 4096); Object.assign(sun.shadow.camera,{left:-32,right:32,top:32,bottom:-32,near:10,far:160}); sun.shadow.bias = -.0004; sun.shadow.normalBias = .04; scene.add(sun, sun.target);
const hemi = new T.HemisphereLight('#dff1ff','#9a8f74',.7); scene.add(hemi);
const pts = [[-6,2.6,-2,1],[2,2.6,-2,1],[-7,2.6,-9,.8],[-7,F2+2.2,-1.5,.9],[-1,F2+2.2,-1,.8],[-2,F2+2.2,-9,.8],[3,2.7,3,.7],[12.2,2.3,3.5,.7],[12,2.3,-3.4,.6],[-1.5,2.7,-13.4,.6]].map(([x,y,z,k]) => { const l = new T.PointLight('#ffb765',0,9,1.6); l.position.set(x,y,z); l.k = k; scene.add(l); return l; });
{ const es = new T.Scene(), c = tex(16,256,(g,w,h) => { const q = g.createLinearGradient(0,0,0,h); [[0,'#8fc4e8'],[.45,'#e9f4f8'],[.52,'#e8dcc4'],[1,'#7f7a62']].forEach(a => q.addColorStop(...a)); g.fillStyle = q; g.fillRect(0,0,w,h); }); const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; es.add(new T.Mesh(new T.SphereGeometry(50,24,16), new T.MeshBasicMaterial({map:t,side:T.BackSide}))); const pm = new T.PMREMGenerator(R); scene.environment = pm.fromScene(es).texture; }
const mats = [...Object.values(mat), leafM, decoM];
const sky = [[6,'#f6b58a','#ffe3bd'],[8,'#9fd3ea','#e8f6f8'],[16.5,'#8fcbe6','#dff2f5'],[18.6,'#f0a06c','#ffe0a8'],[19.6,'#40527f','#d98a72'],[21,'#0b1c33','#23405c'],[22,'#0a182c','#1c3550']];
const clamp = (v,a,b) => Math.min(b,Math.max(a,v)), smooth = (a,b,v) => { v = clamp((v-a)/(b-a),0,1); return v*v*(3-2*v); };
function setHour(h) {
  const t = (h-5.4)/14, el = Math.sin(clamp(t,0,1)*Math.PI), day = smooth(.02,.45,el), dusk = 1-smooth(18.6,19.8,h), night = smooth(18,20,h) + (1-smooth(6,7,h))*.6;
  const az = Math.PI*(.02+t*.96); // sharq → janub → g'arb
  if (dusk > .05) { sun.position.set(Math.cos(az)*70, 10+el*62, Math.sin(az)*46+6); sun.color.set('#ff9a52').lerp(new T.Color('#fff4e2'), day); sun.intensity = (1.2+day*1.55)*dusk; } else { sun.position.set(40,60,30); sun.color.set('#8fb2ff'); sun.intensity = .38; }
  hemi.intensity = .14+.42*day; mats.forEach(m => m.envMapIntensity = .1+.55*day);
  const n = clamp(night,0,1); mat.glass.emissiveIntensity = n*.5; mat.glass.opacity = .34+n*.1; mat.lamp.emissiveIntensity = n*3; mat.water.emissiveIntensity = n*.55; pts.forEach(l => l.intensity = l.k*n*2.4); R.toneMappingExposure = .86+n*.55;
  let i = 0; while (i < sky.length-2 && h > sky[i+1][0]) i++; const k = clamp((h-sky[i][0])/(sky[i+1][0]-sky[i][0]),0,1), mixc = j => '#'+new T.Color(sky[i][j]).lerp(new T.Color(sky[i+1][j]),k).getHexString();
  stage.style.background = `linear-gradient(${mixc(1)},${mixc(2)})`; stage.classList.toggle('night', h > 19.2);
  $('ho').textContent = `${String(h|0).padStart(2,'0')}:${String(Math.round(h%1*60)).padStart(2,'0')}`; R.shadowMap.needsUpdate = true; draw();
}

/* ---------- Kamera va boshqaruv ---------- */
const ctl = new T.OrbitControls(cam, R.domElement); Object.assign(ctl,{enableZoom:false,enablePan:false,maxPolarAngle:1.48,minPolarAngle:.02,rotateSpeed:.7}); R.domElement.style.touchAction = 'pan-y';
const st = {mode:0, view:'garden', hour:15};
const views = {garden:[[33,26.5,47],[0,.3,-1]], street:[[-25,15.5,-53],[0,1.2,-4]], top:[[0,112,-1.4],[0,0,-2.4]], floor:[[2.5,40,10.5],[.6,0,-5.4]]};
let labels = [], pend = 0, fly = 0, zoom = 1;
const fit = v => { const [p,t] = views[v].map(a => new T.Vector3(...a)), a = cam.aspect, need = v === 'floor' ? 1.05 : v === 'top' ? .78 : 1.6; return [p.sub(t).multiplyScalar(Math.max(1, need/a)/zoom).add(t), t]; };
function setLabels() { const top = st.view === 'top' && !st.mode; labels = (st.mode ? ROOMS[st.mode].map(r => [r[0], `${uz(area(r))} m²`, /^Hol/.test(r[0]) && st.mode === 1 ? -1.6 : (r[1]+r[3])/2, st.mode === 2 ? F2+1 : F1+1, (r[2]+r[4])/2]) : top ? YARD.map(y => [y[0],'',y[1],y[0] === 'Uy' ? 7.5 : 2.5,y[2]]) : []).map(([n,a,x,y,z]) => { const d = document.createElement('div'); d.textContent = n; if (a && stage.clientWidth > 620) { const s = document.createElement('small'); s.textContent = a; d.append(s); } return {d, v:new T.Vector3(x,y,z)}; }); $('labs').replaceChildren(...labels.map(l => l.d)); }
function draw() { if (!pend) pend = requestAnimationFrame(() => { pend = 0; R.render(scene, cam); const w = stage.clientWidth, h = stage.clientHeight; for (const l of labels) { const v = l.v.clone().project(cam); l.d.style.transform = `translate(${(v.x+1)/2*w}px,${(1-v.y)/2*h}px) translate(-50%,-50%)`; } }); }
function go(v, quick) { cancelAnimationFrame(fly); const [p,t] = fit(v), s0 = new T.Spherical().setFromVector3(cam.position.clone().sub(ctl.target)), s1 = new T.Spherical().setFromVector3(p.clone().sub(t)), t0 = ctl.target.clone(); let d = s1.theta-s0.theta; d -= Math.round(d/(2*Math.PI))*2*Math.PI;
  const at = k => { const s = new T.Spherical(s0.radius+(s1.radius-s0.radius)*k, s0.phi+(s1.phi-s0.phi)*k, s0.theta+d*k); ctl.target.copy(t0).lerp(t,k); cam.position.setFromSpherical(s).add(ctl.target); ctl.update(); draw(); };
  if (quick || still) return at(1); const b = performance.now(); const step = n => { const k = clamp((n-b)/1100,0,1); at(k*k*(3-2*k)); if (k < 1) fly = requestAnimationFrame(step); }; fly = requestAnimationFrame(step); }
function apply(quick) { const m = st.mode; f1.g.visible = m !== 1; f1c.g.visible = m === 1; sl.g.visible = m !== 1; in2.g.visible = m !== 1; f2.g.visible = m === 0; f2c.g.visible = m === 2; roof.g.visible = m === 0; shade.g.visible = true;
  for (const b of $('mode').children) b.setAttribute('aria-pressed', +b.dataset.v === m); for (const b of $('view').children) b.setAttribute('aria-pressed', b.dataset.v === st.view && !m);
  stage.classList.toggle('flat', !!m || st.view === 'top'); setLabels(); R.shadowMap.needsUpdate = true; go(m ? 'floor' : st.view, quick); draw(); }
$('mode').onclick = e => { const b = e.target.closest('button'); if (b) { st.mode = +b.dataset.v; zoom = 1; apply(); } };
$('view').onclick = e => { const b = e.target.closest('button'); if (b) { st.view = b.dataset.v; st.mode = 0; zoom = 1; apply(); } };
$('hour').oninput = e => setHour(st.hour = +e.target.value);
const zm = k => { const o = clamp(zoom*k,.6,3); cam.position.sub(ctl.target).multiplyScalar(zoom/o).add(ctl.target); zoom = o; ctl.update(); draw(); }; $('zi').onclick = () => zm(1.25); $('zo').onclick = () => zm(.8);
ctl.addEventListener('change', draw); ctl.addEventListener('start', () => cancelAnimationFrame(fly));
function size() { const w = stage.clientWidth, h = stage.clientHeight; R.setSize(w,h); cam.aspect = w/h; cam.setViewOffset(w,h,w < 760 ? 0 : -w*.05,h*(w < 760 ? .07 : .015),w,h); cam.updateProjectionMatrix(); setLabels(); go(st.mode ? 'floor' : st.view, true); }
cam.position.set(27,21,41);
const start = d => { if (d && 'hour' in d) Object.assign(st, d); $('hour').value = st.hour; $('load').remove(); setHour(st.hour); apply(true); const ro = new ResizeObserver(size); ro.observe(stage); };
const hot = self.claude?.hot; hot?.snapshot?.(() => ({...st})); hot?.ready ? hot.ready(start) : start(hot?.data);
}
}
