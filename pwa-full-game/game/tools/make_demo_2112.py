#!/usr/bin/env python3
"""Ubah sumber 2.11.2 (src/index.src.html versi 2.11.2, bukan 2.12) menjadi demo satu musim.
Guna: python3 -I make_demo_2112.py <sumber_2.11.2.html> <index_demo.html>
Setiap ubahan mesti padan tepat N kali, kalau tak skrip berhenti.
Beza daripada demo 2.10: dua pilihan beli (WhatsApp DuitNow RM9 dan itch USD 2) di tiga tempat,
ayat jelas 'beli bila-bila', ping tanpa nama bila panel Demo tamat muncul, nota privasi dikemas kini."""
import sys

src, dst = sys.argv[1], sys.argv[2]
h = open(src, encoding='utf-8').read()


def sub(old, new, n=1):
    global h
    c = h.count(old)
    if c != n:
        sys.exit(f'GAGAL: dijangka {n} padanan, jumpa {c}: {old[:90]!r}')
    h = h.replace(old, new)


# 1. Pemalar dan blok UI demo, diletak betul-betul selepas VERSION
DEMO_BLOCK = r"""const VERSION='Versi 2.11.2';const BUILD='b2B02';
// ===== DEMO: satu musim, semua ciri terbuka =====
const DEMO=true;
const FULL_URL='https://zonan540.itch.io/pengurus-kampung';
const WA_URL='https://wa.me/60197101007?text=nak%20beli%20Pengurus%20Kampung';
function demoBuy(cls){return `<div class="row" style="gap:8px;flex-wrap:wrap"><a class="btn ${cls||''} primary" href="${WA_URL}" target="_blank" rel="noopener" data-buy="wa">Beli RM9 · DuitNow</a><a class="btn ${cls||''}" href="${FULL_URL}" target="_blank" rel="noopener" data-buy="itch">Beli di itch.io · USD 2</a></div>`}
const DEMO_SENT='Boleh beli bila-bila, tak payah tunggu hujung musim. Simpanan demo kau dibawa ke versi penuh.';
function demoCard(){return `<section class="panel" style="border:1px solid #ffc947"><div class="row sp" style="gap:12px;flex-wrap:wrap"><div style="flex:1;min-width:220px"><span class="lbl">Demo percuma</span><p style="margin:.2rem 0 0;font-size:.92rem">Kau main satu musim penuh dengan semua ciri terbuka. ${DEMO_SENT} RM9 melalui DuitNow (WhatsApp), atau USD 2 di itch.io.</p></div>${demoBuy('sm')}</div></section>`}
let DEMO_PINGED=0;
function demoPing(){if(DEMO_PINGED)return;DEMO_PINGED=1;try{if(window.__pkDemoPing)window.__pkDemoPing()}catch(e){}}
function demoEndHTML(){demoPing();return `<div class="box" style="border:2px solid #ffc947;gap:10px"><span class="lbl">Demo tamat</span><h3 style="margin:0">Kau dah habiskan satu musim penuh. Kerjaya kau belum tamat.</h3>
  <p>Versi penuh sambung ke Musim 2 hingga 50 dengan kelab, skuad, wang dan sejarah yang sama. ${DEMO_SENT} Tiga langkah:</p>
  <ol style="margin:0 0 0 1.2rem;display:grid;gap:6px">
   <li><b>Simpan kerjaya kau.</b> Tekan butang muat turun di bawah. Fail <span class="mono">.pksave</span> masuk ke peranti kau. <b>Jangan padam fail ini.</b></li>
   <li><b>Beli versi penuh.</b> DuitNow RM9: tekan butang, WhatsApp dibuka dengan mesej siap, dan kau dapat QR serta cara bayar. Atau USD 2 di itch.io (kad). Kau dapat cara buka game penuh selepas bayar.</li>
   <li><b>Import.</b> Dalam versi penuh: Save / Load, Import simpanan, pilih fail <span class="mono">.pksave</span>. Kemudian tekan Mulakan Musim baharu.</li></ol>
  <div class="row"><button class="btn primary" data-act="exportfile">Muat turun simpanan (.pksave)</button><button class="btn" data-act="copycode">Salin kod simpanan</button></div>
  ${demoBuy('')}
  <span id="expmsg" class="mute" style="font-size:.84rem"></span>
  <p class="mute" style="font-size:.82rem;margin:0">Kalau muat turun tak jalan di pelayar kau, guna Salin kod simpanan dan tampal ke fail teks. Simpanan demo ini juga tersimpan dalam pelayar ini selagi kau tak padam data tapak.</p>
  <p class="mute" style="font-size:.82rem;margin:0">Privasi: bila panel ini muncul, demo hantar satu isyarat tanpa nama ke server kami, sekali sahaja, yang bermaksud "satu pemain sampai hujung demo". Tiada nama, kelab, simpanan atau ID. IP tak disimpan dalam statistik ini.</p></div>`}
function demoIntro(){openModal(`<header><div><span class="lbl">Demo percuma</span><h2>Satu musim, semua ciri</h2></div></header>
  <p>Kau boleh guna semua ciri game: taktik, pindahan, latihan, scouting, lembaga dan semua piala. Demo tamat selepas <b>Musim pertama</b>.</p>
  <p>Game ni auto-save dalam pelayar ini sahaja. Bila musim tamat, kau akan nampak butang muat turun fail <span class="mono">.pksave</span>. Fail itu boleh diimport ke <b>versi penuh</b>, dan kau sambung dari Musim 2 dengan kelab, skuad dan wang yang sama.</p>
  <p class="mute" style="font-size:.88rem">${DEMO_SENT} Save / Load di menu boleh muat turun <span class="mono">.pksave</span> bila-bila masa.</p>
  <p class="mute" style="font-size:.82rem">Satu perkara: bila demo tamat, ia hantar satu isyarat tanpa nama ("satu pemain sampai hujung demo"). Tiada nama, kelab atau simpanan, dan IP tak disimpan.</p>
  <div class="row"><button class="btn primary" data-act="close">Faham, mula main</button></div>${demoBuy('')}`)}
let DEMO_INTRO=0;
function demoIntroMaybe(){if(!DEMO||DEMO_INTRO||UI.screen==='title'||!S||!S.user)return;DEMO_INTRO=1;try{if(localStorage.getItem('pk3-demo-intro'))return;localStorage.setItem('pk3-demo-intro','1')}catch(e){return}setTimeout(demoIntro,350)}"""
sub("const VERSION='Versi 2.11.2';const BUILD='b2B02';", DEMO_BLOCK)

# 2. Tajuk tab
sub('<title>Pengurus Kampung</title>', '<title>Pengurus Kampung - Demo Percuma</title>')

# 3. Skrin tajuk: label demo dan kad demo
sub('<div class="lbl">The Blue Podcast Malaysia · ${VERSION}</div>',
    "<div class=\"lbl\">The Blue Podcast Malaysia · ${VERSION}${DEMO?' · DEMO PERCUMA':''}</div>", 2)
sub('Sambung kerjaya kau atau mulakan yang baharu.</p></div>',
    "Sambung kerjaya kau atau mulakan yang baharu.</p></div>${DEMO?demoCard():''}")

# 4. Label musim: demo tidak ada had 50 musim
n_lbl = h.count('/${MAX_SEASONS}')
assert n_lbl >= 3, n_lbl
h = h.replace('/${MAX_SEASONS}', "${DEMO?' · Demo':'/'+MAX_SEASONS}")

# 4b. Skrin pilih kelab: demo bukan 50 musim
sub('Kerjaya kau berlangsung maksimum ${MAX_SEASONS} musim.',
    "${DEMO?'Demo ini berlangsung satu musim penuh dengan semua ciri terbuka. Versi penuh sambung hingga 50 musim.':`Kerjaya kau berlangsung maksimum ${MAX_SEASONS} musim.`}")

# 4c. Kad demo di skrin pilih kelab
sub("bermula ${fmtDate(S.tl.find(e=>e.c&&e.c[0]==='L').d,'long')}.</p></div>",
    "bermula ${fmtDate(S.tl.find(e=>e.c&&e.c[0]==='L').d,'long')}.</p></div>${DEMO?demoCard():''}")

# 5. Kad demo di Utama
sub("function vHome(){let out=onboardCard()+(S.ended?'':homeClubPanel());",
    "function vHome(){let out=(DEMO?demoCard():'')+onboardCard()+(S.ended?'':homeClubPanel());")

# 6. Hujung musim: ganti butang Musim baharu dengan panel demo tamat
OLD_BTN = ('<button class="btn primary" data-act="newseason">Mulakan Musim ${seasonLabel(S.season+1)}</button>'
           '<span class="mute">Kontrak tamat akan berakhir, pelapis yang tidak dinaikkan dilepaskan, dan 10 pelapis baharu tiba.</span></div></section>`}')
NEW_BTN = ('${DEMO?\'\':`<button class="btn primary" data-act="newseason">Mulakan Musim ${seasonLabel(S.season+1)}</button>'
           '<span class="mute">Kontrak tamat akan berakhir, pelapis yang tidak dinaikkan dilepaskan, dan 10 pelapis baharu tiba.</span>`}</div>'
           '${DEMO?demoEndHTML():\'\'}</section>`}')
sub(OLD_BTN, NEW_BTN)

# 7. Butang header
sub("""<button class="btn primary" data-act="${S.over?'newseason':'go'}">${S.over?'Musim baharu':'Teruskan'}</button>""",
    """<button class="btn primary" data-act="${S.over?(DEMO?'demoend':'newseason'):'go'}">${S.over?(DEMO?'Tamat demo':'Musim baharu'):'Teruskan'}</button>""")

# 8. Tindakan: demoend, dan newseason tak boleh jalan dalam demo
sub("newseason:()=>{if(pkNeedExport()){pkExportModal();return}ACT.newseason2()},",
    "demoend:()=>{UI.view='home';render();window.scrollTo(0,0)},newseason:()=>{if(DEMO){ACT.demoend();return}if(pkNeedExport()){pkExportModal();return}ACT.newseason2()},")
sub('function newSeason(){\n  if(S.ended)return;', 'function newSeason(){\n  if(DEMO||S.ended)return;')

# 9. Save / Load: nota demo
sub('<section class="panel"><h3>Slot save</h3>${SLOTS.map(s=>slotRow(s,true)).join(\'\')}</section>',
    '${DEMO?`<div class="msg ok">Demo: muat turun fail <span class="mono">.pksave</span> bila-bila masa, dan import ke versi penuh untuk sambung kerjaya kau. ${DEMO_SENT} ${demoBuy(\'sm\')}</div>`:\'\'}'
    '<section class="panel"><h3>Slot save</h3>${SLOTS.map(s=>slotRow(s,true)).join(\'\')}</section>')

# 10. Pautan beli di rel menu (semua paparan): dua pautan
n_v = h.count('${VERSION} · Apa baharu</a>')
assert n_v >= 1, n_v
h = h.replace('${VERSION} · Apa baharu</a>',
              "${VERSION}${DEMO?' DEMO':''} · Apa baharu</a>${DEMO?`<a class=\"mono vlink\" href=\"${WA_URL}\" target=\"_blank\" rel=\"noopener\" data-buy=\"wa\">Beli RM9 (DuitNow)</a><a class=\"mono vlink\" href=\"${FULL_URL}\" target=\"_blank\" rel=\"noopener\" data-buy=\"itch\">Beli di itch.io (USD 2)</a>`:''}")

# 11. Popup pertama kali
sub("function render(){if(UI.screen==='title')return renderTitle();",
    "function render(){demoIntroMaybe();if(UI.screen==='title')return renderTitle();")

# 12. Misi panduan
sub("'Habiskan satu musim penuh dan mulakan musim kedua'",
    "(DEMO?'Habiskan satu musim penuh dan muat turun simpanan .pksave':'Habiskan satu musim penuh dan mulakan musim kedua')")

# 13. Nota Versi (teks privasi): demo ada satu pengecualian
sub('Game berjalan sepenuhnya tanpa internet dan tidak menghantar sebarang data. Hanya pautan Maklum balas yang membuka halaman web.',
    'Game berjalan tanpa internet. Satu pengecualian dalam demo ini: bila demo tamat, ia hantar satu isyarat tanpa nama (satu pemain sampai hujung demo), tanpa nama, kelab, simpanan atau ID, dan IP tak disimpan dalam statistik itu. Pautan Maklum balas dan butang beli membuka halaman web.')

open(dst, 'w', encoding='utf-8').write(h)
print('OK', len(h), 'bait; label musim diganti', n_lbl, 'tempat; pautan rel', n_v, 'tempat')
