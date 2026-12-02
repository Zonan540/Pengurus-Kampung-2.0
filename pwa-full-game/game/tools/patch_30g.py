#!/usr/bin/env python3
"""3.0 dunia 120 kelab, langkah 2: penjana dunia enam tahap (selepas patch_30f).

newWorld() menjana dunia 120 kelab (S.w6=1). Dunia lama (60 kelab) boleh dijana dengan ?world=3 (untuk ujian regresi sahaja).
60 kelab lama dipetakan ke Kebangsaan(2), Negeri(3), Kampung(5). 60 kelab baharu (Super 1, Daerah 4, Amatur 6) datang dari
NEWCLUBS6 (jadual yang Zonan lulus). Selagi NEWCLUBS6 tiada, kelab sementara dijana daripada daerah baki dan nama negeri.
SCHEMA 22: simpanan dunia 120 tak boleh dibuka oleh versi lama."""
import re
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)

# literal S dunia lama, dipakai semula untuk dunia baharu
m = re.search(r"S=\{v:3,season:2027,seasonNo:1.*?sv:SCHEMA\};", t, re.S)
assert m, "literal S tidak jumpa"
lit = m.group(0)
assert lit.count("lg:{1:[],2:[],3:[]}") == 1 and lit.count("totw:{1:[],2:[],3:[]}") == 1
lit6 = lit.replace("lg:{1:[],2:[],3:[]}", "lg:{1:[],2:[],3:[],4:[],5:[],6:[]},w6:1") \
          .replace("totw:{1:[],2:[],3:[]}", "totw:{1:[],2:[],3:[],4:[],5:[],6:[]}")

# 1. dunia lama dinamakan semula; setWorld() dipanggil supaya dunia lama sah selepas sesi dunia baharu
sub1("function newWorld(){", "function newWorld3(){")
sub1(lit, lit + "setWorld();")

# 2. makeClub menerima definisi kelab sendiri (nama, stadium, jersi, negeri)
sub1("function makeClub(d,lvl,tier,nick){", "function makeClub(d,lvl,tier,nick,x){")
sub1("  S.clubs[id]=c;\n  const list=[];",
     "  if(x){if(x.n)c.name=x.n;if(x.st)c.stadium=x.st;if(x.k)c.kit=x.k;if(x.mgr)c.mgr=x.mgr}\n  S.clubs[id]=c;\n  const list=[];")

# 3. penjana dunia 120
gen = r"""
// ===== 3.0 dunia 120 kelab =====
// Peta kelab lama ke tahap baharu: Kebangsaan 1->2, Negeri 2->3, Kampung 3->5. Tahap 1 (Super), 4 (Daerah), 6 (Amatur) kelab baharu.
const OLD2NEW={1:2,2:3,3:5};
function newClubDefs6(spare){
  if(typeof NEWCLUBS6!=='undefined'&&NEWCLUBS6)return NEWCLUBS6;
  const st=[...new Set(DISTRICTS.map(d=>d[1]))],zn=['Utara','Selatan','Tengah','Timur','Barat','Pesisir'];let j=0;
  const nxt=()=>{const d=spare[j++];if(d)return{d:d[0],s:d[1],ph:1};const s=st[j%st.length];return{d:s+' '+zn[(j/st.length|0)%6],s,ph:1}};
  const o={1:[],4:[],6:[]};[1,4,6].forEach(l=>{for(let i=0;i<20;i++)o[l].push(nxt())});return o}
function newWorld6(){
  """ + lit6 + r"""setWorld();
  const pool=shuffle(DISTRICTS);const sb=pool.filter(d=>d[1]==='Sabah'),sw=pool.filter(d=>d[1]==='Sarawak');
  const pls=pool.filter(d=>d[1]==='Perlis');const others=pool.filter(d=>d[1]!=='Sabah'&&d[1]!=='Sarawak'&&d[1]!=='Perlis');
  const groups={1:[sb[0],sw[0]],2:[sb[1],sw[1]],3:[sb[2],sw[2]]};
  pls.forEach(d=>{(d[0]==='Kangar'?groups[2]:groups[3]).push(d)});
  const rest=shuffle([...sb.slice(3,6),...sw.slice(3,6),...others]);let k=0;
  [1,2,3].forEach(l=>{while(groups[l].length<20)groups[l].push(rest[k++])});
  const defs=newClubDefs6(rest.slice(k));
  const nicks=shuffle(NICK_A.flatMap(a=>NICK_B.map(b=>a+' '+b)));let ni=0;
  const levelsFor=l=>{const L=TIER[l].lvl;return shuffle([...Array(20)].map((_,i)=>L[0]+(L[1]-L[0])*i/19))};
  [1,2,3,4,5,6].forEach(l=>{const levels=levelsFor(l);
    const o=Object.keys(OLD2NEW).find(x=>OLD2NEW[x]===l);
    (o?groups[o]:defs[l]).forEach((d,i)=>{const c=o?makeClub(d,levels[i],l,nicks[ni++]):makeClub([d.d,d.s],levels[i],l,nicks[ni++],d);S.lg[l].push(c.id)})});
  S.usedDist=[...groups[1],...groups[2],...groups[3]].map(d=>d[0]);
  fillFreeAgents();S.tl=buildTimeline(S.season);makeSchedule()}
function newWorld(){return(typeof location!=='undefined'&&/[?&]world=3\b/.test(location.search))?newWorld3():newWorld6()}
"""
sub1("// ---------- fixtures & tables", gen + "\n// ---------- fixtures & tables")

# 4. kelab amatur pengisi hanya dalam dunia lama
sub1("const pool=shuffle(DISTRICTS.filter(d=>!S.usedDist.includes(d[0])));pool.slice(0,4)",
     "const pool=WORLD===3?shuffle(DISTRICTS.filter(d=>!S.usedDist.includes(d[0]))):[];pool.slice(0,4)")

# 5. SCHEMA 22
sub1("const SCHEMA=21;", "const SCHEMA=22;")
sub1(" 21:()=>{/* v21 (3.0 Mod Cabaran)",
     " 22:()=>{/* v22 (3.0 dunia 120): S.w6=1 menandakan dunia enam tahap. Simpanan lama tiada medan ini dan kekal dunia 60 kelab. */},\n 21:()=>{/* v21 (3.0 Mod Cabaran)")
P.write_text(t, encoding="utf-8")
print("patch_30g langkah 2 siap")
