#!/usr/bin/env python3
"""3.0 dunia 120 kelab, langkah 5: skrin pemilihan kelab (selepas patch_30l).
Dunia baharu: tab Amatur..Kebangsaan + tab Super dikunci, carian nama/bandar/gelaran, penapis negeri.
Cabaran Asia/Anak Tempatan: Liga Negeri sahaja. Kelab sendiri ganti kelab terlemah Liga Kampung. Dunia lama tidak berubah."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)

# kelab sendiri: kelab terlemah Liga Kampung (tahap 5 dunia baharu, tahap 3 dunia lama)
sub1("function ownWeakest(){return S.lg[3].slice()", "function ownLg(){return WORLD===6?5:3}\nfunction ownWeakest(){return S.lg[ownLg()].slice()")
sub1("msg:`${name} menggantikan ${S.own.was.name} dalam Liga Kampung.`}}", "msg:`${name} menggantikan ${S.own.was.name} dalam ${LG_NAME[ownLg()]}.`}}")
sub1("Ia menggantikan kelab Liga Kampung yang paling lemah dalam dunia ini", "Ia menggantikan kelab ${LG_NAME[ownLg()]} yang paling lemah dalam dunia ini")

# pemilih kelab
sub1("function renderStart(){const sel=UI.selClub;", r"""function csCard(cid,sel,lockMsg){const c=S.clubs[cid];const lk=lockMsg||(UI.chal==='local'&&!locOK(c.state)?'Negeri ini ada kurang 3 kelab liga':'');return `
    <button class="ccard${sel===cid?' sel':''}"${lk?' disabled aria-disabled="true" style="opacity:.55;cursor:not-allowed"':''} data-act="selclub" data-arg="${cid}">
     <div class="t">${kit(cid,1)}<div><div class="n">${esc(c.name)}</div><div class="k">${esc(c.nick)} · ${esc(c.dist)}, ${esc(c.state)}</div></div></div>
     <dl class="kv"><dt>Kekuatan</dt><dd class="num">${clubStrength(cid).toFixed(1)}</dd><dt>Stadium</dt><dd>${esc(c.stadium)} (${c.cap.toLocaleString('ms-MY')})</dd><dt>Baki</dt><dd class="num">${fmtRM(c.bal)}</dd><dt>Bajet pindahan</dt><dd class="num">${fmtRM(c.tb)}</dd><dt>Jangkaan</dt><dd>${expectation(cid)}</dd></dl>${lk?'<div class="k" style="color:var(--hot)">'+lk+'</div>':''}
    </button>`}
const CS_TABS=[6,5,4,3,2,1];
function csTab(){if(UI.chal==='asia'||UI.chal==='local')return 3;return CS_TABS.includes(UI.csTab)?UI.csTab:5}
function csFilter(ids){const q=(UI.csQ||'').trim().toLowerCase(),st=UI.csState||'';return ids.filter(id=>{const c=S.clubs[id];if(st&&c.state!==st)return false;if(!q)return true;return [c.name,c.nick,c.dist,c.state].some(x=>(x||'').toLowerCase().includes(q))})}
function csListHTML(){const tab=csTab(),ids=csFilter(S.lg[tab]).sort((a,b)=>clubStrength(b)-clubStrength(a)),sel=UI.selClub,lock=tab===1?'Dikunci: capai '+LG_NAME[1]+' melalui kenaikan taraf atau tawaran kontrak':'';
  return (ids.length?ids.map(id=>csCard(id,sel,lock)).join(''):'<p class="mute">Tiada kelab padan dengan carian ini.</p>')}
function csPicker(){if(UI.chal==='escape')return '';
  if(WORLD!==6)return '<h3>Kelab '+LG_NAME[3]+'</h3><div class="cards">'+S.lg[3].slice().sort((a,b)=>clubStrength(b)-clubStrength(a)).map(id=>csCard(id,UI.selClub)).join('')+'</div>';
  const tab=csTab(),one=UI.chal==='asia'||UI.chal==='local';const states=[...new Set(S.lg[tab].map(id=>S.clubs[id].state))].sort();
  return `<div class="row" role="tablist" aria-label="Divisyen">${(one?[3]:CS_TABS).map(l=>`<button class="btn ${l===tab?'primary':''}" role="tab" aria-selected="${l===tab}" data-act="cstab" data-arg="${l}">${LG_NAME[l]}${l===1?' 🔒':''}</button>`).join('')}</div>
   ${tab===1?`<p class="mute" style="font-size:.88rem">${LG_NAME[1]} tak boleh dipilih terus. Kau sampai ke sana melalui kenaikan taraf, atau bila kelab ${LG_NAME[1]} menawarkan kontrak kepada pengurus ${LG_NAME[2]} yang berjaya.</p>`:''}
   <div class="row"><label class="lbl" for="cs_q">Cari kelab</label><input type="text" id="cs_q" placeholder="Nama, bandar atau gelaran" value="${esc(UI.csQ||'')}" data-inp="csq" style="min-width:220px"><label class="lbl" for="cs_st">Negeri</label><select id="cs_st" data-chg="csst"><option value="">Semua negeri</option>${states.map(s=>`<option ${s===UI.csState?'selected':''}>${esc(s)}</option>`).join('')}</select></div>
   <div class="cards" id="cslist">${csListHTML()}</div>`}
function renderStart(){const sel=UI.selClub;""")
# masthead
sub1("<p>Tiga divisyen, 60 kelab daerah fiksyen. Kau bermula di Liga Kampung, divisyen ketiga. Tiga teratas naik ke Liga Negeri, dan tiga teratas Liga Negeri naik ke Liga Kebangsaan. Kerjaya kau",
     "<p>${WORLD===6?'Enam divisyen, 120 kelab daerah fiksyen. Pilih kelab dari '+LG_NAME[6]+' hingga '+LG_NAME[2]+'. '+LG_NAME[1]+' hanya dicapai melalui kenaikan taraf atau tawaran kontrak. Tiga teratas setiap divisyen naik, kecuali dua teratas '+LG_NAME[2]+' naik ke '+LG_NAME[1]+'.':'Tiga divisyen, 60 kelab daerah fiksyen. Kau bermula di Liga Kampung, divisyen ketiga. Tiga teratas naik ke Liga Negeri, dan tiga teratas Liga Negeri naik ke Liga Kebangsaan.'} Kerjaya kau")
# senarai kad lama diganti picker
a = t.index("   ${UI.chal==='escape'?'':'<h3>Kelab '+LG_NAME[3]+'</h3>'}")
b = t.index("   <p class=\"mute\" style=\"font-size:.85rem\">Semua pemain, pengurus dan kelab adalah rekaan.")
t = t[:a] + "   ${csPicker()}\n" + t[b:]
sub1("Setiap kelab boleh daftar maksimum 5 import: 3 dari Asia dan 2 dari benua lain.</p>",
     "${WORLD===6?'Kelab '+LG_NAME[1]+' boleh daftar maksimum 6 import: 3 dari Asia dan 3 dari benua lain. Kelab lain maksimum 5: 3 dari Asia dan 2 dari benua lain.':'Setiap kelab boleh daftar maksimum 5 import: 3 dari Asia dan 2 dari benua lain.'}</p>")
# tindakan
sub1("  selclub:a=>{", "  cstab:a=>{const v=document.getElementById('mgr');if(v)S.manager=v.value.trim();UI.nAge=+val('mgr_age')||35;UI.nForm=val('mgr_form')||'4-4-2';UI.csTab=+a;UI.csState='';renderStart()},\n  selclub:a=>{")
sub1("startgame:()=>{if(UI.chal==='escape')return escapeBegin();if(!UI.selClub)return;",
     "startgame:()=>{if(UI.chal==='escape')return escapeBegin();if(!UI.selClub)return;if(WORLD===6&&S.clubs[UI.selClub].tier===1)return;")
sub1("UI.chal=a==='asia'?'asia':a==='escape'?'escape':a==='local'?'local':'';if(UI.chal==='local'&&UI.selClub&&!locSelOK(UI.selClub))UI.selClub=null;",
     "UI.chal=a==='asia'?'asia':a==='escape'?'escape':a==='local'?'local':'';if((UI.chal==='asia'||UI.chal==='local')&&UI.selClub&&S.clubs[UI.selClub].tier!==3)UI.selClub=null;if(UI.chal==='local'&&UI.selClub&&!locSelOK(UI.selClub))UI.selClub=null;")
# carian langsung dan penapis
sub1("document.addEventListener('change',e=>{", "const INP={csq:(a,t)=>{UI.csQ=t.value;const l=document.getElementById('cslist');if(l)l.innerHTML=csListHTML()}};\ndocument.addEventListener('input',e=>{const t=e.target.closest('[data-inp]');if(!t)return;const f=INP[t.dataset.inp];if(f)f(t.dataset.arg,t)});\ndocument.addEventListener('change',e=>{")
sub1("const CHG={", "const CHG={csst:(a,t)=>{UI.csState=t.value;const l=document.getElementById('cslist');if(l)l.innerHTML=csListHTML()},") if t.count("const CHG={")==1 else None
P.write_text(t, encoding="utf-8"); print("ok")
