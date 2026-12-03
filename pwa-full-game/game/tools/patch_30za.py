#!/usr/bin/env python3
"""3.0 multipemain peringkat 3a: logik bilik (Sedia bawa susunan, Seimbang/Asal, 3 min, tutup 10 min, paparan 15 saat)
dan data kad kelab dalam pek. Tiada skrin."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function mpLevel(" not in t, "sudah dipatch"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, f"mesti {c} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)

# ---- kad kelab: data dipisahkan daripada lukisan supaya kad lawan (dari peranti lain) boleh dilukis
sub("""async function drawCard(cv,cid){const W=1080,H=1350;cv.width=W;cv.height=H;const x=cv.getContext('2d');const c=S.clubs[cid];const[k1,k2]=c.kit;const R=clubRatings(cid);const T=clubTenure(cid);
""", """function cardData(cid){const c=S.clubs[cid];const R=clubRatings(cid),T=clubTenure(cid),cf=crestCfg(cid);
  return{name:c.name,kit:[c.kit[0],c.kit[1]],mgr:S.manager||'',season:seasonLabel(S.season),tag:LG_SHORT[c.tier]||'AMT',lg:LG_NAME[c.tier]||'Amatur',crest:{shape:cf.shape,txt:cf.txt},
    ovr:R.ovr,att:R.att,def:R.def,mid:R.mid,gk:R.gk,stars:R.stars,form:R.form,seasons:T.seasons,tro:T.tro,up:T.up,val:squadValue(cid)}}
function drawCard(cv,cid){return drawCardD(cv,cardData(cid))}
async function drawCardD(cv,d,label){const W=1080,H=1350;cv.width=W;cv.height=H;const x=cv.getContext('2d');const[k1,k2]=d.kit;const R=d,T=d;
""")
sub("x.fillText(`KAD KELAB  ·  MUSIM ${seasonLabel(S.season)}`,W/2,100);", "x.fillText(`KAD KELAB  ·  MUSIM ${d.season}`,W/2,100);")
sub("x.textAlign='center';x.fillText(LG_SHORT[c.tier]||'AMT',cx0+132,cy0+350);\n  const cf=crestCfg(cid);",
    "x.textAlign='center';x.fillText(d.tag,cx0+132,cy0+350);\n  const cf=d.crest;")
sub("const nm=c.name.toUpperCase();fitText(x,nm,cw-120,116,800,DISP)", "const nm=d.name.toUpperCase();fitText(x,nm,cw-120,116,800,DISP)")
sub("const info=`${R.form}  ·  ${LG_NAME[c.tier]||'Amatur'}  ·  Pengurus ${S.manager}`;", "const info=`${R.form}  ·  ${d.lg}  ·  Pengurus ${d.mgr}`;")
sub("[fmtRM(squadValue(cid)),'Nilai skuad']];", "[fmtRM(d.val),'Nilai skuad']];")
i = t.index("x.fillStyle='#4f8cff';x.fillRect(0,1196,W,6)", t.index("async function drawCardD("))   # kaki kad kelab sahaja
t = t[:i] + """if(label){x.font=`800 44px ${DISP}`;const lw=x.measureText(label).width+56;x.fillStyle='#ffc947';x.beginPath();x.roundRect(W/2-lw/2,cy0-24,lw,64,10);x.fill();x.fillStyle='#06102a';x.textAlign='center';x.fillText(label,W/2,cy0+23)}
  """ + t[i:]

# ---- pek bawa data kad
sub("form:c.form,lu,tac,sp,cap,players}))}", "form:c.form,lu,tac,sp,cap,card:cardData(cid),players}))}")

# ---- Seimbang / Asal
sub("function mpNew(host,guest){const W=mpWorld([host,guest]);",
"""// Suis "Seimbang": semua atribut pasukan lemah dinaikkan sebanyak beza purata 11 terbaik. Nama, posisi dan kad kelab kekal asal.
const mpAvg11=k=>{const r=k.players.map(p=>rawRating(p,p.pos)).sort((a,b)=>b-a).slice(0,11);return r.reduce((a,b)=>a+b,0)/Math.max(1,r.length)};
function mpLevel(a,b){const d=mpAvg11(a)-mpAvg11(b);if(Math.abs(d)<.05)return[a,b];const up=k=>{const q=JSON.parse(JSON.stringify(k));q.players.forEach(p=>{for(const x in p.a)p.a[x]=clamp(p.a[x]+Math.abs(d),1,20)});return q};
  return d>0?[a,up(b)]:[up(a),b]}
function mpNew(host,guest,mode){if(mode==='seimbang')[host,guest]=mpLevel(host,guest);const W=mpWorld([host,guest]);""")

# ---- sambungan: bilik
a = t.index("const MP_T={stepMs:2000")
b = t.index("const MP_STORE='pk3-mp';")
t = t[:a] + """const MP_T={stepMs:2000,pollMs:1500,readyMs:120000,lobbyMs:600000,setMs:180000,revealMs:15000,graceMs:10000,lostMs:60000,url:'/api/mp'};
""" + t[b:]
a = t.index("// o: {pack, lic:{key,deviceId,token}, on, timing}")
b = t.index("let LIVE=null;")
HOST = r"""// Aliran: wait (tunggu kawan) > lobby (atur pasukan, tekan Sedia) > reveal (paparan 15 saat) > play / ht > done.
// N.draft = susunan yang sedang diatur (salinan; simpanan kerjaya tak disentuh). N.deadline = bila kira detik semasa tamat.
const mpClone=o=>o?JSON.parse(JSON.stringify(o)):o;
const mpSideInfo=k=>({name:k.name,mgr:k.mgr,tier:k.tier,kit:k.kit});
// o: {pack, mode:'seimbang'|'asal', lic:{key,deviceId,token}, on, timing}
async function mpHost(o){const N=mpBase(o);N.side=0;N.mode=o.mode==='asal'?'asal':'seimbang';const lic=o.lic||clLic();if(!lic){N.stop('error','key');return N}
  const pack=o.pack||mpPack(S.user);N.draft=mpClone(pack);const r=await mpApi(N.T,Object.assign({action:'create',v:mpVer(),pack},lic));
  if(!r.ok){N.stop('error',r.error);return N}
  N.code=r.code;N.joinBy=r.joinBy;const rt=r.rt;let M=null,join=null,final=null,wantFinal=false,mine=null,night=false,cards=null;
  let stage=1,myReady=0,guestReady=0,deadline=0,nextStep=0,nextSync=0,lastOk=Date.now(),ack=0,seq=0,dirty=false,res=[];
  const ready=[0,0];const left=()=>Math.max(0,deadline-Date.now());
  const until=ms=>{deadline=Date.now()+ms;N.deadline=deadline};
  const snap=()=>{
    if(N.status==='lobby')N.view={status:'lobby',stage:1,mode:N.mode,sides:[mpSideInfo(pack),mpSideInfo(join)],ready:ready.slice(),left:left()};
    else if(M)N.view=mpView(M,{stage,ack,res:res.slice(-6),ready:[myReady,guestReady],left:left(),status:N.status,mode:N.mode,night,cards});
    else return N.emit();
    dirty=true;nextSync=0;N.emit()};
  N.setMode=v=>{if((N.status!=='wait'&&N.status!=='lobby')||ready[0]||ready[1]||(v!=='asal'&&v!=='seimbang'))return false;N.mode=v;snap();return true};
  N.ready=()=>{if(N.status==='lobby'&&!ready[0]){mine=mpClone(N.draft);ready[0]=1;if(!ready[1])until(N.T.setMs);snap()}else if(M&&N.status==='ht'){myReady=stage;snap()}};
  N.cmd=c=>{if(!M||(N.status!=='play'&&N.status!=='ht'))return{ok:false,why:'belum'};const x=mpCmd(M,0,c);snap();return x};
  const bye=()=>mpApi(N.T,{action:'leave',code:N.code,rt});
  N.leave=()=>{bye();N.stop('closed')};
  const reveal=()=>{const g=final||join;M=mpNew(mine,g,N.mode);M.info=[mine,g];cards=[mine.card||null,g.card||null];night=Math.random()<.5;N.status='reveal';until(N.T.revealMs);snap()};
  const kick=()=>{N.status='play';mpStep(M);nextStep=Date.now()+N.T.stepMs;snap()};
  async function sync(){const sent=dirty&&N.view;if(sent){dirty=false;seq++}
    const r=await mpApi(N.T,Object.assign({action:'host',code:N.code,rt,needPack:!join||(wantFinal&&!final)},sent?{seq,state:N.view}:{}));
    if(N.closed)return;
    if(!r.ok){if(sent)dirty=true;if(MP_FATAL.includes(r.error))N.stop('error',r.error);return}
    lastOk=Date.now();wantFinal=!!r.final;
    if(!M){
      if(r.guest){if(r.final)final=r.guest;if(!join)join=r.guest}
      if(N.status==='wait'){if(join){N.status='lobby';until(N.T.lobbyMs);snap()}else if(Date.now()>r.joinBy)N.stop('error','expired')}
      if(N.status==='lobby'&&r.ready===1&&final&&!ready[1]){ready[1]=1;if(!ready[0])until(N.T.setMs);snap()}
    }else{
      guestReady=r.ready;let changed=false;
      for(const x of r.cmds.slice().sort((a,b)=>a.n-b.n))if(x.n>ack){ack=x.n;const z=N.status==='play'||N.status==='ht'?mpCmd(M,1,x.c):{ok:false,why:'belum'};res.push({n:x.n,ok:z.ok,why:z.why});changed=true}
      if(changed)snap();
    }
    const gone=r.peerLeft||(r.peerAge!==null&&r.peerAge>N.T.lostMs);N.peerGone=gone;
    if(gone&&(N.status==='lobby'||N.status==='reveal')){bye();N.stop('cancelled','peer')}}
  let busy=false;
  const tick=async()=>{if(N.closed)return;try{const now=Date.now();
      if(N.status==='lobby'){
        if(ready[0]&&ready[1])reveal();
        else if(now>=deadline){
          if(!ready[0]&&!ready[1]){bye();N.stop('cancelled','idle')}   // 10 minit, tiada siapa Sedia
          else if(!ready[0])N.ready();                                   // masa habis: guna susunan terakhir
          else if(now>=deadline+N.T.graceMs){ready[1]=1;snap()}}}        // kawan tak sempat hantar: guna pek semasa dia masuk
      else if(N.status==='reveal'){if(now>=deadline)kick()}
      else if(N.status==='ht'){if((myReady===stage&&guestReady===stage)||now>=deadline)kick()}
      else if(N.status==='play'&&now>=nextStep){nextStep=now+N.T.stepMs;mpStep(M);if(M.m.done)N.status='done';else if(M.m.phase==='HT'){stage=2;N.status='ht';until(N.T.readyMs)}snap()}
      if(!N.closed&&!busy&&now>=nextSync){busy=true;nextSync=now+N.T.pollMs;sync().then(()=>{if(!N.closed&&N.status==='done'&&!dirty)N.stop('done')}).catch(e=>logErr((e&&e.message)||e,'mp')).finally(()=>{busy=false})}
      if(!N.closed&&N.status!=='done'&&now-lastOk>N.T.lostMs)N.stop('cancelled','net');
    }catch(e){logErr((e&&e.message)||e,'mp');N.stop('error','engine')}
    if(!N.closed)N.timer=setTimeout(tick,50)};
  tick();N.emit();return N}

// o: {code, pack, lic, on, timing} atau {resume:true} untuk sambung semula selepas app ditutup
async function mpJoin(o){const N=mpBase(o);N.side=1;let rt,n=0;N.draft=o.pack?mpClone(o.pack):(S&&S.user?mpPack(S.user):null);
  if(o.resume){let k=null;try{k=JSON.parse(localStorage.getItem(MP_STORE))}catch(e){}if(!k){N.stop('error','no_room');return N}N.code=k.code;rt=k.rt;n=k.n||0}
  else{const lic=o.lic||clLic();if(!lic){N.stop('error','key');return N}
    const r=await mpApi(N.T,Object.assign({action:'join',code:o.code,v:mpVer(),pack:N.draft},lic));
    if(!r.ok){N.stop('error',r.error);return N}N.code=r.code;rt=r.rt}
  const keep=()=>{try{localStorage.setItem(MP_STORE,JSON.stringify({code:N.code,rt,n}))}catch(e){}};keep();
  let queue=[],ready=0,got=false,final=null,since=-1,lastOk=Date.now();
  const st=()=>N.view&&N.view.status;
  N.ready=()=>{if(st()==='lobby'&&!ready&&N.draft){ready=1;final=mpClone(N.draft);N.emit()}else if(st()==='ht'){ready=N.view.stage;N.emit()}};
  Object.defineProperty(N,'sentReady',{get:()=>ready>0});
  N.cmd=c=>{if(st()!=='play'&&st()!=='ht')return{ok:false,why:'belum'};n=Math.max(n,N.view.ack||0)+1;queue.push({n,c});keep();return{ok:true,n}};
  N.leave=()=>{mpApi(N.T,{action:'leave',code:N.code,rt});N.stop('closed')};
  const tick=async()=>{if(N.closed)return;
    if(st()==='lobby'&&!ready&&N.view.ready[0]&&Date.now()>=N.deadline)N.ready();   // masa habis: guna susunan terakhir
    const body={action:'guest',code:N.code,rt,ready,since,cmds:queue};if(ready===1&&!got&&final)body.pack=final;
    const r=await mpApi(N.T,body);
    if(N.closed)return;
    if(!r.ok){if(MP_FATAL.includes(r.error)||r.error==='pack')N.stop('error',r.error);else{N.offline=Date.now()-lastOk;if(N.offline>N.T.lostMs&&N.status!=='lost'){N.status='lost';N.emit()}}}
    else{lastOk=Date.now();N.offline=0;if(r.got&&body.pack)got=true;
      if(r.state){since=r.seq;N.view=r.state;N.deadline=Date.now()+(r.state.left||0);queue=queue.filter(x=>!(x.n<=N.view.ack));
        if(N.view.status==='lobby'&&N.view.ready[1]&&!ready){ready=1;got=true}}   // sambung semula selepas sudah Sedia
      N.status=st()||'wait';N.emit();
      if(N.view&&N.view.done){N.stop('done');return}
      if(r.peerLeft||(r.peerAge!==null&&r.peerAge>N.T.lostMs)){const v=N.view;
        N.stop('cancelled',v&&v.status==='lobby'&&!v.ready[0]&&!v.ready[1]&&Date.now()>=N.deadline-5000?'idle':'peer');return}}
    N.timer=setTimeout(tick,N.T.pollMs)};
  tick();return N}

"""
t = t[:a] + HOST + t[b:]
P.write_text(t, encoding="utf-8")
print("ok")
