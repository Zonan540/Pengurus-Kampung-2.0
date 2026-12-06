"""3.0 audit: fuzz skrin multiplayer kawan. Keadaan daripada host (rentetan jahat, null, jenis salah) tak boleh suntik DOM atau ranapkan skrin. Jalankan: PK_DEV=1 python3 tools/build.py && python3 tools/test_30zm.py"""
import asyncio, sys, json
from playwright.async_api import async_playwright
from pathlib import Path
URL="file://"+str(Path(__file__).resolve().parent.parent/"public/index.html")
P='"><img src=x onerror="window.__x=(window.__x||0)+1">'
P2="<script>window.__x=(window.__x||0)+1</script>"
START="""()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.chalsel('');ACT.selclub(id);document.getElementById('mgr').value='Z';ACT.startgame()}"""
JS="""async(args)=>{const [P,P2]=args;const res=[];
 const A=mpPack(S.user);const B=mpPack(Object.keys(S.clubs).filter(k=>S.clubs[k].tier==S.clubs[S.user].tier&&k!==S.user)[0]);
 const M=mpNew(A,B);M.info=[A,B];mpStep(M);
 let play=mpView(M,{});
 const evil=(o,d)=>{d=d||0;if(Math.random()<.12)return [null,undefined,{},[],1e308,-1,"",NaN][Math.floor(Math.random()*8)];if(typeof o==="string")return Math.random()<.5?P:P2;if(Array.isArray(o))return o.map(x=>evil(x,d+1));if(o&&typeof o==='object'){const r={};for(const k in o)r[k]=evil(o[k],d+1);return r}return o};
 const pv=evil(play);
 const side=(n)=>({name:P,mgr:P2,tier:P,kit:P,form:P,on:[{id:P,no:P,name:P,p:P,pos:P,x:P,y:P,cond:P}],bench:[],tac:{press:P,tempo:P},subs:P,ment:P});
 const views={
  lobby:{status:'lobby',rd:P,ready:[0,0],mode:P,sides:[side(),side()],sc:[P,P],cards:[{name:P,mgr:P,kit:P,crest:{shape:P,txt:P}},{name:P2}],series:P,night:P,venue:P},
  reveal:{status:'reveal',rd:P,ready:[1,1],mode:P,sides:[side(),side()],cards:[{name:P,mgr:P,kit:P,crest:{shape:P,txt:P}},{name:P2}],night:P,venue:P2},
  play:Object.assign({},pv,{status:'play',rd:P,mode:P}),
  ht:Object.assign({},pv,{status:'ht',rd:P}),
  done:Object.assign({},pv,{status:'done',done:true,rd:P,cards:[{name:P},{name:P2}]}),
 };
 const errs=[];window.addEventListener('error',e=>errs.push(String(e.message)));
 for(const side of [0,1]) for(const [st,v] of Object.entries(views)){
   let ok=true,msg='';
   try{ if(!document.getElementById('mpx')){const d=document.createElement('div');d.id='mpx';document.body.appendChild(d)}
     MPU.N={status:st==='done'?'play':st,view:v,side,draft:null,chat:[{me:false,x:P,n:1},{me:true,x:P2,n:2}],chatOut:[],chatN:0,chatSeen:0,unread:0,closed:false,code:P,error:P,timer:null,T:{},emit(){},stop(){}};
     if(!mpVSafe(v)){res.push({st,side,ok:true,msg:'dibuang',inj:0,x:0});continue}MPU.html='';mpMatchReset();mpUI();
   }catch(e){ok=false;msg=String(e&&e.stack||e)}
   const el=document.getElementById('mpx');
   const inj=el?el.querySelectorAll('img[src="x"],script,[onerror]').length:0;
   res.push({st,side,ok,msg:msg.slice(0,500),inj,x:window.__x||0});
 }
 return {res,errs:errs.slice(0,5)}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page();errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL+"?seed=5");await pg.wait_for_timeout(900);await pg.evaluate(START)
        bad=0;n=0
        for rnd in range(8):
            r=await pg.evaluate(JS,[P,P2]);n+=len(r['res'])
            bad+=sum(1 for q in r['res'] if not q['ok'] or q['inj'])
            if rnd==0: print(("LULUS " if not bad else "GAGAL ")+"fuzz pusingan 1 tiada ranap/suntikan")
        await pg.wait_for_timeout(500)
        x=await pg.evaluate("window.__x||0")
        print(("LULUS " if bad==0 else "GAGAL ")+f"{n} paparan fuzz, {bad} ranap/suntikan")
        print(("LULUS " if x==0 else "GAGAL ")+f"skrip suntikan tak berjalan ({x})")
        print(("LULUS " if not errs else "GAGAL ")+f"tiada pageerror {errs[:2]}")
        sys.exit(0 if bad==0 and x==0 and not errs else 1)
        await b.close()
asyncio.run(main())
