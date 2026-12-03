#!/usr/bin/env python3
"""3.0 multipemain 4b: bunyi penonton (enjin sama seperti kerjaya), tab Rating pemain (formula kerjaya tanpa unsur
rawak) dan rentak 2.5 saat satu minit (lebih kurang 2 minit satu babak, 4 minit satu perlawanan)."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "function mpSounds(" not in t, "sudah dipatch"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, f"mesti {c} padanan: {old[:70]!r} ({t.count(old)})"
    t = t.replace(old, new)

sub("const MP_T={stepMs:2000,", "const MP_T={stepMs:2500,")
# enjin bunyi kerjaya boleh dimulakan dengan aras sendiri (multipemain tiada LIVE)
sub("function sndStart(){if(!sndOn()||!LIVE)return;", "function sndStart(lvl){if(!sndOn()||(!LIVE&&lvl==null))return;")
sub("SND.lvl=sndLevel(LIVE.m);sndAmb(LIVE.paused?.55:.8)", "SND.lvl=lvl!=null?lvl:sndLevel(LIVE.m);sndAmb(lvl==null&&LIVE.paused?.55:.8)")
sub("}else sndStop();if(LIVE)updateMatch(true)},", "}else sndStop();if(LIVE)updateMatch(true);if(MPU.N)mpMatchUpdate()},")

# rating dihantar bersama view
sub("function mpView(M,extra){return mpRun(", """// rating sama formula dengan finishMatch kerjaya, tanpa gauss() supaya stabil bila dipapar semasa main
function mpRatings(m){return m.sides.map((sd,s)=>{const gf=m.sc[s],ga=m.sc[1-s],res=gf>ga?1:gf<ga?-1:0;
  return sd.on.map(e=>{const p=S.players[e.id];let r=6.3+res*.35+e.g*1.0+e.as*.6;
    if(e.pos==='GK')r+=e.sv*.28-e.ga*.35+(e.ga===0?.6:0);else if(DEFP.includes(e.pos))r+=-e.ga*.18+(e.ga===0?.4:0);else if(e.pos==='DM')r+=-e.ga*.08+(e.ga===0?.2:0);
    r+=(roleRating(p,e.pos)-12)*.06;if(e.red)r-=1.5;const end=e.out!=null?e.out:90;if(end-e.in<20)r=6+(r-6.3)*.5;
    return[p.no,p.name,e.pos,Math.round(clamp(r,3.5,10)*10)/10,e.g,e.as,e.in||0,e.out!=null?e.out:0,e.red?1:0]})})}
function mpView(M,extra){return mpRun(""")
sub("    mom:(m.mom||[]).map(x=>Math.round(x*100)/100),\n", "    mom:(m.mom||[]).map(x=>Math.round(x*100)/100),rt:mpRatings(m),\n")

CODE = r"""// ---- rating pemain
function mpRtList(v,s){return(Array.isArray(v.rt&&v.rt[s])?v.rt[s]:[]).slice(0,25).map(x=>({s,no:mpN(x[0]),name:String(x[1]).slice(0,30),pos:String(x[2]).slice(0,3),r:mpN(x[3]),g:mpN(x[4]),as:mpN(x[5]),in:mpN(x[6]),out:mpN(x[7]),red:!!x[8]}))}
function mpMotm(v){return[...mpRtList(v,0),...mpRtList(v,1)].reduce((b,x)=>!b||x.r>b.r?x:b,null)}
function mpTabRating(N,v){const best=mpMotm(v),me=N.side;
  const star=x=>best&&x.s===best.s&&x.no===best.no&&x.name===best.name;
  const row=x=>`<div class="mpr"><span class="mono mute">${x.no||''}</span><span class="n">${mpE(x.name)}${star(x)?' <i class="mpr-s">★</i>':''} <small>${mpE(x.pos)}${x.g?` · ${x.g} gol`:''}${x.as?` · ${x.as} bantuan`:''}${x.in?` · masuk ${x.in}'`:''}${x.red?' · kad merah':x.out?` · keluar ${x.out}'`:''}</small></span><b class="num ${x.r>=7.5?'hi':x.r<6?'lo':''}">${x.r.toFixed(1)}</b></div>`;
  const panel=s=>`<section class="panel mpr-box"><h3>${mpE(mpSide(v,s).name)}${s===me?' (anda)':''}</h3>${mpRtList(v,s).sort((a,b)=>b.r-a.r).map(row).join('')}</section>`;
  return(best?`<p class="mpr-best">★ ${v.done?'Pemain terbaik':'Terbaik setakat ini'}: <b>${mpE(best.name)}</b> (${best.r.toFixed(1)}), ${mpE(mpSide(v,best.s).name)}</p>`:'')+panel(me?1:0)+panel(me?0:1)}
// ---- bunyi penonton: enjin kerjaya, dipacu oleh ulasan yang diterima. Math.random sahaja supaya RNG permainan tak terusik.
function mpSndUnlock(){if(!sndOn())return;const c=sndCtx();if(c&&c.state==='suspended')try{c.resume()}catch(e){}}
document.addEventListener('pointerdown',e=>{if(e.target.closest&&e.target.closest('#mpx'))mpSndUnlock()},true);
function mpSounds(N,v){const L=v.log||[];if(MPU.sndI==null)MPU.sndI=L.length>4?L.length:0;
  if(!sndOn()){MPU.sndI=L.length;return}
  if(!SND.amb){if(v.done){MPU.sndI=L.length;return}sndStart(.08);MPU.sndPh=null}
  let i=MPU.sndI;if(L.length-i>6)i=L.length-2;MPU.sndI=L.length; // lepas putus talian, jangan bunyikan semua sekali
  const ph=v.done?'end':v.phase==='HT'?'ht':'main';
  if(sndOk()&&SND.ctx.state==='running'){
    for(;i<L.length;i++){const s=L[i][1],k=L[i][2],x=String(L[i][3]||'');
      if(k==='goal'){if(s===N.side){sndRoar(1);sndChant(.9)}else{sndGroan();sndRoar(.3)}}
      else if(k==='pm')sndOoh();else if((k==='save'||k==='miss')&&/keemasan|tiang|penalti/i.test(x))sndOoh();
      else if(k==='rc')sndBurst({f:300,f2:260,q:.7,peak:.12,att:.3,hold:.6,dec:1,type:'lowpass'});
      else if(k==='info'){if(/^(Sepak mula|Separuh masa kedua bermula)/.test(x))sndWhistle(1,false);else if(/^Wisel separuh masa/.test(x))sndWhistle(2,false);else if(/^Wisel penamat/.test(x))sndWhistle(3,true)}}
    const min=parseInt(v.clock,10)||0;if(ph==='main'){if(MPU.chantAt==null)MPU.chantAt=min+3+Math.floor(Math.random()*5);else if(min>=MPU.chantAt){MPU.chantAt=min+9+Math.floor(Math.random()*8);sndChant(.8)}}}
  if(ph!==MPU.sndPh){MPU.sndPh=ph;if(ph==='end')sndEnd();else sndAmb(ph==='ht'?.45:.8)}}
"""
sub("// ---- skrin perlawanan: rangka tetap", CODE + "// ---- skrin perlawanan: rangka tetap")
sub("hold:0,kad:null});", "hold:0,kad:null,sndI:null,sndPh:null,chantAt:null});")
sub("mpNotes(N,v);mpAcks(v);", "mpNotes(N,v);mpAcks(v);mpSounds(N,v);")
sub("[['kad','Kad'],['ulasan','Ulasan'],['stat','Statistik']]:[['ulasan','Ulasan'],['stat','Statistik'],", "[['kad','Kad'],['rating','Rating'],['ulasan','Ulasan'],['stat','Statistik']]:[['ulasan','Ulasan'],['stat','Statistik'],['rating','Rating'],")
sub('`<div class="tabs seg">${tabs.map(([k,l])=>`<button class="${MPU.mtab===k', '`<div class="tabs seg mpm-tb">${tabs.map(([k,l])=>`<button class="${MPU.mtab===k')
sub("MPU.mtab==='kad'?mpTabKad():", "MPU.mtab==='kad'?mpTabKad():MPU.mtab==='rating'?mpTabRating(N,v):")
sub("""data-act="mpquit">${MPU.ask?'Sahkan keluar':'Keluar'}</button>`+""", """data-act="mpquit">${MPU.ask?'Sahkan keluar':'Keluar'}</button>`+(MPU.ask?'':sndBtn())+""")
# hentikan bunyi bila skrin perlawanan ditutup atau diganti
sub("function mpClose(){", "function mpClose(){if(!LIVE)sndStop();")
sub("  mpMatchUpdate()}\ndocument.addEventListener('visibilitychange'", "  if(SND.amb&&!LIVE&&!document.getElementById('mpm-sb'))sndStop();\n  mpMatchUpdate()}\ndocument.addEventListener('visibilitychange'")
sub(".mp-cards canvas{", """.tabs.seg.mpm-tb button{font-size:.8rem;padding-left:2px;padding-right:2px}
.mpr-box{gap:0}.mpr{display:grid;grid-template-columns:24px minmax(0,1fr) auto;gap:8px;align-items:center;padding:5px 0;border-top:1px solid var(--line)}
.mpr .n{overflow-wrap:anywhere;line-height:1.2}.mpr small{display:block;color:var(--mute);font-size:.72rem}.mpr b.hi{color:var(--win)}.mpr b.lo{color:var(--loss)}
.mpr-s{color:var(--hot);font-style:normal}.mpr-best{margin:0;font-size:.88rem}
.mp-cards canvas{""")
P.write_text(t, encoding="utf-8")
