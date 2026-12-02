#!/usr/bin/env python3
"""Pilihan "Biar dia pergi" untuk tawaran pra-perjanjian kelab AI (selepas patch_30d).

Sebelum ini, kalau pemain tak boleh disambung (gaji melebihi had, dia minta terlalu tinggi), blocker
"hampir teken pra-perjanjian" tak ada jalan keluar kecuali lepaskan atau jual pemain.
Sekarang blocker dan baris profil ada butang "Biar dia pergi" (dengan pengesahan, tak boleh diundur):
dia teken pra-perjanjian dengan kelab itu dan sertai percuma pada 1 Julai, terus bermain untuk kau sehingga musim tamat.
Kalau kelab itu tak lagi mampu (ruang gaji / skuad), tawaran gugur dan dia menjadi ejen bebas bila kontraknya tamat.
Tiada panggilan R() baharu."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)

# 1. fungsi
sub1("function pofTick(){",
     "function mPofGo(pid){const p=S.players[pid],o=(S.pof||[]).find(x=>x.pid===pid&&pofLive(x));if(!p||!o)return;\n"
     "  openModal(`<header><h2>Biar ${esc(p.name)} pergi?</h2></header><p>Kau tak menyambung kontraknya. ${esc(cname(o.from))} akan menandatanganinya dan dia sertai mereka percuma pada 1 Julai. Dia terus bermain untuk kau sehingga musim tamat. <b>Keputusan ini tidak boleh diundur.</b></p>\n"
     "  <div class=\"row\"><button class=\"btn bad\" data-act=\"pofgook\" data-arg=\"${pid}\">Ya, biar dia pergi</button><button class=\"btn\" data-act=\"close\">Batal</button></div>`)}\n"
     "function pofGo(pid){closeModal();const o=(S.pof||[]).find(x=>x.pid===pid&&pofLive(x));if(!o){render();return}\n"
     "  const p=S.players[pid],c=S.clubs[o.from];S.pof=S.pof.filter(x=>x!==o);const ps=preSum(o.from);\n"
     "  if(c&&c.tier&&c.wb-wageBill(o.from)-ps.w>=o.wage&&c.players.length+ps.n<29){S.pre[pid]={to:o.from,wage:o.wage,yrs:o.yrs,from:S.user,t:S.t};S.offers=S.offers.filter(x=>x.pid!==pid);\n"
     "    inbox('ctr',`${p.name} teken pra-perjanjian dengan ${c.name}`,`Kau biarkan ${p.name} pergi. Dia sertai ${c.name} percuma pada 1 Julai dan terus bermain untuk kau sehingga musim tamat.`,{pl:pid,read:true})}\n"
     "  else inbox('ctr',`${c?c.name:'Kelab itu'} tidak jadi menandatangani ${p.name}`,`${c?c.name:'Kelab itu'} tidak lagi mampu menandatanganinya. Kontraknya tamat 30 Jun dan dia akan menjadi ejen bebas.`,{pl:pid,read:true});\n"
     "  save();render()}\n"
     "function pofTick(){")

# 2. blocker bawa id pemain; modal tunjuk butang
sub1("Sambung kontraknya sekarang atau dia pergi percuma pada 1 Julai.`,v:'squad'})",
     "Sambung kontraknya sekarang atau dia pergi percuma pada 1 Julai.`,v:'squad',g:p.id})")
sub1("`<button class=\"btn sm\" data-act=\"nav\" data-arg=\"${b.v}\">Buka</button>`}</div></div>`",
     "`<button class=\"btn sm\" data-act=\"nav\" data-arg=\"${b.v}\">Buka</button>`}${b.g?`<button class=\"btn sm bad\" data-act=\"pofgo\" data-arg=\"${b.g}\">Biar dia pergi</button>`:''}</div></div>`")

# 3. profil pemain
sub1("Sambung kontraknya sebelum dia teken.</div>`;return ''}",
     "Sambung kontraknya sebelum dia teken. <button class=\"btn sm bad\" data-act=\"pofgo\" data-arg=\"${p.id}\">Biar dia pergi</button></div>`;return ''}")

# 4. aksi
sub1("blkopen:a=>{closeModal();ACT.imsg(a)},",
     "pofgo:a=>mPofGo(a),pofgook:a=>pofGo(a),blkopen:a=>{closeModal();ACT.imsg(a)},")

P.write_text(t, encoding="utf-8"); print("patch_30e OK")
