#!/usr/bin/env python3
"""3.0: jaga save lama. Dialog di skrin tajuk, sandaran sekali sebelum naik taraf, kad sekali untuk pemain lama."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:70]); t = t.replace(old, new)

JS = r"""// ===== Jaga save lama (3.0) =====
// 'pk3-backup-pra30': salinan mentah auto-save sebelum 3.0 menyentuhnya. 'pk3-kad30': '0' kad belum dibaca, '1' selesai.
const BK30='pk3-backup-pra30';
function jagaModal(h){openModal(h);document.querySelector('#modal .modal').classList.add('jaga')}
function lsGet(k){try{return localStorage.getItem(k)}catch(e){return null}}
function lsSet(k,v){try{localStorage.setItem(k,v);return true}catch(e){return false}}
function isPra30(raw){try{const s=raw&&parseSave(raw).s;return !!s&&(s.sv||1)<22}catch(e){return false}}
function boot30(){if(lsGet('pk3-kad30')!==null)return;const auto=lsGet(skey('auto'));const lama=isPra30(auto);
  if(lama&&!lsGet(BK30))lsSet(BK30,auto);
  lsSet('pk3-kad30',lama||['1','2','3'].some(n=>isPra30(lsGet(skey(n))))?'0':'1')}
// Fail .pksave daripada simpanan mentah, tanpa memuatkannya ke dalam game (sv asal kekal).
function dl30(){try{const raw=lsGet(BK30)||lsGet(skey('auto'))||['1','2','3'].map(n=>lsGet(skey(n))).find(Boolean);const s=parseSave(raw).s;if(!s)throw 0;
    const j=JSON.stringify(s),txt=window.LZString?'B'+LZString.compressToBase64(j):j;const url=URL.createObjectURL(new Blob([txt],{type:'text/plain'}));
    const a=document.createElement('a');a.href=url;a.download='pengurus-kampung-sandaran-sebelum-3.0.pksave';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),4000)}
  catch(e){alertMsg('Sandaran tidak dapat dibaca.')}}
function mKad30(){if(lsGet('pk3-kad30')!=='0')return;const tiada=isPra30(lsGet(skey('auto')))&&!lsGet(BK30);
  jagaModal(`<header><h2>Save lama anda berharga</h2></header><p>Kerjaya lama kekal dengan susunan liga asal. Susunan liga baharu hanya untuk kerjaya baharu.</p><p>Simpanan Awan ada satu slot sahaja bagi setiap key. Untuk simpan lebih daripada satu kerjaya, guna Slot 1 hingga 3 atau muat turun fail .pksave.</p>${tiada?'<p><b>Storan pelayar penuh, jadi sandaran automatik tidak dibuat. Muat turun fail sekarang.</b></p>':''}<div class="row"><button class="btn primary" data-act="bk30dl">Muat turun sandaran</button><button class="btn" data-act="kad30ok">Faham</button></div>`)}
function baruGo(){closeModal();UI.hist=[];UI.lastKey=null;newWorld();UI.selClub=null;UI.screen='game';UI.saveMsg=null;render()}
const JAGA_H='<header><h2>Jaga kerjaya lama anda</h2><button class="btn sm" data-act="close">Batal</button></header>';
function mJaga(){jagaModal(`${JAGA_H}<p>Kerjaya dalam auto-save akan ditulis ganti sebaik anda memilih kelab baharu. Simpan dahulu jika mahu kembali kepadanya.</p><div class="row"><button class="btn primary" data-act="jagapilih">Simpan ke slot dahulu</button><button class="btn bad" data-act="jagaterus">Teruskan tanpa simpan</button></div>`)}
function mJagaSlot(){const m=getMeta();jagaModal(`${JAGA_H}<p>Pilih slot untuk kerjaya dalam auto-save.</p><div class="row">${['1','2','3'].map(n=>`<button class="btn" data-act="jagaslot" data-arg="${n}">${SLOT_NAME[n]} · ${lsGet(skey(n))?esc(m[n]?m[n].club:'terisi'):'kosong'}</button>`).join('')}</div>`)}
function jagaSalin(n){const raw=lsGet(skey('auto'));
  if(!raw||!lsSet(skey(n),raw)){jagaModal(`${JAGA_H}<p>Storan pelayar penuh, jadi kerjaya tidak dapat disimpan ke ${SLOT_NAME[n]}. Muat turun fail .pksave dahulu.</p><div class="row"><button class="btn primary" data-act="jagadl">Muat turun fail .pksave</button><button class="btn bad" data-act="jagaterus">Teruskan</button></div>`);return}
  const m=getMeta();m[n]=Object.assign({},m.auto);setMeta(m);baruGo();showToast(`Kerjaya lama disimpan ke ${SLOT_NAME[n]}.`)}
function jagaDl(){try{const s=parseSave(lsGet(skey('auto'))).s,j=JSON.stringify(s),txt=window.LZString?'B'+LZString.compressToBase64(j):j;const url=URL.createObjectURL(new Blob([txt],{type:'text/plain'}));
    const a=document.createElement('a');a.href=url;a.download='pengurus-kampung-kerjaya-lama.pksave';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),4000)}
  catch(e){alertMsg('Sandaran tidak dapat dibaca.')}}
"""
sub1("function start(data){migrateLegacy();", JS + "function start(data){migrateLegacy();boot30();")
sub1("render();window.__pkStarted=1;", "render();if(UI.screen==='title')mKad30();window.__pkStarted=1;")
sub1("  newfromtitle:()=>{UI.hist=[];UI.lastKey=null;newWorld();UI.selClub=null;UI.screen='game';UI.saveMsg=null;render()},",
     "  newfromtitle:()=>{saveFlush();if(lsGet(skey('auto')))return mJaga();baruGo()},\n"
     "  jagapilih:()=>mJagaSlot(),jagaterus:()=>baruGo(),jagadl:()=>jagaDl(),\n"
     "  jagaslot:n=>{if(!lsGet(skey(n)))return jagaSalin(n);const m=getMeta()[n];jagaModal(`${JAGA_H}<p>${SLOT_NAME[n]} sudah ada kerjaya${m?' '+esc(m.club):''}. Overwrite dengan kerjaya dalam auto-save?</p><div class=\"row\"><button class=\"btn bad\" data-act=\"jagatindih\" data-arg=\"${n}\">Overwrite</button><button class=\"btn\" data-act=\"jagapilih\">Pilih slot lain</button></div>`)},\n"
     "  jagatindih:n=>jagaSalin(n),\n"
     "  bk30dl:()=>dl30(),kad30ok:()=>{lsSet('pk3-kad30','1');closeModal()},bk30del:()=>{if(UI.bk30Ask){try{localStorage.removeItem(BK30)}catch(e){}UI.bk30Ask=0}else UI.bk30Ask=1;render()},")
# Save & Load dan skrin tajuk: muat turun / padam sandaran
sub1("${cloudPanel(false)}${importBox()}</div>`}", "${bk30Panel()}${cloudPanel(false)}${importBox()}</div>`}")
sub1("function vSaves(){", "function bk30Panel(){return lsGet(BK30)?`<section class=\"panel jaga\"><h3>Sandaran sebelum 3.0</h3><p class=\"mute\" style=\"font-size:.88rem\">Salinan auto-save anda sebelum naik taraf.</p><div class=\"row\"><button class=\"btn sm\" data-act=\"bk30dl\">Muat turun sandaran</button><button class=\"btn sm bad\" data-act=\"bk30del\">${UI.bk30Ask?'Sahkan padam':'Padam sandaran'}</button></div></section>`:''}\nfunction vSaves(){")
sub1("${cloudPanel(true)}<section class=\"panel\"><h3>Slot save</h3>", "${bk30Panel()}${cloudPanel(true)}<section class=\"panel\"><h3>Slot save</h3>")
sub1(".btn.bad{border-color:var(--loss);color:var(--loss)}", ".btn.bad{border-color:var(--loss);color:var(--loss)}\n.modal.jaga,.panel.jaga{border:2px solid var(--loss)}.modal.jaga h2,.panel.jaga h3{color:var(--loss)}")
# amaran "mula semula" dari dalam game: merah juga
sub1("function mConfirmNew(){openModal(`", "function mConfirmNew(){jagaModal(`")
sub1('<button class="btn primary" data-act="newgameok">Ya, mula semula</button>', '<button class="btn bad" data-act="newgameok">Ya, mula semula</button>')
P.write_text(t, encoding="utf-8")
