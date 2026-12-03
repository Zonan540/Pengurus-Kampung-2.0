#!/usr/bin/env python3
"""3.0: simpanan awan di sebelah klien (panel Save / Load dan skrin tajuk). Server: netlify/functions/cloud.mts."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:70]); t = t.replace(old, new)

JS = r"""// ===== Simpanan awan (3.0) =====
// Hanya untuk PWA berkunci. Mati sehingga pemain tekan Aktifkan. Kegagalan automatik senyap dan tak pernah menyekat permainan.
// Keadaan peranti (localStorage 'pk-cloud'): on, careerId + rev yang terakhir disamakan, dirty, tanda akhir musim.
const CL={busy:false,msg:null,info:null,conflict:null,gone:false,ask:null,vers:false};
const CL_MSG={net:'Tiada sambungan internet. Save game anda di peranti selamat.',server:'Server tidak dapat dihubungi. Save game anda di peranti selamat.',
  key:'Key ini tidak boleh guna simpanan server.',version:'Save game di server tidak sepadan dengan versi game. Mulakan semula game ini.',
  rate:'Tunggu seminit dan cuba lagi.',big:'Saiz save game terlalu besar untuk server. Guna eksport .pksave.',
  empty:'Tiada save game di server.',store:'Storan pelayar penuh, jadi sandaran tidak dapat dibuat. Eksport .pksave dan padam satu slot dahulu.'};
const CL_CONSENT='Simpanan awan menghantar kerjaya semasa anda ke server kami, termasuk nama pengurus. Ia diikat pada key anda dan tidak disulitkan hujung ke hujung. Anda boleh padam bila-bila masa. Jika key dibatalkan, data awan dipadam selepas 30 hari.';
function clGet(){try{return JSON.parse(localStorage.getItem('pk-cloud'))||{}}catch(e){return{}}}
function clSet(o){try{localStorage.setItem('pk-cloud',JSON.stringify(Object.assign(clGet(),o)))}catch(e){}}
function clLic(){try{const l=JSON.parse(localStorage.getItem('pk-lic')),d=localStorage.getItem('pk-did');return l&&l.key&&l.token&&d?{key:l.key,token:l.token,deviceId:d}:null}catch(e){return null}}
function clAvail(){return /^https?:$/.test(location.protocol)&&!!window.fflate&&!!clLic()&&!(typeof DEMO!=='undefined'&&DEMO)}
function clOn(){return clAvail()&&!!clGet().on}
function clId(){return window.crypto&&crypto.randomUUID?crypto.randomUUID():'c-'+Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,12)}
function clB64(u){let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)}
function clUnb64(s){const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u}
function clErr(status,error){if(status===401||status===403)return 'key';if(error==='schema_old')return 'version';if(status===429)return 'rate';if(status===413)return 'big';if(error==='empty'||error==='no_version')return 'empty';return 'server'}
async function clCall(action,extra){
  const L=clLic();if(!L)return{ok:false,code:'key'};
  let r;try{r=await fetch('/api/cloud',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(Object.assign({action,schema:SCHEMA},L,extra||{}))})}catch(e){return{ok:false,code:'net'}}
  let j=null;try{j=await r.json()}catch(e){}
  if(r.ok&&j)return{ok:true,body:j};
  return{ok:false,code:clErr(r.status,j&&j.error),error:j&&j.error,body:j}}
function clSay(code,okText){CL.msg=code?{ok:false,msg:CL_MSG[code]||CL_MSG.server}:okText?{ok:true,msg:okText}:null}
function clRefresh(){if(UI.screen==='title')renderTitle();else if(S&&(!S.user&&!(S.job&&(S.job.jobless||S.ended))||S.user&&UI.view==='saves'))render()}
// Muat naik. manual=pemain tekan butang. force=pemain sudah pilih untuk ganti isi awan.
async function clUpload(manual,force){
  if(!clOn()||CL.busy||!S||!S.user||LIVE)return;
  if(!manual&&!force&&(CL.conflict||CL.gone||!clGet().dirty))return;
  CL.busy=true;if(manual){CL.msg=null;clRefresh()}
  try{
    if(!S.cloudId){S.cloudId=clId();save();saveFlush()}
    const st=clGet(),careerId=S.cloudId,c=S.clubs[S.user],mark=careerId+':'+S.seasonNo+':'+(S.over?1:0);
    S.sv=SCHEMA;S.bld=VERSION+' '+BUILD;
    const gz=fflate.gzipSync(fflate.strToU8(JSON.stringify(S)),{level:6});
    if(gz.length>2*1024*1024){if(manual)clSay('big');return}
    clSet({dirty:false});
    const r=await clCall('put',{careerId,baseRev:st.rev||0,data:clB64(gz),club:c.name,season:S.seasonNo,force:!!force});
    if(r.ok){clSet({careerId,rev:r.body.rev,at:Date.now(),mark,club:c.name,season:S.seasonNo});CL.info=r.body;CL.conflict=null;CL.gone=false;if(manual||force)clSay(null,'Berjaya disimpan ke awan.');return}
    clSet({dirty:true});
    if(r.error==='conflict'){CL.conflict=r.body.cloud;CL.msg=null;if(!manual)showToast('Simpanan awan tak sepadan. Buka Save / Load untuk pilih.')}
    else if(r.error==='cloud_deleted'){CL.gone=true;CL.msg=null;if(!manual)showToast('Simpanan awan sudah dipadam. Buka Save / Load.')}
    else if(manual||force)clSay(r.code)
  }catch(e){logErr((e&&e.message)||e,'cloudup');if(manual)clSay('server')}
  finally{CL.busy=false;if(manual||force||CL.conflict||CL.gone)clRefresh()}}
async function clCheck(){
  if(!clOn()||CL.busy)return;CL.busy=true;CL.msg=null;clRefresh();
  const r=await clCall('meta');CL.busy=false;
  if(r.ok){CL.info=r.body;if(!r.body.exists)clSay('empty')}else clSay(r.code);
  clRefresh()}
// Ambil dari awan. Simpanan peranti disandarkan dahulu; kalau sandaran gagal, tiada apa ditimpa.
async function clDownload(rev){
  if(!clOn()||CL.busy||LIVE)return;CL.busy=true;CL.msg=null;clRefresh();
  try{
    const r=await clCall('get',rev?{rev}:{});
    if(!r.ok){clSay(r.code);return}
    let s=null,err=null;
    try{const p=parseSave(new TextDecoder().decode(fflate.gunzipSync(clUnb64(r.body.data))));s=p.s;err=p.err}catch(e){err='Simpanan awan tidak dapat dibaca.'}
    if(!s){CL.msg={ok:false,msg:err||'Simpanan awan tidak dapat dibaca.'};return}
    saveFlush();
    try{const a=localStorage.getItem(skey('auto'));if(a)localStorage.setItem('pk3-backup-precloud',a)}catch(e){clSay('store');return}
    const m=await clCall('meta');if(m.ok)CL.info=m.body;
    CL.busy=false;CL.conflict=null;CL.gone=false;
    try{loadState(s)}catch(e){logErr((e&&e.message)||e,'cloudload');CL.msg={ok:false,msg:'Simpanan awan gagal dimuatkan. Permainan semasa tidak diubah.'};return}
    save();saveFlush();
    // Rev semasa di awan (bukan rev versi lama yang diambil), supaya muat naik seterusnya tak jadi konflik palsu.
    const cur=m.ok&&m.body.exists?m.body.rev:r.body.rev;
    clSet({careerId:r.body.careerId,rev:cur,at:Date.now(),dirty:!!(rev&&rev!==cur),mark:S.cloudId+':'+S.seasonNo+':'+(S.over?1:0),club:S.clubs[S.user].name,season:S.seasonNo});
    UI.view='saves';clSay(null,'Save game dari awan dimuatkan.');render()
  }finally{CL.busy=false;clRefresh()}}
function clRestoreLocal(){let s=null;try{s=unpack(localStorage.getItem('pk3-backup-precloud'))}catch(e){}
  if(!s){alertMsg('Sandaran tidak dapat dibaca.');return}
  try{loadState(s)}catch(e){logErr((e&&e.message)||e,'cloudrestore');alertMsg('Sandaran gagal dimuatkan.');return}
  save();UI.view='saves';clSay(null,'Simpanan peranti sebelum ambil dari awan dipulihkan.');render()}
async function clDelete(){
  if(!clOn()||CL.busy)return;CL.busy=true;CL.ask=null;clRefresh();
  const r=await clCall('delete');CL.busy=false;
  if(r.ok){clSet({on:false,rev:0,careerId:null,at:0,dirty:false,mark:null});CL.info=null;CL.conflict=null;CL.gone=false;clSay(null,'Data awan dipadam. Simpanan awan dimatikan pada peranti ini.')}else clSay(r.code);
  clRefresh()}
// Dipanggil selepas autosave berjaya: tanda ada perubahan, dan muat naik sekali pada penghujung musim.
function clSaved(){if(!clOn()||!S||!S.user)return;clSet({dirty:true});
  if(S.over&&clGet().mark!==S.cloudId+':'+S.seasonNo+':1')setTimeout(()=>clUpload(false),0)}
try{document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'){saveFlush();clUpload(false)}})}catch(e){}
// Notis sahaja: server ada save yang peranti ini belum samakan. Tiada muat turun tanpa pemain tekan.
let CL_PEEK=0;
function clStale(m){const st=clGet();return !!(m&&m.exists)&&(m.rev!==(st.rev||0)||m.careerId!==st.careerId)}
async function clPeek(){
  if(!clOn()||CL.busy||LIVE||Date.now()-CL_PEEK<60000)return;CL_PEEK=Date.now();
  const r=await clCall('meta');if(!r.ok)return;CL.info=r.body;
  if(!clStale(r.body))return;
  if(UI.screen==='title')renderTitle();else if(!LIVE&&S&&S.user&&(UI.view==='home'||UI.view==='saves'))render();
  if(CL.seen!==r.body.rev)showToast('Ada save game lebih baharu di server. Buka Save / Load.')}
function clNewCard(){const m=CL.info;if(!clOn()||!clStale(m)||CL.seen===m.rev)return '';
  return `<section class="panel onboard" id="clnewcard"><h3>Ada save game lebih baharu di server</h3><p style="font-size:.92rem">${clLine(m.current)}</p><p class="mute" style="font-size:.86rem">Tiada apa dimuat turun sehingga anda pilih.</p><div class="row"><button class="btn primary" data-act="nav" data-arg="saves">Lihat di Save / Load</button><button class="btn" data-act="clseen">Nanti</button></div></section>`}
try{document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')clPeek()});setTimeout(clPeek,4000)}catch(e){}
function clLine(v){return `<b>${esc(v.club)}</b> · Musim ${v.season} · <span class="mute">${new Date(v.at).toLocaleString('ms-MY')}</span>`}
function cloudPanel(inGame){
  if(!clAvail())return '';
  const st=clGet(),dis=CL.busy?' disabled':'';
  const msg=CL.msg?`<div class="msg ${CL.msg.ok?'ok':'no'}">${esc(CL.msg.msg)}</div>`:'';
  const head=`<section class="panel" id="cloudpanel"><h3>Simpanan Awan</h3>${msg}`;
  if(!st.on)return head+`<p class="mute" style="font-size:.88rem;max-width:72ch">${CL_CONSENT}</p>${CL.ask==='no'?'':`<div class="row"><button class="btn sm primary" data-act="clon">Aktifkan</button><button class="btn sm" data-act="clno">Tak nak</button></div>`}${CL.ask==='no'?'<p class="mute" style="font-size:.84rem">Simpanan awan kekal mati. <button class="btn sm" data-act="claskreset">Tunjuk pilihan semula</button></p>':''}</section>`;
  let body=`<p class="mute" style="font-size:.86rem;max-width:72ch">Satu slot untuk key anda, dikongsi antara peranti. Muat naik pada penghujung musim, bila game disembunyikan, atau bila anda tekan butang.${st.at?' Kali terakhir disamakan: '+new Date(st.at).toLocaleString('ms-MY')+'.':''}</p>`;
  if(CL.conflict&&inGame&&S&&S.user){const v=CL.conflict.current;
    body+=`<div class="box"><span class="lbl">Dua save game tak sama</span><div>Di server: ${clLine(v)}</div><div>Di peranti ini: <b>${esc(S.clubs[S.user].name)}</b> · Musim ${S.seasonNo}</div><p class="mute" style="font-size:.84rem">Yang tak dipilih disimpan sebagai sandaran.</p><div class="row"><button class="btn sm primary" data-act="clget"${dis}>Guna yang di server</button><button class="btn sm bad" data-act="clforce"${dis}>Guna yang di peranti ini</button></div></div>`}
  else if(CL.gone&&inGame){body+=`<div class="box"><span class="lbl">Data awan sudah dipadam</span><p class="mute" style="font-size:.86rem">Ia dipadam dari peranti lain. Muat naik semula save game di peranti ini?</p><div class="row"><button class="btn sm primary" data-act="clforce"${dis}>Muat naik semula</button><button class="btn sm" data-act="cloff">Matikan di peranti ini</button></div></div>`}
  if(CL.info&&CL.info.exists){const v=CL.info.current;
    body+=`<div class="box"><span class="lbl">Di server sekarang</span><div>${clLine(v)}</div><div class="row">${CL.ask==='get'?`<button class="btn sm bad" data-act="clget"${dis}>Sahkan ambil</button><button class="btn sm" data-act="claskreset">Batal</button>`:`<button class="btn sm primary" data-act="clask" data-arg="get"${dis}>Ambil dari awan</button>`}${CL.info.versions.length?`<button class="btn sm" data-act="clvers">${CL.vers?'Tutup versi lama':'Versi lama'}</button>`:''}</div>${CL.ask==='get'&&inGame?'<p class="mute" style="font-size:.84rem">Permainan semasa diganti. Salinannya disimpan sebagai sandaran.</p>':''}${CL.vers?CL.info.versions.map(o=>`<div class="row sp"><span>${clLine(o)}</span><button class="btn sm" data-act="clgetold" data-arg="${o.rev}"${dis}>Ambil</button></div>`).join(''):''}</div>`}
  let bk=false;try{bk=!!localStorage.getItem('pk3-backup-precloud')}catch(e){}
  body+=`<div class="row">${inGame?`<button class="btn sm good" data-act="clup"${dis}>Simpan ke awan sekarang</button>`:''}<button class="btn sm" data-act="clcheck"${dis}>Semak awan</button>${bk?'<button class="btn sm" data-act="clrestore">Pulihkan simpanan sebelum ambil dari awan</button>':''}<button class="btn sm" data-act="cloff">Matikan</button>${CL.ask==='del'?`<button class="btn sm bad" data-act="cldel"${dis}>Sahkan padam data awan</button><button class="btn sm" data-act="claskreset">Batal</button>`:`<button class="btn sm" data-act="clask" data-arg="del"${dis}>Padam data awan</button>`}${CL.busy?'<span class="mute" style="font-size:.84rem">Sekejap…</span>':''}</div>`;
  return head+body+'</section>'}
"""
sub1("function loadSlot(slot){", JS + "function loadSlot(slot){")
sub1("if(err)saveWarn(err);else saveWarnClear()}", "if(err)saveWarn(err);else{saveWarnClear();clSaved()}}")
# panel: Save / Load dan skrin tajuk
sub1("function vHome(){let out=ulasanCard()+", "function vHome(){let out=clNewCard()+ulasanCard()+")
# peranti baharu tanpa simpanan terus ke skrin pilih kelab, bukan skrin tajuk: panel mesti ada di situ juga
sub1("${csPicker()}\n", "${csPicker()}\n   ${cloudPanel(false)}\n")
sub1("${modSwitch()}<section class=\"panel\"><h3>Slot save</h3>", "${modSwitch()}${cloudPanel(true)}<section class=\"panel\"><h3>Slot save</h3>")
sub1("<section class=\"panel\"><h3>Load permainan</h3>${SLOTS.map(s=>slotRow(s,false)).join('')}</section>", "<section class=\"panel\"><h3>Load permainan</h3>${SLOTS.map(s=>slotRow(s,false)).join('')}</section>${cloudPanel(false)}")
sub1("Simpanan disimpan dalam pelayar peranti ini sahaja.", "Simpanan disimpan dalam pelayar peranti ini${clAvail()?', dan di server hanya jika Simpanan Awan diaktifkan':' sahaja'}.")
sub1("  savewarnx:()=>{", """  clon:()=>{CL.ask=null;CL.msg=null;clSet({on:true,dirty:true});clRefresh();clCheck()},
  clno:()=>{CL.ask='no';clRefresh()},
  cloff:()=>{clSet({on:false});CL.info=null;CL.conflict=null;CL.gone=false;CL.ask=null;CL.msg={ok:true,msg:'Simpanan awan dimatikan pada peranti ini. Data di server kekal sehingga anda padam.'};clRefresh()},
  clup:()=>{saveFlush();clUpload(true)},clforce:()=>{saveFlush();clUpload(true,true)},clcheck:()=>{CL.ask=null;clCheck()},
  clget:()=>{CL.ask=null;clDownload()},clgetold:a=>{CL.ask=null;CL.vers=false;clDownload(+a)},clrestore:()=>clRestoreLocal(),cldel:()=>clDelete(),
  clseen:()=>{CL.seen=CL.info&&CL.info.rev;render()},
  clask:a=>{CL.ask=a;CL.msg=null;clRefresh()},claskreset:()=>{CL.ask=null;clRefresh()},clvers:()=>{CL.vers=!CL.vers;clRefresh()},
  savewarnx:()=>{""")
P.write_text(t, encoding="utf-8"); print("patch_30t OK")
