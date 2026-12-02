#!/usr/bin/env python3
"""Bina PRATONTON dalaman 3.0 (satu fail HTML, tiada pintu kunci/GA/statistik/service worker).
Storan dipisah (awalan PRE.), label 'Versi 3.0 Pratonton (dalaman)', kad 'dalam pembangunan', dan papan alat ujian (lompat musim, tawaran Liga Super).
Jalankan: python3 tools/build_preview.py  ->  dist/pratonton/pengurus-kampung-3.0-pratonton.html"""
import re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
html = (R / "src/index.src.html").read_text(encoding="utf-8")
def sub1(s, old, new):
    assert s.count(old) == 1, f"mesti 1 padanan: {old[:70]!r} ({s.count(old)})"
    return s.replace(old, new)

html = sub1(html, "const VERSION='Versi 2.13.1';const BUILD='b2B05';", "const VERSION='Versi 3.0 Pratonton (dalaman)';const BUILD='pv1';")

# kad 'dalam pembangunan' di skrin mula dan skrin kerjaya baharu
html = sub1(html, "function renderTitle(){",
  "function pvNote(){return `<div class=\"banner\"><b>3.0 Pratonton (dalaman).</b> Dunia 120 kelab dan enam liga sudah boleh dicuba. <b>Dalam pembangunan:</b> Simpanan Awan dan Multipemain. Butang PRATONTON di kanan bawah hanya untuk ujian dan tiada dalam versi jualan.</div>`}\nfunction renderTitle(){")
html = sub1(html, "Sambung kerjaya kau atau mulakan yang baharu.</p></div>", "Sambung kerjaya kau atau mulakan yang baharu.</p></div>${pvNote()}")
html = sub1(html, "fmtDate(S.tl.find(e=>e.c&&e.c[0]==='L').d,'long')}.</p></div>", "fmtDate(S.tl.find(e=>e.c&&e.c[0]==='L').d,'long')}.</p></div>${pvNote()}")

# storan berasingan: semua kunci diberi awalan PRE. supaya kerjaya lain (versi jualan) tak tersentuh
ISO = r"""<script>(function(){try{var P='PRE.',S=Storage.prototype,g=S.getItem,s=S.setItem,r=S.removeItem,k=S.key;
function mine(st){var o=[];for(var i=0;i<st.length;i++){var n=k.call(st,i);if(n&&n.indexOf(P)===0)o.push(n.slice(P.length))}return o}
S.getItem=function(n){return g.call(this,P+n)};S.setItem=function(n,v){return s.call(this,P+n,v)};S.removeItem=function(n){return r.call(this,P+n)};
S.key=function(i){var m=mine(this);return i<m.length?m[i]:null};
var d=Object.getOwnPropertyDescriptor(S,'length');if(d&&d.get){var gl=d.get;Object.defineProperty(S,'length',{get:function(){var c=0;for(var i=0;i<gl.call(this);i++){var n=k.call(this,i);if(n&&n.indexOf(P)===0)c++}return c},configurable:true})}
}catch(e){}})();</script>"""
html = sub1(html, '<meta name="theme-color" content="#0a1630">', '<meta name="theme-color" content="#0a1630">' + ISO)

# papan alat ujian
TOOL = r"""<style>#pvb{position:fixed;right:10px;bottom:10px;z-index:99999;font:700 13px 'Saira Condensed',sans-serif;letter-spacing:.06em}
#pvb>button{background:#f2b73b;color:#1f1600;border:0;border-radius:8px;padding:9px 14px;font:inherit;cursor:pointer}
#pvp{display:none;margin-bottom:8px;background:#0e1d3b;border:1px solid #f2b73b;border-radius:10px;padding:10px;width:230px}
#pvp button{display:block;width:100%;margin:0 0 6px;background:#16294f;color:#eef3ff;border:1px solid #2c4585;border-radius:8px;padding:9px 8px;font:600 14px 'Source Sans 3',sans-serif;cursor:pointer;text-align:left}
#pvp small{display:block;color:#a9b9dc;font:400 12px 'Source Sans 3',sans-serif;margin-top:4px}</style>
<div id="pvb"><div id="pvp">
<button data-pv="s1">Lompat ke penghujung musim</button>
<button data-pv="s3">Lompat 3 musim</button>
<button data-pv="o">Reputasi 35 + tawaran Liga Super</button>
<small id="pvm">Hanya untuk ujian. Semasa lompat, keyakinan lembaga dikunci supaya kau tak dipecat.</small></div>
<button id="pvt">PRATONTON</button></div>
<script>(function(){
function say(t){var m=document.getElementById('pvm');if(m)m.textContent=t}
function guard(){if(S.job){if(S.job.conf<70)S.job.conf=70;S.job.warn=0}}
function skip(n){if(!S||!S.user){say('Mulakan kerjaya dahulu.');return}var done=0,why='',R0=window.render,S0=window.save;
 window.render=function(){};window.save=function(){};
 try{for(;done<n;done++){
  if(S.over){if(S.ended){why='kerjaya tamat';break}guard();newSeason();if(!S.user){why='kau tiada kelab';break}}
  var g=0;while(!S.over&&g<900){try{closeModal()}catch(e){}var pk=S.job&&S.job.pk;if(pk&&pk.st==='pend'){try{ACT.pkpick('M')}catch(e){}}
   guard();if(!S.user){why='kau tiada kelab';break}doAdvance();g++}
  if(why)break}}catch(e){why='ralat: '+(e&&e.message||e)}
 window.render=R0;window.save=S0;if(!why&&!S.user)why='kau dipecat di penghujung musim';
 try{save()}catch(e){}UI.view='home';render();say('Selesai. Musim dilangkau: '+done+(why?'. Berhenti: '+why:'.')+' Keyakinan lembaga dikunci semasa lompat.')}
function offer(){if(!S||!S.user){say('Mulakan kerjaya dahulu.');return}
 try{S.job.rep=Math.max(S.job.rep,35);var el=S.lg[1].filter(function(id){return jobEligible(S.clubs[id])&&id!==S.user});var c=el.length?el[Math.floor(Math.random()*el.length)]:S.lg[1][0];
  addJobOffer(c,'end',null);UI.view='jobs';render();say('Tawaran dari '+S.clubs[c].name+' ditambah. Lihat tab Kerjaya.')}catch(e){say('Gagal: '+(e&&e.message||e))}}
document.getElementById('pvt').onclick=function(){var p=document.getElementById('pvp');p.style.display=p.style.display==='block'?'none':'block'};
document.getElementById('pvp').onclick=function(ev){var t=ev.target.getAttribute&&ev.target.getAttribute('data-pv');if(!t)return;if(t==='s1')skip(1);else if(t==='s3')skip(3);else if(t==='o')offer()};
})();</script>"""
i = html.rindex("</body>")
html = html[:i] + TOOL + html[i:]
assert "googletagmanager" not in html and "serviceWorker.register" not in html
D = R / "dist/pratonton"; D.mkdir(parents=True, exist_ok=True)
(D / "pengurus-kampung-3.0-pratonton.html").write_text(html, encoding="utf-8")
print("siap", len(html) // 1024, "KB")
