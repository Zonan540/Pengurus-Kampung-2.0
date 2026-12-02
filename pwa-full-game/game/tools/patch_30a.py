#!/usr/bin/env python3
"""3.0 bahagian 1: Mod Cabaran, cabaran pertama "Jalan ke Asia". Atas sumber 2.13. Tiada R() baharu, jadi simulasi dan benih tak berubah.
- S.chal = {k:'asia', cid, nm, kit, mgr, s0, no0, st:'on'|'won'|'lost', end:{s,no,why}} atau null (kerjaya biasa).
- Dipilih semasa mula kerjaya baru (skrin pilih kelab). Mula dari Liga Kampung (kerjaya sedia ada sudah begitu).
- Menang: kelab pengguna ada dalam aq.acl (Liga Juara Asia) pada akhir mana-mana musim dalam 7 musim pertama. Juara Piala FA dikira (asiaQualify sedia ada).
  Liga Asia (peringkat kedua) TIDAK dikira. Kalah: musim ke-7 tamat tanpa slot, atau pengguna tinggalkan kelab (dipecat, letak jawatan, berpindah, kontrak tamat).
- Tamat cabaran (menang atau kalah): inbox, sambutan, kad kongsi PNG 1080x1350; lencana pencapaian hanya bila menang. Kerjaya sambung biasa.
- SCHEMA 21, migrasi 21 (S.chal=null)."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:80]); t = t.replace(old, new)

# 1. lencana pencapaian (menang sahaja)
sub1("d:'Memenangi 5 gelaran Liga 1 bersama satu kelab. Stadium diberi nama kau.'}];",
     "d:'Memenangi 5 gelaran Liga 1 bersama satu kelab. Stadium diberi nama kau.'},\n"
     "  {id:'chalasia',n:'Jalan ke Asia',ic:'🌏',cat:'Cabaran',d:'Melayakkan kelab dari Liga Kampung ke Liga Juara Asia dalam 7 musim.'}];")

# 2. logik cabaran: letak sebelum jobSeasonEnd
CHAL = r"""// ===== 3.0 Mod Cabaran: Jalan ke Asia =====
const CHAL_ASIA_N=7;
function chalStart(){const k=UI.chal;UI.chal='';S.chal=null;const c=S.user&&S.clubs[S.user];if(k!=='asia'||!c||c.tier!==3)return;
  S.chal={k:'asia',cid:S.user,nm:c.name,kit:c.kit.slice(),mgr:S.manager,s0:S.season,no0:S.seasonNo,st:'on'};
  inbox('board','Cabaran: Jalan ke Asia',`Layakkan ${c.name} ke Liga Juara Asia dalam ${CHAL_ASIA_N} musim, bermula dari Liga Kampung. Tempat Liga Juara Asia: empat teratas Liga Kebangsaan atau juara Piala FA. Tempat Liga Asia tidak dikira. Kau menang sebaik sahaja tempat itu dapat pada akhir mana-mana musim. Kalau ${CHAL_ASIA_N} musim berlalu tanpa tempat itu, atau kau meninggalkan kelab ini, cabaran gagal dan kerjaya terus seperti biasa.`)}
function chalNo(){const C=S.chal;return C?S.seasonNo-C.no0+1:0}
function chalEnd(st,why){const C=S.chal;if(!C||C.st!=='on')return;C.st=st;C.end={s:S.season,no:Math.min(chalNo(),CHAL_ASIA_N),why:why||''}}
function chalSeasonEnd(rec){const C=S.chal;if(!C||C.k!=='asia'||C.st!=='on'||!S.user||S.user!==C.cid)return;const no=chalNo();
  if(rec.asia&&rec.asia.acl&&rec.asia.acl.includes(C.cid)){chalEnd('won','');
    (S.trophies=S.trophies||[]).push({s:S.season,c:C.cid,t:'Cabaran Jalan ke Asia berjaya'});
    inbox('award','Cabaran Jalan ke Asia berjaya',`${C.nm} layak ke Liga Juara Asia pada musim ke-${no}. Kad kongsi cabaran ada di halaman Utama. Kerjaya kau sambung seperti biasa.`);
    achGive('chalasia',`${C.nm}, musim ke-${no} daripada ${CHAL_ASIA_N}.`);return}
  if(no>=CHAL_ASIA_N){chalEnd('lost',`${CHAL_ASIA_N} musim tamat tanpa tempat Liga Juara Asia.`);
    inbox('award','Cabaran Jalan ke Asia gagal',`${CHAL_ASIA_N} musim sudah berlalu dan ${C.nm} belum mendapat tempat Liga Juara Asia. Cabaran tamat, tetapi kerjaya kau sambung seperti biasa. Kad kongsi ada di halaman Utama.`);
    celebrate('chal|lost','down','Cabaran Jalan ke Asia gagal',`${CHAL_ASIA_N} musim tamat tanpa tempat Liga Juara Asia. Kerjaya kau terus, dan Asia masih boleh dikejar.`,`Mod Cabaran · ${seasonLabel(S.season)}`);return}
  inbox('league',`Jalan ke Asia: musim ${no} daripada ${CHAL_ASIA_N}`,`Tiada tempat Liga Juara Asia untuk ${C.nm} musim ini. Baki ${CHAL_ASIA_N-no} musim.`,{read:true})}
function chalLeave(kind){const C=S.chal;if(!C||C.st!=='on'||C.cid!==S.user)return;chalEnd('lost',`Kau meninggalkan ${C.nm} (${kind}) sebelum tempat Liga Juara Asia dapat.`);
  inbox('award','Cabaran Jalan ke Asia gagal',`Kau meninggalkan ${C.nm} (${kind}) sebelum mendapat tempat Liga Juara Asia, jadi cabaran gagal. Kerjaya kau terus seperti biasa dengan kelab lain. Kad kongsi ada di halaman Utama.`)}
function chalPanel(){const C=S.chal;if(!C)return '';const no=chalNo();
  if(C.st==='on')return `<section class="panel"><span class="lbl">Mod Cabaran</span><h3>Jalan ke Asia</h3><div class="career">
    <div class="tile"><span class="lbl">Musim</span><b>${Math.min(no,CHAL_ASIA_N)} / ${CHAL_ASIA_N}</b></div><div class="tile"><span class="lbl">Sasaran</span><b>Liga Juara Asia</b></div><div class="tile"><span class="lbl">Divisyen kini</span><b>${LG_SHORT[S.clubs[C.cid]?S.clubs[C.cid].tier:3]||'—'}</b></div></div>
    <p class="mute" style="font-size:.88rem">Empat teratas Liga Kebangsaan atau juara Piala FA dapat tempat Liga Juara Asia. Tempat Liga Asia tidak dikira. Meninggalkan kelab ini menamatkan cabaran.</p></section>`;
  const won=C.st==='won';
  return `<section class="panel"><span class="lbl">Mod Cabaran</span><h3>Jalan ke Asia · ${won?'Berjaya':'Gagal'}</h3>
    <p class="mute" style="font-size:.9rem">${won?`${esc(C.nm)} layak ke Liga Juara Asia pada musim ke-${C.end.no} (${seasonLabel(C.end.s)}).`:esc(C.end.why)}</p>
    <div class="row"><button class="btn" data-act="chalcard">Kad kongsi cabaran</button></div></section>`}
async function drawChalCard(cv){const C=S.chal,W=1080,H=1350;cv.width=W;cv.height=H;const x=cv.getContext('2d');const won=C.st==='won',k1=C.kit[0],k2=C.kit[1];
  const DISP="'Saira Condensed','Arial Narrow',sans-serif",BODY="'Source Sans 3','Segoe UI',sans-serif";
  try{await Promise.all([document.fonts.load(`800 120px 'Saira Condensed'`),document.fonts.load(`600 40px 'Saira Condensed'`),document.fonts.load(`600 30px 'Source Sans 3'`)])}catch(e){}
  let g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0d1d44');g.addColorStop(1,'#091433');x.fillStyle=g;x.fillRect(0,0,W,H);
  x.save();x.globalAlpha=.22;x.fillStyle=k1;x.beginPath();x.moveTo(0,300);x.lineTo(W,40);x.lineTo(W,170);x.lineTo(0,430);x.fill();x.globalAlpha=.12;x.fillStyle=k2;x.beginPath();x.moveTo(0,430);x.lineTo(W,170);x.lineTo(W,230);x.lineTo(0,490);x.fill();x.restore();
  x.textAlign='center';x.fillStyle='#9fb3d8';x.font=`700 46px ${DISP}`;x.fillText('MOD CABARAN  ·  JALAN KE ASIA',W/2,96);
  const ccx=W/2,ccy=250,CR=110;x.save();x.shadowColor='rgba(0,0,0,.35)';x.shadowBlur=24;x.fillStyle='#fff';x.beginPath();x.arc(ccx,ccy,CR,0,7);x.fill();x.restore();
  g=x.createLinearGradient(ccx-CR,ccy-CR,ccx+CR,ccy+CR);g.addColorStop(.5,k1);g.addColorStop(.5,k2);x.fillStyle=g;x.beginPath();x.arc(ccx,ccy,CR*.875,0,7);x.fill();x.lineWidth=4;x.strokeStyle=won?'#ffc947':'#8aa0c8';x.beginPath();x.arc(ccx,ccy,CR*.73,0,7);x.stroke();
  x.fillStyle='rgba(6,16,42,.55)';x.beginPath();x.arc(ccx,ccy,CR*.58,0,7);x.fill();x.fillStyle='#fff';x.font=`800 52px ${DISP}`;x.textBaseline='middle';x.fillText('ASIA',ccx,ccy+3);x.textBaseline='alphabetic';
  const nm=C.nm.toUpperCase();fitText(x,nm,W-160,104,800,DISP);x.fillStyle='#fff';x.fillText(nm,W/2,440);
  x.fillStyle=won?'#ffc947':'#f87171';x.font=`800 84px ${DISP}`;x.fillText(won?'CABARAN BERJAYA':'CABARAN GAGAL',W/2,548);
  x.fillStyle='#dbe5fb';fitText(x,`Pengurus ${C.mgr}`,W-200,36,600,BODY);x.fillText(`Pengurus ${C.mgr}`,W/2,602);
  const line=won?`Layak ke Liga Juara Asia dalam ${C.end.no} musim`:`Tamat tanpa tempat Liga Juara Asia`;
  x.fillStyle='#fff';fitText(x,line,W-160,56,800,DISP);x.fillText(line,W/2,720);
  const sub=`Bermula dari Liga Kampung, musim ${seasonLabel(C.s0)}`;
  x.fillStyle='#9fb3d8';fitText(x,sub,W-160,34,600,BODY);x.fillText(sub,W/2,772);
  const tiles=[[`${C.end.no} / ${CHAL_ASIA_N}`,'Musim digunakan'],[won?'YA':'TIDAK','Tempat Liga Juara Asia'],[seasonLabel(C.end.s),'Musim tamat']];
  tiles.forEach(([v,l],i)=>{const tw=300,tx=70+i*320,ty=840;x.fillStyle='rgba(79,140,255,.16)';x.strokeStyle='rgba(79,140,255,.45)';x.lineWidth=2;x.beginPath();x.roundRect(tx,ty,tw,150,12);x.fill();x.stroke();
    x.fillStyle='#fff';fitText(x,v,tw-30,64,800,DISP);x.textAlign='center';x.fillText(v,tx+tw/2,ty+80);x.fillStyle='#9fb3d8';fitText(x,l,tw-30,26,600,BODY);x.fillText(l,tx+tw/2,ty+126)});
  if(!won){x.fillStyle='#9fb3d8';fitText(x,C.end.why,W-160,30,600,BODY);x.fillText(C.end.why,W/2,1070)}
  x.fillStyle='#4f8cff';x.fillRect(0,1196,W,6);x.fillStyle='#050d22';x.fillRect(0,1202,W,148);
  x.textAlign='left';fitText(x,'PENGURUS KAMPUNG',420,64,800,DISP);x.fillStyle='#fff';x.fillText('PENGURUS',56,1296);const pw=x.measureText('PENGURUS ').width;x.fillStyle='#4f8cff';x.fillText('KAMPUNG',56+pw,1296);
  x.textAlign='right';x.fillStyle='#ffc947';fitText(x,'THE BLUE PODCAST MALAYSIA',400,30,700,DISP);x.fillText('THE BLUE PODCAST MALAYSIA',884,1262);x.fillStyle='#9fb3d8';fitText(x,'pengurus-kampung.com',400,26,600,BODY);x.fillText('pengurus-kampung.com',884,1306);
  const q=QR_ROWS.length,qs=124,cell=qs/(q+2),qx=W-qs-42,qy=1214;x.fillStyle='#fff';x.beginPath();x.roundRect(qx-4,qy-4,qs+8,qs+8,8);x.fill();x.fillStyle='#06102a';
  QR_ROWS.forEach((row,r)=>{for(let k=0;k<row.length;k++)if(row[k]==='1')x.fillRect(qx+(k+1)*cell,qy+(r+1)*cell,cell+.4,cell+.4)})}
async function mChalCard(){const C=S.chal;if(!C||C.st==='on')return;UI.cardName=`kad-cabaran-asia-${String(C.nm).toLowerCase().replace(/[^a-z0-9]+/g,'-')}.png`;
  openModal(`<header><div><span class="lbl">Kad cabaran</span><h2>Jalan ke Asia · ${esc(C.nm)}</h2></div><button class="btn sm" data-act="close">Tutup</button></header>
   <div class="cardwrap"><img id="cardimg" alt="Kad cabaran Jalan ke Asia" src=""><p class="mute" id="cardmsg" style="font-size:.84rem">Menjana kad...</p></div>
   <div class="row"><button class="btn primary" data-act="carddl">Muat turun PNG</button>${navigator.share?'<button class="btn" data-act="cardshare">Kongsi</button>':''}</div>`);
  const cv=document.createElement('canvas');await drawChalCard(cv);UI.cardCv=cv;const img=document.getElementById('cardimg');if(img){img.src=cv.toDataURL('image/png');const m=document.getElementById('cardmsg');if(m)m.textContent='Di telefon, kau juga boleh tekan lama pada imej untuk simpan.'}}
"""
sub1("function jobSeasonEnd(rec){const J=S.job;if(!J)return;", CHAL + "function jobSeasonEnd(rec){const J=S.job;if(!J)return;")

# 3. cangkuk hujung musim (sebelum jobSeasonEnd, supaya kemenangan direkod sebelum pemecatan)
sub1("jobSeasonEnd(rec);seasonCelebrations(rec);",
     "try{chalSeasonEnd(rec)}catch(e){logErr(e&&e.message||e,'chal')}jobSeasonEnd(rec);seasonCelebrations(rec);")

# 4. meninggalkan kelab = cabaran gagal (dipanggil sebelum S.user dikosongkan)
sub1("function leaveClub(kind){const cid=S.user;if(!cid)return null;const c=S.clubs[cid];const J=S.job;",
     "function leaveClub(kind){const cid=S.user;if(!cid)return null;const c=S.clubs[cid];const J=S.job;try{chalLeave(kind)}catch(e){logErr(e&&e.message||e,'chalLeave')}")

# 5. skrin mula: pemilih mod
sub1("   ${ownClubBox()}\n   <h3>Kelab Liga Kampung</h3>",
     "   <section class=\"panel\"><span class=\"lbl\">Mod Cabaran</span><div class=\"row\"><button class=\"btn ${UI.chal?'':'primary'}\" data-act=\"chalsel\" data-arg=\"\">Kerjaya biasa</button><button class=\"btn ${UI.chal==='asia'?'primary':''}\" data-act=\"chalsel\" data-arg=\"asia\">Jalan ke Asia</button></div>\n"
     "    <p class=\"mute\" style=\"font-size:.88rem\">${UI.chal==='asia'?'Layakkan kelab pilihan kau ke Liga Juara Asia dalam 7 musim, bermula dari Liga Kampung. Empat teratas Liga Kebangsaan atau juara Piala FA dapat tempat itu. Kerjaya sambung biasa selepas cabaran tamat.':'Kerjaya biasa, tanpa sasaran khas. Atau pilih satu cabaran.'}</p></section>\n"
     "   ${ownClubBox()}\n   <h3>Kelab Liga Kampung</h3>")

# 6. tindakan: pilih mod, kad cabaran
sub1("  pkpick:a=>{pkApply(a);save();render()},",
     "  pkpick:a=>{pkApply(a);save();render()},\n"
     "  chalsel:a=>{const v=document.getElementById('mgr');if(v)S.manager=v.value.trim();UI.nAge=+val('mgr_age')||35;UI.nForm=val('mgr_form')||'4-4-2';UI.chal=a==='asia'?'asia':'';renderStart()},chalcard:()=>mChalCard(),")

# 7. mula kerjaya: cipta S.chal selepas snapBase
sub1("S.job=null;ensureState();resetFam();try{snapBase()}catch(e){}",
     "S.job=null;ensureState();resetFam();try{snapBase()}catch(e){}try{chalStart()}catch(e){logErr(e&&e.message||e,'chalStart')}")

# 8. panel di Utama
sub1("function vHome(){let out=onboardCard()+(S.ended?'':homeClubPanel());",
     "function vHome(){let out=onboardCard()+(S.ended?'':homeClubPanel())+chalPanel();")

# 9. skema 21 dan nilai lalai
sub1("if(S.own===undefined)S.own=null;", "if(S.own===undefined)S.own=null;if(S.chal===undefined)S.chal=null;")
sub1("const SCHEMA=20;", "const SCHEMA=21;")
sub1(" 20:()=>{/* v20 (2.13 Mod Pengurus)",
     " 21:()=>{/* v21 (3.0 Mod Cabaran): S.chal (cabaran aktif atau selesai), null untuk kerjaya biasa */if(S.chal===undefined)S.chal=null},\n 20:()=>{/* v20 (2.13 Mod Pengurus)")
P.write_text(t, encoding="utf-8"); print("OK 30a")
