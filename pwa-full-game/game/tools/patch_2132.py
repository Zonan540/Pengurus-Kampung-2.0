#!/usr/bin/env python3
"""2.13.2: kad ulasan sekali sahaja (selepas >=1 musim) + butang di Maklum balas. Jalankan selepas patch_2131."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:70]); t = t.replace(old, new)
sub1("const VERSION='Versi 2.13.1';const BUILD='b2B05';", "const VERSION='Versi 2.13.2';const BUILD='b2B06';\n// Pautan borang ulasan. Kosong = kad dan butang ulasan tersembunyi.\nconst ULASAN_URL='https://docs.google.com/forms/d/e/1FAIpQLSfF6z3QZuMVtV9wGgcth_CNJZTyB2mDbslK7pM0w6IQWvy7FA/viewform';")
sub1("return ['Versi 2.13.1','Peranti: '", "return ['Versi 2.13.2','Peranti: '")

sub1("function homeClubPanel(){", """function ulasanOn(){return !!ULASAN_URL&&!(typeof DEMO!=='undefined'&&DEMO)}
function ulasanDone(){try{return localStorage.getItem('pk3-ulasan')==='1'}catch(e){return true}}
function ulasanMark(){try{localStorage.setItem('pk3-ulasan','1')}catch(e){}}
function ulasanCard(){if(!ulasanOn()||ulasanDone()||!(S.honours||[]).some(h=>h.user))return '';
  return `<section class="panel onboard ulasankad"><h3>Seronok main setakat ni?</h3>
   <p style="font-size:.92rem">Anda dah habiskan satu musim. Kongsi satu dua ayat tentang Pengurus Kampung. Ulasan anda mungkin dipaparkan di pengurus-kampung.com, dengan izin anda.</p>
   <div class="row"><button class="btn primary" data-act="ulasanbuka">Tulis ulasan</button><button class="btn" data-act="ulasantutup">Tutup</button></div></section>`}
function homeClubPanel(){""")
sub1("function vHome(){let out=onboardCard()+", "function vHome(){let out=ulasanCard()+onboardCard()+")
sub1("  hidehelp:()=>{", "  ulasanbuka:()=>{ulasanMark();window.open(ULASAN_URL,'_blank','noopener');render()},\n  ulasantutup:()=>{ulasanMark();render()},\n  hidehelp:()=>{")
sub1("""   <div class="grid2"><section class="panel"><h3>Hantar maklum balas</h3>""", """   ${ulasanOn()?`<section class="panel"><h3>Ulasan anda</h3><p class="mute" style="font-size:.88rem">Suka main Pengurus Kampung? Ulasan anda mungkin dipaparkan di pengurus-kampung.com, dengan izin anda. Untuk bug, guna borang maklum balas di bawah.</p><div class="row"><button class="btn primary" data-act="ulasanbuka">Tulis ulasan</button></div></section>`:''}
   <div class="grid2"><section class="panel"><h3>Hantar maklum balas</h3>""")

nav_old = '<a href=\\"#v2131\\">Versi 2.13.1</a>'
sub1(nav_old, '<a href=\\"#v2132\\">Versi 2.13.2</a>\\n  ' + nav_old)
sec_old = '<section id=\\"v2131\\">'
new_sec = (
 '<section id=\\"v2132\\">\\n  <h2>Versi 2.13.2</h2>\\n  <div class=\\"date\\">3 Disember 2026 \\u00b7 Ulasan pemain</div>\\n'
 '  <h3>Baharu</h3>\\n  <ul>\\n'
 '    <li><b>Tulis ulasan:</b> selepas habis sekurang-kurangnya satu musim, satu kad keluar sekali di skrin Utama untuk ajak anda kongsi pendapat. Butang yang sama ada di halaman Maklum balas. Borang dibuka di tab baharu.</li>\\n'
 '  </ul>\\n  <h3>Perkara yang patut tahu</h3>\\n  <ul>\\n'
 '    <li>Tiada perubahan pada enjin perlawanan atau format simpanan. Simpanan 2.13.1 dibuka seperti biasa.</li>\\n'
 '  </ul>\\n</section>\\n')
sub1(sec_old, new_sec + sec_old)
P.write_text(t, encoding="utf-8"); print("patch_2132 OK")
