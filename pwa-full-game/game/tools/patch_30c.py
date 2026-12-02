#!/usr/bin/env python3
"""3.0 bahagian 3: cabaran "Anak Tempatan". Atas hasil patch_30b.
- Anak tempatan = nat MAS dan p.bp sama dengan negeri kelab (p.bp sudah wujud, jadi tiada data pemain atau aliran PRNG baharu).
- Hanya negeri dengan sekurang-kurangnya 3 kelab liga dalam dunia itu boleh dipilih; kelab lain dikunci dengan sebab.
- Hari pertama: semua pemain bukan tempatan (skuad utama + pelapis) ditukar di tempat (id sama) dengan pemain tempatan baharu, kedudukan dan tahap setara.
  Hanya pada laluan cabaran, jadi benih kerjaya biasa dan cabaran lain tak berubah.
- Sekat: canBuy (beli, ejen bebas, Bosman) dan loanRequest. Pelapis akademi kelab pengguna dipaksa bp=negeri tanpa panggilan R().
- Menang: juara Liga Kebangsaan dengan skuad 100% tempatan (lencana chalnegeri + kad). Juara divisyen bawah: mesej inbox sahaja. Tiada tarikh akhir.
- Lepaskan sekatan (pengesahan, amaran tidak boleh diundur) = tamat tanpa lencana. Tinggalkan kelab = gagal."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)

# 1. lencana
sub1("selepas mengambil alih pada pusingan 20.'}];",
     "selepas mengambil alih pada pusingan 20.'},\n"
     "  {id:'chalnegeri',n:'Anak Tempatan',ic:'🏠',cat:'Cabaran',d:'Menjuarai Liga Kebangsaan dengan skuad 100% pemain kelahiran negeri kelab.'}];")

# 2. pembantu
sub1("function chalEnd(st,why,ex){const C=S.chal;if(!C||C.st!=='on')return;C.st=st;C.end=Object.assign({s:S.season,no:Math.min(chalNo(),C.k==='escape'?1:CHAL_ASIA_N),why:why||''},ex||{})}",
     "function chalEnd(st,why,ex){const C=S.chal;if(!C||C.st!=='on')return;C.st=st;C.end=Object.assign({s:S.season,no:C.k==='local'?chalNo():Math.min(chalNo(),C.k==='escape'?1:CHAL_ASIA_N),why:why||''},ex||{})}")
sub1("function chalLabel(C){return C&&C.k==='escape'?'Great Escape':'Jalan ke Asia'}",
     "function chalLabel(C){return C&&C.k==='escape'?'Great Escape':C&&C.k==='local'?'Anak Tempatan':'Jalan ke Asia'}")
sub1("function chalSeasonEnd(rec){const C=S.chal;if(C&&C.k==='escape')return escSeasonEnd(rec);",
     "function chalSeasonEnd(rec){const C=S.chal;if(C&&C.k==='escape')return escSeasonEnd(rec);if(C&&C.k==='local')return locSeasonEnd(rec);")
sub1("function chalPanel(){const C=S.chal;if(!C)return '';return C.k==='escape'?chalPanelEsc():chalPanelAsia()}",
     "function chalPanel(){const C=S.chal;if(!C)return '';return C.k==='escape'?chalPanelEsc():C.k==='local'?chalPanelLoc():chalPanelAsia()}")

# 3. chalLeave umum
i = t.index("function chalLeave(kind){"); j = t.index("function chalPanelAsia(){")
t = t[:i] + r"""function chalLeave(kind){const C=S.chal;if(!C||C.st!=='on'||C.cid!==S.user)return;const esc_=C.k==='escape',loc=C.k==='local';let ex=null;
  if(esc_){try{const tb=leagueTable(1),k=tb.findIndex(r=>r.id===C.cid);ex={pos:k+1,pts:tb[k].pts}}catch(e){}}
  const goal=esc_?'kelab selamat daripada penyingkiran':loc?'menjuarai Liga Kebangsaan dengan skuad 100% tempatan':'mendapat tempat Liga Juara Asia';
  chalEnd('lost',`Kau meninggalkan ${C.nm} (${kind}) sebelum ${goal}.`,ex);
  inbox('award',`Cabaran ${chalLabel(C)} gagal`,`Kau meninggalkan ${C.nm} (${kind}) sebelum ${goal}, jadi cabaran gagal. Kerjaya kau terus seperti biasa dengan kelab lain. Kad kongsi ada di halaman Utama.`)}
""" + t[j:]

# 4. logik Anak Tempatan (sebelum panel Asia)
LOC = r"""// ===== 3.0 Mod Cabaran: Anak Tempatan =====
const LOC_MIN=3;
function locCount(st){return Object.values(S.clubs).filter(c=>c.tier>0&&c.state===st).length}
function locOK(st){return locCount(st)>=LOC_MIN}
function locSelOK(cid){return UI.chal!=='local'||!S.clubs[cid]||locOK(S.clubs[cid].state)}
function isLoc(p,st){return !!p&&p.nat==='MAS'&&p.bp===st}
function locOn(){const C=S.chal;return !!(C&&C.k==='local'&&C.st==='on'&&C.cid===S.user)}
function atErr(p){if(!locOn())return '';return isLoc(p,S.chal.state)?'':`Bukan anak tempatan ${S.chal.state}. Cabaran Anak Tempatan hanya benarkan pemain warganegara Malaysia kelahiran ${S.chal.state}.`}
function locSquad(){const c=S.clubs[S.user],st=S.chal.state;const ids=[...c.players,...(c.res||[])];return[ids.filter(id=>isLoc(S.players[id],st)).length,ids.length]}
function locConvert(c,st){let n=0;[...c.players,...(c.res||[])].forEach(id=>{const o=S.players[id];if(!o||isLoc(o,st))return;
  const np=makePlayer(o.pos,Math.max(3,ability(o)),originFor(st),o.age,false,st);delete S.players[np.id];
  const keep={id:o.id,club:o.club,res:o.res,no:o.no,wage:o.wage,ctr:o.ctr,loan:o.loan};
  Object.assign(o,np,keep);o.nat='MAS';o.imp=false;o.bp=st;if(!o.res)o.wage=wageFor(o);n++});return n}
function locStart(c){if(!c||c.tier!==3||!locOK(c.state))return;
  S.chal={k:'local',cid:S.user,nm:c.name,kit:c.kit.slice(),mgr:S.manager,s0:S.season,no0:S.seasonNo,st:'on',state:c.state};
  const n=locConvert(c,c.state);S.chal.n0=n;
  try{setUserAuto(S.prof.form);spAutoFill();snapBase()}catch(e){logErr(e&&e.message||e,'locStart')}
  inbox('board','Cabaran: Anak Tempatan',`Menangi Liga Kebangsaan bersama ${c.name} dengan skuad 100% anak ${c.state}. ${n} pemain bukan tempatan sudah diganti dengan pemain tempatan baharu. Selepas ini kau hanya boleh beli, pinjam atau tandatangan pemain warganegara Malaysia kelahiran ${c.state}, dan pelapis akademi pun tempatan. Tiada had masa. Meninggalkan kelab ini menamatkan cabaran. Kau boleh lepaskan sekatan dari halaman Utama, tetapi keputusan itu tidak boleh diundur dan tiada lencana.`)}
function locSeasonEnd(rec){const C=S.chal;if(!C||C.st!=='on'||!S.user||S.user!==C.cid||!rec.user||rec.user.pos!==1)return;const l=rec.user.l,no=chalNo();
  if(l===1){const[n,tt]=locSquad();
    if(n===tt){chalEnd('won','',{n,t:tt});C.ask=1;(S.trophies=S.trophies||[]).push({s:S.season,c:C.cid,t:'Cabaran Anak Tempatan berjaya'});
      inbox('award','Cabaran Anak Tempatan berjaya',`${C.nm} juara Liga Kebangsaan dengan skuad 100% anak ${C.state}, pada musim ke-${no}. Kad kongsi cabaran ada di halaman Utama.`);
      achGive('chalnegeri',`${C.nm}, ${C.state}, musim ke-${no}.`)}
    return}
  inbox('league',`Anak Tempatan: juara ${LG_NAME[l]||'divisyen'}`,`${C.nm} juara ${LG_NAME[l]||'divisyen'} dengan skuad tempatan. Cabaran belum tamat: menangi Liga Kebangsaan untuk berjaya.`,{read:true})}
function mLocRelease(){openModal(`<header><div><span class="lbl">Mod Cabaran</span><h2>Lepaskan sekatan?</h2></div></header>
  <p>Cabaran Anak Tempatan tamat sekarang tanpa lencana, dan kau boleh ambil pemain dari mana-mana negeri semula. <b>Keputusan ini tidak boleh diundur.</b></p>
  <div class="row"><button class="btn bad" data-act="chalreleaseok">Ya, lepaskan sekatan</button><button class="btn" data-act="close">Batal</button></div>`)}
function locRelease(){const C=S.chal;if(!C||C.k!=='local'||C.st!=='on')return;chalEnd('lost','Sekatan dilepaskan sebelum menjuarai Liga Kebangsaan dengan skuad 100% tempatan.',{rel:1});
  inbox('award','Cabaran Anak Tempatan ditamatkan',`Kau lepaskan sekatan anak tempatan di ${C.nm}. Cabaran tamat tanpa lencana dan kerjaya sambung seperti biasa.`);closeModal();save();render()}
function chalPanelLoc(){const C=S.chal;
  if(C.st==='on'){const[n,tt]=locSquad(),c=S.clubs[C.cid];
    return `<section class="panel"><span class="lbl">Mod Cabaran</span><h3>Anak Tempatan</h3><div class="career">
    <div class="tile"><span class="lbl">Negeri</span><b>${esc(C.state)}</b></div><div class="tile"><span class="lbl">Skuad tempatan</span><b>${n} / ${tt}</b></div><div class="tile"><span class="lbl">Divisyen kini</span><b>${LG_SHORT[c?c.tier:3]||'—'}</b></div></div>
    <p class="mute" style="font-size:.88rem">Hanya warganegara Malaysia kelahiran ${esc(C.state)} boleh masuk kelab: beli, ejen bebas, pinjaman dan pelapis akademi. Menangi Liga Kebangsaan dengan skuad 100% tempatan. Tiada had masa. Meninggalkan kelab ini menamatkan cabaran.</p>
    <div class="row"><button class="btn sm" data-act="chalrelease">Lepaskan sekatan</button></div></section>`}
  const won=C.st==='won',rel=!!(C.end&&C.end.rel);
  return `<section class="panel"><span class="lbl">Mod Cabaran</span><h3>Anak Tempatan · ${won?'Berjaya':rel?'Ditamatkan':'Gagal'}</h3>
    <p class="mute" style="font-size:.9rem">${won?`${esc(C.nm)} juara Liga Kebangsaan dengan skuad 100% anak ${esc(C.state)} pada musim ke-${C.end.no} (${seasonLabel(C.end.s)}).`:esc(C.end.why)}</p>
    <div class="row"><button class="btn" data-act="chalcard">Kad kongsi cabaran</button></div></section>`}
"""
sub1("function chalPanelAsia(){", LOC + "function chalPanelAsia(){")

# 5. permulaan cabaran
sub1("if(k!=='asia'||!c||c.tier!==3)return;", "if(k==='local')return locStart(c);if(k!=='asia'||!c||c.tier!==3)return;")

# 6. sekat pemain masuk
sub1("function canBuy(cid,p,fee,wage,loan,bos){const c=S.clubs[cid];",
     "function canBuy(cid,p,fee,wage,loan,bos){const c=S.clubs[cid];if(cid===S.user){const ae=atErr(p);if(ae)return ae}")
sub1("if(!p.club||S.clubs[p.club].tier===0)return{ok:false,msg:'Pinjaman hanya untuk pemain kelab liga.'};",
     "if(!p.club||S.clubs[p.club].tier===0)return{ok:false,msg:'Pinjaman hanya untuk pemain kelab liga.'};{const ae=atErr(p);if(ae)return{ok:false,msg:ae}}")
sub1("(R()<yl*.12?1:0));p.res=true;p.club=c.id;",
     "(R()<yl*.12?1:0));if(locOn()&&c.id===S.user){p.nat='MAS';p.imp=false;p.bp=c.state}p.res=true;p.club=c.id;")

# 7. tetingkap pilihan: amaran
sub1('<p class="mute" style="font-size:.84rem">Teruskan: kerjaya sambung seperti biasa.',
     '<p class="mute" style="font-size:.84rem">Teruskan: kerjaya sambung seperti biasa.${C.k===\'local\'&&won?\' Sekatan anak tempatan dilepaskan, dan keputusan ini tidak boleh diundur.\':\'\'}')

# 8. kad kongsi
sub1("x.fillText(C.k==='escape'?'MOD CABARAN  ·  GREAT ESCAPE':'MOD CABARAN  ·  JALAN KE ASIA',W/2,96)",
     "x.fillText(C.k==='escape'?'MOD CABARAN  ·  GREAT ESCAPE':C.k==='local'?'MOD CABARAN  ·  ANAK TEMPATAN':'MOD CABARAN  ·  JALAN KE ASIA',W/2,96)")
sub1("x.fillText(C.k==='escape'?'GE':'ASIA',ccx,ccy+3)", "x.fillText(C.k==='escape'?'GE':C.k==='local'?'AT':'ASIA',ccx,ccy+3)")
sub1("x.fillText(won?'CABARAN BERJAYA':'CABARAN GAGAL',W/2,548)",
     "x.fillText(won?'CABARAN BERJAYA':(C.end&&C.end.rel)?'CABARAN DITAMATKAN':'CABARAN GAGAL',W/2,548)")
sub1("const line=esc2?", "const line=C.k==='local'?(won?`Juara Liga Kebangsaan, skuad 100% anak ${C.state}`:`Sasaran tidak dicapai`):esc2?")
sub1("const sub=esc2?", "const sub=C.k==='local'?`Anak ${C.state} sahaja, bermula musim ${seasonLabel(C.s0)}`:esc2?")
sub1("const tiles=esc2?[", "const tiles=C.k==='local'?[[`${C.end.no}`,'Musim digunakan'],[won?'YA':'TIDAK','Juara Liga Kebangsaan'],[seasonLabel(C.end.s),'Musim tamat']]:esc2?[")
sub1("C.k==='escape'?'escape':'asia'}-${String(C.nm)", "C.k==='escape'?'escape':C.k==='local'?'anak-tempatan':'asia'}-${String(C.nm)")

# 9. skrin mula
sub1('data-act="chalsel" data-arg="escape">Great Escape</button></div>',
     'data-act="chalsel" data-arg="escape">Great Escape</button><button class="btn ${UI.chal===\'local\'?\'primary\':\'\'}" data-act="chalsel" data-arg="local">Anak Tempatan</button></div>')
sub1(":UI.chal==='asia'?'Layakkan kelab pilihan kau",
     ":UI.chal==='local'?'Menangi Liga Kebangsaan dengan skuad 100% pemain kelahiran negeri kelab kau. Pada hari pertama, semua pemain yang bukan warganegara Malaysia kelahiran negeri itu diganti dengan pemain tempatan baharu yang setara. Selepas itu kau hanya boleh beli, pinjam atau tandatangan anak tempatan, dan pelapis akademi pun tempatan. Hanya negeri yang ada sekurang-kurangnya 3 kelab liga dalam dunia ini boleh dipilih. Kelab negeri lain dikunci. Tiada had masa. Kau boleh lepaskan sekatan bila-bila masa, tetapi keputusan itu tidak boleh diundur dan tiada lencana.':UI.chal==='asia'?'Layakkan kelab pilihan kau")
sub1("${sel||UI.chal==='escape'?'':'disabled'}", "${(sel&&locSelOK(sel))||UI.chal==='escape'?'':'disabled'}")
sub1("sel?'Urus '+esc(S.clubs[sel].name):'Pilih kelab dahulu'}", "sel?(locSelOK(sel)?'Urus '+esc(S.clubs[sel].name):'Negeri dikunci'):'Pilih kelab dahulu'}")
sub1(".map(cid=>{const c=S.clubs[cid];return `\n    <button class=\"ccard${sel===cid?' sel':''}\" data-act=\"selclub\" data-arg=\"${cid}\">",
     ".map(cid=>{const c=S.clubs[cid];const lk=UI.chal==='local'&&!locOK(c.state);return `\n    <button class=\"ccard${sel===cid?' sel':''}\"${lk?' disabled aria-disabled=\"true\" style=\"opacity:.55;cursor:not-allowed\"':''} data-act=\"selclub\" data-arg=\"${cid}\">")
sub1("<dt>Jangkaan</dt><dd>${expectation(cid)}</dd></dl>\n    </button>",
     "<dt>Jangkaan</dt><dd>${expectation(cid)}</dd></dl>${lk?'<div class=\"k\" style=\"color:var(--hot)\">Negeri ini ada kurang 3 kelab liga</div>':''}\n    </button>")
sub1("UI.chal=a==='asia'?'asia':a==='escape'?'escape':'';renderStart()}",
     "UI.chal=a==='asia'?'asia':a==='escape'?'escape':a==='local'?'local':'';if(UI.chal==='local'&&UI.selClub&&!locSelOK(UI.selClub))UI.selClub=null;renderStart()}")
sub1("startgame:()=>{if(UI.chal==='escape')return escapeBegin();if(!UI.selClub)return;",
     "startgame:()=>{if(UI.chal==='escape')return escapeBegin();if(!UI.selClub)return;if(!locSelOK(UI.selClub))return alertMsg('Negeri ini ada kurang 3 kelab liga, jadi tak boleh dipilih untuk cabaran Anak Tempatan.');")

# 10. aksi
sub1("chalcont:()=>{if(S.chal)S.chal.choice='terus'", "chalrelease:()=>mLocRelease(),chalreleaseok:()=>locRelease(),chalcont:()=>{if(S.chal)S.chal.choice='terus'")

P.write_text(t, encoding="utf-8"); print("patch_30c OK")
