#!/usr/bin/env python3
"""3.0 multipemain peringkat 2: sambungan host/kawan melalui /api/mp. Tiada UI."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function mpHost(" not in t, "sudah dipatch"
def sub(old, new):
    global t
    assert t.count(old) == 1, f"mesti 1 padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)

# sebelum sepak mula, pertukaran dibuat melalui kesebelasan, bukan jatah 5 pertukaran
sub("if(c.k==='sub'){if(sd.subs<=0)return no('had');", "if(c.k==='sub'){if(m.phase==='PRE')return no('awal');if(sd.subs<=0)return no('had');")

JS = r"""// ----- peringkat 2: sambungan (host kira, kawan terima). UI hanya baca N.view / N.status dan panggil N.ready(), N.cmd(), N.leave().
// N.view datang daripada peranti lain di pihak kawan: UI WAJIB guna esc() untuk semua teks.
const MP_T={stepMs:2000,pollMs:1500,readyMs:120000,lostMs:60000,url:'/api/mp'};
const MP_STORE='pk3-mp';
const mpVer=()=>VERSION+'|'+BUILD;
function mpView(M,extra){return mpRun(M.W,()=>{const m=M.m;const pl=(id,e)=>{const p=S.players[id];return Object.assign({id,no:p.no,name:p.name,p:p.pos},e)};
  return Object.assign({phase:m.phase,clock:clockLabel(m),min:m.min,sc:m.sc.slice(),st:m.st,done:m.done,venue:m.venue,att:m.att,
    log:m.log.map(l=>[l.t,l.s,l.k,l.x,l.p||null]),notes:M.notes.slice(),
    sides:m.sides.map((sd,s)=>({name:cnm(m,s),mgr:M.info[s].mgr,tier:M.info[s].tier,kit:M.info[s].kit,form:sd.form,ment:sd.ment,tac:sd.tac,subs:sd.subs,
      on:sd.on.filter(e=>!e.off).map(e=>pl(e.id,{pos:e.pos,x:e.x,y:e.y,cond:Math.round(e.cond),yel:e.yel,red:!!e.red,g:e.g,inj:e.inj})),
      bench:sd.bench.map(id=>pl(id,{ovr:Math.round(ability(S.players[id])*10)/10}))}))},extra||{})})}
async function mpApi(T,body){let r;try{r=await fetch(T.url,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body),signal:AbortSignal.timeout(8000)})}catch(e){return{ok:false,error:'net'}}
  let j=null;try{j=await r.json()}catch(e){}return r.ok&&j?j:{ok:false,error:(j&&j.error)||(r.status===429?'rate':'server'),http:r.status}}
function mpBase(o){const T=Object.assign({},MP_T,o.timing||{});const N={T,status:'wait',view:null,code:null,error:null,closed:false,on:o.on||function(){}};
  N.emit=()=>{try{N.on(N)}catch(e){logErr((e&&e.message)||e,'mp')}};
  N.stop=(status,why)=>{if(N.closed)return;N.closed=true;clearTimeout(N.timer);N.status=status;N.error=why||null;if(status!=='lost')try{localStorage.removeItem(MP_STORE)}catch(e){}N.emit()};
  return N}
const MP_FATAL=['no_room','unknown','format'];

// o: {pack, lic:{key,deviceId,token}, on, timing}
async function mpHost(o){const N=mpBase(o);N.side=0;const lic=o.lic||clLic();if(!lic){N.stop('error','key');return N}
  const pack=o.pack||mpPack(S.user);const r=await mpApi(N.T,Object.assign({action:'create',v:mpVer(),pack},lic));
  if(!r.ok){N.stop('error',r.error);return N}
  N.code=r.code;const rt=r.rt;let M=null,stage=0,myReady=0,guestReady=0,deadline=0,nextStep=0,nextSync=0,lastOk=Date.now(),ack=0,seq=0,dirty=false,res=[];
  const snap=()=>{if(!M)return;N.view=mpView(M,{stage,ack,res:res.slice(-6),ready:[myReady,guestReady],left:Math.max(0,deadline-Date.now()),status:N.status});dirty=true;N.emit()};
  const wait=(st,status)=>{stage=st;N.status=status;deadline=Date.now()+N.T.readyMs};
  N.ready=()=>{if(M&&(N.status==='pre'||N.status==='ht')){myReady=stage;snap()}};
  N.cmd=c=>{if(!M||N.status==='done')return{ok:false,why:'belum'};const x=mpCmd(M,0,c);snap();return x};
  N.leave=()=>{mpApi(N.T,{action:'leave',code:N.code,rt});N.stop('closed')};
  async function sync(){const sent=dirty&&N.view;if(sent){dirty=false;seq++}
    const r=await mpApi(N.T,Object.assign({action:'host',code:N.code,rt,needPack:!M},sent?{seq,state:N.view}:{}));
    if(N.closed)return;
    if(!r.ok){if(sent)dirty=true;if(MP_FATAL.includes(r.error))N.stop('error',r.error);return}
    lastOk=Date.now();
    if(!M){if(r.guest){M=mpNew(pack,r.guest);M.info=[pack,r.guest];wait(1,'pre');snap()}else if(Date.now()>r.joinBy)N.stop('error','expired');return}
    guestReady=r.ready;let changed=false;
    for(const x of r.cmds.slice().sort((a,b)=>a.n-b.n))if(x.n>ack){ack=x.n;const z=mpCmd(M,1,x.c);res.push({n:x.n,ok:z.ok,why:z.why});changed=true}
    if(changed)snap();
    const gone=r.peerLeft||(r.peerAge!==null&&r.peerAge>N.T.lostMs);N.peerGone=gone;
    if(gone&&N.status==='pre'){mpApi(N.T,{action:'leave',code:N.code,rt});N.stop('cancelled','peer')}}
  let busy=false;
  const tick=async()=>{if(N.closed)return;try{const now=Date.now();
      if((N.status==='pre'||N.status==='ht')&&((myReady===stage&&guestReady===stage)||now>=deadline)){N.status='play';mpStep(M);nextStep=now+N.T.stepMs;snap()}
      else if(N.status==='play'&&now>=nextStep){nextStep=now+N.T.stepMs;mpStep(M);if(M.m.done)N.status='done';else if(M.m.phase==='HT')wait(2,'ht');snap();nextSync=0}
      if(!busy&&now>=nextSync){busy=true;nextSync=now+N.T.pollMs;sync().then(()=>{if(!N.closed&&N.status==='done'&&!dirty)N.stop('done')}).catch(e=>logErr((e&&e.message)||e,'mp')).finally(()=>{busy=false})}
      if(N.status!=='done'&&now-lastOk>N.T.lostMs)N.stop('cancelled','net');
    }catch(e){logErr((e&&e.message)||e,'mp');N.stop('error','engine')}
    if(!N.closed)N.timer=setTimeout(tick,50)};
  tick();N.emit();return N}

// o: {code, lic, on, timing} atau {resume:true} untuk sambung semula selepas app ditutup
async function mpJoin(o){const N=mpBase(o);N.side=1;let rt,n=0;
  if(o.resume){let k=null;try{k=JSON.parse(localStorage.getItem(MP_STORE))}catch(e){}if(!k){N.stop('error','no_room');return N}N.code=k.code;rt=k.rt;n=k.n||0}
  else{const lic=o.lic||clLic();if(!lic){N.stop('error','key');return N}
    const r=await mpApi(N.T,Object.assign({action:'join',code:o.code,v:mpVer(),pack:o.pack||mpPack(S.user)},lic));
    if(!r.ok){N.stop('error',r.error);return N}N.code=r.code;rt=r.rt}
  const keep=()=>{try{localStorage.setItem(MP_STORE,JSON.stringify({code:N.code,rt,n}))}catch(e){}};keep();
  let queue=[],ready=0,since=-1,lastOk=Date.now();
  N.ready=()=>{if(N.view&&(N.view.status==='pre'||N.view.status==='ht')){ready=N.view.stage;N.emit()}};
  N.cmd=c=>{if(N.view&&N.view.done)return{ok:false,why:'tamat'};n=Math.max(n,N.view?N.view.ack:0)+1;queue.push({n,c});keep();return{ok:true,n}};
  N.leave=()=>{mpApi(N.T,{action:'leave',code:N.code,rt});N.stop('closed')};
  const tick=async()=>{if(N.closed)return;
    const r=await mpApi(N.T,{action:'guest',code:N.code,rt,ready,since,cmds:queue});
    if(N.closed)return;
    if(!r.ok){if(MP_FATAL.includes(r.error))N.stop('error',r.error);else{N.offline=Date.now()-lastOk;if(N.offline>N.T.lostMs&&N.status!=='lost'){N.status='lost';N.emit()}}}
    else{lastOk=Date.now();N.offline=0;
      if(r.state){since=r.seq;N.view=r.state;queue=queue.filter(x=>x.n>N.view.ack)}
      N.status=N.view?N.view.status:'pre';N.emit();
      if(N.view&&N.view.done){N.stop('done');return}
      if(r.peerLeft||(r.peerAge!==null&&r.peerAge>N.T.lostMs)){N.stop('cancelled','peer');return}}
    N.timer=setTimeout(tick,N.T.pollMs)};
  tick();return N}

"""
sub("let LIVE=null;", JS + "let LIVE=null;")
P.write_text(t, encoding="utf-8")
print("siap")
