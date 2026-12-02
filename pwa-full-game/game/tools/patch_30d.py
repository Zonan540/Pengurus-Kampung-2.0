#!/usr/bin/env python3
"""Pembaikan bug: tawaran pra-perjanjian kelab AI (S.pof) tersangkut selepas pemain disambung kontrak.

Gejala (aduan pengguna, 29 Nov 2026): pemain dah disambung kontrak, tapi inbox/profil masih tulis
"X mahu menandatangani <pemain>. Sambung kontraknya sebelum dia teken", dan tetingkap
"Ada perkara perlu diselesaikan: <pemain> hampir teken pra-perjanjian..." keluar. Masa tak boleh diteruskan.

Punca: renewTalk() tak buang entri S.pof. Satu-satunya pembersih ialah pofTick(), tapi ia hanya jalan
di dalam advance(), dan go() memanggil blockers() DAHULU lalu berhenti. Bila sambung kontrak dibuat
pada langkah amaran (S.t >= exp-1), blocker tak pernah hilang dan advance() tak pernah dipanggil: deadlock.

Pembaikan:
1. renewTalk(): buang tawaran S.pof pemain itu bila sambung berjaya (mesej "berundur", sama seperti pofTick).
2. pofLive(o) + pofPrune(): entri basi (pemain dah ada kontrak panjang, bukan lagi milik kau, atau dah teken
   pra-perjanjian lain) dibuang. blockers() panggil pofPrune() supaya simpanan yang sudah tersangkut pulih sendiri.
3. preLine, chip PRA, praN dan jadual Pra-perjanjian hanya tunjuk tawaran yang masih hidup (pofLive).
Tiada panggilan R() baharu, jadi benih dan keputusan enjin tak berubah."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)

# 1. pembantu
sub1("function pofTick(){",
     "function pofLive(o){const p=S.players[o.pid];return !!(p&&p.club===S.user&&p.ctr<=S.season&&!(S.pre&&S.pre[o.pid]))}\n"
     "function pofPrune(){if(S.pof&&S.pof.length)S.pof=S.pof.filter(pofLive)}\n"
     "function pofTick(){")

# 2. sambung kontrak buang tawaran
sub1("const ow=p.wage;p.wage=wage;p.ctr=S.season+years;p.mor=clamp(p.mor+8,20,100);",
     "const ow=p.wage;p.wage=wage;p.ctr=S.season+years;p.mor=clamp(p.mor+8,20,100);"
     "if(S.pof&&S.pof.some(o=>o.pid===pid)){const gone=S.pof.filter(o=>o.pid===pid);S.pof=S.pof.filter(o=>o.pid!==pid);"
     "gone.forEach(o=>{const oc=S.clubs[o.from];if(oc)inbox('ctr',`${oc.name} berundur dari ${p.name}`,`${p.name} sudah menyambung kontrak, jadi ${oc.name} tidak meneruskan pra-perjanjian.`,{pl:p.id,read:true})})}")

# 3. blockers sembuhkan simpanan yang sudah tersangkut
sub1("function blockers(){const L=[];if(!S.user)return L;",
     "function blockers(){const L=[];if(!S.user)return L;pofPrune();")

# 4. paparan hanya tawaran hidup
sub1("const o=(S.pof||[]).find(x=>x.pid===p.id);if(o)return `<div class=\"msg no\">",
     "const o=(S.pof||[]).find(x=>x.pid===p.id&&pofLive(x));if(o)return `<div class=\"msg no\">")
sub1("e.to===S.user||e.from===S.user}).length+(S.pof||[]).length}",
     "e.to===S.user||e.from===S.user}).length+(S.pof||[]).filter(pofLive).length}")
sub1("(S.pof||[]).forEach(o=>{const p=S.players[o.pid];if(!p)return;rows.push(",
     "(S.pof||[]).filter(pofLive).forEach(o=>{const p=S.players[o.pid];if(!p)return;rows.push(")
sub1("else if((S.pof||[]).some(o=>o.pid===p.id))s+=tagChip('PRA','a',",
     "else if((S.pof||[]).some(o=>o.pid===p.id&&pofLive(o)))s+=tagChip('PRA','a',")

P.write_text(t, encoding="utf-8"); print("patch_30d OK")
