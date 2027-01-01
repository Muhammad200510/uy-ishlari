import re
src='/home/user/uy-ishlari/uy-maketi/'
s=open(src+'maket.js').read()
def R(a,b,n=1):
    global s
    assert a in s,a
    s=s.replace(a,b) if n==0 else s.replace(a,b,n)
s='window.REC={prim:[],tree:[],archa:[],bush:[],flowers:[],tex:{}};let SOFT=0;\n'+s
# hi-res textures
R("c.width = w; c.height = h; draw(c.getContext('2d'), w, h);","const HQ=w>=256?4:1; c.width = w*HQ; c.height = h*HQ; const g0=c.getContext('2d'); g0.scale(HQ,HQ); draw(g0, w, h);")
R("if (k === 'G') {","if (k==='d' && t==='i') { b('wood', a+.03, c-.03, 0, hi-.03, .05); b('frame', a, a+.03, 0, hi, .18); b('frame', c-.03, c, 0, hi, .18); b('frame', a, c, hi-.03, hi, .18); b('steel', c-.16, c-.06, 1, 1.03, .14); } if (k === 'G') {")
R("p.box(c,x1,x2,y+.08,y+.42,z1,z2); const t","p.box(c,x1+.02,x2-.02,y+.08,y+.4,z1+.02,z2-.02); const t")
R("constructor() {","constructor(n) { this.n = n;")
R("if (!this.m.has(m))","REC.prim.push([this.n,m,SOFT,Array.from(geo.attributes.position.array,v=>+v.toFixed(4))]); if (!this.m.has(m))")
s=re.sub(r"(\w+) = new Part\(\)",r"\1 = new Part('\1')",s)
R("sofa = (p, c, x1, x2, z1, z2, y, back) => {","sofa = (p, c, x1, x2, z1, z2, y, back) => { SOFT=1; try {")
R("if (back.includes('e')) p.box(c,x2-t,x2,y+.3,y+.82,z1,z2); };","if (back.includes('e')) p.box(c,x2-t,x2,y+.3,y+.82,z1,z2); {const bw=back.includes('w')?t:0,be=back.includes('e')?t:0,bn=back.includes('n')?t:0,bs=back.includes('s')?t:0,X=x2-be-x1-bw,Z=z2-bs-z1-bn,nx=Math.max(1,Math.round(X/.85)),nz=Math.max(1,Math.round(Z/.85));for(let i=0;i<nx;i++)for(let j=0;j<nz;j++)p.box(c,x1+bw+X*i/nx+.01,x1+bw+X*(i+1)/nx-.01,y+.4,y+.56,z1+bn+Z*j/nz+.01,z1+bn+Z*(j+1)/nz-.01);} } finally { SOFT=0; } };")
R("w, c, flip) => {","w, c, flip) => { SOFT=2; try {")
R("p.box('line',x+.06,x+w/2-.1,y+.5,y+.62,...a(.12,.55)); };","p.box('line',x+.06,x+w/2-.1,y+.5,y+.62,...a(.12,.55)); } finally { SOFT=0; } };")
R("function tree(x, z, h, r, hue, fruit) {","function tree(x, z, h, r, hue, fruit) { REC.tree.push([x,z,h,r,hue,fruit||'']); return;")
R("const archa = (x, z, h) => {","const archa = (x, z, h) => { REC.archa.push([x,z,h]); return;")
R("const bush = (x, z, s, h = 100, l = 30) => {","const bush = (x, z, s, h = 100, l = 30) => { REC.bush.push([x,z,s]); return;")
R("const flowers = (x1,x2,z1,z2,n,cs) => {","const flowers = (x1,x2,z1,z2,n,cs) => { REC.flowers.push([x1,x2,z1,z2,n,cs]); return;")
R("const car = (p, c, x, z, y, a) => {","const car = (p, c, x, z, y, a) => { return;")
R("/* ---------- Yorug'lik","REC.tex={brick:cBrick,wood:cWood,deck:cDeck,pave:cPave,tile:cTile,lattice:cLattice}; REC.blobs=blobs.map(b=>b.slice(0,5)); REC.deco=deco; REC.gr=gr;\n/* ---------- Yorug'lik")
open('r/m.js','w').write(s)
