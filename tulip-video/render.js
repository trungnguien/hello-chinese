const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
 const dir=__dirname,out=process.argv[2]||path.join(dir,'frames'),fps=30,dur=0;
 const T=JSON.parse(fs.readFileSync(path.join(dir,'timings.json')));const subs=T.subs;
 fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.addInitScript(T=>{window.SUBS=T.subs;window.SC=T.SC},T);
 await p.goto('file://'+path.join(dir,'index.html'));
 const only=process.argv[3]?process.argv[3].split(',').map(Number):null;
 const n=Math.round(T.dur*fps);
 for(let i=0;i<n;i++){const t=i/fps;if(only&&!only.includes(Math.round(t*100)/100))continue;
  await p.evaluate(t=>window.draw(t),t);
  await p.screenshot({path:path.join(out,String(i).padStart(5,'0')+(only?'.png':'.jpg')),...(only?{}:{type:'jpeg',quality:92})});}
 await b.close();})();
