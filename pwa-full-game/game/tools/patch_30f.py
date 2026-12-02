#!/usr/bin/env python3
"""3.0 dunia 120 kelab, langkah 1: jadual enam tahap dan penukar dunia (selepas patch_30e).

Dunia lama (60 kelab, 3 tahap) kekal sebagai nilai asal (X3). Dunia baharu (S.w6=1) guna enam tahap,
1=Liga Super hingga 6=Liga Amatur. Semua jadual per tahap ditukar oleh setWorld() mengikut S.w6.
Tiada panggilan R() baharu dalam dunia lama; bukti: tools/world_hash.py (hash dunia ikut seed tak berubah)."""
import re
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)
def rx(pat, repl, n):
    global t
    t, k = re.subn(pat, repl, t); assert k == n, (k, pat[:80])

# 0. peta literal dan gelung tahap dahulu (sebelum blok pembantu dimasukkan)
rx(r"\{1:([^{}]*?),2:([^{}]*?),3:([^{}]*?)\}\[([^\[\]]+?)\]", r"TM({1:\1,2:\2,3:\3},\4)", 10)
sub1("(S.faV===2?{1:'SF',2:'R32',3:'R2'}:{1:'QF',2:'R16',3:'R32'})[c.tier]",
     "TM(S.faV===2?{1:'SF',2:'R32',3:'R2'}:{1:'QF',2:'R16',3:'R32'},c.tier)")
rx(r"\[1,2,3\]", "TIERS", 29)

# 1. jadual asal dikekalkan sebagai X3; nama sebenar jadi let
sub1("const LG_NAME={1:'Liga Kebangsaan',2:'Liga Negeri',3:'Liga Kampung'};",
     "const LG_NAME3={1:'Liga Kebangsaan',2:'Liga Negeri',3:'Liga Kampung'};let LG_NAME=LG_NAME3;")
sub1("const LG_SHORT={1:'KEB',2:'NEG',3:'KPG'};", "const LG_SHORT3={1:'KEB',2:'NEG',3:'KPG'};let LG_SHORT=LG_SHORT3;")
sub1("const TIER={1:{tv:180000", "const TIER3={1:{tv:180000")
sub1("lvl:[7.5,10.1]}};", "lvl:[7.5,10.1]}};let TIER=TIER3;" + r"""
// ===== 3.0 dunia 120: enam tahap (1=Super, 2=Kebangsaan, 3=Negeri, 4=Daerah, 5=Kampung, 6=Amatur) =====
let WORLD=3,NT=3,TIERS=[1,2,3],UPN={1:3,2:3},W6CACHE=null;
const POS6=[0,1,1,2,2.5,3,3];
function tmv(m,t,w){if(w===3)return m[t];const p=POS6[t];if(p===undefined)return undefined;const f=Math.floor(p),c=Math.ceil(p),a=m[f],b=m[c];if(typeof a==='number'&&typeof b==='number')return a+(b-a)*(p-f);return m[Math.round(p)]}
function TM(m,t){return tmv(m,t,WORLD)}
function ex6(m){const o={};for(let t=1;t<=6;t++)o[t]=tmv(m,t,6);return o}
function gm(a,b,t){return +(a*Math.pow(b/a,t)).toPrecision(3)}
function mixT(A,B,t){const o={};for(const k in A){const x=A[k],y=B[k];o[k]=Array.isArray(x)?x.map((v,i)=>gm(v,y[i],t)):gm(x,y,t)}return o}
function mkTier6(){const T=TIER3;
  return{1:Object.assign(mixT(T[2],T[1],2),{lvl:[15.2,18],cap:[16,30]}),
    2:Object.assign({},T[1],{cap:[10,24]}),
    3:Object.assign({},T[2],{cap:[6,18]}),
    4:Object.assign(mixT(T[2],T[3],.5),{lvl:[8.5,10.2],cap:[3,10]}),
    5:Object.assign({},T[3],{lvl:[6.9,8.7],cap:[2,8]}),
    6:Object.assign(mixT(T[2],T[3],1.5),{lvl:[5.4,7.1],cap:[1,4]})}}
function w6c(){if(!W6CACHE)W6CACHE={
  LG_NAME:{1:'Liga Super',2:'Liga Kebangsaan',3:'Liga Negeri',4:'Liga Daerah',5:'Liga Kampung',6:'Liga Amatur'},
  LG_SHORT:{1:'SUP',2:'KEB',3:'NEG',4:'DAE',5:'KPG',6:'AMT'},TIER:mkTier6(),
  RP_BAND:{1:[45,100],2:[30,92],3:[10,75],4:[4,62],5:[0,50],6:[0,38]},
  SQUADT:{1:SQUAD1,2:SQUAD1,3:SQUAD1,4:SQUAD1,5:SQUADT3[3],6:SQUADT3[3]},
  AI_CAP:{1:9e6,2:4e6,3:1.2e6,4:7e5,5:4e5,6:2e5},CAP_MAX:{1:30000,2:24000,3:18000,4:10000,5:8000,6:4000},
  STAD_STEPS:ex6(STAD3),SEAT_COST:ex6(SEAT3),RESERVE:{1:12e6,2:6e6,3:2.5e6,4:1.6e6,5:1e6,6:5e5},
  PARACHUTE:{1:2e6,2:1200000,3:300000,4:150000,5:60000},PROMO:{1:2e6,2:1200000,3:400000,4:200000,5:100000},
  FAC_MAX:ex6(FAC_MAX3),TW_ABK:ex6(TW_ABK3),FR_FEE:ex6(FR_FEE3)};return W6CACHE}
function setWorld(){const w=(S&&S.w6)?6:3;if(w===WORLD)return;WORLD=w;const C=w===6?w6c():null;
  NT=w===6?6:3;TIERS=w===6?[1,2,3,4,5,6]:[1,2,3];UPN=w===6?{1:2,2:3,3:3,4:3,5:3}:{1:3,2:3};
  LG_NAME=C?C.LG_NAME:LG_NAME3;LG_SHORT=C?C.LG_SHORT:LG_SHORT3;TIER=C?C.TIER:TIER3;RP_BAND=C?C.RP_BAND:RP_BAND3;
  SQUADT=C?C.SQUADT:SQUADT3;AI_CAP=C?C.AI_CAP:AI_CAP3;CAP_MAX=C?C.CAP_MAX:CAP_MAX3;STAD_STEPS=C?C.STAD_STEPS:STAD3;
  SEAT_COST=C?C.SEAT_COST:SEAT3;RESERVE=C?C.RESERVE:RESERVE3;PARACHUTE=C?C.PARACHUTE:PARACHUTE3;PROMO=C?C.PROMO:PROMO3;
  FAC_MAX=C?C.FAC_MAX:FAC_MAX3;TW_ABK=C?C.TW_ABK:TW_ABK3;FR_FEE=C?C.FR_FEE:FR_FEE3}
""")
sub1("const RP_BAND={1:[30,100],2:[10,75],3:[0,50]};", "const RP_BAND3={1:[30,100],2:[10,75],3:[0,50]};let RP_BAND=RP_BAND3;")
sub1("const SQUADT={1:SQUAD1,2:SQUAD1,3:{GK:3,CB:4,RB:2,LB:2,DM:2,CM:3,AM:1,RM:1,LM:1,RWF:1,LWF:1,CF:2}};",
     "const SQUADT3={1:SQUAD1,2:SQUAD1,3:{GK:3,CB:4,RB:2,LB:2,DM:2,CM:3,AM:1,RM:1,LM:1,RWF:1,LWF:1,CF:2}};let SQUADT=SQUADT3;")
sub1("const AI_CAP={1:4e6,2:1.2e6,3:4e5},BID_PREM_MAX=.25;", "const AI_CAP3={1:4e6,2:1.2e6,3:4e5},BID_PREM_MAX=.25;let AI_CAP=AI_CAP3;")
sub1("const CAP_MAX={1:30000,2:18000,3:8000},CAP_ABS=30000;", "const CAP_MAX3={1:30000,2:18000,3:8000},CAP_ABS=30000;let CAP_MAX=CAP_MAX3;")
sub1("const STAD_STEPS={1:[2500,5000,10000],2:[1000,2500,5000],3:[500,1000,2000]},SEAT_COST={1:300,2:220,3:150};",
     "const STAD3={1:[2500,5000,10000],2:[1000,2500,5000],3:[500,1000,2000]},SEAT3={1:300,2:220,3:150};let STAD_STEPS=STAD3,SEAT_COST=SEAT3;")
sub1("const RESERVE={1:6e6,2:2.5e6,3:1e6},INVEST_RATE=.3,PARACHUTE={1:1200000,2:300000};const PROMO={1:1200000,2:400000};",
     "const RESERVE3={1:6e6,2:2.5e6,3:1e6},INVEST_RATE=.3,PARACHUTE3={1:1200000,2:300000};const PROMO3={1:1200000,2:400000};let RESERVE=RESERVE3,PARACHUTE=PARACHUTE3,PROMO=PROMO3;")
sub1("FAC_MAX={1:5,2:4,3:3},FAC_ORDER=['youth','train','med'];", "FAC_MAX3={1:5,2:4,3:3},FAC_ORDER=['youth','train','med'];let FAC_MAX=FAC_MAX3;")
sub1("const TW_ABK={1:0,2:-.3,3:-.6};", "const TW_ABK3={1:0,2:-.3,3:-.6};let TW_ABK=TW_ABK3;")
sub1("const FR_FEE={1:15000,2:8000,3:4000};", "const FR_FEE3={1:15000,2:8000,3:4000};let FR_FEE=FR_FEE3;")

# 2. peta literal {1:..,2:..,3:..}[tier] -> TM(...) (dunia lama: m[t] tepat sama)

# 3. gelung tahap
sub1("function tierOf(cid){return cid&&S.clubs[cid]?(S.clubs[cid].tier||4):3}",
     "function tierOf(cid){return cid&&S.clubs[cid]?(S.clubs[cid].tier||NT+1):NT}")
sub1("S.lg[Math.min(3,sc.tier+1)]", "S.lg[Math.min(NT,sc.tier+1)]")

# 4. makeClub: import awal, baki awal
sub1("const nImp=tier===1?5:tier===2?ri(4,5):tier===3?ri(1,4):0;",
     "const nImp=WORLD===6?(tier===1?6:tier===2?5:tier===3?ri(4,5):tier===4?ri(2,4):tier===5?ri(1,4):ri(0,2)):(tier===1?5:tier===2?ri(4,5):tier===3?ri(1,4):0);")
sub1("c.bal=(tier===1?2.5e6:tier===2?1e6:3e5)+r*(tier===1?9e5:tier===2?3e5:1e5)+ri(0,4)*(tier===1?2e5:5e4);",
     "c.bal=TM({1:2.5e6,2:1e6,3:3e5},tier)*(WORLD===6&&tier===1?1.6:1)+r*TM({1:9e5,2:3e5,3:1e5},tier)+ri(0,4)*TM({1:2e5,2:5e4,3:5e4},tier);")

# 5. kuota import: Liga Super 3 Asia + 3 bukan Asia (jumlah 6); tahap lain 3+2 (jumlah 5)
sub1("if(c.A+c.O>=5)return false;return g==='A'?c.A<3:c.O<2}",
     "const sp=WORLD===6&&S.clubs[cid].tier===1;if(c.A+c.O>=(sp?6:5))return false;return g==='A'?c.A<3:c.O<(sp?3:2)}")
sub1("const target=c.tier===3?3:5;", "const target=c.tier===NT?3:(c.tier===1&&WORLD===6?6:5);")

# 6. kemudahan lalai, zon jadual
sub1("function defaultFac(c){const b=c.tier===1?3:c.tier===2?2:1;",
     "function defaultFac(c){const b=WORLD===6?(c.tier<=2?3:c.tier<=4?2:1):(c.tier===1?3:c.tier===2?2:1);")
sub1("const zone=c.tier>1&&i<3?'Zon naik divisyen':c.tier<3&&i>16?'Zon penyingkiran':'';",
     "const zone=c.tier>1&&i<(UPN[c.tier-1]||3)?'Zon naik divisyen':c.tier<NT&&i>=20-(UPN[c.tier]||3)?'Zon penyingkiran':'';")

# 7. naik turun umum (3/3, Super-Kebangsaan 2/2); dunia lama menghasilkan senarai yang sama
sub1("rec.down=[...rec.tables[1].slice(17).map(id=>[id,1,2]),...rec.tables[2].slice(17).map(id=>[id,2,3])];",
     "rec.down=TIERS.slice(0,-1).flatMap(l=>rec.tables[l].slice(20-UPN[l]).map(id=>[id,l,l+1]));")
sub1("rec.up=[...rec.tables[2].slice(0,3).map(id=>[id,2,1]),...rec.tables[3].slice(0,3).map(id=>[id,3,2])];",
     "rec.up=TIERS.slice(0,-1).flatMap(l=>rec.tables[l+1].slice(0,UPN[l]).map(id=>[id,l+1,l]));")

# 8. keadaan: penukar dunia dipanggil setiap kali S diguna semula
sub1("function ensureState(){if(!S)return;", "function ensureState(){if(!S)return;setWorld();")
P.write_text(t, encoding="utf-8")
print("patch_30f langkah 1 siap")
