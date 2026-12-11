import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {sourceRequest,fetchSource} from './geo-sources.mjs';
let geoInFlight=0;
const files = new Map([['/',['index.html','text/html; charset=utf-8']],['/app.js',['app.js','text/javascript; charset=utf-8']],['/workspace-nav.js',['workspace-nav.js','text/javascript; charset=utf-8']],['/pwa.js',['pwa.js','text/javascript; charset=utf-8']],['/pwa-assets.js',['pwa-assets.js','text/javascript; charset=utf-8']],['/sw.js',['sw.js','text/javascript; charset=utf-8']],['/manifest.webmanifest',['manifest.webmanifest','application/manifest+json; charset=utf-8']],['/icons/chi.svg',['icons/chi.svg','image/svg+xml']],['/core.js',['core.js','text/javascript; charset=utf-8']],['/styles.css',['styles.css','text/css; charset=utf-8']],['/charts.js',['charts.js','text/javascript; charset=utf-8']],['/evidence-core.js',['evidence-core.js','text/javascript; charset=utf-8']],['/research-copilot-core.js',['research-copilot-core.js','text/javascript; charset=utf-8']],['/research-copilot.js',['research-copilot.js','text/javascript; charset=utf-8']],['/research-pipeline.js',['research-pipeline.js','text/javascript; charset=utf-8']],['/decision-core.js',['decision-core.js','text/javascript; charset=utf-8']],['/institution-preview-core.js',['institution-preview-core.js','text/javascript; charset=utf-8']],['/institution-preview.js',['institution-preview.js','text/javascript; charset=utf-8']],['/decision-workspace.js',['decision-workspace.js','text/javascript; charset=utf-8']],['/evidence-workspace.js',['evidence-workspace.js','text/javascript; charset=utf-8']],['/data/evidence.json',['data/evidence.json','application/json; charset=utf-8']],['/research-core.js',['research-core.js','text/javascript; charset=utf-8']],['/environmental-scenario-core.js',['environmental-scenario-core.js','text/javascript; charset=utf-8']],['/environmental-scenario-view.js',['environmental-scenario-view.js','text/javascript; charset=utf-8']],['/environmental-scenario-workspace.js',['environmental-scenario-workspace.js','text/javascript; charset=utf-8']],['/climate-trend-core.js',['climate-trend-core.js','text/javascript; charset=utf-8']],['/climate-trend-view.js',['climate-trend-view.js','text/javascript; charset=utf-8']],['/climate-trend-workspace.js',['climate-trend-workspace.js','text/javascript; charset=utf-8']],['/multi-site-core.js',['multi-site-core.js','text/javascript; charset=utf-8']],['/multi-site-workspace.js',['multi-site-workspace.js','text/javascript; charset=utf-8']],['/climate-history-core.js',['climate-history-core.js','text/javascript; charset=utf-8']],['/climate-history-view.js',['climate-history-view.js','text/javascript; charset=utf-8']],['/climate-history-workspace.js',['climate-history-workspace.js','text/javascript; charset=utf-8']],['/research-workspace.js',['research-workspace.js','text/javascript; charset=utf-8']],['/map-core.js',['map-core.js','text/javascript; charset=utf-8']],['/global-map.js',['global-map.js','text/javascript; charset=utf-8']],['/data/world-land.json',['data/world-land.json','application/json; charset=utf-8']],['/vendor/maplibre/maplibre-gl.mjs',['vendor/maplibre/maplibre-gl.mjs','text/javascript; charset=utf-8']],['/vendor/maplibre/maplibre-gl-worker.mjs',['vendor/maplibre/maplibre-gl-worker.mjs','text/javascript; charset=utf-8']],['/vendor/maplibre/maplibre-gl.css',['vendor/maplibre/maplibre-gl.css','text/css; charset=utf-8']],['/vendor/maplibre/LICENSE.txt',['vendor/maplibre/LICENSE.txt','text/plain; charset=utf-8']],['/vendor/uPlot.iife.min.js',['vendor/uPlot.iife.min.js','text/javascript; charset=utf-8']],['/vendor/uPlot.min.css',['vendor/uPlot.min.css','text/css; charset=utf-8']],['/vendor/uPlot.LICENSE.txt',['vendor/uPlot.LICENSE.txt','text/plain; charset=utf-8']]]);
createServer(async (req,res)=>{
  const route=req.url?.split('?')[0];
  const file=files.get(route);
  res.setHeader('X-Content-Type-Options','nosniff');
  res.setHeader('Referrer-Policy','no-referrer');
  res.setHeader('Content-Security-Policy',"default-src 'self'; worker-src 'self'; img-src 'self' data: blob:; connect-src 'self' https://geocoding-api.open-meteo.com https://api.open-meteo.com https://air-quality-api.open-meteo.com https://archive-api.open-meteo.com https://power.larc.nasa.gov; frame-src https://www.openstreetmap.org; object-src 'none'; base-uri 'none'; frame-ancestors 'none'");
  if (route==='/health/live' && req.method==='GET') {res.writeHead(200,{'Content-Type':'application/json','Cache-Control':'no-store'});return res.end(JSON.stringify({status:'ok'}));}
  if (['/api/v1/geo/scenes','/api/v1/geo/population','/api/v1/geo/country-search'].includes(route)) {
    const reply=(status,value)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'});res.end(JSON.stringify(value));};
    if(req.method!=='GET')return reply(405,{error:'method not allowed'});
    if((req.url?.length??0)>1024)return reply(400,{error:'invalid query'});
    let request;
    try{request=sourceRequest(route,new URL(req.url,'http://localhost').searchParams);}catch{return reply(400,{error:'invalid query'});}
    if(geoInFlight>=2)return reply(429,{error:'catalogue busy'});
    geoInFlight++;
    try{return reply(200,await fetchSource(request));}catch{return reply(503,{error:'catalogue unavailable'});}finally{geoInFlight--;}
  }
  if (route==='/api/v1/locations' || route==='/api/v1/observations/latest') {
    const reply=(status,value)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'});res.end(JSON.stringify(value));};
    if(req.method!=='GET')return reply(405,{error:'method not allowed'});
    if(process.env.DATA_PLATFORM_ENABLED!=='yes')return reply(503,{error:'data platform disabled'});
    if((req.url?.length??0)>1024)return reply(400,{error:'invalid query'});
    try {
      const incoming=new URL(req.url,'http://localhost');
      const mode=incoming.searchParams.get('mode')??'modeled';
      const key=incoming.searchParams.get('location')??'';
      if(!['modeled','synthetic'].includes(mode)||(route.endsWith('/latest')&&!/^[a-zA-Z0-9_-]{1,64}$/.test(key)))return reply(400,{error:'invalid query'});
      const upstream=new URL(route.slice(4),'http://data-api:8090');upstream.searchParams.set('mode',mode);
      if(route.endsWith('/latest'))upstream.searchParams.set('location',key);
      const response=await fetch(upstream,{signal:AbortSignal.timeout(6000),redirect:'error'});
      if(![200,400,404,503].includes(response.status))return reply(503,{error:'data unavailable'});
      return reply(response.status,await response.json());
    } catch {return reply(503,{error:'data unavailable'});}
  }
  if (!file || !['GET','HEAD'].includes(req.method)) {res.writeHead(404);return res.end();}
  try {const data=await readFile(new URL('./web/'+file[0],import.meta.url));res.writeHead(200,{'Content-Type':file[1],'Cache-Control':'no-cache'});res.end(req.method==='HEAD'?undefined:data);}
  catch (e) {res.writeHead(e.code==='ENOENT'?404:500);res.end(e.code==='ENOENT'?'Not found':'Server error');}
}).listen(8080,process.env.HOST==='0.0.0.0'?'0.0.0.0':'127.0.0.1',()=>console.log('CHI: http://localhost:8080'));
