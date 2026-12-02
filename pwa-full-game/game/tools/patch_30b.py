#!/usr/bin/env python3
"""3.0 bahagian 2: cabaran "Great Escape" + tetingkap pilihan selepas cabaran tamat (kedua-dua cabaran). Atas hasil patch_30a.
- Great Escape: pemain tidak pilih kelab. Game jalankan 20 pusingan Liga Kebangsaan tanpa pengguna, kemudian pemain ambil alih kelab tercorot.
  Jurang mata ke kedudukan 17 mesti 8 hingga 12 (ditala dengan simulasi); kalau tidak, 20 pusingan dijana semula dengan keputusan rawak lain (sehingga ESC_TRY kali, kemudian ambil yang terdekat).
  Bajet kecemasan sekali (tb dan baki). Dilindungi daripada dipecat sehingga pusingan 30 (peraturan biasa selepas itu).
  Menang: hujung musim itu tamat kedudukan 17 ke atas. Kalah: kedudukan 18 ke bawah, atau tinggalkan kelab (dipecat, letak jawatan, berpindah).
- Tetingkap pilihan (Teruskan / Letak jawatan / Bersara atau Game over) selepas cabaran tamat di hujung musim, untuk kedua-dua cabaran. Tutup tetingkap = Teruskan.
- Tiada R() baharu dalam jalan kerjaya biasa dan Jalan ke Asia, jadi benih sedia ada tak berubah."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)

# 1. lencana
sub1("d:'Melayakkan kelab dari Liga Kampung ke Liga Juara Asia dalam 7 musim.'}];",
     "d:'Melayakkan kelab dari Liga Kampung ke Liga Juara Asia dalam 7 musim.'},\n"
     "  {id:'chalescape',n:'Great Escape',ic:'🔓',cat:'Cabaran',d:'Menyelamatkan kelab tercorot Liga Kebangsaan daripada penyingkiran selepas mengambil alih pada pusingan 20.'}];")

# 2. umum: chalEnd boleh bawa maklumat tambahan; Jalan ke Asia minta tetingkap pilihan
sub1("function chalEnd(st,why){const C=S.chal;if(!C||C.st!=='on')return;C.st=st;C.end={s:S.season,no:Math.min(chalNo(),CHAL_ASIA_N),why:why||''}}",
     "function chalEnd(st,why,ex){const C=S.chal;if(!C||C.st!=='on')return;C.st=st;C.end=Object.assign({s:S.season,no:Math.min(chalNo(),C.k==='escape'?1:CHAL_ASIA_N),why:why||''},ex||{})}\n"
     "function chalLabel(C){return C&&C.k==='escape'?'Great Escape':'Jalan ke Asia'}")
sub1("if(rec.asia&&rec.asia.acl&&rec.asia.acl.includes(C.cid)){chalEnd('won','');",
     "if(rec.asia&&rec.asia.acl&&rec.asia.acl.includes(C.cid)){chalEnd('won','');C.ask=1;")
sub1("if(no>=CHAL_ASIA_N){chalEnd('lost',`${CHAL_ASIA_N} musim tamat tanpa tempat Liga Juara Asia.`);",
     "if(no>=CHAL_ASIA_N){chalEnd('lost',`${CHAL_ASIA_N} musim tamat tanpa tempat Liga Juara Asia.`);C.ask=1;")
sub1("function chalSeasonEnd(rec){const C=S.chal;if(!C||C.k!=='asia'",
     "function chalSeasonEnd(rec){const C=S.chal;if(C&&C.k==='escape')return escSeasonEnd(rec);if(!C||C.k!=='asia'")

# 3. chalLeave umum
i = t.index("function chalLeave(kind){"); j = t.index("function chalPanel(){")
t = t[:i] + r"""function chalLeave(kind){const C=S.chal;if(!C||C.st!=='on'||C.cid!==S.user)return;const esc_=C.k==='escape';let ex=null;
  if(esc_){try{const tb=leagueTable(1),k=tb.findIndex(r=>r.id===C.cid);ex={pos:k+1,pts:tb[k].pts}}catch(e){}}
  chalEnd('lost',`Kau meninggalkan ${C.nm} (${kind}) sebelum ${esc_?'kelab selamat daripada penyingkiran':'mendapat tempat Liga Juara Asia'}.`,ex);
  inbox('award',`Cabaran ${chalLabel(C)} gagal`,`Kau meninggalkan ${C.nm} (${kind}) sebelum ${esc_?'kelab selamat daripada penyingkiran':'mendapat tempat Liga Juara Asia'}, jadi cabaran gagal. Kerjaya kau terus seperti biasa dengan kelab lain. Kad kongsi ada di halaman Utama.`)}
""" + t[j:]

# 4. panel: asal jadi chalPanelAsia, pembahagi baharu
sub1("function chalPanel(){", "function chalPanelAsia(){")

# 5. logik Great Escape + tetingkap pilihan, sebelum drawChalCard
ESC = r"""// ===== 3.0 Mod Cabaran: Great Escape =====
const ESC_TRY=25,ESC_GAP=[8,12],ESC_RD=20,ESC_PROT=30,ESC_BUDGET=1000000;
function chalRound(){let r=0;for(let i=0;i<S.t&&i<S.tl.length;i++){const e=S.tl[i];if(e.c&&e.c[0]==='L')r=+e.c[1]}return r}
function chalProtOff(){const C=S.chal;return !!(C&&C.k==='escape'&&C.st==='on'&&C.cid===S.user&&C.s0===S.season&&chalRound()>ESC_PROT)}
function escapeBegin(){const mgr=(val('mgr')||'').trim()||'Pengurus',age=clamp(+val('mgr_age')||35,25,80),form=val('mgr_form')||'4-4-2';UI.busy=true;
  let ov=document.getElementById('proc');if(!ov){ov=document.createElement('div');ov.id='proc';ov.setAttribute('role','status');document.body.appendChild(ov)}
  ov.innerHTML=`<div class="procb"><span class="spin" aria-hidden="true"></span><b>Menyediakan Great Escape…</b><span class="mute">Menjalankan 20 pusingan Liga Kebangsaan</span></div>`;ov.className='on';
  setTimeout(()=>{try{escapeRun(mgr,age,form)}catch(e){logErr(e&&e.message||e,'escape');alertMsg('Gagal menyediakan Great Escape. Cuba jana dunia baharu.')}ov.className='';UI.busy=false},60)}
function escapeRun(mgr,age,form){
  S.manager=mgr;S.prof={born:S.season-age,origin:'',form};S.tac=null;S.user=null;S.job=null;S.chal=null;ensureState();
  const idx=tIndex('L',ESC_RD),snap=JSON.stringify(S);let best=null,bestD=1e9,ok=false,tries=0;
  for(let a=0;a<ESC_TRY&&!ok;a++){tries++;if(a>0){S=JSON.parse(snap);ensureState()}
    let n=0;while(S.t<=idx&&n++<400)advance();
    const tb=leagueTable(1),gap=tb[16].pts-tb[19].pts,d=gap<ESC_GAP[0]?ESC_GAP[0]-gap:gap>ESC_GAP[1]?gap-ESC_GAP[1]:0;
    if(d===0){ok=true;break}if(d<bestD){bestD=d;best=JSON.stringify(S)}}
  if(!ok&&best){S=JSON.parse(best);ensureState()}
  const tb=leagueTable(1),row=tb[19],cid=row.id,gap=tb[16].pts-row.pts;
  S.inbox=[];S.celQ=[];takeJob(cid);const c=S.clubs[cid];c.tb+=ESC_BUDGET;c.bal+=ESC_BUDGET;
  S.chal={k:'escape',cid,nm:c.name,kit:c.kit.slice(),mgr:S.manager,s0:S.season,no0:S.seasonNo,st:'on',pos0:20,pts0:row.pts,p0:row.p,gap0:gap,bud:ESC_BUDGET,tries};
  try{snapBase()}catch(e){}UI.chal='';UI.selClub=null;
  const w=windowInfo();const wtxt=w.open?`Jendela pindahan terbuka sehingga ${fmtDate(w.close,'long')}.`:w.next?`Jendela pindahan seterusnya dibuka ${fmtDate(w.next,'long')}.`:'Jendela pindahan sudah tutup.';
  inbox('board','Cabaran: Great Escape',`Lembaga ${c.name} melantik kau selepas ${row.p} perlawanan. Kelab di tangga terbawah dengan ${row.pts} mata, ${gap} mata di belakang kedudukan 17, iaitu zon selamat. Tinggal ${38-row.p} perlawanan. Tamat musim di kedudukan 17 ke atas untuk berjaya. Lembaga memberi bajet kecemasan ${fmtRM(ESC_BUDGET)}, sekali sahaja, untuk pindahan. ${wtxt} Kau dilindungi daripada dipecat sehingga pusingan ${ESC_PROT}.`);
  inbox('board','Selamat datang ke Pengurus Kampung',`Terima kasih kerana membeli dan bermain Pengurus Kampung ${VERSION}. Mulakan di halaman Cara main untuk panduan ringkas. Jumpa masalah atau ada cadangan? Hantar melalui halaman Maklum balas.`,{links:[['help','Buka Cara main'],['feedback','Buka Maklum balas']]});
  wageReview(null);inbox('youth','10 pemain pelapis menunggu',`Akademi ${c.name} mempunyai 10 pemain muda berusia 18 hingga 21 tahun. Semak bahagian pelapis di halaman Skuad.`);
  UI.view='home';UI.screen='game';save();render()}
function escSeasonEnd(rec){const C=S.chal;if(!C||C.st!=='on'||!S.user||S.user!==C.cid||!rec.user)return;const l=rec.user.l,pos=rec.user.pos;
  const row=leagueTable(l).find(r=>r.id===C.cid),pts=row?row.pts:0;
  if(l===1&&pos<=17){chalEnd('won','',{pos,pts});C.ask=1;(S.trophies=S.trophies||[]).push({s:S.season,c:C.cid,t:'Cabaran Great Escape berjaya'});
    inbox('award','Cabaran Great Escape berjaya',`${C.nm} tamat di kedudukan ${pos} dengan ${pts} mata dan selamat daripada penyingkiran. Kad kongsi cabaran ada di halaman Utama.`);
    achGive('chalescape',`${C.nm}, kedudukan ${pos}, ${pts} mata.`);return}
  chalEnd('lost',`${C.nm} tamat di kedudukan ${pos} dan turun taraf.`,{pos,pts});C.ask=1;
  inbox('award','Cabaran Great Escape gagal',`${C.nm} tamat di kedudukan ${pos} dengan ${pts} mata dan turun taraf. Cabaran tamat. Kad kongsi ada di halaman Utama.`);
  celebrate('chal|lost','down','Cabaran Great Escape gagal',`${C.nm} turun taraf. Kerjaya kau boleh terus dan kelab boleh naik semula.`,`Mod Cabaran · ${seasonLabel(S.season)}`)}
function chalPanelEsc(){const C=S.chal;
  if(C.st==='on'){const tb=leagueTable(1),k=tb.findIndex(r=>r.id===C.cid);if(k<0)return '';const me=tb[k],rd=chalRound();
    const gapTxt=k>=17?`${tb[16].pts-me.pts} mata ke kedudukan 17`:`${me.pts-tb[17].pts} mata atas zon turun`;
    return `<section class="panel"><span class="lbl">Mod Cabaran</span><h3>Great Escape</h3><div class="career">
    <div class="tile"><span class="lbl">Pusingan</span><b>${rd} / 38</b></div><div class="tile"><span class="lbl">Kedudukan</span><b>${k+1} / 20</b></div><div class="tile"><span class="lbl">Mata</span><b>${me.pts}</b></div><div class="tile"><span class="lbl">Jurang</span><b>${gapTxt}</b></div></div>
    <p class="mute" style="font-size:.88rem">Tamat musim di kedudukan 17 ke atas untuk berjaya. Tiga terbawah turun. Meninggalkan kelab ini menamatkan cabaran.${rd<=ESC_PROT?` Lembaga tidak memecat kau sehingga pusingan ${ESC_PROT}.`:''}</p></section>`}
  const won=C.st==='won';
  return `<section class="panel"><span class="lbl">Mod Cabaran</span><h3>Great Escape · ${won?'Berjaya':'Gagal'}</h3>
    <p class="mute" style="font-size:.9rem">${won?`${esc(C.nm)} selamat daripada penyingkiran dan tamat di kedudukan ${C.end.pos} (${seasonLabel(C.end.s)}).`:esc(C.end.why)}</p>
    <div class="row"><button class="btn" data-act="chalcard">Kad kongsi cabaran</button></div></section>`}
function chalPanel(){const C=S.chal;if(!C)return '';return C.k==='escape'?chalPanelEsc():chalPanelAsia()}
// Tetingkap pilihan selepas cabaran tamat di hujung musim. Dipaparkan sekali; tutup = teruskan.
function chalAskSoon(){const C=S.chal;if(!C||!C.ask||!S.user)return;setTimeout(chalAskOpen,350)}
function chalAskOpen(){const C=S.chal;if(!C||!C.ask||!S||!S.user||UI.screen!=='game')return;
  if(document.getElementById('modal').innerHTML||document.getElementById('summ').innerHTML||(typeof LIVE!=='undefined'&&LIVE)||(S.celQ&&S.celQ.length)||seqDue())return;
  C.ask=0;save();const won=C.st==='won',c=S.clubs[S.user];
  openModal(`<header><div><span class="lbl">Mod Cabaran</span><h2>${chalLabel(C)} ${won?'berjaya':'gagal'}</h2></div></header>
   <p>${won?'Cabaran selesai. Apa kau nak buat sekarang?':'Cabaran tamat tanpa kejayaan. Apa kau nak buat sekarang?'}</p>
   <div class="row" style="flex-direction:column;align-items:stretch;gap:10px">
    <button class="btn primary" data-act="chalcont">Teruskan bersama ${esc(c.name)}</button>
    <button class="btn" data-act="chalresign">Letak jawatan</button>
    <button class="btn bad" data-act="chalend">${won?'Bersara':'Game over'}</button></div>
   <p class="mute" style="font-size:.84rem">Teruskan: kerjaya sambung seperti biasa. Letak jawatan: kau tinggalkan kelab dan cari tawaran lain, reputasi turun sedikit. ${won?'Bersara':'Game over'}: kerjaya tamat dan ringkasan kerjaya keluar. Kau boleh mulakan kerjaya baharu selepas itu.</p>`)}
"""
sub1("async function drawChalCard(cv){", ESC + "async function drawChalCard(cv){")

# 6. kad: varian Great Escape
sub1("x.fillText('MOD CABARAN  ·  JALAN KE ASIA',W/2,96)", "x.fillText(C.k==='escape'?'MOD CABARAN  ·  GREAT ESCAPE':'MOD CABARAN  ·  JALAN KE ASIA',W/2,96)")
sub1("x.fillText('ASIA',ccx,ccy+3)", "x.fillText(C.k==='escape'?'GE':'ASIA',ccx,ccy+3)")
sub1("const line=won?`Layak ke Liga Juara Asia dalam ${C.end.no} musim`:`Tamat tanpa tempat Liga Juara Asia`;",
     "const esc2=C.k==='escape';const line=esc2?(won?`Selamat daripada penyingkiran`:`Turun taraf`):won?`Layak ke Liga Juara Asia dalam ${C.end.no} musim`:`Tamat tanpa tempat Liga Juara Asia`;")
sub1("const sub=`Bermula dari Liga Kampung, musim ${seasonLabel(C.s0)}`;",
     "const sub=esc2?`Ambil alih di tangga terbawah selepas ${C.p0} perlawanan, musim ${seasonLabel(C.s0)}`:`Bermula dari Liga Kampung, musim ${seasonLabel(C.s0)}`;")
sub1("const tiles=[[`${C.end.no} / ${CHAL_ASIA_N}`,'Musim digunakan'],[won?'YA':'TIDAK','Tempat Liga Juara Asia'],[seasonLabel(C.end.s),'Musim tamat']];",
     "const tiles=esc2?[[`${C.pos0} → ${C.end.pos||'?'}`,'Kedudukan'],[`${C.end.pts!=null?C.end.pts-C.pts0:'?'}`,'Mata dikutip'],[seasonLabel(C.end.s),'Musim tamat']]:[[`${C.end.no} / ${CHAL_ASIA_N}`,'Musim digunakan'],[won?'YA':'TIDAK','Tempat Liga Juara Asia'],[seasonLabel(C.end.s),'Musim tamat']];")
sub1("UI.cardName=`kad-cabaran-asia-${String(C.nm)", "UI.cardName=`kad-cabaran-${C.k==='escape'?'escape':'asia'}-${String(C.nm)")
sub1("<h2>Jalan ke Asia · ${esc(C.nm)}</h2>", "<h2>${chalLabel(C)} · ${esc(C.nm)}</h2>")
sub1('alt="Kad cabaran Jalan ke Asia"', 'alt="Kad cabaran ${chalLabel(C)}"')

# 7. kaitan: pemecatan, skrin mula, ACT, render
sub1("const prot=J.since===S.season&&c.bal>PROT_BAL;", "const prot=J.since===S.season&&c.bal>PROT_BAL&&!chalProtOff();")
sub1("data-act=\"chalsel\" data-arg=\"asia\">Jalan ke Asia</button></div>",
     "data-act=\"chalsel\" data-arg=\"asia\">Jalan ke Asia</button><button class=\"btn ${UI.chal==='escape'?'primary':''}\" data-act=\"chalsel\" data-arg=\"escape\">Great Escape</button></div>")
sub1("<p class=\"mute\" style=\"font-size:.88rem\">${UI.chal==='asia'?'Layakkan",
     "<p class=\"mute\" style=\"font-size:.88rem\">${UI.chal==='escape'?'Kau tak pilih kelab. Game jalankan 20 pusingan Liga Kebangsaan, kemudian kau ambil alih kelab di tangga terbawah dengan 18 perlawanan berbaki. Tamat musim di kedudukan 17 ke atas untuk berjaya. Tiga terbawah turun. Lembaga beri bajet kecemasan sekali sahaja. Kerjaya sambung biasa selepas cabaran tamat.':UI.chal==='asia'?'Layakkan")
sub1("<button class=\"btn primary\" data-act=\"startgame\" ${sel?'':'disabled'}>${sel?'Urus '+esc(S.clubs[sel].name):'Pilih kelab dahulu'}</button>",
     "<button class=\"btn primary\" data-act=\"startgame\" ${sel||UI.chal==='escape'?'':'disabled'}>${UI.chal==='escape'?'Mula Great Escape':sel?'Urus '+esc(S.clubs[sel].name):'Pilih kelab dahulu'}</button>")
sub1("${ownClubBox()}", "${UI.chal==='escape'?'':ownClubBox()}")
sub1("<h3>Kelab Liga Kampung</h3>", "${UI.chal==='escape'?'':'<h3>Kelab Liga Kampung</h3>'}")
sub1("<div class=\"cards\">${S.lg[3].slice()", "<div class=\"cards\">${UI.chal==='escape'?'':S.lg[3].slice()")
sub1("UI.chal=a==='asia'?'asia':'';renderStart()}", "UI.chal=a==='asia'?'asia':a==='escape'?'escape':'';renderStart()}")
sub1("startgame:()=>{if(!UI.selClub)return;", "startgame:()=>{if(UI.chal==='escape')return escapeBegin();if(!UI.selClub)return;")
sub1("chalcard:()=>mChalCard(),",
     "chalcard:()=>mChalCard(),\n  chalcont:()=>{if(S.chal)S.chal.choice='terus';closeModal();save();render()},\n"
     "  chalresign:()=>{if(S.chal)S.chal.choice='letak';closeModal();resignUser();save();render()},\n"
     "  chalend:()=>{if(S.chal)S.chal.choice=S.chal.st==='won'?'bersara':'gameover';S.ended=true;S.job.dead=true;save();closeModal();render()},")
sub1("seqOpen(0);else celShow()}catch(e){}},400)}", "seqOpen(0);else{celShow();chalAskOpen()}}catch(e){}},400)}")
sub1("UI.celCur=null;closeModal();celShow()},achtab", "UI.celCur=null;closeModal();celShow();try{chalAskOpen()}catch(e){}},achtab")
sub1("<main>${renderView()}</main></div>`}", "<main>${renderView()}</main></div>`;try{chalAskSoon()}catch(e){}}")

P.write_text(t, encoding="utf-8")
print("patch_30b ok")
