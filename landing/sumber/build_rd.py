import re, os
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,'index.src.html'),encoding='utf-8').read()
YT_PC='jAY4elbhXQ4'   # ID video YouTube versi PC (16:9)
YT_PH='_oVetQ7jfow'   # ID video YouTube versi telefon (9:16)
SOC=[('YouTube','TBPMalaysia','https://www.youtube.com/@TBPMalaysia'),('TikTok','@zonan540','https://www.tiktok.com/@zonan540'),('Threads','@akmallradzi','https://www.threads.com/@akmallradzi')]
def SOCIAL(): return '<ul class="soc">'+''.join(f'<li><a href="{u}" target="_blank" rel="noopener"><b>{n}</b><span>{h}</span></a></li>' for n,h,u in SOC)+'</ul>'
def sec(h):
    i=src.index(h); a=src.rfind('<section',0,i); b=src.index('</section>',i)+10
    inner=src[a:b]; return re.sub(r'^<section[^>]*>','',inner)[:-10]
def T(ms,en,tag='span'): return f'<{tag} lang="ms">{ms}</{tag}><{tag} lang="en">{en}</{tag}>'
def PX(a,b): return f'<span class="xl">{a}</span><span class="xr">{b}</span>'
WA='https://wa.me/60197101007'
DEMO='https://zonan540.itch.io/demo-pengurus-kampung'
BUY=lambda cls='': f'<button class="btn buy {cls}" data-buy>{PX(T("Beli Sekarang · RM9","Buy Now · RM9"),T("Beli Sekarang · RM15","Buy Now · RM15"))}</button>'
intro=sec('Tentang game ini'); about=sec('Tentang saya'); who=sec('Siapa yang sesuai'); faq=sec('Soalan yang kerap'); itch=sec('Sudah beli melalui itch.io'); news=sec('Berita dan changelog')
# bahagian skrin sedia ada
shots=sec('>Skrin<') if '>Skrin<' in src else ''
feat=[
('01-pilih-kelab','Pilih kelab','Pick a club','120 kelab daerah rekaan','120 fictional district clubs','Semua pemain, pengurus dan kelab dalam game ini ialah rekaan.','All players, managers and clubs in the game are fictional.'),
('03-taktik','Taktik','Tactics','Taktik yang pelbagai','Varied tactics','13 formasi, 24 peranan pemain dan tahap keserasian antara pemain.','13 formations, 24 player roles and player chemistry.'),
('04-pasaran','Pasaran','Transfer market','Pasaran pemain dan peraturan Bosman','Transfer Market and the Bosman Ruling','Mulai 1 Januari, anda boleh berunding terus dengan pemain yang kontraknya berbaki 6 bulan. Kelab AI juga boleh mendapatkan pemain anda.','From 1 January, you can negotiate directly with players who have 6 months left on their contracts. AI-controlled clubs can also sign your players.'),
('02-hari-perlawanan','Hari perlawanan','Match day','Setiap kelab AI ada gaya tersendiri','Every AI club has its own style','Tekan Tinggi, Serangan Balas, Kuasai Bola dan banyak lagi. Setiap lawan bermain dengan cara berbeza.','High Press, Counter-Attack, Possession and more. Each opponent plays differently.'),
('05-hujung-musim','Hujung musim','End of season','Banyak untuk diterokai','Plenty to explore','Urus lembaga pengarah dan kewangan. Hadapi konflik bilik persalinan, rangkaian acara hujung musim dan anugerah. Bina kerjaya sehingga 50 musim.','Manage the board and finances. Deal with dressing-room conflicts, the season-end sequence and awards. Build a career of up to 50 seasons.'),
('06-kad-kongsi','Kad kongsi','Share cards','Kongsi kelab dan musim anda','Share your club and season','Jana kad kelab, kad pengurus dan kad musim sebagai gambar untuk dikongsi.','Generate club, manager and season cards as images to share.'),
]
rows=''.join(f'<article class="fc frm"><figure><img src="img/{f}.webp" loading="lazy" width="412" height="820" alt="{em}"></figure><div class="fb"><p class="kick">0{i+1}</p><h3>{T(tm,te)}</h3>{T(dm,de,"p")}</div></article>' for i,(f,sm,em,tm,te,dm,de) in enumerate(feat))
allshots=''.join(f'<figure><img src="img/{f}.webp" loading="lazy" width="412" height="820" alt="{e}"><figcaption>{T(m,e)}</figcaption></figure>' for f,m,e in [('01-pilih-kelab','Pilih kelab','Pick a club'),('02-hari-perlawanan','Hari perlawanan','Match day'),('03-taktik','Taktik','Tactics'),('04-pasaran','Pasaran','Transfer market'),('05-hujung-musim','Hujung musim','End of season'),('06-kad-kongsi','Kad kongsi','Share card'),('07-main-kawan','Main dengan kawan','Play with a friend')])
ic={'cart':'<path d="M3 4h2l2.2 11h10.6L20 7H6.2M9 20a1 1 0 100-2 1 1 0 000 2zm8 0a1 1 0 100-2 1 1 0 000 2z"/>','card':'<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18"/>','mail':'<path d="M3 6h18v12H3zM3 7l9 7 9-7"/>','key':'<circle cx="8" cy="12" r="3.5"/><path d="M11.5 12H21M17 12v3M20 12v2"/>'}
def st(i,n,ms,en,dms,den): return f'<li class="frm"><span class="ic"><svg viewBox="0 0 24 24">{ic[i]}</svg></span><b>{n}. {T(ms,en)}</b>{T(dms,den,"p")}</li>'
steps=''.join([st('cart',1,'Beli','Buy','Tekan Beli Sekarang di laman ini.','Tap Buy Now on this page.'),
 st('card',2,'Bayar','Pay','Bayar melalui Stripe: kad, Google Pay, GrabPay atau Link.','Pay through Stripe: card, Google Pay, GrabPay or Link.'),
 st('mail',3,'Terima key','Get your key','Resit Stripe dan e-mel berisi key, pautan game dan README tiba secara automatik.','A Stripe receipt and an email with your key, game link and README arrive automatically.'),
 st('key',4,'Aktifkan dan main','Activate and play','Buka pautan, masukkan key dan mula bermain.','Open the link, enter your key and start playing.')])
stats=[('120','kelab daerah rekaan','fictional district clubs'),('6','divisyen','divisions'),('13','formasi','formations'),('24','peranan pemain','player roles'),('50','musim kerjaya (maksimum)','career seasons (max)')]
SI=["<path d='M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z'/>", "<path d='M4 18h16M6 14h12M8 10h8M10 6h4'/>", "<rect x='4' y='4' width='16' height='16' rx='2'/><path d='M12 4v16M4 12h16'/>", "<circle cx='12' cy='8' r='3.2'/><path d='M5 20c0-4 3-6 7-6s7 2 7 6'/>", "<rect x='4' y='5' width='16' height='15' rx='2'/><path d='M4 10h16M9 3v4M15 3v4'/>"]
statshtml='<div class="sf frm">'+''.join(f'<div><svg class="si" viewBox="0 0 24 24" aria-hidden="true">{SI[k]}</svg><b>{n}</b>{T(m,e)}</div>' for k,(n,m,e) in enumerate(stats))+'</div>'
pitch="url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 800 500'%3E%3Cg fill='none' stroke='%23ffc947' stroke-width='2' opacity='.5'%3E%3Ccircle cx='400' cy='250' r='90'/%3E%3Cpath d='M400 0v500M0 130h110v240H0M800 130H690v240h800'/%3E%3C/g%3E%3C/svg%3E\")"
# Testimoni pembeli. Ayat asal; ejaan sahaja dibetulkan (keputusan Zonan 3 Dis). Tiada purata bintang, tiada ayat rekaan, tak diterjemah.
TESTI=[
('Fikri','Sebagai seorang yang tak pernah main football manager dekat mana-mana platform sebelum ni, saya enjoy main game ni, versi Malaysia pulak tu. Sesuai untuk orang lain main sama ada newbie macam saya atau orang yang dah berpengalaman dengan game macam ni.'),
('MRO','Saya enjoy gila main game ni. Jangan ingat mudah tau, tak pandai manage mahu kena pecat dalam 1st season'),
('Syazwan','Seronok main Pengurus Kampung—konsep dia fresh dan senang nak faham, tambah pula bila dapat bawa kelab naik sampai ke tahap liga tertinggi dan piala Asia. Moga ke depan boleh tambah lagi variasi event atau interaksi pemain/kelab supaya makin lama makin padu!'),
('Amran','Best semua ada.. Terbaik.. Info tentang game terbaik. Setiap data game.. Pemain terbaik.'),
]
testi=''.join(f'<figure class="tq frm"><blockquote><p>“{q}”</p></blockquote><figcaption>{n}</figcaption></figure>' for n,q in TESTI)

newcards=''.join(f'<article class="frm"><h3>{T(a,b)}</h3>{T(c,d,"p")}</article>' for a,b,c,d in [
('Liga Super','Super League','Dunia 120 kelab dengan enam divisyen. Liga Super terkunci pada permulaan: naik taraf ke sana, atau tunggu tawaran kontrak.','A 120-club world with six divisions. The Super League is locked at the start: earn promotion, or wait for a contract offer.'),
('Main dengan kawan','Play with a friend','Perlawanan persahabatan secara langsung dengan kod bilik enam aksara.','Live friendly matches with a six-character room code.'),
('Tiga cabaran','Three challenges','Jalan ke Asia, Great Escape dan Anak Tempatan.','Jalan ke Asia (reach Asia), Great Escape and Anak Tempatan (local players only).'),
('Simpanan Server','Server Save','Salinan kerjaya di server, mati sehingga anda aktifkan. Satu slot bagi setiap key.','A copy of your career on the server, off until you turn it on. One slot per key.'),
])
html=f'''<!doctype html>
<html lang="ms"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<script>try{{if(Date.now()>=Date.parse('2027-01-01T00:00:00+08:00'))document.documentElement.className+=' reg'}}catch(e){{}}</script>
<title>Pengurus Kampung | Game pengurusan kelab bola sepak Malaysia</title><meta name="description" content="Game pengurusan kelab bola sepak Malaysia dalam BM. 120 kelab, enam divisyen, kerjaya boleh dimainkan offline.">
<meta property="og:title" content="Pengurus Kampung | Game urus kelab bola Malaysia"><meta property="og:description" content="Game pengurusan kelab bola sepak Malaysia dalam BM. 120 kelab, enam divisyen, kerjaya boleh dimainkan offline.">
<meta property="og:type" content="website"><meta property="og:url" content="https://pengurus-kampung.com/">
<meta name="theme-color" content="#06102a"><link rel="canonical" href="https://pengurus-kampung.com/">
<link rel="icon" href="img/pk-emblem-sm.webp">
<link rel="stylesheet" href="home.css"></head><body>
<header class="top"><div class="wrap"><a class="logo" href="#atas"><img src="img/pk-emblem-sm.webp" width="40" height="38" alt=""><span>PENGURUS <b>KAMPUNG</b></span></a>
<nav class="nav"><a href="#game">{T("Game","Game")}</a><a href="#cara-main">{T("Cara main","How to play")}</a><a href="#beli">{T("Cara beli","How to buy")}</a><a href="#faq">{T("Soalan","FAQ")}</a></nav>
<div class="hr"><div class="lang"><button data-l="ms">BM</button><button data-l="en">EN</button></div><a class="btn buy sm fr-btn" href="#beli">{PX("RM9","RM15")}</a></div></div></header>

<section class="hero" id="atas"><div class="wrap hg">
<div class="ht">
<div class="kr"><p class="kick">{T("GAME PENGURUSAN KELAB BOLA SEPAK","FOOTBALL MANAGEMENT GAME")}</p><a class="mkb" href="https://makakami.com.my/app/pengurus-kampung-2" target="_blank" rel="noopener"><img src="https://makakami.com.my/badge/pengurus-kampung-2.svg?theme=dark" alt="Listed on MakaKami" width="150" height="40"></a></div>
<h1>PENGURUS <b>KAMPUNG</b></h1>
<p class="slogan">Bina Pasukan. Cipta Legenda.</p>
<p class="hook">{T("Mampukah anda bawa kelab kecil sampai ke Liga Super?","Can you take a small club all the way to the Super League?")}</p>
<p class="tag">{T("120 kelab dalam enam divisyen. Mula dari Liga Amatur, naik ke Liga Super dan pentas Asia. Main dalam Bahasa Melayu Malaysia, termasuk secara offline.","120 clubs across six divisions. Start in the Amateur League, climb to the Super League and the Asian stage. Play in Malaysian Malay, including offline.")}</p>
<div class="price"><s class="was xl">RM15</s><b>{PX("RM9","RM15")}</b><span>{T("Bayar sekali sahaja. Tiada yuran langganan.","Pay once. No subscription fee.")}</span></div>
<p class="promo xl">{T("Harga pelancaran. Tamat 31 Dis 2026.","Launch price. Ends 31 Dec 2026.")}</p>
<div class="btns">{BUY()}<a class="btn" href="{DEMO}">{T("Cuba Demo Percuma","Try the Free Demo")}</a></div>
<p class="mono demo-nota">{T("Demo ialah versi lama dan belum ada ciri 3.0.","The demo is an older version without the 3.0 features.")}</p>
<div class="err"></div>
<p class="mono">{T(f'Kad (Visa atau Mastercard), Google Pay, GrabPay atau Link. Tiada kad? <a href="{WA}">WhatsApp saya</a> untuk membuat bayaran melalui DuitNow. Key dihantar melalui e-mel.',f'Card (Visa or Mastercard), Google Pay, GrabPay or Link. No card? <a href="{WA}">WhatsApp me</a> and pay by DuitNow. Your key will be emailed to you.')}</p>
<p class="mono"><span lang="en">The game is in Malay only.</span></p>
</div>
<div class="hv"><img class="mc" src="img/pengurus.webp" width="760" height="695" alt="Pengurus kelab kampung dengan wisel dan jaket latihan"><img class="s1" src="img/02-hari-perlawanan.webp" width="412" height="820" alt="Match day screen"><img class="s2" src="img/03-taktik.webp" width="412" height="820" alt="Tactics screen"></div>
</div></section>

<section class="sec new3" id="baharu"><div class="wrap"><h2>{T("Apa baru dalam 3.0","What’s new in 3.0")}</h2>
<div class="ngrid">{newcards}</div>
<p class="mono c">{T("Percuma untuk pembeli sedia ada, guna key yang sama. Dunia 120 kelab hanya untuk kerjaya baharu.","Free for existing buyers with the same key. The 120-club world is for new careers only.")}</p></div></section>

<a class="hq" href="#testimoni"><span class="wrap"><q>{TESTI[1][1]}</q><b>{TESTI[1][0]}</b></span></a>

<section class="stats"><div class="wrap">{statshtml}</div><img class="notch" src="img/pk-emblem-sm.webp" width="44" height="42" alt=""></section>

<section class="sec vids" id="cara-main"><div class="wrap"><h2>{T("Tonton cara main (kurang 3 setengah minit)","Watch how to play (under 3.5 minutes)")}</h2>
<p class="vlead">{T("Tujuh langkah, dari memilih kelab sampai bermain bersama rakan. Pilih skrin yang anda guna.","Seven steps, from picking a club to playing with a friend. Choose the screen you use.")}</p>
<div class="vg">
<figure class="vc vph"><div class="vf" data-yt="{YT_PH}" data-kind="telefon" role="button" tabindex="0" aria-label="Main video cara main di telefon"><img src="img/cara-main-phone.webp" width="540" height="720" loading="lazy" alt="Cara main di telefon"><span class="xl" aria-hidden="true"></span></div><figcaption><b>{T("Di telefon","On phone")}</b><span>3:11</span></figcaption></figure>
<figure class="vc vpc"><div class="vf" data-yt="{YT_PC}" data-kind="pc" role="button" tabindex="0" aria-label="Main video cara main di komputer"><img src="img/cara-main-pc.webp" width="960" height="540" loading="lazy" alt="Cara main di komputer"><span class="xl" aria-hidden="true"></span></div><figcaption><b>{T("Di komputer","On computer")}</b><span>3:11</span></figcaption></figure>
</div>
<p class="mono vnote">{T("Video dirakam pada Versi 3.0. Main dengan kawan memerlukan key Full Game.","The videos were recorded on Version 3.0. Play with a friend needs a Full Game key.")}</p>
<p class="mono vnote">{T("Video dimainkan oleh YouTube hanya selepas anda menekan butang main.","The video is served by YouTube only after you press play.")}</p>
</div></section>

<section class="sec intro" id="game">{intro}</section>

<section class="sec ladder"><div class="wrap lg"><div class="lt"><h2>{T("Naik dari bawah","Climb from the bottom")}</h2>{T("Enam divisyen, 20 kelab setiap satu. Tiga teratas naik dan tiga terbawah turun. Antara Liga Kebangsaan dan Liga Super, hanya dua yang bertukar tempat.","Six divisions of 20 clubs. Three go up and three go down. Between the National League and the Super League, only two swap places.","p")}{T("Semua kelab dan pemain adalah rekaan. Sebahagian kelab diinspirasikan daripada daerah sebenar, kelab liga sebenar dan kelab yang telah dibubarkan.","All clubs and players are fictional. Some clubs are inspired by real districts, real league clubs and clubs that have been disbanded.","p")}</div>
<ol class="lad l7"><li><b>{T("Pentas Asia","Asian stage")}</b></li><li><b>{T("Liga Super","Super League")}</b></li><li><b>{T("Liga Kebangsaan","National League")}</b></li><li><b>{T("Liga Negeri","State League")}</b></li><li><b>{T("Liga Daerah","District League")}</b></li><li><b>{T("Liga Kampung","Village League")}</b></li><li><b>{T("Liga Amatur","Amateur League")}</b><i>{T("paling bawah","the bottom")}</i></li></ol></div></section>

<section class="sec mp" id="kawan"><div class="wrap"><h2>{T("Main dengan kawan","Play with a friend")}</h2>
<div class="mpg"><figure><img src="img/07-main-kawan.webp" loading="lazy" width="412" height="820" alt="Main dengan kawan"></figure><div>{T("Host buka bilik dan kongsi kod. Kedua-dua pemain susun pasukan, kemudian menonton perlawanan yang sama serentak.","The host opens a room and shares the code. Both players set up their teams, then watch the same match together.","p")}<ul class="t" lang="ms"><li>Tukar taktik dan pemain semasa perlawanan</li><li>Pilihan Seimbang supaya kelab lemah ada peluang, atau Asal</li><li>Main lagi dalam bilik yang sama, dengan kiraan siri</li><li>Chat dan kad keputusan untuk dikongsi</li></ul><ul class="t" lang="en"><li>Change tactics and players during the match</li><li>Balanced option so a weaker club has a chance, or Original strength</li><li>Rematch in the same room, with a series score</li><li>Chat and a result card to share</li></ul><h4>{T("Sebelum anda beli","Before you buy")}</h4><ul class="t" lang="ms"><li>Perlu internet yang baik, dengan game terbuka dan skrin menyala</li><li>Kedua-dua pemain perlu key sendiri</li><li>Perlawanan persahabatan sahaja. Tiada ranking, tiada ganjaran, dan kerjaya anda tidak berubah</li><li>Anda perlu ajak kawan sendiri. Game tidak mencari lawan untuk anda</li></ul><ul class="t" lang="en"><li>Needs a good internet connection, with the game open and the screen on</li><li>Each player needs their own key</li><li>Friendly matches only. No ranking, no rewards, and your career is not affected</li><li>You invite your own friend. The game does not find an opponent for you</li></ul></div></div></div></section>

<section class="sec feats"><div class="wrap"><div class="fgrid">{rows}</div></div></section>

<section class="sec shots"><div class="wrap"><h2>{T("Skrin dari game sebenar","Screens from the real game")}</h2><div class="rail">{allshots}</div></div></section>

<section class="sec testi" id="testimoni"><div class="wrap"><h2>{T("Kata pemain","What players say")}</h2><div class="tgrid">{testi}</div><p class="mono c"><span lang="en">Reviews are shown in the original Malay.</span></p></div></section>

<section class="sec" id="beli"><div class="wrap"><h2>{T("Cara mendapatkan game","How to get the game")}</h2>
<ol class="flow">{steps}</ol>
<p class="pbeli xl">{T('<s>RM15</s> <b>RM9</b>: harga pelancaran, tamat 31 Dis 2026. Bayar sekali sahaja. Harga biasa RM15 bermula 1 Jan 2027.','<s>RM15</s> <b>RM9</b>: launch price, ends 31 Dec 2026. Pay once. The regular price of RM15 starts on 1 Jan 2027.')}</p>
<p class="pbeli xr">{T('Harga RM15. Bayar sekali sahaja.','Price RM15. Pay once.')}</p>
<div class="wa">{T(f'Tiada kad? <a href="{WA}">WhatsApp saya</a> untuk membuat bayaran melalui DuitNow. Key dihantar secara manual.',f'No card? <a href="{WA}">WhatsApp me</a>, you can pay by DuitNow and I will send your key manually.',"p")}
<span class="xl">{T('Harga RM9 terpakai jika anda hubungi saya sebelum 1 Jan 2027.','The RM9 price applies if you contact me before 1 Jan 2027.','p')}</span></div>
<div class="btns c">{BUY()}</div><div class="err"></div>
<p class="mono c">{T("Ada masalah? Balas e-mel tersebut atau hubungi saya melalui WhatsApp.","Having a problem? Reply to the email or contact me via WhatsApp.")}</p></div></section>

<section class="sec who">{who}</section>
<section class="sec" id="faq">{faq}</section>
<section class="sec">{about}<div class="wrap follow"><h3>{T("Ikuti saya","Follow me")}</h3>{SOCIAL()}</div></section>
<section class="sec">{itch}</section>
<section class="sec news" id="berita">{news}</section>

<section class="band"><div class="wrap"><h2>{T("Sedia bawa kelab kampung anda ke puncak?","Ready to take your village club to the top?")}</h2><p class="bp">{PX("RM9","RM15")} · {T("bayar sekali, key terus ke e-mel anda","pay once, key straight to your email")}</p><div class="btns c">{BUY("dark")}</div><div class="err"></div></div></section>

<footer><div class="wrap"><div class="fl"><img src="img/pk-emblem-sm.webp" width="40" height="38" alt="Pengurus Kampung"><img src="img/tbpm.webp" width="105" height="110" alt="The Blue Podcast Malaysia"><a class="mkb" href="https://makakami.com.my/app/pengurus-kampung-2" target="_blank" rel="noopener"><img src="https://makakami.com.my/badge/pengurus-kampung-2.svg?theme=dark" alt="Listed on MakaKami" width="150" height="40"></a></div>
{SOCIAL()}
<p>{T("Dibangunkan seorang diri oleh Zonan dari The Blue Podcast Malaysia.","Built by Zonan of The Blue Podcast Malaysia.")}</p>
<p><a href="/privasi/">{T("Privasi","Privacy")}</a><a href="/bayaran-balik/">{T("Bayaran Balik","Refunds")}</a><a href="/hubungi/">{T("Hubungi","Contact")}</a></p>
<p class="mono">pk@pengurus-kampung.com</p></div></footer>
<script src="app.js"></script></body></html>'''
open('index.html','w',encoding='utf-8').write(html)
open('pitch.txt','w').write(pitch)
print(len(html))
