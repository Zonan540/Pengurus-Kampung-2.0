#!/usr/bin/env python3
"""2.13 bahagian 2: antara muka Mod Pengurus. Jalankan selepas patch_213a.
Suis S.mod (tak ditetapkan atau 1 = hidup, 0 = mati). Rekod data tak bergantung pada suis."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:80]); t = t.replace(old, new)

UI = r"""// ===== 2.13 Mod Pengurus: antara muka =====
function modOn(){return !S||S.mod!==0}
function modSwitch(){return `<section class="panel"><h3>Mod Pengurus</h3><p class="mute" style="font-size:.88rem;margin:0 0 8px">Data lebih terperinci untuk peminat angka: tab Pemain dalam Data Hub (minit, xG, rating, kad), laporan tembakan dan graf xG untuk 10 perlawanan terakhir, dan sejarah statistik serta kemajuan atribut dalam profil pemain. Game tetap merekod data walaupun ini dimatikan, jadi bila dihidupkan semula semuanya masih ada. Tiada data dihantar ke mana-mana.</p><div class="row"><span class="mono">${modOn()?'HIDUP':'MATI'}</span><button class="btn sm" data-act="modtoggle">${modOn()?'Matikan':'Hidupkan'}</button></div></section>`}
function modRows(sn){const ks=sn==='all'?Object.keys(S.hub||{}):[String(sn)];const M={};
  ks.forEach(k=>{const H=S.hub[k];if(!H)return;Object.entries(H.ps).forEach(([id,r])=>{const o=M[id]||(M[id]={id,n:r.n,ap:0,mn:0,g:0,as:0,xg:0,rt:0,v:0,yc:0,rc:0});o.ap+=r.ap;o.g+=r.g;o.as+=r.as;
    if(r.v){o.mn+=r.mn||0;o.xg+=r.xg||0;o.rt+=r.rt||0;o.v+=r.v;o.yc+=r.yc||0;o.rc+=r.rc||0}})});
  return Object.values(M)}
function modCells(r){const f=(x,d)=>r.v?(Math.round(x*Math.pow(10,d))/Math.pow(10,d)).toFixed(d):'-';
  return `<td class="r num">${r.ap}</td><td class="r num">${r.v?r.mn:'-'}</td><td class="r num">${r.g}</td><td class="r num">${r.as}</td><td class="r num">${f(r.xg,1)}</td><td class="r num">${r.v?(r.rt/r.v).toFixed(1):'-'}</td><td class="r num">${r.v?r.yc+'/'+r.rc:'-'}</td>`}
const MOD_TH='<th class="r">M</th><th class="r">Min</th><th class="r">G</th><th class="r">B</th><th class="r">xG</th><th class="r">Rt</th><th class="r">Kad</th>';
function hubPlayers(sn){const all=!!UI.modAll;const rows=modRows(all?'all':sn);const key=UI.modSort||'ap';
  const val=r=>key==='mn'?r.mn:key==='g'?r.g:key==='as'?r.as:key==='xg'?r.xg:key==='rt'?(r.v?r.rt/r.v:0):r.ap;
  rows.sort((a,b)=>val(b)-val(a)||b.ap-a.ap);
  const sel=`<select data-chg="modsort" aria-label="Susun">${[['ap','Susun: main'],['mn','Susun: minit'],['g','Susun: gol'],['as','Susun: bantuan'],['xg','Susun: xG'],['rt','Susun: rating']].map(([k,t])=>`<option value="${k}" ${k===key?'selected':''}>${t}</option>`).join('')}</select>`;
  return `<section class="panel"><div class="row sp"><h3>Statistik pemain ${all?'(semua musim)':''}</h3><div class="row">${sel}<button class="btn sm" data-act="modall">${all?'Musim ini sahaja':'Semua musim'}</button></div></div>
    ${rows.length?`<div class="tbl"><table><thead><tr><th>Pemain</th>${MOD_TH}</tr></thead><tbody>${rows.map(r=>`<tr><td class="nm">${S.players[r.id]?plink(r.id):esc(r.n)}</td>${modCells(r)}</tr>`).join('')}</tbody></table></div>`:'<p class="mute">Belum ada data.</p>'}
    <p class="mute" style="font-size:.8rem">M main, Min minit, G gol, B bantuan, xG gol dijangka daripada kualiti peluang, Rt purata rating, Kad kuning/merah. Liga, piala dan Asia, tanpa persahabatan. Minit, xG, rating dan kad direkod mulai 2.13, jadi musim sebelum itu tunjuk "-".</p></section>`}
function shotsBtn(fx){return modOn()&&fx&&fx.shots&&fx.shots.length?`<button class="btn sm" data-act="shots" data-arg="${fx.id}">Laporan tembakan</button>`:''}
function mShots(fid){const fx=S.fixtures[fid];if(!fx||!fx.shots||!fx.shots.length)return;const sh=fx.shots.slice().sort((a,b)=>a[0]-b[0]);
  const cn=[S.clubs[fx.h].name,S.clubs[fx.a].name];const me=fx.a===S.user?1:0;const end=Math.max(90,...sh.map(x=>x[0]));
  const tot=[0,0],n=[0,0],ot=[0,0],gl=[0,0];sh.forEach(x=>{tot[x[1]]+=x[3]/100;n[x[1]]++;if(x[4]>0)ot[x[1]]++;if(x[4]===2)gl[x[1]]++});
  const ymax=Math.max(.5,tot[0],tot[1])*1.15,W=340,Hh=150,pl=30,pb=20,pt=10,pr=8;
  const xs=m=>pl+m/end*(W-pl-pr),ys=v=>Hh-pb-v/ymax*(Hh-pb-pt);
  const line=s=>{let c=0,d=`M${xs(0)} ${ys(0)}`,dots='';sh.forEach(x=>{if(x[1]!==s)return;d+=` L${xs(x[0])} ${ys(c)}`;c+=x[3]/100;d+=` L${xs(x[0])} ${ys(c)}`;if(x[4]===2)dots+=`<circle cx="${xs(x[0])}" cy="${ys(c)}" r="4.5" fill="${s===me?'var(--accent)':'var(--loss)'}" stroke="var(--bg)" stroke-width="1.5"/>`});
    d+=` L${xs(end)} ${ys(c)}`;return `<path d="${d}" fill="none" stroke="${s===me?'var(--accent)':'var(--loss)'}" stroke-width="2.2"/>${dots}`};
  const ticks=[0,15,30,45,60,75,90].filter(v=>v<=end).map(v=>`<text x="${xs(v)}" y="${Hh-5}" font-size="10" text-anchor="middle" fill="currentColor" opacity=".7">${v}</text>`).join('');
  const svg=`<svg viewBox="0 0 ${W} ${Hh}" style="width:100%;max-width:520px" role="img" aria-label="xG kumulatif mengikut minit"><line x1="${pl}" y1="${ys(0)}" x2="${W-pr}" y2="${ys(0)}" stroke="currentColor" opacity=".25"/><text x="${pl-4}" y="${ys(0)+3}" font-size="10" text-anchor="end" fill="currentColor" opacity=".7">0</text><text x="${pl-4}" y="${ys(ymax/1.15)+3}" font-size="10" text-anchor="end" fill="currentColor" opacity=".7">${(ymax/1.15).toFixed(1)}</text>${ticks}${line(0)}${line(1)}</svg>`;
  const row=(l,a,b)=>`<div class="statrow"><span class="v">${a}</span><span class="lb">${l}</span><span class="v r">${b}</span></div>`;
  const res=x=>x[4]===2?(x[5]?'Gol (penalti)':'Gol'):x[4]===1?'Ditepis':(x[5]?'Penalti gagal':'Tersasar');
  openModal(`<header><div><span class="lbl">Laporan tembakan · ${fmtDate(dateOfT(fx.t),'long')}</span><h2>${esc(cn[0])} ${fx.hg}-${fx.ag} ${esc(cn[1])}</h2></div><button class="btn sm" data-act="close">Tutup</button></header>
   <div style="display:flex;flex-direction:column;gap:6px;max-width:420px">${row('xG',tot[0].toFixed(2),tot[1].toFixed(2))}${row('Tembakan',n[0],n[1])}${row('Tepat sasaran',ot[0],ot[1])}${row('Gol',gl[0],gl[1])}</div>
   <div><span class="lbl">xG kumulatif mengikut minit</span>${svg}<div class="mute" style="font-size:.8rem"><span style="color:var(--accent)">&#9632;</span> ${esc(cn[me])} <span style="color:var(--loss)">&#9632;</span> ${esc(cn[1-me])}. Bulatan ialah gol.</div></div>
   <div class="tbl"><table><thead><tr><th class="r">Min</th><th>Pasukan</th><th>Pemain</th><th class="r">xG</th><th>Hasil</th></tr></thead><tbody>${sh.map(x=>`<tr class="${x[1]===me?'me':''}"><td class="r num">${x[0]}'</td><td>${esc(cn[x[1]])}</td><td class="nm">${S.players[x[2]]?plink(x[2]):'?'}</td><td class="r num">${(x[3]/100).toFixed(2)}</td><td>${res(x)}</td></tr>`).join('')}</tbody></table></div>
   <p class="mute" style="font-size:.8rem">Hanya 10 perlawanan terakhir kau menyimpan senarai tembakan. xG ialah kebarangkalian gol setiap peluang menurut enjin.</p>`)}
function ahUnp(s){return String(s).split('').map(c=>parseInt(c,21)||0)}
function ahDelta(a,b){const A=ahUnp(a),B=ahUnp(b);const d=ATTR.map((k,i)=>[k,B[i]-A[i]]).filter(x=>x[1]!==0).sort((x,y)=>Math.abs(y[1])-Math.abs(x[1])).slice(0,3);
  return d.length?d.map(([k,v])=>`${ATTR_NAME[k]||k} ${v>0?'+':''}${v}`).join(', '):'tiada perubahan'}
function modPlayer(p){if(!modOn()||!p)return '';
  const rows=[];Object.keys(S.hub||{}).map(Number).sort((a,b)=>a-b).forEach(k=>{const r=S.hub[k].ps[p.id];if(r)rows.push([k,r])});
  const st=rows.length?`<span class="lbl">Statistik terperinci mengikut musim</span><div class="tbl"><table><thead><tr><th>Musim</th>${MOD_TH}</tr></thead><tbody>${rows.map(([k,r])=>`<tr><td>${seasonLabel(k)}</td>${modCells({ap:r.ap,mn:r.mn||0,g:r.g,as:r.as,xg:r.xg||0,rt:r.rt||0,v:r.v||0,yc:r.yc||0,rc:r.rc||0})}</tr>`).join('')}</tbody></table></div><p class="mute" style="font-size:.78rem;margin:0">Kelab kau sahaja. "-" bermakna musim sebelum 2.13.</p>`:'';
  const ah=(p.ah||[]).slice();let pr='';
  if(ah.length){const cur=[null,Math.round(ability(p)*10)/10,ahPack(p),'n'];const all=ah.concat([cur]);
    pr=`<span class="lbl">Kemajuan atribut (kelab kau)</span><div class="tbl"><table><thead><tr><th></th><th class="r">Kebolehan</th><th>Perubahan sejak baris atas</th></tr></thead><tbody>${all.map((x,i)=>`<tr><td>${x[3]==='b'?'Mula, '+seasonLabel(x[0]):x[3]==='e'?'Hujung '+seasonLabel(x[0]):'Sekarang'}</td><td class="r num">${x[1].toFixed(1)}</td><td class="mute">${i?ahDelta(all[i-1][2],x[2]):'-'}</td></tr>`).join('')}</tbody></table></div>`}
  if(!st&&!pr)return '';
  return `<details><summary class="lbl" style="cursor:pointer">Mod Pengurus: statistik dan kemajuan</summary><div style="display:flex;flex-direction:column;gap:8px;margin-top:8px">${st}${pr}</div></details>`}
"""
sub1("function aggTie(m){const fx=S.fixtures[m.fx];", UI + "function aggTie(m){const fx=S.fixtures[m.fx];") if False else None
# letak blok UI sebelum vHub supaya semua pembolehubah global sedia
sub1("function vHub(){", UI + "function vHub(){")
# vHub: tab, cabang
sub1("[['umum','Umum'],['serang','Menyerang'],['tahan','Bertahan']]", "[['umum','Umum'],['serang','Menyerang'],['tahan','Bertahan']].concat(modOn()?[['pemain','Pemain']]:[])")
sub1("const tab=UI.hubT||'umum';", "const tab=UI.hubT==='pemain'&&!modOn()?'umum':(UI.hubT||'umum');")
sub1("  else if(tab==='serang'){", "  else if(tab==='pemain'){body=hubPlayers(sn)}\n  else if(tab==='serang'){")
# butang laporan tembakan
sub1('<button class="btn sm" data-act="sumfull" data-arg="${fx.id}">Ulasan penuh</button>', '<button class="btn sm" data-act="sumfull" data-arg="${fx.id}">Ulasan penuh</button>${shotsBtn(fx)}')
sub1("${fx.motm&&S.players[fx.motm]?`<div><span class=\"lbl\">Pemain terbaik perlawanan</span>", "${shotsBtn(fx)}${fx.motm&&S.players[fx.motm]?`<div><span class=\"lbl\">Pemain terbaik perlawanan</span>")
# profil pemain
sub1("${medicalBox(p)}${mine?restBtn(p):''}${careerHTML(p)}", "${medicalBox(p)}${mine?restBtn(p):''}${careerHTML(p)}${modPlayer(p)}")
# suis dalam Save / Load
sub1('<section class="panel"><h3>Slot save</h3>', '${modSwitch()}<section class="panel"><h3>Slot save</h3>')
# tindakan
sub1("hubtab:a=>{UI.hubT=a;render()},", "hubtab:a=>{UI.hubT=a;render()},modtoggle:()=>{S.mod=modOn()?0:1;save();render()},modall:()=>{UI.modAll=!UI.modAll;render()},shots:a=>mShots(a),")
sub1("const CHG={hubseason:", "const CHG={modsort:(a,el)=>{UI.modSort=el.value;render()},hubseason:")
P.write_text(t, encoding="utf-8"); print("OK b")
