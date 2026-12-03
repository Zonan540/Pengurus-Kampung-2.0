#!/usr/bin/env python3
"""3.0 multipemain (selepas ujian dua peranti 3 Dis): rentak 1.5 saat seminit, pergerakan padat antara minit
(multipemain sahaja, gambaran sisi klien; keputusan tak berubah), rating masuk tab Pertukaran, kotak tanya Keluar."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function mpAnim(" not in t, "sudah dipatch"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, f"mesti {c} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)
def between(a, b, new):
    global t
    i = t.index(a); j = t.index(b, i)
    t = t[:i] + new + t[j:]

# ---- rentak; kawan tinjau setiap pollMs termasuk masa rangkaian supaya tak ketinggalan minit
sub("const MP_T={stepMs:2500,", "const MP_T={stepMs:1500,")
sub("  const tick=async()=>{if(N.closed)return;\n    if(st()==='lobby'", "  const tick=async()=>{if(N.closed)return;const began=Date.now();\n    if(st()==='lobby'")
sub("    N.timer=setTimeout(tick,N.T.pollMs)};\n  tick();return N}", "    N.timer=setTimeout(tick,Math.max(Math.min(300,N.T.pollMs),N.T.pollMs-(Date.now()-began)))};\n  tick();return N}")

# ---- pergerakan
sub("    vzTargets(MPU.vzm);if(first)vzSnap()}\n", """    vzTargets(MPU.vzm);if(first)vzSnap();
    const k=v.clock+'|'+v.phase+'|'+v.done;if(MPU.planK!==k){MPU.planK=k;mpPlan(MPU.vzm,MPU.N&&MPU.N.T?MPU.N.T.stepMs:MP_T.stepMs)}}
""")
between("  if(!MPU.raf){let last=0;const loop=", "function mpNotes(", """  if(!MPU.raf){let last=0;const loop=ts=>{const c=document.getElementById('mpm-cv');if(!c){MPU.raf=0;return}
      const dt=Math.min(.1,(ts-(last||ts))/1000);last=ts;mpAnim(performance.now(),dt);vzDraw(MPU.vzm,c);MPU.raf=requestAnimationFrame(loop)};MPU.raf=requestAnimationFrame(loop)}}
// Gambaran antara dua minit: bola dihantar 3 kali dalam pasukan yang menyerang, kemudian ke kejadian minit itu. Math.random sahaja.
function mpPlan(m,dur){const c=m.ti&&m.ti.chs[m.ti.chs.length-1];MPU.plan=null;
  if(m.done||m.phase==='HT'||m.phase==='PEN'||(c&&c.pen))return;
  const end={x:VZ.bt.x,y:VZ.bt.y},all=Object.entries(VZ.tg).filter(([,p])=>!p.gk),d=p=>(p.x-end.x)**2+(p.y-end.y)**2;
  if(!all.length)return;const s=c?c.s:all.slice().sort((a,b)=>d(a[1])-d(b[1]))[0][1].s;
  const pool=all.filter(([,p])=>p.s===s).map(([id,p])=>({id,x:p.x,y:p.y,r:Math.random()})).sort((a,b)=>a.r-b.r).slice(0,3).sort((a,b)=>d(b)-d(a));
  const sh=c&&VZ.tg[c.p];if(sh){const i=pool.findIndex(q=>q.id===c.p);if(i>=0)pool.splice(i,1);else pool.shift();pool.push({id:c.p,x:sh.x,y:sh.y})}
  MPU.plan={t0:performance.now(),dur:dur*.92,pts:[{x:VZ.ball.x,y:VZ.ball.y},...pool,end]}}
function mpAnim(now,dt){const m=MPU.vzm;if(!m)return;const c=m.ti&&m.ti.chs[m.ti.chs.length-1],live=!m.done&&m.phase!=='HT'&&m.phase!=='PEN'&&!(c&&c.pen),P=live?MPU.plan:null;
  if(VZ.pend&&now>=VZ.pend.at){VZ.bt=VZ.pend.bt;VZ.pend=null}
  const bx0=VZ.ball.x,by0=VZ.ball.y;let to=null;
  if(P){const n=P.pts.length-1,f=clamp((now-P.t0)/P.dur,0,1)*n,i=Math.min(n-1,Math.floor(f)),u=f-i,e=u*(2-u),a=P.pts[i],b=P.pts[i+1];to=b;
    VZ.ball.x=a.x+(b.x-a.x)*e;VZ.ball.y=a.y+(b.y-a.y)*e}
  else{const k=1-Math.exp(-dt*6);VZ.ball.x+=(VZ.bt.x-VZ.ball.x)*k;VZ.ball.y+=(VZ.bt.y-VZ.ball.y)*k}
  VZ.rot=(VZ.rot||0)+Math.hypot(VZ.ball.x-bx0,VZ.ball.y-by0)*.3;
  const k=1-Math.exp(-dt*(live?5:3));
  for(const id in VZ.tg){const t=VZ.tg[id],p=VZ.pos[id]||(VZ.pos[id]=Object.assign({},t));let x=t.x,y=t.y;
    if(live){let h=0;for(let i=0;i<id.length;i++)h=(h*31+id.charCodeAt(i))%628;h/=100;
      if(t.gk){y+=(VZ.ball.y-t.y)*.15+Math.sin(now/380+h)*1.2}
      else{x+=(VZ.ball.x-t.x)*.16+Math.sin(now/370+h)*2.2;y+=(VZ.ball.y-t.y)*.14+Math.cos(now/450+h*1.7)*3.4;
        if(to&&to.id===id){x=to.x;y=to.y}}}
    x=clamp(x,1.5,98.5);y=clamp(y,3,97);p.x+=(x-p.x)*k;p.y+=(y-p.y)*k;p.s=t.s;p.no=t.no;p.gk=t.gk}
  for(const id in VZ.pos)if(!VZ.tg[id])delete VZ.pos[id]}
""")
sub("hold:0,kad:null,sndI:null,sndPh:null,chantAt:null});", "hold:0,kad:null,sndI:null,sndPh:null,chantAt:null,plan:null,planK:null,vzm:null,opp:false});")

# ---- rating masuk tab Pertukaran
sub("e.in||0,e.out!=null?e.out:0,e.red?1:0]})})}", "e.in||0,e.out!=null?e.out:0,e.red?1:0,e.id]})})}")
sub("in:mpN(x[6]),out:mpN(x[7]),red:!!x[8]}))}", "in:mpN(x[6]),out:mpN(x[7]),red:!!x[8],id:String(x[9]||'')}))}")
between("function mpTabTukar(N,v){", "function mpMatchUpdate(){", """function mpTabTukar(N,v){const me=N.side,sd=mpSide(v,me);const wait=MPU.sent.some(x=>x.c.k==='sub');
  const on=sd.on.filter(e=>!e.red).slice().sort((a,b)=>POSL.indexOf(a.pos)-POSL.indexOf(b.pos));const bench=sd.bench;
  if(!on.some(e=>e.id===MPU.out))MPU.out=null;if(!bench.some(e=>e.id===MPU.inn))MPU.inn=null;
  const o=on.find(e=>e.id===MPU.out),i=bench.find(e=>e.id===MPU.inn),can=sd.subs>0;
  const rt=new Map(mpRtList(v,me).map(x=>[x.id,x])),cls=r=>r>=7.5?'hi':r<6?'lo':'';
  const head=`<div class="row sp"><span class="lbl">Pertukaran · baki ${sd.subs}/5</span>${wait?'<span class="chip">Menghantar…</span>':''}</div>`;
  const confirm=!can?'<p class="mute">Semua 5 pertukaran sudah digunakan.</p>':o&&i?`<div class="banner"><div><b>▲ ${mpE(i.name)}</b> masuk · ▼ ${mpE(o.name)} keluar</div><div class="row" style="margin-top:8px"><button class="btn good" data-act="mpsubok" ${wait?'disabled':''}>Sahkan pertukaran</button></div></div>`:'<p class="mute" style="font-size:.82rem">Ketik pemain keluar dan pemain masuk. Perlawanan tidak berhenti dan lawan dimaklumkan.</p>';
  const name=(e,note)=>`<span>${mpN(e.no)}. ${mpE(e.name)}${note?` <small>${note}</small>`:''}</span>`;
  const rowOn=e=>{const x=rt.get(e.id)||{r:6.3,g:0,as:0};const note=[x.g?x.g+' gol':'',x.as?x.as+' bantuan':'',e.yel?'<i style="color:var(--hot)">▮</i>':'',e.inj?'<i style="color:var(--loss)">✚</i>':''].filter(Boolean).join(' ');
    return `<button class="mpm-pl rt ${e.id===MPU.out?'on':''}" data-act="mpout" data-arg="${mpE(e.id)}" ${can?'':'disabled'}><span class="mono mute">${mpE(e.pos)}</span>${name(e,note)}<span class="num mute">${mpN(e.cond)}%</span><b class="num ${cls(x.r)}">${x.r.toFixed(1)}</b></button>`};
  const rowIn=e=>`<button class="mpm-pl ${e.id===MPU.inn?'on':''}" data-act="mpin" data-arg="${mpE(e.id)}"><span class="mono mute">${mpE(e.p)}</span>${name(e,'')}<span class="num">${mpN(e.ovr).toFixed(1)}</span></button>`;
  const them=mpRtList(v,1-me).sort((a,b)=>b.r-a.r);
  const opp=`<button class="btn sm" data-act="mpopp" aria-expanded="${!!MPU.opp}">Rating lawan ${MPU.opp?'▴':'▾'}</button>`+(MPU.opp?`<section class="panel mpr-box"><h3>${mpE(mpSide(v,1-me).name)}</h3>${them.map(x=>`<div class="mpr"><span class="mono mute">${x.no||''}</span><span class="n">${mpE(x.name)} <small>${mpE(x.pos)}${x.g?` · ${x.g} gol`:''}${x.red?' · kad merah':''}</small></span><b class="num ${cls(x.r)}">${x.r.toFixed(1)}</b></div>`).join('')}</section>`:'');
  return head+confirm+`<div class="row sp"><span class="lbl">Di padang</span><span class="lbl">kondisi · rating</span></div><div class="splist">${on.map(rowOn).join('')}</div>
   <div class="row sp"><span class="lbl">Simpanan</span><span class="lbl">kebolehan</span></div><div class="splist">${can?bench.map(rowIn).join('')||'<p class="mute">Tiada.</p>':''}</div>${opp}`}
""")
sub("['rating','Rating'],['taktik','Taktik'],['tukar','Tukar']];", "['taktik','Taktik'],['tukar','Pertukaran']];")
sub(".mpm-pl.on{border-color:var(--hot)}.mpm-pl span:nth-child(2){", ".mpm-pl.rt{grid-template-columns:40px minmax(0,1fr) 40px 30px}.mpm-pl b{text-align:right}.mpm-pl b.hi{color:var(--hot)}.mpm-pl b.lo{color:var(--loss)}.mpm-pl small{color:var(--mute)}.mpm-pl small i{font-style:normal}.mpm-pl.on{border-color:var(--hot)}.mpm-pl span:nth-child(2){")
sub("  mpmtab:a=>{MPU.mtab=a;mpUI()},", "  mpopp:()=>{MPU.opp=!MPU.opp;MPU.hold=0;mpUI()},mpstay:()=>mpAskClose(),mpleave:()=>mpClose(),\n  mpmtab:a=>{MPU.mtab=a;mpUI()},")

sub("done?[['kad','Kad'],['rating','Rating'],", "done?[['kad','Kad'],['tukar','Pemain'],")
sub("MPU.mtab==='tukar'?mpTabTukar(N,v):", "MPU.mtab==='tukar'?(done?mpTabRating(N,v):mpTabTukar(N,v)):")
sub(":MPU.mtab==='rating'?mpTabRating(N,v):mpTabUlasan(v));", ":mpTabUlasan(v));")
# ---- kotak tanya Keluar
between("function mpQuit(){", "async function mpWake(", """function mpQuit(){const N=MPU.N;if(!N||N.closed){mpClose();return}mpAsk()}
function mpAskText(N){const v=N.view,inMatch=v&&(v.status==='play'||v.status==='ht'||v.status==='reveal');
  return inMatch&&N.side===1?'Perlawanan diteruskan tanpa anda dan anda tidak boleh masuk semula.':inMatch?'Perlawanan dibatalkan dan bilik ditutup untuk dua-dua.':N.status==='wait'?'Kod bilik ini tidak boleh digunakan lagi.':'Bilik ditutup untuk dua-dua. Perlu kod baharu untuk main lagi.'}
function mpAsk(){mpAskClose();const d=document.createElement('div');d.id='mpask';d.className='mp-ask';d.setAttribute('role','alertdialog');d.setAttribute('aria-label','Keluar bilik?');
  d.innerHTML=`<div class="panel"><h3>Keluar bilik?</h3><p>${mpAskText(MPU.N)}</p><button class="btn primary" data-act="mpstay">Kekal</button><button class="btn sm bad" data-act="mpleave">Keluar</button></div>`;document.body.appendChild(d);d.querySelector('button').focus()}
function mpAskClose(){const d=document.getElementById('mpask');if(d)d.remove()}
""")
sub("function mpClose(){if(!LIVE)sndStop();", "function mpClose(){mpAskClose();if(!LIVE)sndStop();")
sub("""function mpFoot(main){return `<div class="mpx-f"><button class="btn sm bad" data-act="mpquit">${MPU.ask?'Sahkan keluar':'Keluar'}</button>${main||''}</div>`}""",
    """function mpFoot(main){return `<div class="mpx-f"><button class="btn sm bad" data-act="mpquit">Keluar</button>${main||''}</div>`}""")
sub("""    `<button class="btn sm bad" data-act="mpquit">${MPU.ask?'Sahkan keluar':'Keluar'}</button>`+(MPU.ask?'':sndBtn())+(MPU.ask?`<span class="mute" style="font-size:.8rem">${me===0?'Perlawanan akan dibatalkan.':'Perlawanan diteruskan tanpa anda.'}</span>`:v.status==='ht'&&!MPU.htDone?'<button class="btn primary" data-act="mpready">Sedia babak kedua</button>':''));""",
    """    `<button class="btn sm bad" data-act="mpquit">Keluar</button>`+sndBtn()+(v.status==='ht'&&!MPU.htDone?'<button class="btn primary" data-act="mpready">Sedia babak kedua</button>':''));""")
sub("code:'',html:'',timer:null,ask:false,", "code:'',html:'',timer:null,")
sub("  MPU.html='';MPU.ask=false;mpUI();", "  MPU.html='';mpUI();")
sub("  mpWake(!!N&&!N.closed);\n", "  mpWake(!!N&&!N.closed);if(!N||N.closed)mpAskClose();\n")
sub(".mpx{--hm:#4f8cff;", ".mp-ask{position:fixed;inset:0;z-index:60;background:rgba(2,8,22,.78);display:flex;align-items:center;justify-content:center;padding:20px}.mp-ask .panel{max-width:340px;width:100%;display:flex;flex-direction:column;gap:12px;padding:16px}.mp-ask .btn.primary{padding:14px;font-size:1.05rem}\n.mpx{--hm:#4f8cff;")
P.write_text(t, encoding="utf-8")
print("siap 30zg")
