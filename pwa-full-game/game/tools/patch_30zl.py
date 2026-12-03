#!/usr/bin/env python3
"""3.0 regresi: pilihan skrin (UI) daripada kerjaya lama tak lagi dibawa ke kerjaya lain.
Bug 1: tawaran persahabatan yang dipilih (UI.frSel) kekal selepas muat/mula kerjaya lain -> "Dipilih 5/3" dan Sahkan jadual ranap separuh jalan.
Bug 2: tab liga Anugerah (UI.awLg=6) kekal selepas muat save dunia lama -> skrin Anugerah ranap."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function uiReset(" not in t, "sudah ditampal"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, (t.count(old), old[:70]); t = t.replace(old, new)

# dipanggil setiap kali kerjaya ditukar (muat slot/fail/server) atau dunia baharu dijana
sub("function loadState(s){const prev=S;try{S=s;ensureState()}catch(e){S=prev;throw e}LIVE=null;",
    "function uiReset(){['frSel','awLg','awRound','statLg','lgView','lgRound','faRound','abkS','hubS','sacked','press','trRes','loanT','sqf','cardCid','cardName','celCur','dlOk','ovAsk','seqI','crestDraft','clubView','inboxSel'].forEach(k=>UI[k]=null);UI.statComp='ALL';UI.tf.tier=''}\n"
    "function loadState(s){const prev=S;try{S=s;ensureState()}catch(e){S=prev;throw e}uiReset();LIVE=null;")
sub("function newWorld(){return(", "function newWorld(){uiReset();return(")
# lapisan kedua: pilihan persahabatan yang tak lagi wujud dibuang
sub("function mFriendly(){const F=S.fr;if(!F||F.done){closeModal();return}if(!UI.frSel)UI.frSel=[];",
    "function mFriendly(){const F=S.fr;if(!F||F.done){closeModal();return}UI.frSel=(UI.frSel||[]).filter(i=>F.opts[i]);")
sub("const ids=(UI.frSel||[]).slice().sort((a,b)=>a-b);if(!F||F.done||ids.length<F.min)return;",
    "if(!F||F.done)return;const ids=(UI.frSel||[]).filter(i=>F.opts[i]).sort((a,b)=>a-b);if(ids.length<F.min)return;")
sub("F.opts=F.opts.filter(o=>o.t>=S.t&&S.tl[o.t]&&S.tl[o.t].k==='P');",
    "const n0=F.opts.length;F.opts=F.opts.filter(o=>o.t>=S.t&&S.tl[o.t]&&S.tl[o.t].k==='P');if(F.opts.length!==n0)UI.frSel=[];")
sub("function vAwards(){const l=UI.awLg||myTier();", "function vAwards(){const l=S.aw.totw[UI.awLg]?UI.awLg:myTier();")
P.write_text(t, encoding="utf-8")
print("ditampal")
