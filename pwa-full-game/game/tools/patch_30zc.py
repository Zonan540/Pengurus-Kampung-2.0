#!/usr/bin/env python3
"""3.0 multipemain: boleh keluar ke WhatsApp sebelum sepak mula tanpa bilik mati; butang kongsi kod;
kad kelab ikut formasi yang dipilih dalam bilik."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "awayMs" not in t, "sudah dipatch"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, f"mesti {c} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)

# sebelum sepak mula, pihak yang senyap diberi 10 minit (had bilik); dalam perlawanan kekal 60 saat
sub("graceMs:10000,lostMs:60000,url:", "graceMs:10000,lostMs:60000,awayMs:600000,url:")
sub("""    const gone=r.peerLeft||(r.peerAge!==null&&r.peerAge>N.T.lostMs);N.peerGone=gone;
    if(gone&&""", """    const gone=r.peerLeft||(r.peerAge!==null&&r.peerAge>(N.status==='wait'||N.status==='lobby'?N.T.awayMs:N.T.lostMs));N.peerGone=gone;
    if(gone&&""")
# telefon menggantung app di belakang: bila hidup semula di bilik, jangan anggap talian putus
sub("""  let busy=false;
  const tick=async()=>{if(N.closed)return;try{const now=Date.now();
""", """  let busy=false,beat=Date.now();
  const tick=async()=>{if(N.closed)return;try{const now=Date.now();
      if(now-beat>Math.min(4000,N.T.lostMs/2)&&(N.status==='wait'||N.status==='lobby'))lastOk=now;beat=now;
""")
sub("""      if(r.peerLeft||(r.peerAge!==null&&r.peerAge>N.T.lostMs)){const v=N.view;""",
    """      if(r.peerLeft||(r.peerAge!==null&&r.peerAge>(!N.view||N.view.status==='lobby'?N.T.awayMs:N.T.lostMs))){const v=N.view;""")

# kad ikut formasi sebenar perlawanan
sub("M.info=[mine,g];cards=[mine.card||null,g.card||null];", "M.info=[mine,g];cards=[mine,g].map((k,s)=>k.card?Object.assign({},k.card,{form:M.m.sides[s].form}):null);")

# kongsi kod
sub("mpcopy:()=>mpCopy(),", "mpcopy:()=>mpCopy(),mpshare:()=>mpShare(),")
sub("// ---- kira detik dan gelongsor", """async function mpShare(){const c=MPU.N&&MPU.N.code;if(!c)return;const text=`Jom lawan aku dalam Pengurus Kampung. Buka Main dengan kawan, masukkan kod bilik: ${c} (kod tamat dalam 10 minit).`;
  if(navigator.share){try{await navigator.share({text});return}catch(e){if(e&&e.name==='AbortError')return}}
  window.open('https://wa.me/?text='+encodeURIComponent(text),'_blank','noopener')}
// ---- kira detik dan gelongsor""")
sub('<button class="btn sm" data-act="mpcopy">Salin kod</button><p class="mute" style="text-align:center">Beri kod ini kepada kawan. Tamat dalam <b data-mpclock></b>.</p>',
    '<button class="btn primary" data-act="mpshare">Kongsi kod</button><button class="btn sm" data-act="mpcopy">Salin kod</button><p class="mute" style="text-align:center">Tamat dalam <b data-mpclock></b>. Anda boleh keluar ke WhatsApp untuk hantar kod, kemudian buka semula game ini. Jangan tutup game.</p>')
sub("""  if(s==='wait')return N.side===0?mpWaitJoin(N):mpHead('Bilik','Menyambung…')+mpFoot();
  if(!N.view)return mpHead('Bilik','Menyambung…')+mpFoot();""", """  const wait=()=>mpHead('Bilik','Menunggu host…')+'<section class="panel"><p>Anda sudah masuk. Bilik dibuka sebaik sahaja host kembali ke game.</p></section>'+mpNet+mpFoot();
  if(s==='wait')return N.side===0?mpWaitJoin(N):wait();
  if(!N.view)return wait();""")
P.write_text(t, encoding="utf-8")
print("ok")
