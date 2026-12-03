#!/usr/bin/env python3
"""3.0 multipemain: chat dalam bilik (taip bebas 120 aksara, butang pantas, penunjuk mesej baharu, senyapkan lawan).
Tidak disimpan dalam simpanan kerjaya. Semua teks lawan ialah data tak dipercayai: wajib mpE()."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function mpSay(" not in t, "sudah dipatch"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, f"mesti {c} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)

# ---- sambungan
sub("  return N}\nconst MP_FATAL=", """  Object.assign(N,{chat:[],chatOut:[],chatN:0,chatSeen:0,unread:0,muted:false});
  return N}
// ---- chat. n = cap masa (naik sentiasa, termasuk selepas sambung semula); server pulangkan chatN sebagai akuan.
const MP_QUICK=['GG','Sekali lagi?','Tunggu jap'];
const mpMsg=x=>Array.from(String(x==null?'':x).replace(/[<>\\u0000-\\u001f\\u007f]/g,'').trim()).slice(0,120).join('');
function mpSay(N,x){x=mpMsg(x);if(!N||N.closed||!x||N.chatOut.length>=5)return false;N.chatN=Math.max(Date.now(),N.chatN+1);
  N.chatOut.push({n:N.chatN,x});N.chat.push({me:true,n:N.chatN,x});if(N.chat.length>40)N.chat.shift();return true}   // tumpang tinjauan biasa, tiada permintaan tambahan
function mpChatSync(N,r){let changed=false;if(r.chatN){const n=N.chatOut.length;N.chatOut=N.chatOut.filter(m=>m.n>r.chatN);changed=n!==N.chatOut.length}
  for(const m of Array.isArray(r.chat)?r.chat:[]){const n=+(m&&m.n),x=mpMsg(m&&m.x);if(!(n>N.chatSeen)||!x)continue;N.chatSeen=n;N.chat.push({me:false,n,x});if(N.chat.length>40)N.chat.shift();if(!N.muted)N.unread++;changed=true}
  return changed}
const MP_FATAL=""")
# host
sub("needPack:!join||(wantFinal&&!final),kick:M?rd:rd-1},", "needPack:!join||(wantFinal&&!final),kick:M?rd:rd-1},N.chatOut.length?{chat:N.chatOut.slice()}:{},")
sub("lastOk=Date.now();const sedia=", "lastOk=Date.now();if(mpChatSync(N,r))N.emit();const sedia=")
# kawan
sub("  N.leave=()=>{mpApi(N.T,{action:'leave',code:N.code,rt});N.stop('closed')};", "  const bye=()=>mpApi(N.T,{action:'leave',code:N.code,rt});\n  N.leave=()=>{bye();N.stop('closed')};")
sub("if(ready===base()+1&&!got&&final)body.pack=final;", "if(ready===base()+1&&!got&&final)body.pack=final;if(N.chatOut.length)body.chat=N.chatOut.slice();")
sub("else{lastOk=Date.now();N.offline=0;if(r.got", "else{lastOk=Date.now();N.offline=0;mpChatSync(N,r);if(r.got")
sub("N.stop('done',Date.now()>=N.deadline-3000?'timeout':'left');return}}", "bye();N.stop('done',Date.now()>=N.deadline-3000?'timeout':'left');return}}")
sub("const v=N.view;\n        N.stop('cancelled',", "const v=N.view;bye();\n        N.stop('cancelled',")

# ---- skrin
sub("function mpFoot(main){", """// rangka tetap supaya kotak taip tak dilukis semula bila mesej masuk; senarai diisi oleh mpChatFill()
function mpChatBox(){return `<section class="panel mp-chat"><div id="mpchat-log" class="mp-log" aria-live="polite"></div><div class="mp-quick">${MP_QUICK.map((q,i)=>`<button class="btn sm" data-act="mpquick" data-arg="${i}">${q}</button>`).join('')}</div><form class="mp-say" data-mpsay><input type="text" id="mpchat-in" maxlength="120" autocomplete="off" enterkeyhint="send" placeholder="Taip mesej" aria-label="Mesej"><button class="btn" type="submit">Hantar</button></form></section>`}
function mpChatFill(){const N=MPU.N,el=document.getElementById('mpchat-log');if(!N||!el)return;N.unread=0;
  const rows=N.chat.filter(m=>m.me||!N.muted).map(m=>`<div class="mp-m ${m.me?'me':''}">${mpE(m.x)}${m.me&&N.chatOut.some(o=>o.n===m.n)?' <small>…</small>':''}</div>`).join('');
  const html=`<div class="mp-msgs">${rows||'<p class="mute">Belum ada mesej.</p>'}</div><button class="btn sm" data-act="mpmute">${N.muted?'Buka semula mesej lawan':'Senyapkan lawan'}</button>`;
  if(el.mpHTML!==html){el.mpHTML=html;el.innerHTML=html;const l=el.firstChild;l.scrollTop=l.scrollHeight}
  const i=document.getElementById('mpchat-in');if(i&&i.value!==MPU.msg)i.value=MPU.msg;
  if(N.closed)el.parentNode.querySelectorAll('input,button').forEach(b=>{b.disabled=true})}
const mpChatLbl=N=>N.unread?`Chat <b class="mp-baru">${N.unread}</b>`:'Chat';
function mpChatSend(x){const N=MPU.N;if(!mpSay(N,x))return false;mpChatFill();return true}
document.addEventListener('input',e=>{if(e.target&&e.target.id==='mpchat-in')MPU.msg=e.target.value});
document.addEventListener('submit',e=>{if(!e.target.matches||!e.target.matches('[data-mpsay]'))return;e.preventDefault();if(mpChatSend(MPU.msg)){MPU.msg='';mpChatFill()}});
function mpFoot(main){""")
# bilik
sub("""<p class="mute">${theirs?'Kedua-dua sudah Sedia.':'Susunan anda sudah dihantar. Perlawanan bermula selepas lawan tekan Sedia atau masanya habis.'}</p></section>${mpModeBox(N,v.mode,true)}${mpNet}`+mpFoot();""",
    """<p class="mute">${theirs?'Kedua-dua sudah Sedia.':'Susunan anda sudah dihantar. Perlawanan bermula selepas lawan tekan Sedia atau masanya habis.'}</p></section>${mpChatBox()}${mpModeBox(N,v.mode,true)}${mpNet}`+mpFoot();""")
sub("const tabs=[['xi','Pasukan'],['tac','Taktik'],['sp','Set piece']];", "const tabs=[['xi','Pasukan'],['tac','Taktik'],['sp','Set piece'],['chat',MPU.tab==='chat'?'Chat':mpChatLbl(N)]];")
sub("(MPU.tab==='tac'?mpSetupTac(d):", "(MPU.tab==='chat'?mpChatBox():MPU.tab==='tac'?mpSetupTac(d):")
# perlawanan
sub("if(done&&!MPU.kad){MPU.mtab='kad';", "if(done&&!MPU.kad){if(MPU.mtab!=='chat')MPU.mtab='kad';")
sub("['stat','Statistik']]:[['ulasan','Ulasan'],['stat','Statistik'],['taktik','Taktik'],['tukar','Pertukaran']];",
    "['stat','Statistik']]:[['ulasan','Ulasan'],['stat','Statistik'],['taktik','Taktik'],['tukar','Pertukaran']];\n  tabs.push(['chat',MPU.mtab==='chat'?'Chat':mpChatLbl(N)]);")
sub("if(!(MPU.hold>Date.now())&&!typing)mpSet('mpm-body',MPU.mtab==='stat'?", "if(MPU.mtab==='chat')mpSet('mpm-body',mpChatBox());else if(!(MPU.hold>Date.now())&&!typing)mpSet('mpm-body',MPU.mtab==='stat'?")
sub("  mpTick(true)}\n", "  mpChatFill();mpTick(true)}\n")
sub("  if(html!==MPU.html){MPU.html=html;const y=el.scrollTop;el.innerHTML=html;el.scrollTop=y;mpTick()}\n",
    "  if(html!==MPU.html){const a=document.activeElement,sel=a&&a.id==='mpchat-in'?[a.selectionStart,a.selectionEnd]:null;\n"
    "    MPU.html=html;const y=el.scrollTop;el.innerHTML=html;el.scrollTop=y;mpTick();mpChatFill();\n"
    "    const i=sel&&document.getElementById('mpchat-in');if(i){i.focus();i.setSelectionRange(sel[0],sel[1])}}\n  mpChatFill();\n")
sub("MPU.N=N;MPU.rd=null;", "MPU.N=N;MPU.rd=null;MPU.msg='';")
sub("code:'',html:'',rd:null,", "code:'',html:'',rd:null,msg:'',")
sub("mpagain:()=>{", "mpquick:a=>{mpChatSend(MP_QUICK[+a])},mpmute:()=>{const N=MPU.N;if(N){N.muted=!N.muted;N.unread=0;mpChatFill()}},mpagain:()=>{")
sub(".mp-siri{", ".mp-chat{display:flex;flex-direction:column;gap:8px}.mp-log{display:flex;flex-direction:column;gap:8px;align-items:flex-start}.mp-msgs{align-self:stretch;display:flex;flex-direction:column;gap:6px;max-height:34vh;min-height:64px;overflow-y:auto}.mp-m{align-self:flex-start;max-width:85%;padding:7px 11px;border-radius:12px;background:var(--board);border:1px solid var(--line);overflow-wrap:anywhere}.mp-m.me{align-self:flex-end;border-color:var(--hm)}.mp-quick{display:flex;flex-wrap:wrap;gap:6px}.mp-say{display:flex;gap:8px}.mp-say input{flex:1;min-width:0;font-size:16px;padding:10px;background:var(--board);color:inherit;border:1px solid var(--line);border-radius:8px}.mp-baru{display:inline-block;min-width:18px;padding:0 5px;border-radius:9px;background:var(--loss);color:#2a0905;font-size:.72rem}\n.mp-siri{")
P.write_text(t, encoding="utf-8")
print("siap 30zi")
