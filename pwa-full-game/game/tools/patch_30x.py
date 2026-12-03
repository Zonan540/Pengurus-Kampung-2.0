#!/usr/bin/env python3
"""3.0 multipemain peringkat 1: enjin dua pemain (host kira). Tiada UI, tiada server. Idempoten sekali sahaja.
m.userSide kekal -1 (tiada bonus kerjaya untuk mana-mana pihak); m.mp menandakan dua pihak manusia."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "// ===== 3.0 Multipemain" not in t, "sudah dipatch"

def sub(old, new, n=1):
    global t
    assert t.count(old) == n, f"mesti {n} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)

sub("if(s===m.userSide){const t=sd.tac;if(!t||t.form!==sd.form||!Array.isArray(t.rl))return;",
    "if(s===m.userSide||m.mp){const t=sd.tac;if(!t||t.form!==sd.form||!Array.isArray(t.rl))return;")
sub("function styAdj(m,s){if(s===m.userSide)return[1,1,1];", "function styAdj(m,s){if(s===m.userSide||m.mp)return[1,1,1];")
sub("for(let s=0;s<2;s++)if(s!==m.userSide||!m.liveUser)aiManage(m,s);", "for(let s=0;s<2;s++)if(!m.mp&&(s!==m.userSide||!m.liveUser))aiManage(m,s);")
sub("if(!silent&&prev&&c&&m.userSide>=0)", "if(!silent&&prev&&c&&(m.userSide>=0||m.mp))")
sub("if(m.userSide>=0)lg(m,s,'build',`Sepakan sudut", "if(m.userSide>=0||m.mp)lg(m,s,'build',`Sepakan sudut")
sub("if(m.userSide>=0&&R()<.45)lg(m,s,'build'", "if((m.userSide>=0||m.mp)&&R()<.45)lg(m,s,'build'")
sub("if(m.userSide>=0){let v=(pH-.5)*.9;", "if(m.userSide>=0||m.mp){let v=(pH-.5)*.9;")
sub("if(m.userSide>=0&&R()<.07){const ps=", "if((m.userSide>=0||m.mp)&&R()<.07){const ps=")

JS = r"""// ===== 3.0 Multipemain: enjin dua pemain (peringkat 1) =====
// Semua kerja enjin berjalan dalam "dunia" sementara (W) yang menggantikan S secara segerak, kemudian S dipulangkan.
// Jadi simpanan kerjaya tak boleh terusik. Pihak 0 = host, pihak 1 = kawan. Padang neutral, tiada bonus kerjaya.
const MP_MOR=70;
function mpRun(W,fn){const keep=S;S=W;try{return fn()}finally{S=keep}}
// Pakej pasukan daripada dunia semasa (S). Kelab sendiri guna kesebelasan dan taktik pemain; kelab lain guna susunan automatik.
function mpPack(cid){const c=S.clubs[cid];const mine=cid===S.user;
  const players=c.players.map(id=>S.players[id]).filter(p=>!p.res).map(p=>{trOf(p);const q=JSON.parse(JSON.stringify(p));delete q.ah;return q});
  let lu,tac=null,sp={pen:null,fk:null,crn:null},cap=[];
  if(mine){ensureTac();lu={form:S.lu.form,xi:S.lu.xi.slice(),bench:S.lu.bench.slice(),ment:S.lu.ment||'S'};tac=JSON.parse(JSON.stringify(curTac()));const u=userSP();sp={pen:u.pen,fk:u.fk,crn:u.crn};cap=u.cap.filter(Boolean)}
  return JSON.parse(JSON.stringify({v:VERSION,cid,name:c.name,tier:c.tier,kit:c.kit,stadium:c.stadium,state:c.state||'',form:c.form,lu,tac,sp,cap,players}))}
function mpFit(p){p.cond=100;p.mor=MP_MOR;p.inj=0;p.ban=0;p.rest=0;return p}
// Dunia sementara: id diberi awalan h:/g: supaya dua kerjaya dengan id sama tak bertembung.
function mpWorld(packs){const W={season:0,user:null,clubs:{},players:{},fixtures:{}};
  packs.forEach((k,s)=>{const pre=s?'g:':'h:',cid='mp'+s;const ids=[];
    k.players.forEach(p=>{const q=mpFit(JSON.parse(JSON.stringify(p)));q.id=pre+p.id;W.players[q.id]=q;ids.push(q.id)});
    W.clubs[cid]={id:cid,name:k.name,tier:k.tier,kit:k.kit,stadium:k.stadium,state:k.state,form:k.form,players:ids,cap:5000}});
  W.fixtures.MP={id:'MP',comp:'FR',h:'mp0',a:'mp1',neutral:true,round:1};return W}
function mpSetup(m,s,k){const sd=m.sides[s];const pre=s?'g:':'h:';const map=id=>id!=null&&S.players[pre+id]?pre+id:null;
  const auto=autoLineup('mp'+s,k.form);let lu=auto;
  if(k.lu&&FORMS[k.lu.form]){const xi=k.lu.xi.map(map),bench=k.lu.bench.map(map).filter(Boolean);
    const used=new Set(xi.filter(Boolean));if(used.size===11)lu={form:k.lu.form,xi,bench:[...new Set(bench)].filter(id=>!used.has(id))}}
  const slots=FORMS[lu.form];sd.form=lu.form;sd.on=[];
  lu.xi.forEach((id,i)=>{if(id){const e=mkEntry(id,slots[i][0],0,slots[i][1],slots[i][2]);e.si=i;sd.on.push(e)}});
  sd.bench=lu.bench.slice(0,9);sd.ment=(k.lu&&k.lu.ment)||aiMent('mp'+s,'mp'+(1-s),false);sd.day=clamp(1+gauss()*ENG.dayS,ENG.dayLo,ENG.dayHi);
  sd.tac=k.tac?Object.assign({},k.tac):null;sd.cap=(k.cap||[]).map(map).filter(Boolean);sd.sp={};['pen','fk','crn'].forEach(x=>{const id=map(k.sp&&k.sp[x]);if(id)sd.sp[x]=id});
  assignRoles(m,s);sd.capNow=null;updateCaptain(m,s,true);sd.form0=sd.form;sd.bench0=sd.bench.slice();sd.cap0=sd.capNow}
function mpNew(host,guest){const W=mpWorld([host,guest]);const m=mpRun(W,()=>{const m=newMatch(S.fixtures.MP,-1);m.mp=true;mpSetup(m,0,host);mpSetup(m,1,guest);
    const gs=m.sides.map(sd=>{const g=sd.on.find(e=>e.pos==='GK');return g?roleRating(S.players[g.id],'GK'):8});m.gRef=Math.max(3,(gs[0]+gs[1])/2);
    let fs=0,fn=0;m.sides.forEach(sd=>sd.on.forEach(e=>{if(e.pos!=='GK'){fs+=finComp(S.players[e.id],e);fn++}}));m.fcRef=fn?fs/fn:10;
    const sr=m.sides.map(sd=>sd.on.reduce((a,e)=>a+roleRating(S.players[e.id],e.pos),0)/Math.max(1,sd.on.length));m.sides[0].rel=Math.log(sr[0]/sr[1]);m.sides[1].rel=-m.sides[0].rel;
    m.venue=NEUTRAL_VENUE;return m});
  return{W,m,seq:0,notes:[]}}
// Satu langkah (satu minit). Separuh masa: langkah seterusnya hanya dipanggil selepas kedua-dua sedia (diurus oleh lapisan sambungan).
function mpStep(M){if(M.m.done)return false;mpRun(M.W,()=>{stepMinute(M.m);M.m.pauseReq=false});M.seq++;return true}
// Arahan daripada pihak s, boleh bila-bila masa. Pulang {ok} atau {ok:false,why}. Setiap arahan disemak di sini (data kawan tak dipercayai).
function mpCmd(M,s,c){if(s!==0&&s!==1)return{ok:false,why:'pihak'};if(M.m.done)return{ok:false,why:'tamat'};if(!c||typeof c!=='object')return{ok:false,why:'arahan'};
  return mpRun(M.W,()=>{const m=M.m,sd=m.sides[s];const no=why=>({ok:false,why});const has=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
    if(c.k==='sub'){if(sd.subs<=0)return no('had');const out=activeOn(m,s).find(e=>e.id===c.out);if(!out)return no('keluar');if(!sd.bench.includes(c.in))return no('masuk');
      doSub(m,s,out,c.in);assignRoles(m,s);updateCaptain(m,s,true);M.notes.push({seq:M.seq,s,t:clockLabel(m),in:S.players[c.in].name,out:S.players[out.id].name});return{ok:true}}
    if(c.k==='ment'){if(typeof c.v!=='string'||!has(MENT,c.v))return no('mentaliti');if(sd.ment!==c.v){sd.ment=c.v;lg(m,s,'info',`${cnm(m,s)} menukar mentaliti kepada ${MENT[c.v]}.`)}return{ok:true}}
    if(c.k==='form'){if(typeof c.v!=='string'||!has(formsFor(activeOn(m,s).length),c.v))return no('formasi');return changeFormation(m,s,c.v)?{ok:true}:no('formasi')}
    if(c.k==='tac'){const v=c.v;if(!v||typeof v!=='object')return no('taktik');const t=Object.assign({},sd.tac||{form:sd.form});
      for(const k of ['line','press','tempo','width','pass'])if(v[k]!==undefined){if(!['L','M','H'].includes(v[k]))return no('taktik');t[k]=v[k]}
      sd.tac=t;assignRoles(m,s);lg(m,s,'info',`${cnm(m,s)} mengubah arahan taktikal.`);return{ok:true}}
    return no('arahan')})}

"""
sub("let LIVE=null;", JS + "let LIVE=null;")
P.write_text(t, encoding="utf-8")
print("siap")
