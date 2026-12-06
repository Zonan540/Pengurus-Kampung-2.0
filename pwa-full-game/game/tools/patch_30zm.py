#!/usr/bin/env python3
"""3.0 audit: skrin perlawanan kawan tak lagi ranap bila host hantar pemain/pukulan null dalam keadaan perlawanan (data tak dipercayai).
Ditemui oleh ujian fuzz multiplayer (null dalam sides[].on). Tiada XSS ditemui; ini hanya kekukuhan."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function mpVSafe(" not in t, "sudah ditampal"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, (t.count(old), old[:70]); t = t.replace(old, new)
sub("on:Array.isArray(d.on)?d.on:[],bench:Array.isArray(d.bench)?d.bench:[]}};",
    "on:Array.isArray(d.on)?d.on.filter(e=>e&&typeof e==='object'):[],bench:Array.isArray(d.bench)?d.bench.filter(e=>e&&typeof e==='object'):[]}};")
sub("(v.ti.chs||[]).map(c=>({s:c.s?1:0", "(v.ti.chs||[]).filter(c=>c&&typeof c==='object').map(c=>({s:c.s?1:0")
# lapisan tengah: keadaan daripada host dibersihkan sebaik tiba di peranti kawan (bentuk sahaja; teks tetap dilepaskan oleh mpE/mpC semasa paparan)
sub("async function mpApi(T,body){", "function mpVSafe(s){if(!s||typeof s!=='object'||Array.isArray(s))return null;const A=(x,f)=>Array.isArray(x)?(f?x.filter(f):x):[];const row=e=>Array.isArray(e),obj=e=>e&&typeof e==='object';\n  s.log=A(s.log,row);s.ev=A(s.ev,row);s.notes=A(s.notes);s.res=A(s.res);s.mom=A(s.mom);s.sides=A(s.sides,obj);s.ready=A(s.ready);s.sc=A(s.sc);s.cards=Array.isArray(s.cards)?s.cards:null;\n  if(s.ti&&!obj(s.ti))s.ti=null;if(s.ti)s.ti.chs=A(s.ti.chs,obj);if(s.st&&!obj(s.st))s.st=null;return s}\nasync function mpApi(T,body){")
sub("if(r.state){since=r.seq;N.view=r.state;N.deadline=Date.now()+(r.state.left||0);queue=queue.filter(x=>!(x.n<=N.view.ack));",
    "if(r.state&&mpVSafe(r.state)){since=r.seq;N.view=r.state;N.deadline=Date.now()+(r.state.left||0);queue=queue.filter(x=>!(x.n<=N.view.ack));")
P.write_text(t, encoding="utf-8")
