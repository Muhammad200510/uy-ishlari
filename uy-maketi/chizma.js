// A3 (420 × 297 mm) chizma varaqlari. Hammasi reja.js dagi devor va xonalardan hisoblanadi.
const CHIZMA = (() => {
  const F2 = 3.5, TOP = 6.5, ROOF = 6.9, GR = -.45;            // balandliklar: 1-qavat poli = 0
  const mm = v => Math.round(v*1000), n1 = v => uz(Math.round(v*10)/10), lev = v => (v > 0 ? '+' : v < 0 ? '−' : '±') + Math.abs(v).toFixed(3).replace('.', ',');
  const ln = (x1,y1,x2,y2,w=.18,c='#111',d='') => `<path d="M${x1} ${y1}L${x2} ${y2}" stroke="${c}" stroke-width="${w}" fill="none"${d && ` stroke-dasharray="${d}"`}/>`;
  const rc = (x,y,w,h,f='none',s='#111',k=.18,d='') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" stroke="${s}" stroke-width="${k}"${d && ` stroke-dasharray="${d}"`}/>`;
  const tx = (x,y,t,s=3,a='middle',w=400,r=0) => `<text x="${x}" y="${y}" font-size="${s}" text-anchor="${a}" font-weight="${w}"${r ? ` transform="rotate(${r} ${x} ${y})"` : ''}>${t}</text>`;
  const defs = `<defs><pattern id="hb" width="4" height="2" patternUnits="userSpaceOnUse"><path d="M0 0H4M0 1H4M1 0V1M3 1V2" stroke="#b79a6c" stroke-width=".1"/></pattern><pattern id="hw" width="1.4" height="4" patternUnits="userSpaceOnUse"><path d="M0 0V4" stroke="#8a5630" stroke-width=".15"/></pattern><pattern id="hc" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V1.6" stroke="#111" stroke-width=".16"/></pattern><pattern id="hg" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V3" stroke="#777" stroke-width=".14"/></pattern></defs>`;
  const sheet = (no, title, scale, body) => `<svg viewBox="0 0 420 297" role="img" aria-label="${title}" font-family="'Golos Text',Arial,sans-serif" fill="#111">${defs}<rect width="420" height="297" fill="#fff"/>${rc(20,5,395,287,'none','#111',.6)}${body}
    ${rc(285,268,130,24,'#fff','#111',.5)}${ln(285,280,415,280)}${ln(370,268,370,292)}${ln(392,280,392,292)}${tx(288,275.5,'12 sotixli hovli uy, 30 × 40 m',3.6,'start',600)}${tx(288,287.5,title,4,'start',600)}${tx(392.5,275.5,'Eskiz loyiha',3.2)}${tx(381,287.5,scale,3.6)}${tx(403.5,287.5,`${no} / 6`,3.6)}</svg>`;
  // o'lcham zanjiri: nuqtalar metrda, o = chizma boshi, k = mm/m
  const dimH = (pts, o, k, y, from) => { let s = ln(o+pts[0]*k-2,y,o+pts[pts.length-1]*k+2,y,.13); pts.forEach((p,i) => { const x = o+p*k; s += ln(x,from,x,y+Math.sign(y-from)*1.5,.1,'#777')+ln(x-1,y+1,x+1,y-1,.3); if (i) s += tx((x+o+pts[i-1]*k)/2,y-1,mm(p-pts[i-1]),(p-pts[i-1])*k < 7 ? 2 : 2.6); }); return s; };
  const dimV = (pts, o, k, x, from) => { let s = ln(x,o+pts[0]*k-2,x,o+pts[pts.length-1]*k+2,.13); pts.forEach((p,i) => { const y = o+p*k; s += ln(from,y,x+Math.sign(x-from)*1.5,y,.1,'#777')+ln(x-1,y+1,x+1,y-1,.3); if (i) s += tx(x-1,(y+o+pts[i-1]*k)/2,mm(p-pts[i-1]),(p-pts[i-1])*k < 7 ? 2 : 2.6,'middle',400,-90); }); return s; };
  const axis = (x,y,t) => `<circle cx="${x}" cy="${y}" r="3.4" fill="#fff" stroke="#111" stroke-width=".25"/>${tx(x,y+1.2,t,3.3)}`;

  // Jihozlar: [x1, z1, x2, z2]
  const FURN = {1:[[-9.75,-10.6,-8.9,-6.4],[-7.6,-10,-6.4,-6.9],[-8.4,-11.8,-5.2,-11.4],[-8.4,-4.2,-5,-3.3],[-9.3,-4.2,-8.4,-1.4],[-7.2,-2.6,-5.6,-1.8],[-4.3,-2.9,-3.4,-1.9],[1,-4.35,5.8,-3.75],[2,-2.85,4.6,-2],[-1.4,-2.5,1,-1.4],[3.9,-6.6,5.5,-5.9],[1.9,-7.85,5.7,-7.5],[3.8,-11.75,5.8,-10.95],[2.3,-11.7,2.7,-11.1],[1.3,-11.8,2,-11.3],[2.3,-8.75,3,-8.15],[3.2,-8.75,3.9,-8.15],[4.1,-8.75,4.8,-8.15],[6.8,-13.7,8.6,-9.2],[9.4,-13.7,11.2,-9.2]],
    2:[[-7.95,-4.2,-6.05,-2.15],[-8.5,-4.3,-8.05,-3.9],[-5.9,-4.3,-5.45,-3.9],[-9.65,-10.7,-8.55,-8.65],[-7.75,-10.7,-6.65,-8.65],[-5.9,-10.8,-4.3,-10.2],[-9.7,-7.95,-8,-7.6],[.4,-2.7,1.6,-.65],[-3.8,-2,-3.2,-.4],[-6.8,-7.35,-4.2,-6.8],[-6.85,-6.8,-6.4,-5],[-9.8,-7.3,-8,-6.5],[-9.7,-5.7,-9.1,-5.3],[-7.6,-6.1,-7.15,-5],[1.1,-5.1,1.8,-3.3],[-.6,-5.15,.3,-4.75],[-.85,-9.7,-.5,-5.6],[.2,-6.5,1.6,-5.6]]};
  const half = (f, r, side) => { const v = side < 2, c = [r[1],r[3],r[2],r[4]][side], m = v ? (r[2]+r[4])/2 : (r[1]+r[3])/2; const w = WALLS[f].find(([x1,z1,x2,z2]) => v ? x1 === x2 && x1 === c && m > z1 && m < z2 : z1 === z2 && z1 === c && m > x1 && m < x2); return !w ? 0 : w[4] === 'i' ? .075 : .15; };
  const net = (f, r) => (r[3]-r[1]-half(f,r,0)-half(f,r,1))*(r[4]-r[2]-half(f,r,2)-half(f,r,3));
  // Deraza va eshik turlari
  const TYPES = []; const typeOf = (o, t) => { const ext = t !== 'i', key = [o[4],o[1],o[2],o[3],ext].join(); let q = TYPES.find(a => a.key === key); if (!q) { q = {key,k:o[4],w:o[1],lo:o[2],h:o[3]-o[2],ext,n:0}; TYPES.push(q); } return q; };
  for (const f of [1,2]) for (const w of WALLS[f]) for (const o of w[5]) if (o[4] !== 'o') typeOf(o,w[4]).n++;
  { let d = 0, e = 0; for (const q of TYPES) q.id = /[ws]/.test(q.k) ? 'D'+(++d) : 'E'+(++e); }

  function plan(f, ox, oy, k) {
    const X = x => ox+x*k, Y = z => oy+z*k; let s = '';
    if (f === 2) s += rc(X(2),Y(-12),4*k,12*k,'none','#555',.2,'2 1')+rc(X(6),Y(-15),6*k,7*k,'none','#555',.2,'2 1')+rc(X(-10),Y(1),12*k,1.5*k,'none','#555',.2)+tx(X(4),Y(-6),'Ochiq terrasa',3,'middle',500)+tx(X(4),Y(-5.5),'90 m² (garaj usti bilan)',2.5)+tx(X(-4),Y(1.9),'Balkon 18 m²',3);
    else s += rc(X(-10),Y(0),16*k,5*k,'none','#555',.2)+tx(X(-4),Y(2.7),'Yozgi terrasa 80 m²',3.2)+rc(X(0),Y(.4),6*k,4.8*k,'none','#3f7d3a',.25,'2 1')+tx(X(3),Y(2.7),'Tokli ayvon',3)+rc(X(-3.4),Y(-14),3.8*k,2*k,'none','#555',.2)+tx(X(-1.5),Y(-12.9),'Ayvoncha',2.5);
    for (const [a,b,c,d] of FURN[f]) s += rc(X(a),Y(b),(c-a)*k,(d-b)*k,'none','#9a9a9a',.14);
    const z0 = f === 1 ? STAIR.z0 : STAIR.z1, st = (STAIR.z2-STAIR.z0)/20; for (let i = 0; i <= 20; i++) { const z = STAIR.z0+i*st; if (z >= z0-.01) s += ln(X(STAIR.x1),Y(z),X(STAIR.x2),Y(z),.13); } s += rc(X(STAIR.x1),Y(z0),1.2*k,(STAIR.z2-z0)*k,'none','#111',.18)+ln(X(-1.6),Y(z0+.15),X(-1.6),Y(STAIR.z2-.2),.2)+`<path d="M${X(-1.6)-1} ${Y(STAIR.z2-.2)-2}l1 2l1 -2" fill="none" stroke="#111" stroke-width=".2"/>`;
    for (const [x1,z1,x2,z2,t,ops] of WALLS[f]) { const h = z1 === z2, L = h ? x2-x1 : z2-z1, w = t === 'i' ? .15 : .3, e = t === 'i' ? 0 : w/2;
      const box = (a,b,fill,d=w,sw=.3) => h ? rc(X(x1+a),Y(z1-d/2),(b-a)*k,d*k,fill,'#111',sw) : rc(X(x1-d/2),Y(z1+a),d*k,(b-a)*k,fill,'#111',sw);
      let p = -e; for (const o of ops) { const a = o[0]-o[1]/2, b = o[0]+o[1]/2; s += box(p,a,t === 'i' ? '#333' : 'url(#hc)'); p = b; const ty = o[4] !== 'o' && typeOf(o,t);
        if (/[wsG]/.test(o[4])) s += box(a,b,'#fff',w,.15)+box(a,b,'#bfe3e8',.07,.12);
        if (o[4] === 'd') { const g = x1 === -4 || z1 === -4.5 || z1 === -8 ? -1 : 1, r = o[1]*k; s += h ? `<path d="M${X(x1+a)} ${Y(z1)}v${g*r}A${r} ${r} 0 0 ${g > 0 ? 0 : 1} ${X(x1+b)} ${Y(z1)}" fill="none" stroke="#111" stroke-width=".16"/>` : `<path d="M${X(x1)} ${Y(z1+a)}h${g*r}A${r} ${r} 0 0 ${g > 0 ? 1 : 0} ${X(x1)} ${Y(z1+b)}" fill="none" stroke="#111" stroke-width=".16"/>`; }
        if (ty) { const out = t === 'i' ? 0 : 3.4, sgn = h ? (z1 <= -11 ? -1 : 1) : (x1 < -5 ? -1 : 1); if (t !== 'i') s += h ? tx(X(x1+o[0]),Y(z1)+sgn*out+1,ty.id,2.4,'middle',600) : tx(X(x1)+sgn*out,Y(z1+o[0])+1,ty.id,2.4,'middle',600); } }
      s += box(p,L+e,t === 'i' ? '#333' : 'url(#hc)'); }
    ROOMS[f].forEach((r,i) => { const hall = r[0] === 'Hol', x = hall ? (f === 1 ? -3.1 : -3.1) : (r[1]+r[3])/2, y = hall ? (f === 1 ? -9.6 : -7) : (r[2]+r[4])/2; const big = (r[3]-r[1]) > 3.2 && !hall;
      const a = big ? 15 : hall ? 7.5 : 9; s += `<rect x="${X(x)-a}" y="${Y(y)-4.6}" width="${2*a}" height="8.6" fill="#fff" opacity=".86"/>`+tx(X(x),Y(y)-.8,`${i+1}. ${r[0]}`,big ? 2.9 : 2.3,'middle',600)+tx(X(x),Y(y)+2.8,`${n1(net(f,r))} m²`,big ? 2.8 : 2.4); });
    return s;
  }
  const table = (x, y, w, rows, title) => { const xs = []; let c = x; for (const a of w) { xs.push(c); c += a; } let s = tx(x,y-2.5,title,3.6,'start',600); rows.forEach((r,j) => { const Y = y+j*5.6; s += ln(x,Y,c,Y,j < 2 ? .35 : .12); r.forEach((t,i) => s += i === r.length-1 ? tx(c-1,Y+4,t,2.8,'end',j ? 400 : 600) : tx(xs[i]+1,Y+4,t,2.8,'start',j ? 400 : 600)); }); return s+ln(x,y+rows.length*5.6,c,y+rows.length*5.6,.35); };
  const expl = f => { const r = ROOMS[f].map((q,i) => [i+1,q[0],n1(net(f,q))]); return [['№','Xona','Sof, m²'],...r,['','Jami',n1(ROOMS[f].reduce((a,q) => a+Math.round(net(f,q)*10)/10,0))]]; };

  function s1() { const k = 5, ox = 120, oy = 148, X = x => ox+x*k, Y = z => oy+z*k; let s = rc(X(-15.6),Y(-25.6),31.2*k,3.8*k,'#e3e3e3','#777')+tx(X(0),Y(-23.3),'Ko‘cha',3.4)+rc(X(-15),Y(-20),30*k,40*k,'#eef5e6','#111',.7);
    const b = (x1,z1,x2,z2,f,t,sz=3,a='') => { s += rc(X(x1),Y(z1),(x2-x1)*k,(z2-z1)*k,f,'#333',.25)+tx(X((x1+x2)/2),Y((z1+z2)/2)+1,t,sz,'middle',500)+(a ? tx(X((x1+x2)/2),Y((z1+z2)/2)+4.6,a,2.6) : ''); };
    b(6,-20,12,-15,'#e6e4de','Kirish',2.8); b(-2.5,-20,-.5,-12,'#e6e4de',''); b(6,-8,10,5,'#e6e4de','Hovli',2.8); b(2,5,3.5,19.5,'#e6e4de',''); b(-10,5,2,11,'#e6e4de',''); b(-10,0,6,5,'#e9d6b8','Terrasa',3,'80 m²'); b(-9,6.2,1,10.2,'#9fdbe2','Hovuz',3,'10 × 4 m, chuq. 1,5 m');
    b(-10,-12,6,0,'#f3d9ae','Turar joy uyi',3.8,'2 qavat'); b(6,-15,12,-8,'#e6c48f','Garaj',3.2,'6 × 7 m'); s += rc(X(-10),Y(-11),12*k,12*k,'none','#8a5630',.35,'2 1');
    b(10,-6,14.5,-1,'#d9b48f','Yozgi oshxona',2.4,'22,5 m²'); b(10,1,14.5,6,'#d9b48f','So‘ri',3,'22,5 m²'); b(-14.5,12.5,2,19.5,'#cfe3b8','Mevali bog‘',3.4,'115,5 m², 8 tup'); b(3.5,12.5,14.5,19.5,'#cfe3b8','Tomorqa va issiqxona',3,'77 m²');
    s += dimH([-15,15],ox,k,Y(20)+14,Y(20))+dimH([-15,-10,6,12,15],ox,k,Y(20)+7,Y(20))+dimV([-20,20],oy,k,X(-15)-14,X(-15))+dimV([-20,-12,0,6.2,10.2,12.5,20],oy,k,X(-15)-7,X(-15));
    s += `<path d="M225 48l-5 14l5 -3l5 3z" fill="#111"/>`+tx(225,45,'Sh',4,'middle',600);
    s += table(250,80,[85,35],[['Maydon','m²'],...LAND.map(l => [l[0],uz(l[1])]),['Jami',uz(LAND.reduce((a,l) => a+l[1],0))]],'Yer balansi')+table(250,150,[85,35],[['Ko‘rsatkich','Qiymat'],['Qurilish maydoni (uy va garaj)','234 m²'],['Yer bandligi','19,5 %'],['Turar joy, ikki qavat','336 m²'],['Garaj','42 m²'],['Qavatlar soni','2'],['Uy balandligi, yerdan',n1(ROOF-GR)+' m']],'Asosiy ko‘rsatkichlar');
    return sheet(1,'Bosh reja','1:200',s); }
  function floor(f) { const k = 10, ox = 150, oy = f === 1 ? 192 : 185, X = x => ox+x*k, Y = z => oy+z*k; let s = plan(f,ox,oy,k);
    const xs = f === 1 ? [-10,-4,1,6,12] : [-10,-4,-1,2], zl = f === 1 ? [-15,-12,-4.5,0] : [-11,-7.5,-4.5,1], zr = f === 1 ? [-15,-12,-10,-8,-4.5,0] : [-11,-5.3,-3,1], top = f === 1 ? -15 : f === 2 ? -15 : -12, bot = f === 1 ? 5 : 2.5;
    const so = WALLS[f].find(w => w[1] === (f === 1 ? 0 : 1) && w[1] === w[3] && w[4] === 'e'), ch = [-10]; for (const o of so[5]) ch.push(-10+o[0]-o[1]/2,-10+o[0]+o[1]/2); ch.push(so[2]);
    s += dimH(xs,ox,k,Y(top)-8,Y(top))+dimH([xs[0],xs[xs.length-1]],ox,k,Y(top)-15,Y(top))+dimH(ch,ox,k,Y(bot)+13,Y(bot));
    s += dimV(zl,oy,k,X(-10)-9,X(-10))+dimV([zl[0],zl[zl.length-1]],oy,k,X(-10)-16,X(-10))+dimV(zr,oy,k,X(12)+9,X(f === 1 ? 12 : 2));
    xs.forEach((x,i) => s += axis(X(x),Y(top)-24,i+1)); zl.forEach((z,i) => s += axis(X(-10)-25,Y(z),'ABDEFG'[i]));
    if (f === 1) s += ln(X(-1.6),Y(-15.6),X(-1.6),Y(-14.4),.7)+ln(X(-1.6),Y(5.1),X(-1.6),Y(5.6),.7)+tx(X(-1.6)-3,Y(-14.7),'A',4,'middle',600)+tx(X(-1.6)-3,Y(5.55),'A',4,'middle',600);
    s += table(315,50,[9,58,24],expl(f),'Xonalar ro‘yxati');
    s += tx(315,f === 1 ? 128 : 124,'D — deraza va vitraj, E — eshik (6-varaq)',2.8,'start')+tx(315,f === 1 ? 133 : 129,'Tashqi devor 300 mm, ichki devor 150 mm',2.8,'start')+tx(315,f === 1 ? 138 : 134,'O‘lchamlar devor o‘qlari bo‘yicha, mm',2.8,'start');
    return sheet(f+1,`${f}-qavat rejasi`,'1:100',s); }

  // ---- Fasadlar: hajmlar [x1,x2,y1,y2,z1,z2,rang,devorlar]
  const VOL = [[-10.15,6.15,GR,3.2,-12.15,.15,'b',WALLS[1].filter(w => w[4] === 'e'),0],[6.15,12.15,GR,3.2,-15.15,-7.85,'b',WALLS[1].filter(w => w[4] === 'g'),0],
    [-10.2,6.2,3.2,F2,-12.2,.2,'w'],[6.2,12.2,3.2,F2,-15.2,-7.8,'w'],[-10.2,2.2,3.2,F2,.2,2.6,'w'],[-10.15,2.15,F2,TOP,-11.15,1.15,'w',WALLS[2].filter(w => w[4] === 'e'),F2],[-11,3,TOP,ROOF,-12,2.9,'w'],
    [-10.1,2.1,F2,F2+1,2.45,2.5,'r'],[2.2,6.1,F2,F2+1,.05,.1,'r'],[6.1,12.1,F2,F2+1,-15.1,-7.9,'r'],[-3.4,.4,3.08,3.25,-14,-12.2,'w'],[-3.9,-1.1,F2,TOP,-11.5,-11.4,'l'],
    [-10,6.2,GR,-.09,.2,5,'d'],[-3.3,-3.1,-.15,3.08,-13.9,-13.7,'d'],[.1,.3,-.15,3.08,-13.9,-13.7,'d'],[.2,.4,-.09,2.55,4.6,4.8,'d'],[5.6,5.8,-.09,2.55,4.6,4.8,'d'],[0,6,2.55,2.85,.4,5.1,'v'],[2.15,2.2,F2,TOP,-6.8,-5.1,'d'],[-4.65,-3.25,F2,TOP,1.15,1.2,'d']];
  const FILL = {b:['#f2dfbd','url(#hb)'],w:['#fbfaf7'],r:['#dff0f2'],l:['#e9d3bd','url(#hw)'],d:['#d9b48f','url(#hw)'],v:['#a9c98a']};
  function facade(dir, ox, gy, k) { const H = {S:v => [v[0],v[1],v[5]],N:v => [-v[1],-v[0],-v[4]],E:v => [-v[5],-v[4],v[1]],W:v => [v[4],v[5],-v[0]]}[dir];
    let s = ''; const Y = y => gy-(y-GR)*k; const L = VOL.map(v => [v,H(v)]).sort((a,b) => a[1][2]-b[1][2]);
    for (const [v,[a,b]] of L) { for (const f of FILL[v[6]]) s += rc(ox+a*k,Y(v[3]),(b-a)*k,(v[3]-v[2])*k,f,'#111',.2);
      const face = dir === 'S' ? w => w[1] === w[3] && Math.abs(w[1]-v[5]) < .2 : dir === 'N' ? w => w[1] === w[3] && Math.abs(w[1]-v[4]) < .2 : dir === 'E' ? w => w[0] === w[2] && Math.abs(w[0]-v[1]) < .2 : w => w[0] === w[2] && Math.abs(w[0]-v[0]) < .2;
      for (const w of (v[7]||[]).filter(face)) for (const o of w[5]) { const st = w[1] === w[3] ? w[0] : w[1], c = (st+o[0])*(dir === 'N' || dir === 'E' ? -1 : 1), x = ox+(c-o[1]/2)*k, y = Y(v[8]+o[3]), ww = o[1]*k, hh = (o[3]-o[2])*k, g = /[ws]/.test(o[4]);
        s += rc(x,y,ww,hh,g ? '#bcdde4' : '#c08a5a','#111',.28); if (!g) s += rc(x,y,ww,hh,'url(#hw)','none'); const m = g ? Math.max(1,Math.round(o[1]/(o[4] === 's' ? 1.6 : 1.1))) : 1; for (let i = 1; i < m; i++) s += ln(x+ww*i/m,y,x+ww*i/m,y+hh,.25); } }
    s += ln(ox-17*k,gy,ox+17*k,gy,.6); return s; }
  const levels = (x, gy, k, list) => list.map(v => { const y = gy-(v-GR)*k; return ln(x-3,y,x+11,y,.13)+`<path d="M${x} ${y}l-1.3 -1.8h2.6z" fill="#111"/>`+tx(x+2,y-.9,lev(v),2.4,'start'); }).join('');
  function s4() { const k = 20/3*.97, K = 6.667; let s = ''; [['S','Janubiy fasad, bog‘ tomondan',118,100],['N','Shimoliy fasad, ko‘cha tomondan',318,100],['E','Sharqiy fasad',118,215],['W','G‘arbiy fasad',318,215]].forEach(([d,t,x,y]) => { const q = d === 'S' ? x-6 : d === 'N' ? x+6 : d === 'E' ? x-30 : x+38; s += `<g>${facade(d,q,y,K).replace(/M[-\d.]+ ([\d.]+)L[-\d.]+ \1" stroke="#111" stroke-width="0.6"/,`M${x-82} ${y}L${x+84} ${y}" stroke="#111" stroke-width="0.6"`)}</g>`+tx(x,y+10,t,4,'middle',600)+levels(x-90+(x < 200 ? 0 : 0),y,K,[GR,0,F2,TOP,ROOF]); });
    s += tx(28,252,'Pardoz: 1-qavat — sariq pishiq g‘isht; 2-qavat — oq mineral suvoq; qoplama va panjaralar — termoyog‘och; romlar — to‘q kulrang alyumin.',3,'start'); return sheet(4,'Fasadlar','1:150',s); }
  function s5() { const k = 12.5, ox = 230, gy = 185, X = z => ox+z*k, Y = y => gy-(y-GR)*k, cx = -1.6; let s = '';
    s += rc(X(-16),gy,23*k,30,'url(#hg)','none')+rc(X(-12.2),gy-.01,12.4*k,.45*0+4,'#fff','none');
    for (const z of [-12,-4.5,0]) s += rc(X(z-.3),Y(-1.65),.6*k,.3*k,'url(#hc)','#111',.3)+rc(X(z-.2),Y(-.2),.4*k,1.45*k,'#fff','#111',.3)+rc(X(z-.2),Y(-.2),.4*k,1.45*k,'url(#hc)','none');
    s = s.replace(/height="NaN"/g,'');
    const slab = (a,b,y1,y2) => { s += rc(X(a),Y(y2),(b-a)*k,(y2-y1)*k,'#fff','#111',.35)+rc(X(a),Y(y2),(b-a)*k,(y2-y1)*k,'url(#hc)','none'); };
    slab(-12.15,.15,-.2,0); slab(-12.2,STAIR.z1,3.2,F2); slab(STAIR.z2,2.6,3.2,F2); slab(-12,2.9,TOP,ROOF-.05); slab(-14,-12.2,3.08,3.2); s += rc(X(.15),Y(-.09),4.85*k,.1*k,'#e9d6b8','#111',.25)+ln(X(5),Y(-.09),X(5),gy,.25);
    for (const f of [1,2]) { const b = f === 1 ? 0 : F2, H = f === 1 ? 3.2 : 3; for (const [x1,z1,x2,z2,t,ops] of WALLS[f]) if (z1 === z2 && cx > x1 && cx < x2) { const w = t === 'i' ? .15 : .3, o = ops.find(q => Math.abs(x1+q[0]-cx) < q[1]/2), put = (lo,hi) => { if (hi > lo) s += rc(X(z1-w/2),Y(b+hi),w*k,(hi-lo)*k,'#fff','#111',.35)+rc(X(z1-w/2),Y(b+hi),w*k,(hi-lo)*k,'url(#hc)','none'); }; if (o) { put(0,o[2]); put(o[3],H); if (o[4] !== 'o') s += rc(X(z1-.03),Y(b+o[3]),.06*k,(o[3]-o[2])*k,'#bfe3e8','#111',.2); } else put(0,H); } }
    let d = `M${X(STAIR.z0)} ${Y(0)}`; const st = (STAIR.z2-STAIR.z0)/20; for (let i = 0; i < 20; i++) d += `V${Y((i+1)*F2/20)}H${X(STAIR.z0+(i+1)*st)}`; s += `<path d="${d}V${Y(F2-.3)}L${X(STAIR.z0+.35)} ${Y(0)}Z" fill="#e9d6b8" stroke="#111" stroke-width=".3"/>`;
    s += rc(X(2.52),Y(F2+1),.5,k,'#dff0f2','#111',.2)+rc(X(-9.92),Y(F2+1),4.6*k,1*k,'none','#777',.15)+ln(X(-16),gy,X(-12.2),gy,.6)+ln(X(5),gy,X(7),gy,.6);
    const L = (z,y,t) => s += tx(X(z),Y(y),t,3.4,'middle',600); L(-10.9,1.2,'Hol'); L(-2.2,1.4,'Oshxona'); L(-1,F2+1.4,'Bolalar xonasi'); L(-7.6,F2+1.8,'Hol'); L(2.6,.5,'Terrasa'); L(1.9,F2+1.5,'');
    s += dimH([-12,-4.5,0],ox,k,gy+36,gy+30)+dimH([-12,0],ox,k,gy+43,gy+30)+levels(X(-16),gy,k,[GR,0,3.2,F2,TOP,ROOF]);
    const V = (z,a,b) => { const x = X(z); s += ln(x,Y(a),x,Y(b),.13)+ln(x-1,Y(a)+1,x+1,Y(a)-1,.3)+ln(x-1,Y(b)+1,x+1,Y(b)-1,.3)+tx(x-1,(Y(a)+Y(b))/2,mm(b-a),2.8,'middle',400,-90); }; V(-3.9,0,3.2); V(-3.5+.1+.6,F2,TOP);
    s += tx(332,70,'Konstruksiya (taklif)',3.8,'start',600)+['Zina: 20 pog‘ona, 175 × 257 mm, eni 1,2 m','Qavatlararo plita: monolit temir-beton','Tom: tekis, issiqlik va gidroizolyatsiya bilan','Poydevor: lentasimon; chuqurligi geologiya','va seysmik hisobdan keyin aniqlanadi'].map((t,i) => tx(335,78+i*5.5,t,3,'start')).join('').replace(/x="335"/g,'x="332"');
    return sheet(5,'A–A kesim','1:80',s); }
  function s6() { const k = 6.667, ox = 112, oy = 125, X = x => ox+x*k, Y = z => oy+z*k; let s = tx(X(1),Y(-16.3),'Tom rejasi',4,'middle',600);
    s += rc(X(6),Y(-15.2),6.2*k,7.4*k,'#f1ece2','#111',.3)+rc(X(2),Y(-12.2),4.2*k,12.4*k,'#f1ece2','#111',.3)+rc(X(-11),Y(-12),14*k,14.9*k,'#eceeee','#111',.5)+rc(X(-10.6),Y(-11.6),13.2*k,14.1*k,'none','#111',.2);
    for (let i = 0; i < 6; i++) for (let j = 0; j < 3; j++) s += rc(X(-9.77+i*1.82),Y(-7.55+j*2.6),1.75*k,1.1*k,'#33518a','#111',.2); s += rc(X(-.2),Y(-10),1.2*k,.8*k,'#fff')+tx(X(-4.5),Y(.3),'Quyosh paneli 18 dona, ≈10 kVt',2.8)+tx(X(-4),Y(-10.3),'Nishab 2 %',2.8)+ln(X(-5.5),Y(-9.6),X(-2.5),Y(-9.6),.25)+tx(X(4.2),Y(-6),'Ochiq',2.6)+tx(X(4.2),Y(-5.4),'terrasa',2.6)+tx(X(9),Y(-11.5),'Garaj usti, terrasa',2.6);
    s += dimH([-11,3],ox,k,Y(2.9)+8,Y(2.9))+dimV([-12,2.9],oy,k,X(-11)-7,X(-11));
    const nm = q => q.k === 'w' ? 'Deraza' : q.k === 's' ? 'Surma vitraj' : q.k === 'G' ? 'Garaj darvozasi' : q.ext ? 'Tashqi eshik' : 'Ichki eshik';
    const rows = TYPES.slice().sort((a,b) => a.id[0].localeCompare(b.id[0]) || a.id.slice(1)-b.id.slice(1)).map(q => [q.id,nm(q),`${mm(q.w)} × ${mm(q.h)}`,`${q.n}`]);
    s += table(205,28,[14,42,34,14],[['Belgi','Turi','Eni × bo‘yi, mm','Soni'],...rows],'Eshik va derazalar'); const gl = TYPES.filter(q => /[ws]/.test(q.k)).reduce((a,q) => a+q.n*q.w*q.h,0); s += tx(330,32,`Oynali yuzalar jami ${n1(gl)} m²`,3,'start',600)+tx(330,38,'Ikki kamerali, energiya tejovchi oyna',3,'start');
    return sheet(6,'Tom rejasi, eshik va derazalar','1:150',s); }
  return {names:['Bosh reja','1-qavat','2-qavat','Fasadlar','Kesim','Tom va jadval'], sheets:[s1(),floor(1),floor(2),s4(),s5(),s6()]};
})();
