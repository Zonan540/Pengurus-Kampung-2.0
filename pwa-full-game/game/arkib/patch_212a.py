#!/usr/bin/env python3
"""2.12 bahagian 1: urutan hujung musim. Patch src/index.src.html (idempotent: gagal kalau sudah dipatch)."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function seqOpen(" not in t, "sudah dipatch"
def rep(old, new, n=1):
    global t
    assert t.count(old) == n, (old[:60], t.count(old))
    t = t.replace(old, new)

SEQ = r'''
// ===== 2.12: urutan hujung musim =====
// Beberapa skrin berturutan selepas musim tamat (liga, piala, naik/turun, anugerah, kelab), bukan satu dinding data.
function seqTile(l,v){return `<div class="tile"><span class="lbl">${l}</span><b>${v}</b></div>`}
function seqPages(h){
  const me=S.user,ul=h.user&&h.user.l,pos=h.user&&h.user.pos,sn=(h.user&&h.user.snap)||{w:0,d:0,l:0,gf:0,ga:0,pts:0,fa:'—',tb:'—',as:'',as_n:'',ob:[0,0],tro:[],top:null};
  if(!me||!h.user)return[];
  const P=[],champ=h.ch[ul]===me,up=h.up.find(x=>x[0]===me),dn=h.down.find(x=>x[0]===me),L=seasonLabel(h.s);
  P.push({ic:champ?'🏆':'📋',lbl:`Musim ${L} · Liga`,ttl:champ?`Juara ${LG_NAME[ul]}!`:`Tempat ke-${pos}, ${LG_NAME[ul]}`,
    body:`<div class="career">${seqTile('Menang · Seri · Kalah',`${sn.w}-${sn.d}-${sn.l}`)}${seqTile('Gol',`${sn.gf}:${sn.ga}`)}${seqTile('Mata',sn.pts)}${seqTile('Hadiah liga',fmtRM(prizeFor(ul,pos-1)))}</div>${leagueTableHTML(ul,true)}`});
  const wonCup=[h.FA===me?'Piala FA':'',h.TB===me?'Piala TBPM':''].filter(Boolean);
  P.push({ic:wonCup.length?'🥇':'🏟️',lbl:`Musim ${L} · Piala`,ttl:wonCup.length?`Kau menjuarai ${wonCup.join(' dan ')}!`:'Perjalanan di pertandingan piala',
    body:`<div class="tbl"><table><thead><tr><th>Pertandingan</th><th>Kelab kau</th><th>Juara</th></tr></thead><tbody>
      <tr><td>Piala FA</td><td>${esc(sn.fa)}</td><td>${esc(cname(h.FA))}</td></tr>
      <tr><td>Piala TBPM</td><td>${esc(sn.tb)}</td><td>${esc(cname(h.TB))}</td></tr>
      ${sn.as_n?`<tr><td>${esc(sn.as_n)}</td><td>${esc(sn.as)}</td><td></td></tr>`:''}</tbody></table></div>`});
  P.push({ic:up?'⬆️':dn?'⬇️':'↔️',lbl:`Musim ${L} · Divisyen`,ttl:up?`Naik ke ${LG_NAME[up[2]]}!`:dn?`Turun ke ${LG_NAME[dn[2]]}`:`Kekal di ${LG_NAME[ul]}`,
    body:`<p class="mute">${up?'Kelab kau naik divisyen. Wang hadiah dan harapan lembaga akan berubah musim depan.':dn?'Musim depan ialah peluang untuk bangkit. Skuad dan kewangan kekal dengan kau.':'Tiada perubahan divisyen untuk kelab kau musim depan.'}</p>
    <div class="tbl"><table><thead><tr><th>Naik</th><th>Turun</th></tr></thead><tbody><tr><td>${h.up.map(x=>`${esc(cname(x[0]))} → ${LG_SHORT[x[2]]}`).join('<br>')}</td><td>${h.down.map(x=>`${esc(cname(x[0]))} → ${LG_SHORT[x[2]]}`).join('<br>')}</td></tr></tbody></table></div>`});
  const aw=(S.aw&&S.aw.season||[]).find(x=>x.s===h.s&&x.l===ul);
  if(aw){const row=(lb,x,ex)=>x?`<tr><td>${lb}</td><td>${S.players[x.id]?plink(x.id):esc(x.n)}</td><td>${esc(cname(x.c))}</td><td class="r num">${ex}</td></tr>`:'';
    const mine=[aw.poty,aw.ypoty,aw.boot].filter(x=>x&&x.c===me).length+(aw.moty&&aw.moty.c===me?1:0);
    P.push({ic:'⭐',lbl:`Musim ${L} · Anugerah ${LG_SHORT[ul]}`,ttl:mine?`${mine} anugerah untuk kelab kau`:'Anugerah musim',
      body:`<div class="tbl"><table><thead><tr><th>Anugerah</th><th>Pemenang</th><th>Kelab</th><th class="r"></th></tr></thead><tbody>
      ${row('Pemain Terbaik',aw.poty,aw.poty?aw.poty.avg+' purata':'')}${row('Pemain Muda Terbaik',aw.ypoty,aw.ypoty?aw.ypoty.avg+' purata':'')}${row('Kasut Emas',aw.boot,aw.boot?aw.boot.g+' gol':'')}
      <tr><td>Pengurus Terbaik</td><td>${esc(aw.moty.n)}</td><td>${esc(cname(aw.moty.c))}</td><td></td></tr></tbody></table></div>`})}
  const ob=sn.ob||[0,0];
  P.push({ic:'🧾',lbl:`Musim ${L} · Kelab kau`,ttl:`Rumusan ${esc(sn.club||cname(me))}`,
    body:`<div class="career">${seqTile('Penjaring terbanyak',sn.top?`${esc(sn.top[0])} (${sn.top[1]})`:'—')}${seqTile('Objektif lembaga',ob[1]?`${ob[0]} / ${ob[1]} tercapai`:'—')}${seqTile('Trofi musim ini',sn.tro&&sn.tro.length?esc(sn.tro.join(', ')):'Tiada')}</div>
    <p class="mute">Kontrak tamat akan berakhir, pelapis yang tidak dinaikkan dilepaskan, dan 10 pelapis baharu tiba bila kau mulakan musim baharu.</p>`});
  return P}
function seqDue(){return !!(S&&S.over&&S.user&&!S.ended&&S.seqDone!==S.season&&S.honours&&S.honours[0]&&S.honours[0].user&&S.honours[0].s===S.season)}
function seqOpen(i){if(!S||!S.over||!S.user)return;const h=S.honours&&S.honours[0];if(!h||!h.user)return;const P=seqPages(h);if(!P.length)return;
  i=Math.max(0,Math.min(P.length-1,i|0));UI.seqI=i;const p=P[i],last=i===P.length-1;
  openModal(`<div class="seq"><div class="row sp"><span class="lbl">${p.lbl}</span><span class="mono mute">${i+1}/${P.length}</span></div><div class="celi" aria-hidden="true">${p.ic}</div><h2>${p.ttl.indexOf('<')<0?esc(p.ttl):p.ttl}</h2>${p.body}
   <div class="row">${i?'<button class="btn" data-act="seqgo" data-arg="p">Sebelum</button>':''}${last&&h.user.snap?`<button class="btn" data-act="seasoncard" data-arg="${h.s}">Kad ringkasan musim</button>`:''}<button class="btn primary" data-act="seqgo" data-arg="${last?'x':'n'}">${last?'Selesai':'Seterusnya'}</button></div></div>`);save()}
function celSoon(){setTimeout(()=>{try{if(seqDue()&&!document.getElementById('modal').innerHTML&&!document.getElementById('summ').innerHTML&&!LIVE)seqOpen(0);else celShow()}catch(e){}},400)}
'''
rep("function celSoon(){setTimeout(()=>{try{celShow()}catch(e){}},400)}", SEQ.strip("\n"))
# titik 'Rumusan' guna esc dua kali: ttl dibina dengan esc, jadi tanda '<' tiada. Biar seqOpen esc sekali sahaja.
rep("ttl:`Rumusan ${esc(sn.club||cname(me))}`", "ttl:`Rumusan ${sn.club||cname(me)}`")
# jangan buka mWeek bila urutan akan keluar
rep("else mWeek(e,t,newTf);}", "else if(!(sup&&S.user&&seqDue()))mWeek(e,t,newTf);}")
# handler
rep("sumclose:()=>{closeSummary();", "seqgo:a=>{if(a==='x'){closeModal();S.seqDone=S.season;save();celSoon();return}seqOpen((UI.seqI||0)+(a==='p'?-1:1))},seqopen:()=>seqOpen(0),sumclose:()=>{closeSummary();")
# butang buka semula pada panel Musim tamat
rep('<button class="btn primary" data-act="newseason">Mulakan Musim ${seasonLabel(S.season+1)}</button><span class="mute">Kontrak tamat',
    '${h.user?`<button class="btn" data-act="seqopen">Ringkasan musim</button>`:\'\'}<button class="btn primary" data-act="newseason">Mulakan Musim ${seasonLabel(S.season+1)}</button><span class="mute">Kontrak tamat')
# CSS
rep(".cel .celi{font-size:3rem;line-height:1}", ".seq .celi{font-size:2.6rem;line-height:1;text-align:center}.seq h2{margin:.2rem 0 .5rem;text-align:center}.cel .celi{font-size:3rem;line-height:1}")
P.write_text(t, encoding="utf-8")
print("OK", len(t))
