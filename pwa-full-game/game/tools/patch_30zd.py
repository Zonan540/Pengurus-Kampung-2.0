#!/usr/bin/env python3
"""3.0 multipemain peringkat 3c: skrin perlawanan (padang animasi sama seperti kerjaya, ulasan, statistik, taktik,
pertukaran, notis pertukaran lawan, separuh masa, tamat)."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function mpMatch(" not in t, "sudah dipatch"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, f"mesti {c} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)

# ---- padang 2D kerjaya dijadikan boleh guna untuk data multipemain (kelakuan kerjaya sama)
sub("no:S.players[e.id].no", "no:vzNo(e)", t.count("no:S.players[e.id].no"))
sub("function vzFlip(m){return m.half===2||m.half===4}", "function vzFlip(m){return m.half===2||m.half===4}\nfunction vzNo(e){return e.no!=null?e.no:S.players[e.id].no}")
sub("function vzTargets(){if(!LIVE)return;const m=LIVE.m;", "function vzTargets(mm){if(!mm&&!LIVE)return;const m=mm||LIVE.m;")
sub("function vzDraw(){const cv=document.getElementById('pitch2d');if(!cv||!LIVE)return;", "function vzDraw(mm,el){const cv=el||document.getElementById('pitch2d');if(!cv||(!mm&&!LIVE))return;")
sub("const m=LIVE.m;x.fillStyle='rgba(6,16,42,.85)';x.fillRect(8,8,64,24);", "const m=mm||LIVE.m;x.fillStyle='rgba(6,16,42,.85)';x.fillRect(8,8,64,24);")
sub("x.fillText(m.done?'TAMAT':m.phase==='PEN'?'PEN':clockLabel(m),14,20)", "x.fillText(m.done?'TAMAT':m.phase==='PEN'?'PEN':m.clock||clockLabel(m),14,20)")
a = t.index("  const k=1-Math.exp(-dt*3.2*sp),kb=1-Math.exp(-dt*6*sp);")
b = t.index("  vzDraw();VZ.raf=requestAnimationFrame(vzLoop)}")
body = t[a:b]
t = t[:a] + "  vzStep(dt,sp);\n" + t[b:]
sub("function vzLoop(ts){", "function vzStep(dt,sp){\n" + body.rstrip() + "}\nfunction vzLoop(ts){")
sub("<title>${esc(l.t)} ${esc(pname(l.p))}</title>", "<title>${esc(l.t)} ${esc(l.nm||pname(l.p))}</title>")

# ---- keadaan yang dihantar: tambah apa yang perlu untuk padang, momentum dan detik perlawanan
sub("done:m.done,venue:m.venue,att:m.att,\n", """done:m.done,venue:m.venue,att:m.att,half:m.half||1,add:m.add,ti:m.ti?{pH:Math.round(m.ti.pH*100)/100,chs:m.ti.chs.slice(-1).map(c=>({s:c.s,k:c.k,p:c.p,pen:c.pen?1:0}))}:null,
    mom:(m.mom||[]).map(x=>Math.round(x*100)/100),
    ev:m.log.filter(l=>l.p&&(['goal','yc','rc','inj'].includes(l.k)||(l.pen&&(l.k==='save'||l.k==='miss')))).map(l=>[l.t,l.s,l.k,S.players[l.p]?S.players[l.p].name:'',l.pen?1:0,l.mi||0]),
""")

CSS = """.mpx{--hm:#4f8cff;--aw:#ffc947}
.mpm-sb{position:sticky;top:0;z-index:4;background:var(--board);margin:calc(-12px - env(safe-area-inset-top,0px)) -14px 0;padding:calc(8px + env(safe-area-inset-top,0px)) 14px 8px;border-bottom:1px solid var(--line);text-align:center}
.mpm-line{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:10px;align-items:center}
.mpm-line .tm{font-weight:700;line-height:1.15;overflow-wrap:anywhere}.mpm-line .tm small{display:block;font-weight:500;color:var(--mute);font-size:.72rem}
.mpm-score{font-family:var(--f-display);font-size:2.1rem;font-weight:800;line-height:1}
.mpm-gol{display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:.74rem;color:var(--mute);margin-top:4px}
#mpm-cv{width:100%;aspect-ratio:105/68;border-radius:8px;display:block}
.mpm-last{font-size:.9rem;background:var(--panel-2);border:1px solid var(--line);border-radius:8px;padding:8px 10px;min-height:3.6em}
.mpm-last.goal{background:var(--hot);color:var(--hot-ink);font-weight:700}
#mpm-ban{display:flex;flex-direction:column;gap:6px}#mpm-ban:empty{display:none}
.mpm-feed{display:flex;flex-direction:column;gap:2px}.mpm-feed .ln{grid-template-columns:44px 1fr;font-size:.88rem}
.mpm-pl{display:grid;grid-template-columns:40px minmax(0,1fr) auto;gap:8px;align-items:center;text-align:left;background:var(--panel-2);border:1px solid var(--line);border-radius:6px;padding:7px 9px;cursor:pointer;width:100%}
.mpm-pl.on{border-color:var(--hot)}.mpm-pl span:nth-child(2){overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
"""
sub(".mp-log{font-size:.88rem;display:flex;flex-direction:column;gap:6px}\n", CSS)

sub("mpbench:a=>{mpBench(MPU.N.draft,a);mpUI()},", """mpbench:a=>{mpBench(MPU.N.draft,a);mpUI()},
  mpmtab:a=>{MPU.mtab=a;mpUI()},mplment:a=>mpSend({k:'ment',v:a}),mpltac:a=>{const[k,v]=a.split('|');mpSend({k:'tac',v:{[k]:v}})},
  mpout:a=>{MPU.out=MPU.out===a?null:a;mpUI()},mpin:a=>{MPU.inn=MPU.inn===a?null:a;mpUI()},mpsubok:()=>{if(MPU.out&&MPU.inn){mpSend({k:'sub',out:MPU.out,in:MPU.inn});MPU.out=MPU.inn=null;mpUI()}},""")
sub("mpready:()=>{if(MPU.N){MPU.N.ready();mpUI()}},", "mpready:()=>{if(MPU.N){if(MPU.N.status==='ht')MPU.htDone=true;MPU.N.ready();mpUI()}},")
sub("const CHG={", "const CHG={mplform:(a,el)=>mpSend({k:'form',v:el.value}),")

# ---- ganti skrin sementara
a = t.index("// sementara: skrin perlawanan penuh dibina pada peringkat seterusnya")
b = t.index("function mpScreen(){")
t = t[:a] + r"""// ---- skrin perlawanan: rangka tetap, isi tiap bahagian dikemas kini bila berubah sahaja
const MP_WHY={had:'Semua 5 pertukaran sudah digunakan.',keluar:'Pemain itu sudah tiada di padang.',masuk:'Pemain itu tidak boleh masuk.',formasi:'Formasi itu tidak boleh digunakan sekarang.',belum:'Belum boleh sekarang.',awal:'Tunggu sepak mula.',tamat:'Perlawanan sudah tamat.'};
function mpMatchReset(){Object.assign(MPU,{mtab:'ulasan',out:null,inn:null,sent:[],seen:null,notice:null,htDone:false,vzSig:null,hold:0});cancelAnimationFrame(MPU.raf||0);MPU.raf=0}
function mpSend(c){const N=MPU.N;if(!N)return;const r=N.cmd(c);if(!r.ok)showToast(MP_WHY[r.why]||'Tidak dapat dibuat.');else if(r.n)MPU.sent.push({n:r.n,c});mpUI()}
function mpMatch(){return `<div class="mpm-sb" id="mpm-sb"></div><div id="mpm-ban"></div><canvas id="mpm-cv" role="img" aria-label="Kedudukan pemain dari pandangan atas"></canvas><div class="mpm-last" id="mpm-last" aria-live="polite"></div><div id="mpm-tabs"></div><div id="mpm-body"></div><div class="mpx-f" id="mpm-foot"></div>`}
function mpSet(id,html){const el=document.getElementById(id);if(el&&el.mpHTML!==html){el.mpHTML=html;el.innerHTML=html}}
const mpSide=(v,s)=>{const d=(v.sides&&v.sides[s])||{};return{name:d.name,mgr:d.mgr,kit:mpKit(d.kit),form:String(d.form||''),ment:d.ment,tac:d.tac||{},subs:mpN(d.subs),on:Array.isArray(d.on)?d.on:[],bench:Array.isArray(d.bench)?d.bench:[]}};
function mpVzM(v){return{phase:String(v.phase),done:!!v.done,half:mpN(v.half,1),clock:String(v.clock||''),
  ti:v.ti?{pH:mpN(v.ti.pH,.5),chs:(v.ti.chs||[]).map(c=>({s:c.s?1:0,k:String(c.k),p:c.p,pen:!!c.pen}))}:null,
  sides:[0,1].map(s=>({on:mpSide(v,s).on.map(e=>({id:String(e.id),no:mpN(e.no),pos:e.pos==='GK'?'GK':'CM',x:mpN(e.x,50),y:mpN(e.y,50),red:!!e.red}))}))}}
function mpPitchSync(v){const cv=document.getElementById('mpm-cv');if(!cv)return;const sig=v.clock+'|'+(v.log||[]).length+'|'+v.phase+'|'+mpSide(v,0).on.length+mpSide(v,0).form+mpSide(v,1).form;
  if(MPU.vzSig!==sig){const first=MPU.vzSig===null;MPU.vzSig=sig;MPU.vzm=mpVzM(v);
    const h=mpSide(v,0).kit,a=mpSide(v,1).kit;let ac=a;if(colDist(h[0],a[0])<130)ac=colDist(h[0],a[1])>=130?[a[1],a[0]]:['#f4f4f4','#111111'];
    VZ.col=[{f:h[0],t:colDist(h[0],'#ffffff')<200?'#111':'#fff'},{f:ac[0],t:colDist(ac[0],'#ffffff')<200?'#111':'#fff'}];
    if(first){VZ.pos={};VZ.tg={};VZ.pend=null;VZ.ball={x:50,y:50};VZ.bt={x:50,y:50}}
    vzTargets(MPU.vzm);if(first)vzSnap()}
  if(!MPU.raf){let last=0;const loop=ts=>{const c=document.getElementById('mpm-cv');if(!c){MPU.raf=0;return}
      if(VZ.pend&&performance.now()>=VZ.pend.at){VZ.bt=VZ.pend.bt;VZ.pend=null}const dt=Math.min(.1,(ts-(last||ts))/1000);last=ts;vzStep(dt,.6);vzDraw(MPU.vzm,c);MPU.raf=requestAnimationFrame(loop)};MPU.raf=requestAnimationFrame(loop)}}
function mpNotes(N,v){const notes=Array.isArray(v.notes)?v.notes:[];if(MPU.seen===null){MPU.seen=notes.length;return}
  for(;MPU.seen<notes.length;MPU.seen++){const n=notes[MPU.seen],mine=n.s===N.side;
    if(!mine){MPU.notice=n;showToast(`Pertukaran lawan: ${n.in} masuk, ${n.out} keluar.`)}else showToast(`Pertukaran dibuat: ${n.in} masuk, ${n.out} keluar.`)}}
function mpAcks(v){if(!MPU.sent.length)return;const res=Array.isArray(v.res)?v.res:[];
  MPU.sent=MPU.sent.filter(x=>{if(!(x.n<=mpN(v.ack)))return true;const r=res.find(y=>y.n===x.n);if(r&&!r.ok)showToast(MP_WHY[r.why]||'Arahan tidak diterima.');return false})}
const mpPending=(k,key)=>{for(let i=MPU.sent.length-1;i>=0;i--){const c=MPU.sent[i].c;if(c.k===k){if(!key)return c.v;if(c.v[key]!==undefined)return c.v[key]}}return undefined};
function mpTabUlasan(v){const log=(v.log||[]).slice().reverse();return `<div class="mpm-feed">${log.map(l=>`<div class="ln ${/^[a-z]{1,8}$/.test(l[2])?l[2]:''}"><span class="t">${mpE(l[0])}</span><span class="x">${mpE(l[3])}</span></div>`).join('')}</div>`}
function mpTabStat(v){const st=v.st||{},g=(k,s)=>mpN(st[k]&&st[k][s]);const tp=g('po',0)+g('po',1)||1,ph=Math.round(g('po',0)/tp*100);
  const row=(l,a,b)=>`<div class="statrow"><span class="v">${a}</span><span class="lb">${l}</span><span class="v r">${b}</span></div>`;
  const kad=s=>(v.ev||[]).filter(e=>e[1]===s&&e[2]==='yc').length;
  const mom=liveMomSVG({mom:(v.mom||[]).map(x=>mpN(x)),add:mpN(v.add),phase:String(v.phase),done:!!v.done,log:(v.ev||[]).filter(e=>e[2]==='goal').map(e=>({k:'goal',s:e[1]?1:0,t:e[0],nm:String(e[3]),mi:mpN(e[5])}))});
  return `<section class="panel">${row('Penguasaan',ph+'%',(100-ph)+'%')}${row('Percubaan',g('sh',0),g('sh',1))}${row('Tepat',g('ot',0),g('ot',1))}${row('xG',g('xg',0).toFixed(2),g('xg',1).toFixed(2))}${row('Sudut',g('co',0),g('co',1))}${row('Faul',g('fo',0),g('fo',1))}${row('Kad kuning',kad(0),kad(1))}</section><section class="panel"><h3>Momentum</h3>${mom}</section>`}
function mpTabTaktik(N,v){const sd=mpSide(v,N.side),n=sd.on.filter(e=>!e.red).length,F=formsFor(n);
  const ment=mpPending('ment')||sd.ment,form=mpPending('form')||sd.form;
  return `<section class="panel"><div><span class="lbl">Mentaliti</span><div class="tabs seg">${Object.entries(MENT).map(([k,l])=>`<button class="${ment===k?'on':''}" data-act="mplment" data-arg="${k}">${l}</button>`).join('')}</div></div>
   <label class="mp-sel"><span>Formasi (${n} pemain)</span><select data-chg="mplform">${Object.keys(F).map(f=>`<option ${f===form?'selected':''}>${f}</option>`).join('')}</select></label>
   ${Object.entries(TAC_OPT).map(([k,[label,opts]])=>{const cur=mpPending('tac',k)||sd.tac[k]||'M';return `<div><span class="lbl">${label}</span><div class="tabs seg">${Object.entries(opts).map(([x,l])=>`<button class="${cur===x?'on':''}" data-act="mpltac" data-arg="${k}|${x}">${l}</button>`).join('')}</div></div>`}).join('')}</section>
   <p class="mute" style="font-size:.82rem">Perlawanan tidak berhenti. Perubahan ditulis dalam ulasan.</p>`}
function mpTabTukar(N,v){const sd=mpSide(v,N.side);const wait=MPU.sent.some(x=>x.c.k==='sub');
  const on=sd.on.filter(e=>!e.red).slice().sort((a,b)=>POSL.indexOf(a.pos)-POSL.indexOf(b.pos));const bench=sd.bench;
  if(!on.some(e=>e.id===MPU.out))MPU.out=null;if(!bench.some(e=>e.id===MPU.inn))MPU.inn=null;
  const o=on.find(e=>e.id===MPU.out),i=bench.find(e=>e.id===MPU.inn);
  const head=`<div class="row sp"><span class="lbl">Pertukaran · baki ${sd.subs}/5</span>${wait?'<span class="chip">Menghantar…</span>':''}</div>`;
  if(sd.subs<=0)return head+'<p class="mute">Semua 5 pertukaran sudah digunakan.</p>';
  const confirm=o&&i?`<div class="banner"><div><b>▲ ${mpE(i.name)}</b> masuk · ▼ ${mpE(o.name)} keluar</div><div class="row" style="margin-top:8px"><button class="btn good" data-act="mpsubok" ${wait?'disabled':''}>Sahkan pertukaran</button></div></div>`:'<p class="mute" style="font-size:.82rem">Ketik pemain keluar dan pemain masuk. Perlawanan tidak berhenti dan lawan dimaklumkan.</p>';
  const row=(e,act,sel,extra)=>`<button class="mpm-pl ${sel?'on':''}" data-act="${act}" data-arg="${mpE(e.id)}"><span class="mono mute">${mpE(e.pos||e.p)}</span><span>${mpN(e.no)}. ${mpE(e.name)}</span><span class="num">${extra}</span></button>`;
  return head+confirm+`<span class="lbl">Di padang (kondisi)</span><div class="splist">${on.map(e=>row(e,'mpout',e.id===MPU.out,`${e.yel?'<span style="color:var(--hot)">▮</span> ':''}${e.inj?'<span style="color:var(--loss)">✚</span> ':''}${mpN(e.cond)}%`)).join('')}</div>
   <span class="lbl">Simpanan (rating)</span><div class="splist">${bench.map(e=>row(e,'mpin',e.id===MPU.inn,mpN(e.ovr).toFixed(1))).join('')||'<p class="mute">Tiada.</p>'}</div>`}
function mpMatchUpdate(){const N=MPU.N;if(!N||!N.view||!document.getElementById('mpm-sb'))return;const v=N.view,me=N.side,done=!!v.done;
  if(N.status!=='ht')MPU.htDone=false;mpNotes(N,v);mpAcks(v);
  const nm=s=>`<div class="tm">${mpE(mpSide(v,s).name)}<small>${mpE(mpSide(v,s).mgr)}${s===me?' (anda)':''}</small></div>`;
  const gol=s=>(v.ev||[]).filter(e=>e[1]===s&&e[2]==='goal').map(e=>`${mpE(e[3])} ${mpE(e[0])}${e[4]?' (pen)':''}`).join('<br>');
  mpSet('mpm-sb',`<div class="mpm-line">${nm(0)}<div><div class="mpm-score">${mpN(v.sc&&v.sc[0])} – ${mpN(v.sc&&v.sc[1])}</div><div class="mono" style="font-size:.8rem;color:var(--hot)">${done?'Tamat':v.phase==='HT'?'Separuh masa':mpE(v.clock)}</div></div>${nm(1)}</div><div class="mpm-gol"><div>${gol(0)}</div><div>${gol(1)}</div></div>`);
  const ban=[];
  if(!done&&(N.status==='lost'||N.offline>6000))ban.push('<div class="banner warn">Talian terputus. Cuba menyambung semula…</div>');
  if(!done&&N.side===0&&N.peerGone)ban.push('<div class="banner warn">Lawan terputus. Perlawanan diteruskan dengan taktik terakhirnya.</div>');
  if(!done&&v.status==='ht')ban.push(`<div class="banner">Separuh masa. Babak kedua dalam <b data-mpclock></b>${MPU.htDone?'. Menunggu lawan…':', atau sebaik dua-dua tekan Sedia.'}</div>`);
  if(!done&&MPU.notice){const n=MPU.notice;ban.push(`<div class="banner off">Lawan (${mpE(n.t)}): <b>${mpE(n.in)}</b> masuk, ${mpE(n.out)} keluar.</div>`)}
  if(done){const mine=mpN(v.sc&&v.sc[me]),theirs=mpN(v.sc&&v.sc[1-me]);ban.push(`<div class="banner ${mine<theirs?'warn':''}"><b>${mine>theirs?'Anda menang!':mine<theirs?'Anda kalah.':'Seri.'}</b> Perlawanan persahabatan: simpanan kerjaya anda tidak berubah.</div>`)}
  mpSet('mpm-ban',ban.join(''));
  const last=(v.log||[])[(v.log||[]).length-1];const lb=document.getElementById('mpm-last');if(lb)lb.className='mpm-last'+(last&&last[2]==='goal'?' goal':'');
  mpSet('mpm-last',last?`<b class="num">${mpE(last[0])}</b> ${mpE(last[3])}`:'');
  mpPitchSync(v);
  const tabs=done?[['ulasan','Ulasan'],['stat','Statistik']]:[['ulasan','Ulasan'],['stat','Statistik'],['taktik','Taktik'],['tukar','Tukar']];
  if(!tabs.some(x=>x[0]===MPU.mtab))MPU.mtab='stat';
  mpSet('mpm-tabs',`<div class="tabs seg">${tabs.map(([k,l])=>`<button class="${MPU.mtab===k?'on':''}" data-act="mpmtab" data-arg="${k}">${l}</button>`).join('')}</div>`);
  // jangan ganti butang di bawah jari pemain
  const body=document.getElementById('mpm-body');const typing=body.contains(document.activeElement)&&document.activeElement.tagName==='SELECT';
  if(!(MPU.hold>Date.now())&&!typing)mpSet('mpm-body',MPU.mtab==='stat'?mpTabStat(v):MPU.mtab==='taktik'?mpTabTaktik(N,v):MPU.mtab==='tukar'?mpTabTukar(N,v):mpTabUlasan(v));
  mpSet('mpm-foot',done?'<button class="btn primary" data-act="mpclose">Tutup</button>':
    `<button class="btn sm bad" data-act="mpquit">${MPU.ask?'Sahkan keluar':'Keluar'}</button>`+(MPU.ask?`<span class="mute" style="font-size:.8rem">${me===0?'Perlawanan akan dibatalkan.':'Perlawanan diteruskan tanpa anda.'}</span>`:v.status==='ht'&&!MPU.htDone?'<button class="btn primary" data-act="mpready">Sedia babak kedua</button>':''));
  mpTick(true)}
document.addEventListener('pointerdown',e=>{if(e.target.closest&&e.target.closest('#mpm-body'))MPU.hold=Date.now()+700},true);

""" + t[b:]

sub("if(!done&&(N.status==='error'||N.status==='cancelled'||N.status==='lost'))",
    "const inMatch=!!(N.view&&(N.view.status==='play'||N.view.status==='ht'));\n  if(!done&&(N.status==='error'||N.status==='cancelled'||(N.status==='lost'&&!inMatch)))")
sub("  if(s==='reveal')return mpReveal(N);\n  return mpLive(N)}", "  if(s==='reveal')return mpReveal(N);\n  return mpMatch()}")
sub("  if(N&&N.view&&N.status==='reveal')mpDrawCards(N)}", "  if(N&&N.view&&N.status==='reveal')mpDrawCards(N);\n  mpMatchUpdate()}")
# kira detik; ketika perlawanan juga semak amaran talian
sub("function mpTick(){const N=MPU.N;if(!N)return;", "function mpTick(inner){const N=MPU.N;if(!N)return;if(inner!==true&&document.getElementById('mpm-sb')){mpMatchUpdate();return}")
sub("MPU.N=N;MPU.busy=false;", "MPU.N=N;MPU.busy=false;mpMatchReset();")
P.write_text(t, encoding="utf-8")
print("ok")
