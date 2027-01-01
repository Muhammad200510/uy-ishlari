// Galereya, chizma varaqlari va smeta
{
const $ = id => document.getElementById(id);
const IMG = [['dusk','Kechqurun: hovuz va terrasa yoritilgan'],['street','Ko‘cha tomondan: darvoza, garaj va kirish'],['aerial','Yuqoridan: butun hovli'],['living','Yashash xonasi, hovuzga qaragan'],['guest','Mehmonxona: 8 o‘rinli stol va devor bo‘ylab divan'],['bed','Katta yotoqxona']];
$('gal').innerHTML = IMG.map(([f,t]) => `<figure><img src="rasm/${f}.jpg" alt="${t}" width="1920" height="1080" loading="lazy"><figcaption>${t}</figcaption></figure>`).join('');
const step = d => { const g = $('gal'), w = g.firstElementChild.offsetWidth+14; g.scrollTo({left:(Math.round(g.scrollLeft/w)+d)*w, behavior:'smooth'}); };
$('gp').onclick = () => step(-1); $('gn').onclick = () => step(1); $('gal').onkeydown = e => { const d = {ArrowLeft:-1,ArrowRight:1}[e.key]; if (d) { e.preventDefault(); step(d); } };
const show = i => { $('sheet').innerHTML = CHIZMA.sheets[i]; [...$('tabs').children].forEach((b,j) => b.setAttribute('aria-pressed', i === j)); };
$('tabs').innerHTML = CHIZMA.names.map(n => `<button>${n}</button>`).join(''); [...$('tabs').children].forEach((b,i) => b.onclick = () => show(i)); show(1);

// Narxlar, AQSh dollari. m — tejamkor / o'rtacha / komfort darajasi uchun koeffitsiyent
const LV = [['Tejamkor',450,.75],['O‘rtacha',600,1],['Komfort',900,1.4]];
const IT = [
  ['uy','Uy, kalit topshirish holatida','336 m²',l => 336*LV[l][1]], ['garaj','Garaj','42 m², uy narxining yarmi',l => 21*LV[l][1]],
  ['loyiha','Loyiha: arxitektura','378 m², 20 $ dan; muhandislik qismi alohida',() => 378*20],
  ['tarmoq','Gaz, suv, elektr va kanalizatsiyaga ulanish','yerdagi sharoitga bog‘liq',() => 6000],
  ['devor','Hovli devori va darvozalar','≈130 m devor, 2 darvoza',l => 12500*LV[l][2]], ['hovuz','Hovuz','40 m², beton, koshin, filtr',l => 20000*LV[l][2]],
  ['yol','Terrasa, yo‘lak va hovli toshi','≈230 m²',l => 7000*LV[l][2]], ['sori','So‘ri, yozgi oshxona, tokli ayvon','tandir bilan',l => 8000*LV[l][2]],
  ['bog','Bog‘, maysa va sug‘orish','650 m²',l => 4000*LV[l][2]], ['quyosh','Quyosh paneli, 10 kVt','≈48 mln so‘m, akkumulyatorsiz',() => 3900]];
const STG = [['Poydevor',12,'#8a5630'],['Devor va plitalar',28,'#c79a62'],['Tom',8,'#5c6769'],['Deraza, eshik',10,'#0b9aa6'],['Elektr, suv, isitish',16,'#e0a11b'],['Fasad va ichki pardoz',26,'#6fa544']];
let st = {l:1, off:[], r:12300}; try { Object.assign(st, JSON.parse(localStorage.smeta||'{}')); } catch (e) {}
const sp = n => String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g,' '), r100 = n => Math.round(n/100)*100;
const total = l => r100(IT.reduce((a,t) => a+(st.off.includes(t[0]) ? 0 : t[3](l)),0)*1.1);
$('lvl').innerHTML = LV.map((v,i) => `<label><input type="radio" name="lv" id="lv${i}" value="${i}">${v[0]}, ${v[1]} $/m²</label>`).join('');
$('items').innerHTML = IT.map(t => `<label class="it"><input type="checkbox" id="c-${t[0]}"><span>${t[1]}</span><b></b><small>${t[2]}</small></label>`).join('');
function calc() { const T = total(st.l), rate = st.r > 0 ? st.r : 12300, mln = n => sp(n*rate/1e6)+' mln so‘m';
  $('usd').textContent = sp(T)+' $'; $('som').textContent = '≈ '+String(Math.round(T*rate/1e8)/10).replace('.',',')+' mlrd so‘m'; $('h2s').textContent = Math.round(T/1e4)*10+' ming dollar';
  $('band2').textContent = `Shu bandlar bilan: tejamkor ${sp(total(0))} $, komfort ${sp(total(2))} $.`;
  IT.forEach(t => { const c = $('c-'+t[0]), on = !st.off.includes(t[0]); c.checked = on; c.parentNode.classList.toggle('off',!on); c.parentNode.querySelector('b').textContent = sp(t[3](st.l))+' $'; });
  const H = IT.slice(0,2).reduce((a,t) => a+(st.off.includes(t[0]) ? 0 : t[3](st.l)),0);
  $('stg').innerHTML = STG.map(([n,p,c]) => `<div><span>${n}, ${p} %</span><span class="t"><i style="width:${p/28*100}%;background:${c}"></i></span><b>${sp(H*p/100)} $</b></div>`).join('');
  LV.forEach((v,i) => $('lv'+i).checked = i === st.l); if (document.activeElement !== $('rate')) $('rate').value = st.r; try { localStorage.smeta = JSON.stringify(st); } catch (e) {} }
$('lvl').onchange = e => { st.l = +e.target.value; calc(); }; $('items').onchange = e => { const k = e.target.id.slice(2); st.off = e.target.checked ? st.off.filter(x => x !== k) : [...st.off,k]; calc(); }; $('rate').oninput = e => { st.r = +e.target.value; calc(); };
calc();
}
