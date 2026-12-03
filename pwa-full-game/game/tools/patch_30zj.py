#!/usr/bin/env python3
"""3.0 multipemain (selepas ujian telefon 3 Dis): chat dipadatkan supaya mesej terbaru dan kotak taip muat bawah padang."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "mp-bisu" not in t, "sudah dipatch"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, f"mesti {c} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)
# butang senyap pindah ke baris butang pantas
sub("""${q}</button>`).join('')}</div><form class="mp-say" data-mpsay>""", """${q}</button>`).join('')}<button class="btn sm mp-bisu" data-act="mpmute">Senyapkan</button></div><form class="mp-say" data-mpsay>""")
sub("""  const html=`<div class="mp-msgs">${rows||'<p class="mute">Belum ada mesej.</p>'}</div><button class="btn sm" data-act="mpmute">${N.muted?'Buka semula mesej lawan':'Senyapkan lawan'}</button>`;""",
    """  const html=`<div class="mp-msgs">${rows||'<p class="mute">Belum ada mesej.</p>'}</div>`;
  const b=el.parentNode.querySelector('.mp-bisu');if(b){const s=N.muted?'Buka semula':'Senyapkan';if(b.textContent!==s)b.textContent=s;b.setAttribute('aria-pressed',String(!!N.muted))}""")
# semasa perlawanan: sorok ulasan di tab Chat; selepas tamat, padang pun disorok
sub("  mpChatFill();mpTick(true)}\n", """  const chat=MPU.mtab==='chat',cv=document.getElementById('mpm-cv');if(lb)lb.style.display=chat?'none':'';if(cv)cv.style.display=chat&&done?'none':'';
  mpChatFill();mpTick(true)}
""")
sub(".mp-chat{display:flex;flex-direction:column;gap:8px}", ".mp-chat{display:flex;flex-direction:column;gap:6px}.panel.mp-chat{padding:8px}#mpm-body .mp-msgs{height:92px;min-height:0;max-height:none}#mpm-body:has(.mp-chat)~.mpx-f{padding-top:6px}")
sub("gap:6px;max-height:34vh;min-height:64px;overflow-y:auto}", "gap:4px;max-height:34vh;min-height:48px;overflow-y:auto;font-size:.85rem}")
sub("max-width:85%;padding:7px 11px;border-radius:12px;", "max-width:85%;padding:3px 10px;border-radius:10px;")
sub(".mp-quick{display:flex;flex-wrap:wrap;gap:6px}", ".mp-quick{display:flex;flex-wrap:wrap;gap:4px}.mp-quick .btn{padding:4px 8px;font-size:.78rem;min-height:30px}.mp-quick .mp-bisu{margin-left:auto}")
sub(".mp-say{display:flex;gap:8px}.mp-say input{flex:1;min-width:0;font-size:16px;padding:10px;", ".mp-say{display:flex;gap:6px}.mp-say .btn{padding:6px 12px}.mp-say input{flex:1;min-width:0;font-size:16px;padding:7px 10px;")
# tinggi senarai ikut ruang yang tinggal di atas kaki (notis dan penjaring boleh menolak ke bawah); padang dikecilkan sedikit
sub("""  const i=document.getElementById('mpchat-in');if(i&&i.value!==MPU.msg)i.value=MPU.msg;""",
    """  mpChatFit();
  const i=document.getElementById('mpchat-in');if(i&&i.value!==MPU.msg)i.value=MPU.msg;""")
sub("const mpChatLbl=", """function mpChatFit(){const x=document.getElementById('mpx'),f=document.getElementById('mpm-foot'),i=document.getElementById('mpchat-in'),m=document.querySelector('#mpm-body .mp-msgs');if(!x||!f||!i||!m)return;
  const lebih=i.getBoundingClientRect().bottom+x.scrollTop+8-(x.getBoundingClientRect().bottom-f.offsetHeight),h=Math.round(clamp(m.offsetHeight-lebih,48,130));
  if(Math.abs(h-m.offsetHeight)>1){m.style.height=h+'px';m.scrollTop=m.scrollHeight}}
const mpChatLbl=""")
sub("cv.style.display=chat&&done?'none':'';", "cv.style.display=chat&&done?'none':'';if(cv){cv.style.width=chat?'80%':'';cv.style.marginInline=chat?'auto':''}")
P.write_text(t, encoding="utf-8")
print("siap 30zj")
