import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
const files = new Map([['/',['index.html','text/html; charset=utf-8']],['/app.js',['app.js','text/javascript; charset=utf-8']],['/core.js',['core.js','text/javascript; charset=utf-8']],['/styles.css',['styles.css','text/css; charset=utf-8']]]);
createServer(async (req,res)=>{
  const route=req.url?.split('?')[0];
  const file=files.get(route);
  res.setHeader('X-Content-Type-Options','nosniff');
  res.setHeader('Referrer-Policy','no-referrer');
  res.setHeader('Content-Security-Policy',"default-src 'self'; connect-src 'self' https://geocoding-api.open-meteo.com https://api.open-meteo.com https://air-quality-api.open-meteo.com https://archive-api.open-meteo.com; frame-src https://www.openstreetmap.org; object-src 'none'; base-uri 'none'; frame-ancestors 'none'");
  if (route==='/health/live' && req.method==='GET') {res.writeHead(200,{'Content-Type':'application/json','Cache-Control':'no-store'});return res.end(JSON.stringify({status:'ok'}));}
  if (!file || !['GET','HEAD'].includes(req.method)) {res.writeHead(404);return res.end();}
  try {const data=await readFile(new URL('./web/'+file[0],import.meta.url));res.writeHead(200,{'Content-Type':file[1]});res.end(req.method==='HEAD'?undefined:data);}
  catch {res.writeHead(500);res.end('Server error');}
}).listen(8080,process.env.HOST==='0.0.0.0'?'0.0.0.0':'127.0.0.1',()=>console.log('CHI: http://localhost:8080'));
