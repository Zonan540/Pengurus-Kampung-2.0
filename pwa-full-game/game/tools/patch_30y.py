#!/usr/bin/env python3
"""3.0 multipemain: perubahan taktik ditulis dalam ulasan (mentaliti, arahan taktikal; formasi sedia ada); pek pasukan bawa nama pengurus."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub(old, new):
    global t
    assert t.count(old) == 1, f"mesti 1 padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)
sub("if(sd.ment!==c.v){sd.ment=c.v;lg(m,s,'info',`${cnm(m,s)} menukar mentaliti kepada ${MENT[c.v]}.`)}",
    "if(sd.ment!==c.v){sd.ment=c.v;lg(m,s,'info',`${cnm(m,s)} bertukar kepada ${MP_MENT[c.v]}.`)}")
sub("const t=Object.assign({},sd.tac||{form:sd.form});", "const t=Object.assign({},sd.tac||{form:sd.form}),ubah=[];")
sub("if(!['L','M','H'].includes(v[k]))return no('taktik');t[k]=v[k]}",
    "if(!['L','M','H'].includes(v[k]))return no('taktik');if((t[k]||'M')!==v[k])ubah.push(`${TAC_OPT[k][0].toLowerCase()} kepada ${TAC_OPT[k][1][v[k]].toLowerCase()}`);t[k]=v[k]}")
sub("sd.tac=t;assignRoles(m,s);lg(m,s,'info',`${cnm(m,s)} mengubah arahan taktikal.`);return{ok:true}}",
    "sd.tac=t;assignRoles(m,s);ubah.forEach(x=>lg(m,s,'info',`${cnm(m,s)} menukar ${x}.`));return{ok:true}}")
sub("const MP_MOR=70;", "const MP_MOR=70;\nconst MP_MENT={B:'mod bertahan',S:'mod seimbang',G:'mod menyerang'};")
sub("return JSON.parse(JSON.stringify({v:VERSION,cid,name:c.name,", "return JSON.parse(JSON.stringify({v:VERSION,cid,mgr:(mine?S.manager:c.mgr)||'',name:c.name,")
P.write_text(t, encoding="utf-8")
print("siap")
