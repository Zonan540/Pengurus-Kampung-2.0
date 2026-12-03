#!/usr/bin/env python3
"""3.0 multipemain: "Main lagi" dalam bilik yang sama, rekod siri, bilik ditutup 10 minit selepas tamat jika senyap,
had bilik 1 jam dikira semula setiap sepak mula."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function mpSeries(" not in t, "sudah dipatch"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, f"mesti {c} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)

sub("lostMs:60000,awayMs:600000,url:", "lostMs:60000,awayMs:600000,doneMs:600000,url:")
sub("// Aliran: wait (tunggu kawan) > lobby (atur pasukan, tekan Sedia) > reveal (paparan 15 saat) > play / ht > done.\n",
    "// Aliran: wait (tunggu kawan) > lobby (atur pasukan, tekan Sedia) > reveal (paparan 15 saat) > play / ht > done > lobby (Main lagi).\n"
    "// Medan ready kawan: base=(pusingan-1)*10; base+1 Sedia di bilik, base+2 Sedia babak kedua, base+9 mahu Main lagi.\n"
    "const mpBaseR=rd=>(rd-1)*10;\n")

# ---- host
sub("  const ready=[0,0];const left=", "  let rd=1,myAgain=0;const ser=[0,0,0];   // siri: [host menang, seri, kawan menang]\n  const ready=[0,0];const left=")
sub("if(N.status==='lobby')N.view={status:'lobby',stage:1,mode:N.mode,", "if(N.status==='lobby')N.view={status:'lobby',stage:1,rd,ser:ser.slice(),mode:N.mode,")
sub("status:N.status,mode:N.mode,night,cards});", "status:N.status,mode:N.mode,night,cards,rd,ser:ser.slice(),again:[myAgain,guestReady===mpBaseR(rd)+9?1:0]});")
sub("  N.cmd=c=>{if(!M||(N.status!=='play'&&N.status!=='ht'))", "  N.again=()=>{if(N.closed||N.status!=='done'||myAgain)return;myAgain=1;snap()};\n"
    "  const rematch=()=>{rd++;M=null;stage=1;myReady=0;guestReady=0;myAgain=0;res=[];ready[0]=ready[1]=0;mine=null;cards=null;join=final||join;final=null;wantFinal=false;N.status='lobby';lastOk=Date.now();until(N.T.lobbyMs);snap()};\n"
    "  N.cmd=c=>{if(!M||(N.status!=='play'&&N.status!=='ht'))")
sub("needPack:!join||(wantFinal&&!final)},", "needPack:!join||(wantFinal&&!final),kick:M?rd:rd-1},")
sub("lastOk=Date.now();wantFinal=!!r.final;\n    if(!M){\n      if(r.guest){if(r.final)final=r.guest;",
    "lastOk=Date.now();const sedia=r.ready===mpBaseR(rd)+1;wantFinal=!!r.final&&sedia;   // pek pusingan lama tak dikira\n    if(!M){\n      if(r.guest){if(r.final&&sedia)final=r.guest;")
sub("if(N.status==='lobby'&&r.ready===1&&final&&!ready[1])", "if(N.status==='lobby'&&sedia&&final&&!ready[1])")
sub("      guestReady=r.ready;let changed=false;", "      let changed=N.status==='done'&&(r.ready===mpBaseR(rd)+9)!==(guestReady===mpBaseR(rd)+9);guestReady=r.ready;")
sub("    if(gone&&(N.status==='lobby'||N.status==='reveal')){bye();N.stop('cancelled','peer')}}",
    "    if(gone&&(N.status==='lobby'||N.status==='reveal')){bye();N.stop('cancelled','peer')}\n    else if(r.peerLeft&&N.status==='done'){bye();N.stop('done','left')}}")
sub("(myReady===stage&&guestReady===stage)||now>=deadline", "(myReady===stage&&guestReady===mpBaseR(rd)+stage)||now>=deadline")
sub("mpStep(M);if(M.m.done)N.status='done';else",
    "mpStep(M);if(M.m.done){const[a,b]=M.m.sc;ser[a>b?0:a<b?2:1]++;N.status='done';until(N.T.doneMs)}else")
sub("else if(N.status==='play'&&now>=nextStep){", "else if(N.status==='done'){if(myAgain&&guestReady===mpBaseR(rd)+9)rematch();else if(now>=deadline){bye();N.stop('done','timeout')}}\n      else if(N.status==='play'&&now>=nextStep){")
sub("sync().then(()=>{if(!N.closed&&N.status==='done'&&!dirty)N.stop('done')}).catch(", "sync().catch(")

# ---- kawan
sub("  let queue=[],ready=0,got=false,final=null,since=-1,lastOk=Date.now();\n", "  let queue=[],ready=0,got=false,final=null,since=-1,lastOk=Date.now(),rd=1;const base=()=>mpBaseR(rd);\n")
sub("  N.ready=()=>{if(st()==='lobby'&&!ready&&N.draft){ready=1;final=mpClone(N.draft);N.emit()}else if(st()==='ht'){ready=N.view.stage;N.emit()}};\n  Object.defineProperty(N,'sentReady',{get:()=>ready>0});",
    "  N.ready=()=>{if(st()==='lobby'&&ready<=base()&&N.draft){ready=base()+1;final=mpClone(N.draft);N.emit()}else if(st()==='ht'){ready=base()+N.view.stage;N.emit()}};\n"
    "  N.again=()=>{if(!N.closed&&st()==='done'){ready=base()+9;N.emit()}};\n"
    "  Object.defineProperty(N,'sentReady',{get:()=>ready>base()});Object.defineProperty(N,'sentAgain',{get:()=>ready===base()+9});")
sub("if(st()==='lobby'&&!ready&&N.view.ready[0]&&Date.now()>=N.deadline)N.ready();", "if(st()==='lobby'&&ready<=base()&&N.view.ready[0]&&Date.now()>=N.deadline)N.ready();")
sub("if(ready===1&&!got&&final)body.pack=final;", "if(ready===base()+1&&!got&&final)body.pack=final;")
sub("else{lastOk=Date.now();N.offline=0;if(r.got&&body.pack)got=true;", "else{lastOk=Date.now();N.offline=0;if(r.got&&body.pack&&body.ready===base()+1)got=true;")
sub("queue=queue.filter(x=>!(x.n<=N.view.ack));\n        if(N.view.status==='lobby'&&N.view.ready[1]&&!ready){ready=1;got=true}}   // sambung semula selepas sudah Sedia\n",
    "queue=queue.filter(x=>!(x.n<=N.view.ack));\n"
    "        const vr=N.view.rd|0||1;if(vr!==rd){rd=vr;got=false;final=null;queue=[];if(ready<=base())ready=0}   // pusingan baharu (atau sambung semula)\n"
    "        if(N.view.status==='lobby'&&N.view.ready[1]&&ready<=base()){ready=base()+1;got=true}}   // sambung semula selepas sudah Sedia\n")
sub("      if(N.view&&N.view.done){N.stop('done');return}\n",
    "      if(N.view&&N.view.done){if(r.peerLeft||Date.now()>N.deadline+N.T.graceMs){N.stop('done',Date.now()>=N.deadline-3000?'timeout':'left');return}}\n      else ")
sub("      if(r.peerLeft||(r.peerAge!==null&&r.peerAge>(!N.view", "if(r.peerLeft||(r.peerAge!==null&&r.peerAge>(!N.view")
sub("if(!r.ok){if(MP_FATAL.includes(r.error)||r.error==='pack')N.stop('error',r.error);", "if(!r.ok){if(N.view&&N.view.done&&(MP_FATAL.includes(r.error)||Date.now()>N.deadline+N.T.graceMs)){N.stop('done','left');return}\n      if(MP_FATAL.includes(r.error)||r.error==='pack')N.stop('error',r.error);")

# ---- skrin
sub("function mpFoot(main){", "function mpSeries(v){const s=v&&v.ser;if(!Array.isArray(s)||!(mpN(s[0])+mpN(s[1])+mpN(s[2])))return'';\n"
    "  const nm=i=>mpE(((v.sides&&v.sides[i])||{}).mgr||((v.sides&&v.sides[i])||{}).name);return `<p class=\"mp-siri\">Siri: <b>${nm(0)} ${mpN(s[0])}</b> · Seri ${mpN(s[1])} · <b>${nm(1)} ${mpN(s[2])}</b></p>`}\n"
    "function mpFoot(main){")
sub("<p class=\"mute\" style=\"margin-top:-8px\">Pengurus ${mpE(opp.mgr)}</p>`;", "<p class=\"mute\" style=\"margin-top:-8px\">Pengurus ${mpE(opp.mgr)}</p>`+mpSeries(v);")
sub("  if(done){const mine=mpN(v.sc&&v.sc[me]),theirs=mpN(v.sc&&v.sc[1-me]);ban.push(`<div class=\"banner ${mine<theirs?'warn':''}\"><b>${mine>theirs?'Anda menang!':mine<theirs?'Anda kalah.':'Seri.'}</b> Perlawanan persahabatan: simpanan kerjaya anda tidak berubah.</div>`)}\n",
    "  if(done){const mine=mpN(v.sc&&v.sc[me]),theirs=mpN(v.sc&&v.sc[1-me]);ban.push(`<div class=\"banner ${mine<theirs?'warn':''}\"><b>${mine>theirs?'Anda menang!':mine<theirs?'Anda kalah.':'Seri.'}</b> Perlawanan persahabatan: simpanan kerjaya anda tidak berubah.</div>`+mpSeries(v));\n"
    "    const ag=v.again||[],want=me===1?N.sentAgain:!!ag[0];\n"
    "    ban.push(N.closed?'<div class=\"banner off\">Bilik sudah ditutup.</div>':`<div class=\"banner off\">${ag[1-me]&&!want?'<b>Lawan mahu main lagi!</b> ':want?'Menunggu lawan… ':''}Bilik ditutup dalam <b data-mpclock></b> jika tidak disambung.</div>`)}\n")
sub("mpSet('mpm-foot',done?'<button class=\"btn primary\" data-act=\"mpclose\">Tutup</button>':",
    "mpSet('mpm-foot',done?(N.closed?'<button class=\"btn primary\" data-act=\"mpclose\">Tutup</button>':`<button class=\"btn sm bad\" data-act=\"mpquit\">Keluar</button><button class=\"btn primary\" data-act=\"mpagain\" ${(me===1?N.sentAgain:(v.again||[])[0])?'disabled':''}>Main lagi</button>`):")
sub("  if(html!==MPU.html){", "  // pusingan baharu: buang keadaan perlawanan lepas\n  const vr=N&&N.view?mpN(N.view.rd,1):1;if(vr!==MPU.rd){const first=MPU.rd==null;MPU.rd=vr;if(!first){mpMatchReset();MPU.tab='xi';MPU.slot=null;el.scrollTop=0}}\n  if(html!==MPU.html){")
sub("function mpStarted(N){if(!document.getElementById('mpx')){N.leave();return}MPU.N=N;", "function mpStarted(N){if(!document.getElementById('mpx')){N.leave();return}MPU.N=N;MPU.rd=null;")
sub("code:'',html:'',timer:null,", "code:'',html:'',rd:null,timer:null,")
sub("  mpquit:" if False else "mpquit:()=>mpQuit(),", "mpquit:()=>mpQuit(),mpagain:()=>{if(MPU.N){MPU.N.again();mpUI()}},")
sub(".mpr-s{color:var(--hot);font-style:normal}", ".mp-siri{margin:6px 0 0;text-align:center;font-size:.9rem}.mpr-s{color:var(--hot);font-style:normal}")
P.write_text(t, encoding="utf-8")
print("siap 30zh")
