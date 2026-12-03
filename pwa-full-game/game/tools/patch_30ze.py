#!/usr/bin/env python3
"""3.0 multipemain peringkat 4a: kad PNG 1080x1350 hujung perlawanan (skor, kelab dan tier, penjaring+minit,
penguasaan, tembakan, tepat sasaran, xG, logo TBPM kecil) dengan tab Kad, muat turun dan kongsi."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function mpKad(" not in t, "sudah dipatch"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, f"mesti {c} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)

sub(".mp-cards canvas{", ".mpm-kad{width:100%;max-width:420px;height:auto;align-self:center;border-radius:8px;border:1px solid var(--line)}\n.mp-cards canvas{")

KAD = r"""// ---- kad keputusan (canvas 1080x1350). Data daripada view dianggap tak dipercayai: nombor, teks dan warna ditapis.
const MP_TB=(document.querySelector('.sp-tb')||{}).src||''; // logo TBPM diambil daripada splash sebelum ia dibuang
function mpKadData(v){const st=v.st||{},g=(k,s)=>mpN(st[k]&&st[k][s]),tp=g('po',0)+g('po',1)||1,ph=Math.round(g('po',0)/tp*100);
  const side=s=>{const d=mpSide(v,s),c=mpCardSafe(v.cards&&v.cards[s]),raw=v.sides&&v.sides[s]||{},nm=String(d.name||'').slice(0,40);
    const gol=new Map();(v.ev||[]).filter(e=>e[1]===s&&e[2]==='goal').forEach(e=>{const n=String(e[3]).slice(0,30);if(!gol.has(n))gol.set(n,[]);gol.get(n).push(String(e[0]).slice(0,7)+(e[4]?' (p)':''))});
    return{name:nm,mgr:String(d.mgr||'').slice(0,30),kit:d.kit,tier:LG_NAME[raw.tier]||'Amatur',crest:c?c.crest:{shape:'bulat',txt:nm.slice(0,1).toUpperCase()},
      gol:[...gol].map(([n,m])=>`${n} ${m.join(', ')}`),sc:mpN(v.sc&&v.sc[s])}};
  return{venue:String(v.venue||'').slice(0,50),seimbang:v.mode!=='asal',sides:[side(0),side(1)],
    stats:[['PENGUASAAN',ph,100-ph,'%'],['TEMBAKAN',g('sh',0),g('sh',1),''],['TEPAT SASARAN',g('ot',0),g('ot',1),''],['XG',g('xg',0),g('xg',1),'xg']]}}
async function mpKad(cv,d){const W=1080,H=1350;cv.width=W;cv.height=H;const x=cv.getContext('2d');
  const DISP="'Saira Condensed','Arial Narrow',sans-serif",BODY="'Source Sans 3','Segoe UI',sans-serif";
  try{await Promise.all([document.fonts.load(`800 120px 'Saira Condensed'`),document.fonts.load(`600 40px 'Saira Condensed'`),document.fonts.load(`600 30px 'Source Sans 3'`)])}catch(e){}
  let logo=null;if(MP_TB){logo=new Image();logo.src=MP_TB;try{await logo.decode()}catch(e){logo=null}}
  let g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0d1d44');g.addColorStop(1,'#091433');x.fillStyle=g;x.fillRect(0,0,W,H);
  const [A,B]=d.sides;
  // warna bar: mesti nampak atas latar gelap dan berbeza antara dua pasukan
  const pick=(list,other)=>list.find(c=>colDist(c,'#0d1d44')>=110&&(!other||colDist(c,other)>=130));
  const ka=pick([...A.kit,'#4f8cff','#f4f4f4']),kb=pick([...B.kit,'#f4f4f4','#ffc947'],ka);
  x.save();x.globalAlpha=.2;x.fillStyle=ka;x.beginPath();x.moveTo(0,0);x.lineTo(430,0);x.lineTo(0,560);x.fill();x.fillStyle=kb;x.beginPath();x.moveTo(W,0);x.lineTo(W-430,0);x.lineTo(W,560);x.fill();x.restore();
  x.fillStyle='rgba(255,255,255,.035)';for(let i=0;i<W;i+=36)for(let j=0;j<1200;j+=36)x.fillRect(i,j,2,2);
  const mid=(t,y,font,col,maxW,cx)=>{x.textAlign='center';x.textBaseline='alphabetic';x.font=font;x.fillStyle=col;x.fillText(t,cx||W/2,y,maxW||W-120)};
  mid('PERLAWANAN PERSAHABATAN',90,`700 48px ${DISP}`,'#9fb3d8');mid(d.venue,132,`600 30px ${BODY}`,'#dbe5fb');
  d.sides.forEach((s,i)=>{const cx=i?850:230,cy=290,CR=105,P=r=>new Path2D(crestD(s.crest.shape,cx,cy,r));
    x.save();x.shadowColor='rgba(0,0,0,.35)';x.shadowBlur=24;x.fillStyle='#fff';x.fill(P(CR));x.restore();
    const gr=x.createLinearGradient(cx-CR,cy-CR,cx+CR,cy+CR);gr.addColorStop(.5,s.kit[0]);gr.addColorStop(.5,s.kit[1]);x.fillStyle=gr;x.fill(P(CR*.875));x.lineWidth=3;x.strokeStyle='#ffc947';x.stroke(P(CR*.73));x.fillStyle='rgba(6,16,42,.55)';x.fill(P(CR*.58));
    const tt=s.crest.txt;x.textBaseline='middle';x.textAlign='center';x.fillStyle='#fff';x.font=`800 ${tt.length>=3?50:tt.length===2?66:82}px ${DISP}`;x.fillText(tt,cx,cy+3);x.textBaseline='alphabetic';
    // nama panjang dipecah dua baris
    const nm=s.name.toUpperCase();x.font=`800 60px ${DISP}`;let rows=[nm];const w=nm.split(' ');
    if(x.measureText(nm).width>400&&w.length>1){let best=null;for(let k=1;k<w.length;k++){const r=[w.slice(0,k).join(' '),w.slice(k).join(' ')],m=Math.max(...r.map(z=>x.measureText(z).width));if(!best||m<best[0])best=[m,r]}rows=best[1]}
    const two=rows.length>1;let size=two?46:60;x.font=`800 ${size}px ${DISP}`;while(size>30&&Math.max(...rows.map(z=>x.measureText(z).width))>400){size-=2;x.font=`800 ${size}px ${DISP}`}
    rows.forEach((z,k)=>mid(z,two?448+k*44:468,x.font,'#fff',400,cx));
    mid(s.tier,two?528:508,`700 30px ${DISP}`,'#ffc947',400,cx);mid(`Pengurus ${s.mgr}`,two?562:544,`600 26px ${BODY}`,'#9fb3d8',400,cx)});
  mid(`${A.sc} – ${B.sc}`,345,`800 170px ${DISP}`,'#fff',380);mid('TAMAT',405,`700 36px ${DISP}`,'#ffc947');
  if(d.seimbang){x.font=`800 28px ${DISP}`;const w=x.measureText('SEIMBANG').width+36;x.fillStyle='#ffc947';x.beginPath();x.roundRect(W/2-w/2,428,w,42,8);x.fill();mid('SEIMBANG',459,x.font,'#06102a')}
  const line=y=>{x.strokeStyle='rgba(159,179,216,.3)';x.lineWidth=2;x.beginPath();x.moveTo(70,y);x.lineTo(W-70,y);x.stroke()};
  line(580);mid('PENJARING',622,`700 30px ${DISP}`,'#9fb3d8');
  const MAXG=6;d.sides.forEach((s,i)=>{const list=s.gol.length>MAXG?s.gol.slice(0,MAXG-1).concat(`+${s.gol.length-MAXG+1} penjaring lagi`):s.gol;
    x.textAlign=i?'right':'left';x.font=`600 32px ${BODY}`;x.fillStyle=list.length?'#fff':'#5f739c';(list.length?list:['—']).forEach((g,k)=>x.fillText(g,i?W-70:70,672+k*42,450))});
  line(912);
  d.stats.forEach(([l,a,b,u],i)=>{const y=962+i*62,f=v=>u==='xg'?v.toFixed(2):v+u,tot=a+b;
    x.font=`800 44px ${DISP}`;x.fillStyle='#fff';x.textAlign='left';x.fillText(f(a),70,y);x.textAlign='right';x.fillText(f(b),W-70,y);
    mid(l,y-14,`700 28px ${DISP}`,'#9fb3d8');
    const bx=230,bw=620,wa=tot>0?Math.round((bw-6)*a/tot):(bw-6)/2;x.fillStyle='rgba(159,179,216,.18)';x.fillRect(bx,y,bw,10);
    if(tot>0){x.fillStyle=ka;x.fillRect(bx,y,wa,10);x.fillStyle=kb;x.fillRect(bx+wa+6,y,bw-wa-6,10)}});
  x.fillStyle='#4f8cff';x.fillRect(0,1196,W,6);x.fillStyle='#050d22';x.fillRect(0,1202,W,148);
  x.textAlign='left';x.font=`800 60px ${DISP}`;x.fillStyle='#fff';x.fillText('PENGURUS',56,1276);const pw=x.measureText('PENGURUS ').width;x.fillStyle='#4f8cff';x.fillText('KAMPUNG',56+pw,1276);
  x.font=`600 28px ${BODY}`;x.fillStyle='#9fb3d8';x.fillText('pengurus-kampung.com',56,1320);
  if(logo){const lh=128,lw=lh*logo.naturalWidth/logo.naturalHeight;x.drawImage(logo,876-lw,1212,lw,lh)}
  const q=QR_ROWS.length,qs=124,cell=qs/(q+2),qx=W-qs-42,qy=1214;x.fillStyle='#fff';x.beginPath();x.roundRect(qx-4,qy-4,qs+8,qs+8,8);x.fill();x.fillStyle='#06102a';
  QR_ROWS.forEach((row,r)=>{for(let k=0;k<row.length;k++)if(row[k]==='1')x.fillRect(qx+(k+1)*cell,qy+(r+1)*cell,cell+.4,cell+.4)})}
// dijana sekali bila perlawanan tamat; fail disediakan awal supaya butang Kongsi terus kena pada ketikan pengguna
function mpKadMake(v){const K=MPU.kad={url:'',file:null,msg:''};const d=mpKadData(v),cv=document.createElement('canvas');
  mpKad(cv,d).then(()=>new Promise(r=>cv.toBlob(r,'image/png'))).then(b=>{if(MPU.kad!==K||!b)return;
    const slug=s=>s.name.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')||'kelab';
    K.file=new File([b],`kad-persahabatan-${slug(d.sides[0])}-${slug(d.sides[1])}.png`,{type:'image/png'});K.url=cv.toDataURL('image/png');mpMatchUpdate()})
  .catch(e=>{K.msg='Kad tidak dapat dijana.';logErr((e&&e.message)||e,'mp');mpMatchUpdate()})}
function mpTabKad(){const K=MPU.kad;if(!K||!K.url)return `<section class="panel"><p class="mute">${mpE(K&&K.msg||'Menjana kad…')}</p></section>`;
  return `<section class="panel"><div class="row"><button class="btn primary" data-act="mpkaddl">Muat turun PNG</button>${navigator.share?'<button class="btn" data-act="mpkadshare">Kongsi</button>':''}</div><p class="mute" style="font-size:.8rem">${mpE(K.msg||'Di telefon, tekan lama pada imej pun boleh simpan.')}</p><img class="mpm-kad" alt="Kad keputusan perlawanan" src="${K.url}"></section>`}
function mpKadDownload(){const K=MPU.kad;if(!K||!K.file)return;try{const url=URL.createObjectURL(K.file),a=document.createElement('a');a.href=url;a.download=K.file.name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),4000);K.msg='Muat turun dimulakan. Jika tiada apa berlaku, tekan lama pada imej.'}
  catch(e){K.msg='Muat turun disekat. Tekan lama pada imej untuk simpan.'}mpMatchUpdate()}
async function mpKadShare(){const K=MPU.kad;if(!K||!K.file)return;
  try{if(navigator.canShare&&navigator.canShare({files:[K.file]}))await navigator.share({files:[K.file],title:'Keputusan Pengurus Kampung',text:'Perlawanan persahabatan dalam Pengurus Kampung. Dapatkan di https://pengurus-kampung.com/?utm_source=kad'});
    else{K.msg='Peranti ini tidak menyokong kongsi imej. Guna Muat turun PNG.';mpMatchUpdate()}}catch(e){}}
"""
sub("// ---- skrin perlawanan: rangka tetap", KAD + "// ---- skrin perlawanan: rangka tetap")
sub("sent:[],seen:null,notice:null,htDone:false,vzSig:null,hold:0});", "sent:[],seen:null,notice:null,htDone:false,vzSig:null,hold:0,kad:null});")
sub("const tabs=done?[['ulasan','Ulasan'],['stat','Statistik']]:", "if(done&&!MPU.kad){MPU.mtab='kad';MPU.hold=0;mpKadMake(v)}\n  const tabs=done?[['kad','Kad'],['ulasan','Ulasan'],['stat','Statistik']]:")
sub("MPU.mtab==='tukar'?mpTabTukar(N,v):mpTabUlasan(v));", "MPU.mtab==='tukar'?mpTabTukar(N,v):MPU.mtab==='kad'?mpTabKad():mpTabUlasan(v));")
sub("mpshare:()=>mpShare(),", "mpshare:()=>mpShare(),mpkaddl:()=>mpKadDownload(),mpkadshare:()=>mpKadShare(),")
P.write_text(t, encoding="utf-8")
