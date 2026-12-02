#!/usr/bin/env python3
"""2.13 bahagian 1: lapisan data Mod Pengurus (rekod sahaja, tiada UI). Atas sumber 2.12. Tiada R() baharu, jadi simulasi tak berubah.
- shotTrap: rekod tembakan (minit, pasukan, pemain, xG x100, keputusan, penalti) dan xG setiap pemain, hanya untuk perlawanan yang ada kelab pengguna (m.uc, sama ada langsung atau disimulasi).
- modRec: fx.shots (10 perlawanan terakhir sahaja, S.mrep), dan medan baharu pada S.hub[musim].ps: mn (minit), xg, rt (jumlah rating), yc, rc, v (bilangan perlawanan bermedan baharu).
- snapAh/snapBase: p.ah = [[musim, kebolehan, atribut berpek, jenis 'b' asas atau 'e' hujung musim]], hanya pemain kelab pengguna, maksimum 25.
- SCHEMA 20, migrasi 20: S.mrep=[], S.mod tak ditetapkan (anggap hidup), asas atribut untuk pemain kelab pengguna sedia ada."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:80]); t = t.replace(old, new)

# 1. perangkap tembakan: letak selepas simMinute (sebelum aggTie), bungkus empat fungsi yang menambah xG
TRAP = r"""// ===== 2.13 Mod Pengurus: lapisan data =====
// Bungkus fungsi tembakan untuk merekod tembakan dan xG pemain. Tiada R() dipanggil, jadi keputusan simulasi tak berubah.
function shotTrap(m,s,f,a){if(m.uc===undefined)m.uc=m.sides.some(sd=>sd.cid===S.user);if(!m.uc||!m.ti)return f.apply(null,a);const x0=m.st.xg[s],n0=m.ti.chs.length,r=f.apply(null,a);
  try{const dx=m.st.xg[s]-x0;if(dx>0&&m.ti.chs.length>n0){const c=m.ti.chs[m.ti.chs.length-1];if(c.s===s&&c.p&&S.players[c.p]){const e=m.sides[s].on.find(z=>z.id===c.p);if(e)e.xg=(e.xg||0)+dx;
    (m.shots=m.shots||[]).push([parseInt(String(clockLabel(m)).replace(/[^0-9+]/g,'').split('+')[0],10)||1,s,c.p,Math.round(dx*100),c.k==='goal'?2:c.k==='save'?1:0,c.pen?1:0])}}}catch(e){}
  return r}
{const _c=chance,_p=penaltyKick,_f=freeKick,_k=cornerKick;
  chance=function(m,s,P){return shotTrap(m,s,_c,[m,s,P])};penaltyKick=function(m,s){return shotTrap(m,s,_p,[m,s])};freeKick=function(m,s){return shotTrap(m,s,_f,[m,s])};cornerKick=function(m,s){return shotTrap(m,s,_k,[m,s])}}
function modRec(m,fx){
  if(m.uc&&m.shots&&m.shots.length){fx.shots=m.shots;const q=S.mrep||(S.mrep=[]);if(!q.includes(fx.id))q.push(fx.id);while(q.length>10){const o=q.shift();if(S.fixtures[o])delete S.fixtures[o].shots}}
  if(!S.user||m.neutral||fx.comp==='FR'||fx.comp==='SB')return;const s=fx.h===S.user?0:fx.a===S.user?1:-1;if(s<0)return;const H=S.hub&&S.hub[S.season];if(!H)return;
  m.sides[s].on.forEach(e=>{const r=H.ps[e.id];if(!r)return;const end=e.out!=null?e.out:(m.et?120:90);
    r.mn=(r.mn||0)+Math.max(0,end-(e.in||0));r.xg=Math.round(((r.xg||0)+(e.xg||0))*1000)/1000;r.rt=Math.round(((r.rt||0)+(e.rt||0))*10)/10;if(e.yel)r.yc=(r.yc||0)+1;if(e.red)r.rc=(r.rc||0)+1;r.v=(r.v||0)+1})}
// Snapshot atribut pemain kelab pengguna: asas ('b', mula kerjaya, tanda tangan, migrasi) dan hujung musim ('e').
function ahPack(p){return ATTR.map(k=>(p.a[k]||0).toString(21)).join('')}
function snapAh(p,kind){kind=kind||'e';const a=p.ah||(p.ah=[]);const l=a[a.length-1];if(kind==='e'&&l&&l[3]==='e'&&l[0]===S.season)return;if(kind==='b'&&a.length)return;
  a.push([S.season,Math.round(ability(p)*10)/10,ahPack(p),kind]);if(a.length>25)a.shift()}
function snapBase(){const c=S.user&&S.clubs[S.user];if(!c)return;[...c.players,...(c.res||[])].forEach(id=>{const p=S.players[id];if(p)try{snapAh(p,'b')}catch(e){}})}
"""
sub1("function aggTie(m){const fx=S.fixtures[m.fx];", TRAP + "function aggTie(m){const fx=S.fixtures[m.fx];")

# 2. rekod selepas rating dikira
sub1("fx.rt=rts;fx.motm=motm;fx.ev=", "fx.rt=rts;fx.motm=motm;try{modRec(m,fx)}catch(e){console.error('modRec '+e.message)}fx.ev=")

# 3. snapshot hujung musim sebelum pemain menua
sub1("function develop(p){p.age++;", "function develop(p){if(p.club&&p.club===S.user)try{snapAh(p,'e')}catch(e){}p.age++;")
# asas pada tanda tangan (selepas drEnvy) dan pada mula kerjaya
sub1("if(toCid===S.user&&S.user)try{drEnvy(p)}catch(e){logErr(e&&e.message||e,'envy')}",
     "if(toCid===S.user&&S.user){try{drEnvy(p)}catch(e){logErr(e&&e.message||e,'envy')}try{snapAh(p,'b')}catch(e){}}")
sub1("S.job=null;ensureState();resetFam();", "S.job=null;ensureState();resetFam();try{snapBase()}catch(e){}")

# 4. skema 20
sub1("const SCHEMA=19;", "const SCHEMA=20;")
sub1(" 19:()=>{/* v19 (2.11)", " 20:()=>{/* v20 (2.13 Mod Pengurus): S.mrep (10 perlawanan dengan senarai tembakan), p.ah (asas atribut pemain kelab pengguna). S.mod tak ditetapkan bermakna hidup. */if(!S.mrep)S.mrep=[];try{snapBase()}catch(e){}},\n 19:()=>{/* v19 (2.11)")
P.write_text(t, encoding="utf-8"); print("OK a")
