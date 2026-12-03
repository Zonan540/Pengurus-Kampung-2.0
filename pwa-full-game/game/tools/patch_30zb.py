#!/usr/bin/env python3
"""3.0 multipemain peringkat 3b: skrin masuk, bilik (susun pasukan), tunggu lawan dan paparan sebelum sepak mula.
Skrin perlawanan masih ringkas (sementara). Simpanan kerjaya tak disentuh: semua suntingan pada N.draft."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function mpUI(" not in t, "sudah dipatch"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, f"mesti {c} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)

CSS = """.mpx{position:fixed;inset:0;z-index:45;background:var(--bg);overflow-y:auto;-webkit-overflow-scrolling:touch}
.mpx-w{max-width:560px;margin:0 auto;min-height:100%;display:flex;flex-direction:column;gap:12px;padding:calc(12px + env(safe-area-inset-top,0px)) 14px 0}
.mpx-h{display:flex;justify-content:space-between;align-items:flex-start;gap:10px}
.mpx-f{position:sticky;z-index:3;bottom:0;margin-top:auto;background:var(--board);border-top:1px solid var(--line);margin-inline:-14px;padding:10px 14px calc(10px + env(safe-area-inset-bottom,0px));display:flex;gap:10px;align-items:center}
.mpx-f .btn.primary{flex:1}
.mpx .panel{padding:12px;gap:10px}
.mp-clock{font-family:var(--f-mono);font-size:1.35rem;font-weight:700;color:var(--hot)}
.mp-code{font-family:var(--f-mono);font-size:2.6rem;font-weight:700;letter-spacing:.18em;text-align:center}
.mp-in{font-family:var(--f-mono);font-size:1.5rem;letter-spacing:.2em;text-transform:uppercase;text-align:center;width:100%}
.mpp{position:relative;width:100%;aspect-ratio:68/84;background:linear-gradient(var(--pitch),var(--pitch-2));border:1px solid var(--line);border-radius:8px;overflow:hidden}
.mpp:before{content:"";position:absolute;left:0;right:0;top:50%;border-top:1px solid var(--pitch-line)}
.mpp:after{content:"";position:absolute;left:50%;top:50%;width:22%;aspect-ratio:1;transform:translate(-50%,-50%);border:1px solid var(--pitch-line);border-radius:50%}
.mpm{position:absolute;z-index:1;transform:translate(-50%,-50%);width:23%;display:flex;flex-direction:column;align-items:center;gap:2px;background:none;border:0;padding:0;cursor:pointer;line-height:1.1}
.mpm i{width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:700 .62rem var(--f-mono);font-style:normal;border:2px solid #fff}
.mpm span{font-size:.68rem;font-weight:600;text-shadow:0 1px 3px #000;max-width:100%;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.mpm.on i{outline:3px solid var(--hot);outline-offset:2px}
.mp-pick{display:flex;flex-direction:column;gap:4px;max-height:300px;overflow-y:auto}
.mp-pick button{display:flex;justify-content:space-between;gap:8px;text-align:left;background:var(--panel-2);border:1px solid var(--line);border-radius:6px;padding:7px 10px;cursor:pointer}
.mp-pick button.on{border-color:var(--hot)}
.mp-bench{display:grid;grid-template-columns:1fr 1fr;gap:4px}
.mp-bench button{display:flex;justify-content:space-between;gap:6px;background:none;border:1px solid var(--line);border-radius:6px;padding:6px 8px;cursor:pointer;font-size:.82rem;min-width:0;color:var(--mute)}
.mp-bench button span{overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.mp-bench button.on{border-color:var(--accent);background:var(--panel-2);color:var(--fg)}
.mp-sel{display:flex;justify-content:space-between;align-items:center;gap:10px}.mp-sel select{width:62%}
.mp-cards{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.mp-cards figure{margin:0;display:flex;flex-direction:column;gap:4px;text-align:center;min-width:0}
.mp-cards canvas{width:100%;height:auto;border-radius:8px;border:1px solid var(--line)}
.mp-day{border-radius:8px;padding:10px 12px;text-align:center;border:1px solid var(--line)}
.mp-day.siang{background:linear-gradient(#2f6fc4,#1b4686)}.mp-day.malam{background:linear-gradient(#050a1c,#141f45)}
.mp-slide{overflow:hidden}.mp-track{display:flex;width:200%;transition:transform .7s ease}.mp-track.two{transform:translateX(-50%)}
.mp-track>div{width:50%;display:flex;flex-direction:column;gap:6px;padding-inline:1px}
.mp-slide .mpp{aspect-ratio:68/60}.mp-slide .mpm i{width:22px;height:22px;font-size:.55rem}.mp-slide .mpm span{font-size:.6rem}
.mp-log{font-size:.88rem;display:flex;flex-direction:column;gap:6px}
"""
sub("/* start */\n", CSS + "/* start */\n")

# ---- butang masuk di Utama
sub('<div class="row"><button class="btn sm" data-act="cardopen">Kad kelab</button><button class="btn sm" data-act="nav" data-arg="board">',
    '<div class="row"><button class="btn sm good" data-act="mpopen">Main dengan kawan</button><button class="btn sm" data-act="cardopen">Kad kelab</button><button class="btn sm" data-act="nav" data-arg="board">')

sub("const ACT={", """const ACT={
  mpopen:()=>mpOpen(),mpclose:()=>mpClose(),mpcreate:()=>mpGoHost(),mpjoin:()=>mpGoJoin(),mpresume:()=>mpGoJoin(true),mpquit:()=>mpQuit(),mpcopy:()=>mpCopy(),mpready:()=>{if(MPU.N){MPU.N.ready();mpUI()}},
  mpmode:a=>{if(MPU.N&&MPU.N.setMode){MPU.N.setMode(a);mpUI()}},mptab:a=>{MPU.tab=a;mpUI()},mpslot:a=>{MPU.slot=MPU.slot===+a?null:+a;mpUI()},mppick:a=>{mpPick(MPU.N.draft,MPU.slot,a);MPU.slot=null;mpUI()},
  mpbench:a=>{mpBench(MPU.N.draft,a);mpUI()},mpment:a=>{MPU.N.draft.lu.ment=a;mpUI()},mptac:a=>{const[k,v]=a.split('|');MPU.N.draft.tac[k]=v;mpUI()},""")
sub("const CHG={", "const CHG={mpform:(a,el)=>{const d=MPU.N&&MPU.N.draft;if(!d)return;mpSetForm(d,el.value);MPU.slot=null;mpUI()},mpsp:(a,el)=>{const d=MPU.N&&MPU.N.draft;if(!d)return;const id=el.value||null;if(a==='cap')d.cap=id?[id,...(d.cap||[]).filter(x=>x!==id)].slice(0,3):[];else d.sp[a]=id},")

JS = r"""// ----- peringkat 3: skrin. Semua teks daripada N.view ialah data peranti lain: wajib mpE() / mpC() / mpN().
const MPU={N:null,tab:'xi',slot:null,code:'',html:'',timer:null,ask:false,busy:false,test:null,wake:null,cardKey:''};
const mpE=v=>esc(String(v==null?'':v)).replace(/'/g,'&#39;');
const mpN=(v,d)=>Number.isFinite(+v)?+v:(d||0);
const mpC=(v,d)=>typeof v==='string'&&/^#[0-9a-fA-F]{6}$/.test(v)?v:d;
const mpKit=k=>[mpC(k&&k[0],'#0f8fa8'),mpC(k&&k[1],'#ffffff')];
const mpShort=n=>{const w=String(n||'').trim().split(/\s+/);return w.length>1?w[w.length-1]:w[0]||''};
const MP_ERR={no_room:'Bilik tidak dijumpai. Semak kod.',full:'Bilik sudah ada lawan.',expired:'Kod sudah tamat tempoh. Minta kod baharu.',version:'Versi game tidak sama. Kedua-dua pihak perlu kemas kini.',
  same_key:'Host dan kawan mesti guna key yang berbeza.',pack:'Data pasukan tidak dapat dibaca.',revoked:'Key ini sudah dibatalkan.',unknown:'Key tidak dapat disahkan. Sambung internet dan buka game semula.',
  net:'Tiada sambungan internet.',rate:'Terlalu banyak cubaan. Tunggu seminit.',server:'Server tidak menjawab. Cuba sekali lagi.',busy:'Server sibuk. Cuba sekali lagi.',key:'Multipemain perlukan key Full Game yang aktif pada peranti ini.',
  too_big:'Data terlalu besar.',engine:'Ada ralat dalam perlawanan.',idle:'Bilik ditutup: tiada sesiapa tekan Sedia.',peer:'Lawan keluar atau terputus. Perlawanan dibatalkan.'};
const mpErrText=e=>MP_ERR[e]||'Ada masalah. Cuba sekali lagi.';

// ---- suntingan draf (tulen: hanya mengubah d)
function mpXIFill(d){const F=FORMS[d.lu.form],by=new Map(d.players.map(p=>[p.id,p])),used=new Set();
  d.lu.xi=F.map((s,i)=>{const id=d.lu.xi[i];if(id&&by.has(id)&&!used.has(id)){used.add(id);return id}return null});
  d.lu.xi.forEach((id,i)=>{if(id)return;const best=d.players.filter(p=>!used.has(p.id)).sort((a,b)=>roleRating(b,F[i][0])-roleRating(a,F[i][0]))[0];if(best){d.lu.xi[i]=best.id;used.add(best.id)}});
  d.lu.bench=[...new Set(d.lu.bench)].filter(id=>by.has(id)&&!used.has(id)).slice(0,9)}
function mpDraftPrep(d){if(!d)return;if(!d.lu||!FORMS[d.lu.form]){const f=FORMS[d.form]?d.form:'4-4-2';d.lu={form:f,xi:[],bench:d.players.slice().sort((a,b)=>ability(b)-ability(a)).map(p=>p.id),ment:'S'}}
  if(!d.tac)d.tac={form:d.lu.form,line:'M',press:'M',tempo:'M',width:'M',pass:'M'};
  if(d.tac.form!==d.lu.form){d.tac.form=d.lu.form;delete d.tac.rl}
  if(!d.sp)d.sp={pen:null,fk:null,crn:null};mpXIFill(d)}
function mpSetForm(d,f){if(!FORMS[f]||f===d.lu.form)return;const old=d.lu.xi.filter(Boolean),by=new Map(d.players.map(p=>[p.id,p])),F=FORMS[f],xi=new Array(11).fill(null),used=new Set();
  for(let it=0;it<11;it++){let bs=-1,bp=null,bv=-1;F.forEach((s,i)=>{if(xi[i])return;for(const id of old){if(used.has(id))continue;const v=roleRating(by.get(id),s[0]);if(v>bv){bv=v;bs=i;bp=id}}});if(bp){xi[bs]=bp;used.add(bp)}}
  d.lu.form=f;d.lu.xi=xi;d.tac.form=f;delete d.tac.rl;mpXIFill(d)}
function mpPick(d,slot,id){if(slot==null||!d.players.some(p=>p.id===id))return;const lu=d.lu,from=lu.xi.indexOf(id),out=lu.xi[slot];
  if(from>=0){lu.xi[from]=out;lu.xi[slot]=id;return}
  const b=lu.bench.indexOf(id);lu.xi[slot]=id;if(b>=0&&out)lu.bench[b]=out;else if(b>=0)lu.bench.splice(b,1)}
function mpBench(d,id){const lu=d.lu;if(lu.xi.includes(id))return;if(lu.bench.includes(id))lu.bench=lu.bench.filter(x=>x!==id);else if(lu.bench.length<9)lu.bench.push(id);else showToast('Simpanan sudah penuh (maksimum 9). Keluarkan seorang dahulu.')}

// ---- buka / tutup
function mpHasResume(){try{return !!localStorage.getItem(MP_STORE)}catch(e){return false}}
function mpOpen(){if(!document.getElementById('mpx')){const el=document.createElement('div');el.id='mpx';el.className='mpx';el.setAttribute('role','dialog');el.setAttribute('aria-label','Main dengan kawan');document.body.appendChild(el)}
  MPU.html='';MPU.ask=false;mpUI();clearInterval(MPU.timer);MPU.timer=setInterval(mpTick,250)}
function mpClose(){if(MPU.N&&!MPU.N.closed)MPU.N.leave();MPU.N=null;clearInterval(MPU.timer);mpWake(false);const el=document.getElementById('mpx');if(el)el.remove();MPU.html='';MPU.code=''}
function mpQuit(){const N=MPU.N;if(!N||N.closed){mpClose();return}if(!MPU.ask){MPU.ask=true;mpUI();setTimeout(()=>{MPU.ask=false;mpUI()},4000);return}mpClose()}
async function mpWake(on){try{if(on&&!MPU.wake&&navigator.wakeLock&&document.visibilityState==='visible'){MPU.wake=await navigator.wakeLock.request('screen');MPU.wake.addEventListener('release',()=>{MPU.wake=null})}else if(!on&&MPU.wake){const w=MPU.wake;MPU.wake=null;await w.release()}}catch(e){}}
function mpStarted(N){if(!document.getElementById('mpx')){N.leave();return}MPU.N=N;MPU.busy=false;if(N.draft)mpDraftPrep(N.draft);MPU.tab='xi';MPU.slot=null;N.on=()=>{if(MPU.N===N)mpUI()};mpUI()}
async function mpGoHost(){if(MPU.busy)return;MPU.busy=true;mpUI();const p=mpPack(S.user);mpDraftPrep(p);mpStarted(await mpHost(Object.assign({pack:p},MPU.test||{})))}
async function mpGoJoin(resume){if(MPU.busy)return;const el=document.getElementById('mpcode');if(el)MPU.code=el.value.toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,6);
  if(!resume&&MPU.code.length!==6){showToast('Kod bilik ada 6 aksara.');return}MPU.busy=true;mpUI();let o=resume?{resume:true}:{code:MPU.code};
  if(!resume){const p=mpPack(S.user);mpDraftPrep(p);o.pack=p}mpStarted(await mpJoin(Object.assign(o,MPU.test||{})))}
function mpCopy(){const c=MPU.N&&MPU.N.code;if(!c)return;try{navigator.clipboard.writeText(c).then(()=>showToast('Kod disalin.'),()=>showToast('Salin kod ini: '+c))}catch(e){showToast('Salin kod ini: '+c)}}

// ---- kira detik dan gelongsor (tanpa lukis semula seluruh skrin)
function mpTick(){const N=MPU.N;if(!N)return;const el=document.getElementById('mpx');if(!el)return;
  const to=N.status==='wait'?N.joinBy:N.deadline;const s=Math.max(0,Math.ceil((mpN(to)-Date.now())/1000));
  el.querySelectorAll('[data-mpclock]').forEach(x=>{x.textContent=`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`});
  const tr=el.querySelector('.mp-track');if(tr)tr.classList.toggle('two',mpN(N.deadline)-Date.now()<N.T.revealMs/2)}

// ---- lukisan skrin
function mpPitch(marks,kit,act){const[k1,k2]=mpKit(kit);return `<div class="mpp">${marks.map((m,i)=>{const x=clamp(mpN(m.x,50),8,92),y=clamp(100-mpN(m.y,50),7,93);
  const tag=act?'button':'div';return `<${tag} class="mpm ${act&&MPU.slot===i?'on':''}" style="left:${x}%;top:${y}%" ${act?`data-act="mpslot" data-arg="${i}"`:''}><i style="background:${k1};border-color:${k2}">${mpE(m.pos)}</i><span>${mpE(mpShort(m.name))}</span></${tag}>`}).join('')}</div>`}
function mpHead(title,sub,right){return `<div class="mpx-h"><div><div class="lbl">${title}</div><h2>${sub}</h2></div>${right||''}</div>`}
function mpFoot(main){return `<div class="mpx-f"><button class="btn sm bad" data-act="mpquit">${MPU.ask?'Sahkan keluar':'Keluar'}</button>${main||''}</div>`}
const mpNet='<p class="mute" style="font-size:.82rem">Perlu talian internet yang stabil. Biarkan game terbuka dan skrin menyala sehingga tamat.</p>';
function mpMenu(){const have=S&&S.user&&S.lu;return mpHead('Perlawanan persahabatan','Main dengan kawan','<button class="btn sm" data-act="mpclose">Tutup</button>')+
  (have?`<section class="panel"><h3>Jadi host</h3><p class="mute" style="font-size:.88rem">Anda dapat kod 6 aksara untuk diberi kepada kawan.</p><button class="btn primary" data-act="mpcreate" ${MPU.busy?'disabled':''}>Buat bilik</button></section>
  <section class="panel"><h3>Sertai kawan</h3><input type="text" class="mp-in" id="mpcode" maxlength="6" autocomplete="off" autocapitalize="characters" placeholder="KOD" value="${mpE(MPU.code)}" aria-label="Kod bilik"><button class="btn primary" data-act="mpjoin" ${MPU.busy?'disabled':''}>Sertai</button></section>
  ${mpHasResume()?'<section class="panel"><p>Ada perlawanan yang belum tamat.</p><button class="btn good" data-act="mpresume">Sambung semula</button></section>':''}
  <p class="mute" style="font-size:.82rem">Setiap pihak perlu key Full Game sendiri dan versi game yang sama. Tiada ranking atau hadiah. Simpanan kerjaya anda tidak berubah.</p>${mpNet}`
  :'<section class="panel"><p>Muatkan kerjaya dahulu. Anda bermain dengan skuad kerjaya anda.</p></section>')}
function mpModeBox(N,mode,locked){const txt=mode==='asal'?'Atribut asal. Pasukan yang lebih kuat ada kelebihan penuh.':'Kekuatan pasukan yang lemah dinaikkan supaya setara. Nama dan posisi pemain kekal.';
  return `<section class="panel"><div class="row sp"><h3>Kekuatan pasukan</h3>${N.side===0&&!locked?'':`<span class="chip">${mode==='asal'?'Asal':'Seimbang'}</span>`}</div>
   ${N.side===0&&!locked?`<div class="tabs seg"><button class="${mode!=='asal'?'on':''}" data-act="mpmode" data-arg="seimbang">Seimbang</button><button class="${mode==='asal'?'on':''}" data-act="mpmode" data-arg="asal">Asal</button></div>`:''}
   <p class="mute" style="font-size:.84rem">${txt}</p></section>`}
function mpWaitJoin(N){return mpHead('Bilik anda','Tunggu kawan masuk')+
  `<section class="panel"><div class="mp-code">${mpE(N.code)}</div><button class="btn sm" data-act="mpcopy">Salin kod</button><p class="mute" style="text-align:center">Beri kod ini kepada kawan. Tamat dalam <b data-mpclock></b>.</p></section>${mpModeBox(N,N.mode,false)}${mpNet}`+mpFoot()}
function mpSetupXI(d){const F=FORMS[d.lu.form],by=new Map(d.players.map(p=>[p.id,p]));
  const marks=F.map((s,i)=>({pos:s[0],x:s[1],y:s[2],name:(by.get(d.lu.xi[i])||{}).name}));
  const line=(p,pos)=>`<span>${mpE(p.name)} <span class="mute">${mpE(p.pos)}</span></span><b class="num">${(pos?roleRating(p,pos):ability(p)).toFixed(1)}</b>`;
  let pick='';if(MPU.slot!=null){const pos=F[MPU.slot][0];pick=`<section class="panel"><h3>Pilih pemain: ${mpE(slotLabel(d.lu.form,MPU.slot))}</h3><div class="mp-pick">${d.players.slice().sort((a,b)=>roleRating(b,pos)-roleRating(a,pos)).map(p=>{const i=d.lu.xi.indexOf(p.id);
    return `<button class="${i===MPU.slot?'on':''}" data-act="mppick" data-arg="${mpE(p.id)}">${line(p,pos).replace('</span></span>',`${i>=0?' · di padang':d.lu.bench.includes(p.id)?' · simpanan':''}</span></span>`)}</button>`}).join('')}</div></section>`}
  const rest=d.players.filter(p=>!d.lu.xi.includes(p.id)).sort((a,b)=>(d.lu.bench.includes(b.id)-d.lu.bench.includes(a.id))||ability(b)-ability(a));
  return `<label class="mp-sel"><span>Formasi</span><select data-chg="mpform">${Object.keys(FORMS).map(f=>`<option ${f===d.lu.form?'selected':''}>${f}</option>`).join('')}</select></label>
   ${mpPitch(marks,d.kit,true)}${pick||'<p class="mute" style="font-size:.82rem">Ketik pemain di padang untuk menukarnya.</p>'}
   <section class="panel"><div class="row sp"><h3>Simpanan</h3><span class="mono">${d.lu.bench.length}/9</span></div><div class="mp-bench">${rest.map(p=>`<button class="${d.lu.bench.includes(p.id)?'on':''}" data-act="mpbench" data-arg="${mpE(p.id)}"><span>${mpE(p.pos)} ${mpE(mpShort(p.name))}</span><b class="num">${ability(p).toFixed(1)}</b></button>`).join('')}</div></section>`}
function mpSetupTac(d){return `<section class="panel"><div><span class="lbl">Mentaliti</span><div class="tabs seg">${Object.entries(MENT).map(([k,l])=>`<button class="${d.lu.ment===k?'on':''}" data-act="mpment" data-arg="${k}">${l}</button>`).join('')}</div></div>
  ${Object.entries(TAC_OPT).map(([k,[label,opts,desc]])=>`<div><span class="lbl">${label}</span><div class="tabs seg">${Object.entries(opts).map(([v,l])=>`<button class="${(d.tac[k]||'M')===v?'on':''}" data-act="mptac" data-arg="${k}|${v}">${l}</button>`).join('')}</div><div class="mute tacd">${desc[d.tac[k]||'M']}</div></div>`).join('')}</section>`}
function mpSetupSP(d){const xi=d.lu.xi.map(id=>d.players.find(p=>p.id===id)).filter(Boolean);
  const row=(k,label,val)=>`<label class="mp-sel"><span>${label}</span><select data-chg="mpsp" data-arg="${k}"><option value="">Automatik</option>${xi.map(p=>`<option value="${mpE(p.id)}" ${val===p.id?'selected':''}>${mpE(p.name)}</option>`).join('')}</select></label>`;
  return `<section class="panel">${row('cap','Kapten',(d.cap||[])[0])}${Object.entries(SPK).map(([k,l])=>row(k,l,d.sp[k])).join('')}</section>`}
function mpLobby(N){const v=N.view,me=N.side,opp=v.sides[1-me]||{},d=N.draft,locked=!!(v.ready[0]||v.ready[1]),mine=!!v.ready[me]||(me===1&&N.sentReady),theirs=!!v.ready[1-me];
  const head=mpHead('Lawan anda',mpE(opp.name),`<div style="text-align:right"><div class="lbl">${theirs?'Lawan sudah Sedia':mine?'Masa lawan':'Bilik'}</div><div class="mp-clock" data-mpclock></div></div>`)+`<p class="mute" style="margin-top:-8px">Pengurus ${mpE(opp.mgr)}</p>`;
  if(mine)return head+`<section class="panel" style="text-align:center"><h2>Menunggu lawan…</h2><p class="mute">${theirs?'Kedua-dua sudah Sedia.':'Susunan anda sudah dihantar. Perlawanan bermula selepas lawan tekan Sedia atau masanya habis.'}</p></section>${mpModeBox(N,v.mode,true)}${mpNet}`+mpFoot();
  if(!d)return head+'<section class="panel"><p>Muatkan kerjaya untuk menyusun pasukan.</p></section>'+mpFoot();
  const tabs=[['xi','Pasukan'],['tac','Taktik'],['sp','Set piece']];
  return head+mpModeBox(N,v.mode,locked)+(theirs?'<div class="banner warn">Lawan sudah tekan Sedia. Kalau masa habis, susunan semasa anda dipakai.</div>':'')+
   `<div class="tabs seg">${tabs.map(([k,l])=>`<button class="${MPU.tab===k?'on':''}" data-act="mptab" data-arg="${k}">${l}</button>`).join('')}</div>`+
   (MPU.tab==='tac'?mpSetupTac(d):MPU.tab==='sp'?mpSetupSP(d):mpSetupXI(d))+mpNet+mpFoot('<button class="btn primary" data-act="mpready">Sedia</button>')}
function mpReveal(N){const v=N.view,me=N.side,order=[1-me,me],night=!!v.night;
  const side=s=>v.sides[s]||{on:[]};
  const face=s=>`<div><div class="row sp"><b>${s===me?'Anda':'Lawan'}: ${mpE(side(s).name)}</b><span class="mono">${mpE(side(s).form)}</span></div>${mpPitch((side(s).on||[]).slice(0,11),side(s).kit,false)}</div>`;
  return `<div class="mp-day ${night?'malam':'siang'}"><div class="lbl" style="color:#dbe5fb">Perlawanan persahabatan · ${night?'Malam':'Siang'}</div><h2>${mpE(v.venue)}</h2></div>
   <div class="mp-cards">${order.map(s=>`<figure><canvas id="mpcard${s}" width="1080" height="1350" aria-label="Kad kelab ${mpE(side(s).name)}"></canvas><figcaption class="mute" style="font-size:.8rem">Pengurus ${mpE(side(s).mgr)}</figcaption></figure>`).join('')}</div>
   <div class="mp-slide"><div class="mp-track">${order.map(face).join('')}</div></div>
   <div class="mpx-f" style="justify-content:center"><span>Sepak mula dalam</span><span class="mp-clock" data-mpclock></span></div>`}
// data kad daripada peranti lain: hanya nilai yang disahkan sampai ke kanvas
function mpCardSafe(c){if(!c||typeof c!=='object')return null;const s=(x,n)=>String(x==null?'':x).slice(0,n);
  return{name:s(c.name,40),kit:mpKit(c.kit),mgr:s(c.mgr,30),season:s(c.season,12),tag:s(c.tag,4),lg:s(c.lg,30),crest:{shape:['bulat','perisai','segi'].includes(c.crest&&c.crest.shape)?c.crest.shape:'bulat',txt:s(c.crest&&c.crest.txt,3)},
    ovr:mpN(c.ovr),att:mpN(c.att),def:mpN(c.def),mid:mpN(c.mid),gk:mpN(c.gk),stars:clamp(mpN(c.stars),0,5),form:s(c.form,12),seasons:mpN(c.seasons),tro:mpN(c.tro),up:mpN(c.up),val:mpN(c.val)}}
function mpDrawCards(N){const v=N.view;if(!v.cards)return;for(const s of [0,1]){const cv=document.getElementById('mpcard'+s),d=mpCardSafe(v.cards[s]);if(cv&&d&&!cv.dataset.done){cv.dataset.done='1';drawCardD(cv,d,v.mode==='asal'?'':'SEIMBANG').catch(e=>logErr((e&&e.message)||e,'mp'))}}}
// sementara: skrin perlawanan penuh dibina pada peringkat seterusnya
function mpLive(N){const v=N.view;const sd=v.sides||[{},{}];return mpHead(v.done?'Tamat':N.status==='ht'?'Separuh masa':'Sedang bermain',mpE(v.clock))+
  `<section class="panel" style="text-align:center"><div class="row sp"><b>${mpE(sd[0].name)}</b><span class="mp-clock">${mpN(v.sc&&v.sc[0])} – ${mpN(v.sc&&v.sc[1])}</span><b>${mpE(sd[1].name)}</b></div></section>
   <section class="panel mp-log">${(v.log||[]).slice(-8).reverse().map(l=>`<div><b class="num">${mpE(l[0])}</b> ${mpE(l[3])}</div>`).join('')}</section>`+
  (v.done?'<div class="mpx-f"><button class="btn primary" data-act="mpclose">Tutup</button></div>':mpFoot(N.status==='ht'?'<button class="btn primary" data-act="mpready">Sedia</button>':''))}
function mpScreen(){const N=MPU.N;if(!N)return mpMenu();
  const done=N.view&&N.view.done;
  if(!done&&(N.status==='error'||N.status==='cancelled'||N.status==='lost'))return mpHead('Main dengan kawan','Tidak diteruskan')+`<section class="panel"><p>${mpE(N.status==='lost'?'Sambungan terputus. Semak internet anda.':mpErrText(N.error))}</p><button class="btn primary" data-act="mpclose">Tutup</button></section>`;
  if(N.status==='closed'&&!done)return mpMenu();
  const s=done?'done':N.status;
  if(s==='wait')return N.side===0?mpWaitJoin(N):mpHead('Bilik','Menyambung…')+mpFoot();
  if(!N.view)return mpHead('Bilik','Menyambung…')+mpFoot();
  if(s==='lobby')return mpLobby(N);
  if(s==='reveal')return mpReveal(N);
  return mpLive(N)}
function mpUI(){const el=document.getElementById('mpx');if(!el)return;const N=MPU.N;const html=`<div class="mpx-w">${mpScreen()}</div>`;
  mpWake(!!N&&!N.closed);
  if(html!==MPU.html){MPU.html=html;const y=el.scrollTop;el.innerHTML=html;el.scrollTop=y;mpTick()}
  if(N&&N.view&&N.status==='reveal')mpDrawCards(N)}
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&MPU.N&&!MPU.N.closed)mpWake(true)});

let LIVE=null;"""
sub("\nlet LIVE=null;", "\n" + JS)
P.write_text(t, encoding="utf-8")
print("ok")
