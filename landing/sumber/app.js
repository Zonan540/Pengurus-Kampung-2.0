(function(){
var GA='G-ZQTG6J6DLL';
// KONFIG: ganti selepas server siap
var CHECKOUT_URL='https://pengurus-kampung-full-game.netlify.app/api/checkout';
function lang(l){document.documentElement.lang=l;try{localStorage.setItem('pk-lang',l)}catch(e){}
 document.querySelectorAll('.lang button').forEach(function(b){b.classList.toggle('on',b.dataset.l===l)});}
var l='ms';try{l=localStorage.getItem('pk-lang')||(/^ms|^id/.test(navigator.language)?'ms':'en')}catch(e){}
lang(l);
document.querySelectorAll('.lang button').forEach(function(b){b.onclick=function(){lang(b.dataset.l)}});
// GA4 tanpa data peribadi
window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};
gtag('js',new Date());gtag('config',GA,{anonymize_ip:true,allow_google_signals:false,allow_ad_personalization_signals:false});
var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+GA;document.head.appendChild(s);
if(location.pathname.indexOf('terima-kasih')>-1)gtag('event','bayar_berjaya');
// butang beli
document.querySelectorAll('[data-buy]').forEach(function(b){b.onclick=function(e){
 e.preventDefault();gtag('event','klik_beli');
 var q=new URLSearchParams(location.search);
 var u=CHECKOUT_URL+'?lang='+document.documentElement.lang+(q.get('utm_source')?'&src='+encodeURIComponent(q.get('utm_source')):'');
 b.disabled=true;
 fetch(u,{method:'POST'}).then(function(r){return r.json()}).then(function(j){
  if(j&&j.url){location.href=j.url}else throw 0;
 }).catch(function(){b.disabled=false;var t=document.documentElement.lang==='en'?'Could not open payment. Try again or WhatsApp me.':'Tak dapat buka bayaran. Cuba lagi atau WhatsApp saya.';document.querySelectorAll('.err').forEach(function(m){m.textContent=t})});
};});
})();

(function(){ // video YouTube: klik untuk main (tiada permintaan ke YouTube sebelum klik)
function play(f){var id=f.getAttribute('data-yt');if(!/^[A-Za-z0-9_-]{11}$/.test(id||''))return;
 var i=document.createElement('iframe');i.src='https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0&playsinline=1';
 i.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';i.allowFullscreen=true;i.title='Cara main Pengurus Kampung';
 f.classList.add('on');f.innerHTML='';f.appendChild(i);f.removeAttribute('role');f.removeAttribute('tabindex');
 try{window.gtag&&gtag('event','video_cara_main',{jenis:f.getAttribute('data-kind')})}catch(e){}}
document.querySelectorAll('.vf').forEach(function(f){f.addEventListener('click',function(){play(f)});
 f.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();play(f)}})});
})();
