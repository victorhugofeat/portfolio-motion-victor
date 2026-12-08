// node render_slides.js <outdir> [fps] [seconds]
const { chromium } = require('playwright');
const http=require('http'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..');
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const p=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(p)){r.writeHead(404);return r.end();}
 r.writeHead(200,{'Content-Type':types[path.extname(p)]||'application/octet-stream'});fs.createReadStream(p).pipe(r);}).listen(0,async()=>{
 const [out,fpsS,secS]=process.argv.slice(2); const fps=+(fpsS||30), sec=+(secS||6);
 fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1080,height:1440}});
 pg.on('pageerror',e=>console.log('ERR',e.message));
 await pg.goto(`http://localhost:${srv.address().port}/build/slides.html`);
 await pg.waitForFunction('window.ready',null,{timeout:30000});
 await pg.evaluate(()=>new Promise(r=>{const imgs=[...document.images];Promise.all(imgs.map(i=>i.complete?1:new Promise(x=>i.onload=x))).then(r);}));
 // estáticos
 for(const i of [1,2,3,4,5]){await pg.evaluate(i=>{slide(i);setMode('');setT(0);},i);
   await pg.screenshot({path:`${out}/static_${i+1}.png`});}
 // animados: S, M, T por quadro
 const N=Math.round(fps*sec);
 for(const i of [0,6]){const d=`${out}/anim_${i+1}`;fs.mkdirSync(d,{recursive:true});
   await pg.evaluate(i=>slide(i),i);
   for(let f=0;f<N;f++){await pg.evaluate(t=>setT(t),f/fps);
     for(const m of ['S','M','T']){await pg.evaluate(m=>setMode(m),m);
       await pg.screenshot({path:`${d}/${m}_${String(f).padStart(3,'0')}.png`,omitBackground:m==='T'});}}}
 await b.close(); srv.close();});
