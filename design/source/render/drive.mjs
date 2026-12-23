// node drive.mjs port out shot:frames ...   frames a-b/s or list
import {chromium} from 'playwright-core';import http from 'http';import fs from 'fs';
const [port,out,...jobs]=process.argv.slice(2);const ty={html:'text/html',js:'text/javascript',json:'application/json'};
http.createServer((q,s)=>{const p='.'+q.url.split('?')[0];fs.readFile(p,(e,d)=>{if(e){s.writeHead(404);return s.end();}s.writeHead(200,{'content-type':ty[p.split('.').pop()]||'application/octet-stream'});s.end(d);});}).listen(+port,'127.0.0.1');
const exe='/opt/pw-browsers/chromium';const b=await chromium.launch({executablePath:fs.statSync(exe).isDirectory()?undefined:exe,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']});
const pg=await b.newPage();pg.on('console',m=>{if(m.type()=='error'||m.text().includes('ERROR'))console.log('PAGE',m.text().slice(0,900))});pg.on('pageerror',e=>console.log('ERR',e.message));
await pg.goto(`http://127.0.0.1:${port}/page.html${process.env.Q||''}`);await pg.waitForFunction('window.ready',{timeout:60000});const meta=JSON.parse(fs.readFileSync('meta.json'));fs.mkdirSync(out,{recursive:true});
for(const j of jobs){const[s,f]=j.split(':');let F=[];if(f.includes('-')){const[r,st]=f.split('/');const[a,e]=r.split('-').map(Number);for(let i=a;i<=Math.min(e,meta[s]-1);i+=+(st||1))F.push(i);}else F=f.split(',').map(Number);
 for(const i of F){const fn=`${out}/${s}_${String(i).padStart(4,'0')}.jpg`;if(process.env.SKIP&&fs.existsSync(fn))continue;const t=Date.now();const u=await pg.evaluate(([s,i])=>window.frame(s,i),[s,i]);fs.writeFileSync(fn+'.tmp',Buffer.from(u.split(',')[1],'base64'));fs.renameSync(fn+'.tmp',fn);if(!process.env.QUIET||i%24==0)console.log('F',s,i,Date.now()-t);}}
await b.close();process.exit(0);
