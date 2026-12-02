#!/usr/bin/env python3
"""2.12 bahagian 2: huru-hara bilik persalinan. Patch src/index.src.html."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function drMonth(" not in t, "sudah dipatch"
def rep(old, new):
    global t
    assert t.count(old) == 1, (old[:70], t.count(old))
    t = t.replace(old, new)

DR = r'''// ===== 2.12: huru-hara bilik persalinan =====
// Pencetus: gaji bintang naik (cemburu), masa bermain kurang (moraleMonth sedia ada), moral pemimpin jatuh. Tahap 0 Reda, 1 Tegang, 2 Memuncak, 3 Krisis.
const DR_LV=['Reda','Tegang','Memuncak','Krisis'];
const DR_CAUSE={gaji:'cemburu gaji',masa:'kurang masa bermain',keputusan:'keputusan dan suasana pasukan'};
function drEnvy(p){const c=S.clubs[S.user];if(!c||p.club!==S.user||p.res||p.loan)return;const ap=ability(p),out=[];
  c.players.forEach(id=>{const q=S.players[id];if(!q||q.id===p.id||q.res||q.loan)return;if(ability(q)<ap-2.5||q.wage>=p.wage*.7)return;if(q.moved!=null&&S.season-q.moved<1)return;
    q.mor=clamp(q.mor+(hasTr(q,'loyal')?-2:-5),20,100);q.env=S.season;out.push(q)});
  if(!out.length)return;const D=S.dr||(S.dr={lvl:0,who:[],t:0,cause:''});D.env=(D.env||0)+out.length;
  inbox('squad',`Gaji ${p.name} buat pemain lain cemburu`,`${p.name} kini bergaji ${fmtRM(p.wage)} sebulan. ${out.slice(0,4).map(q=>q.name).join(', ')}${out.length>4?` dan ${out.length-4} lagi`:''} rasa kebolehan mereka setanding tetapi gaji jauh lebih rendah. Moral mereka jatuh. Bercakap dengan mereka atau semak gaji mereka.`,{links:[['morale','Buka Moral skuad']]})}
function drMul(id){const D=S.dr;if(!D||!D.lvl)return 1;const rb=D.who&&D.who.indexOf(id)>=0;return rb?[1,.985,.97,.955][D.lvl]:[1,.998,.993,.985][D.lvl]}
function drCause(sad){const tm=Math.max(1,teamMatches());let en=0,mn=0;sad.forEach(p=>{if(p.env===S.season)en++;if(sum(p,'ap')/tm<SQR[sqRole(p)][1]-.15)mn++});return en>0&&en>=mn?'gaji':mn>0?'masa':'keputusan'}
function drMonth(){if(!S.user||!S.clubs[S.user])return;const T=moraleTiers();const sad=[...T[0],...T[1]].filter(p=>p.mor<40).concat(T[2].filter(p=>p.mor<35));
  const D=S.dr||(S.dr={lvl:0,who:[],t:0,cause:''});const n=sad.length;const lk=[['morale','Buka Moral skuad']];
  if(!D.lvl){if(n>=3){D.lvl=1;D.t=S.t;D.who=sad.map(p=>p.id);D.cause=drCause(sad);D.n=(D.n||0)+1;
    inbox('squad','Bilik persalinan tegang',`${n} pemain penting tidak gembira (${sad.slice(0,4).map(p=>p.name).join(', ')}). Punca utama: ${DR_CAUSE[D.cause]}. Kalau dibiarkan, suasana akan merebak dan prestasi pasukan terjejas.`,{links:lk})}return}
  if(n<=2){const was=D.lvl;D.lvl=0;D.who=[];D.res=(D.res||0)+1;inbox('squad','Suasana bilik persalinan reda',`Pemain kembali tenang. Tahap ${DR_LV[was].toLowerCase()} berakhir.`);return}
  D.who=sad.map(p=>p.id);
  if(n>=3+D.lvl&&D.lvl<3){D.lvl++;inbox('squad',D.lvl===2?'Huru-hara memuncak':'Bilik persalinan dalam krisis',D.lvl===2?'Pemain yang tidak puas hati menjejaskan latihan dan permainan. Pasukan bermain di bawah paras sebenar.':'Lembaga dan penyokong mula hilang sabar. Selesaikan sebelum keadaan jadi lebih teruk.',{links:lk})}
  sad.forEach(p=>{p.mor=clamp(p.mor+1,20,100)});
  if(D.lvl>=3){if(S.job)S.job.conf=clamp(S.job.conf-1,0,100);if(S.fans!=null)S.fans=clamp(S.fans-1,0,100)}}
function drCool(){const d=S.dr&&S.dr.td;if(!d)return 0;const g=daysBetween(d,curDate());return g<7?7-g:0}
function drPanel(){const D=S.dr;
  if(!D||!D.lvl)return `<section class="panel"><div class="row sp"><span class="lbl">Suasana bilik persalinan</span><span class="chip">Reda</span></div><p class="mute" style="font-size:.86rem;max-width:84ch">Tiada pemain penting yang bising. Naikkan gaji seorang bintang, atau abaikan pemain utama, dan suasana boleh berubah.</p></section>`;
  const who=(D.who||[]).map(id=>S.players[id]).filter(p=>p&&p.club===S.user),cd=drCool();
  return `<section class="panel dr dr${D.lvl}"><div class="row sp"><span class="lbl">Suasana bilik persalinan</span><span class="chip">${DR_LV[D.lvl]}</span></div>
  <p>Punca utama: <b>${DR_CAUSE[D.cause]||''}</b>. ${['','Pemain yang bising menjejaskan prestasi sedikit.','Pasukan bermain di bawah paras sebenar.','Lembaga dan penyokong hilang sabar setiap bulan.'][D.lvl]}</p>
  <div class="mchips">${who.map(p=>`<button class="mchip" data-act="player" data-arg="${p.id}">${esc(p.name)} ${moodHTML(p.mor,true)}</button>`).join('')}</div>
  <div class="row"><button class="btn good" data-act="drtalk"${cd?' disabled':''}>Bincang seorang demi seorang</button><span class="mute">${cd?`Boleh lagi dalam ${cd} hari.`:'Pemain yang rapat dengan kau lebih mudah reda. Mesyuarat skuad di bawah juga membantu.'}</span></div></section>`}
function drTalk(){const D=S.dr;if(!D||!D.lvl||drCool())return;const who=(D.who||[]).map(id=>S.players[id]).filter(p=>p&&p.club===S.user);const rows=[];
  who.forEach(p=>{const rel=p.rel==null?60:p.rel;const close=rel>=50;const d=close?ri(7,11):ri(2,5);p.mor=clamp(p.mor+d,20,100);p.rel=clamp(rel+3,0,100);rows.push([p,d,close])});
  D.td=curDate();save();render();
  openModal(`<header><h2>Bincang dengan pemain</h2><button class="btn sm" data-act="close">Tutup</button></header><p class="mute">Kau duduk dengan setiap pemain yang bising. Kali seterusnya boleh dibuat selepas 7 hari.</p><div class="tbl"><table><tbody>${rows.map(([p,d,c])=>`<tr><td>${esc(p.name)}</td><td>${c?'Mendengar dan reda':'Masih curiga'}</td><td class="r num">+${d} moral</td></tr>`).join('')||'<tr><td class="mute">Tiada pemain untuk dibincang.</td></tr>'}</tbody></table></div><div class="row"><button class="btn primary" data-act="close">Teruskan</button></div>`)}
'''
rep("// --- H: scouting", DR + "// --- H: scouting")
rep("delete S.negs[pid];if(S.pre)delete S.pre[pid];_lst=null;assignNo(toCid,p);", "delete S.negs[pid];if(S.pre)delete S.pre[pid];_lst=null;assignNo(toCid,p);if(toCid===S.user&&S.user)try{drEnvy(p)}catch(e){logErr(e&&e.message||e,'envy')}")
rep("p.wage=wage;p.ctr=S.season+years;p.mor=clamp(p.mor+8,20,100);inbox('ctr'", "const ow=p.wage;p.wage=wage;p.ctr=S.season+years;p.mor=clamp(p.mor+8,20,100);if(wage>ow*1.05)try{drEnvy(p)}catch(e){logErr(e&&e.message||e,'envy')}inbox('ctr'")
rep("*(.96+.08*p.mor/100)", "*(.96+.08*p.mor/100)*(s===m.userSide?drMul(e.id):1)")
rep("trMonthReport();moraleMonth()}", "trMonthReport();moraleMonth();try{drMonth()}catch(x){logErr(x&&x.message||x,'dr')}}")
rep("S.season=ny;S.seasonNo++;", "if(S.dr){S.dr.lvl=0;S.dr.who=[]}S.season=ny;S.seasonNo++;")
rep("${tmPanel()}", "${drPanel()}\n   ${tmPanel()}")
rep("seqgo:a=>{", "drtalk:()=>drTalk(),seqgo:a=>{")
rep(".seq .celi{", ".dr1{border-left:3px solid #f5c542}.dr2{border-left:3px solid #fb923c}.dr3{border-left:3px solid #f87171}.seq .celi{")
P.write_text(t, encoding="utf-8"); print("OK")
