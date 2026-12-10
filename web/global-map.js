import {mapPoint,mapValue,project,landPath,pointGeoJSON} from './map-core.js';
const ns='http://www.w3.org/2000/svg';
const $=id=>document.getElementById(id);
function svg(tag,attrs={}){const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));return e;}
let state=null,point=null,layer='temperature',unit='C',landPromise=null,land=null,version=0,zoom=1,center=[360,180],map=null,maplibre=null;
function source(){return landPromise??=(fetch('/data/world-land.json',{credentials:'same-origin'}).then(r=>{if(!r.ok)throw Error('Map data unavailable');return r.json();}).then(d=>{if(d.type!=='FeatureCollection'||!Array.isArray(d.features))throw Error('Invalid land data');land=d;return d;}).catch(e=>{landPromise=null;throw e;}));}
function clamp(){const w=720/zoom,h=360/zoom;center=[Math.min(720-w/2,Math.max(w/2,center[0])),Math.min(360-h/2,Math.max(h/2,center[1]))];return [center[0]-w/2,center[1]-h/2,w,h];}
function paint(){
 const el=$('global-svg');if(!el||!land)return;
 el.setAttribute('viewBox',clamp().join(' '));el.replaceChildren();
 el.append(svg('rect',{width:720,height:360,fill:'#d7e8e9'}));
 for(let lon=-180;lon<=180;lon+=30){const [x]=project(lon,0);el.append(svg('path',{d:'M'+x+' 0 V360',stroke:'#afcace','stroke-width':'.6'}));}
 for(let lat=-60;lat<=60;lat+=30){const [,y]=project(0,lat);el.append(svg('path',{d:'M0 '+y+' H720',stroke:'#afcace','stroke-width':'.6'}));}
 const g=svg('g',{fill:'#9cbfab',stroke:'#648c7d','stroke-width':'.55','fill-rule':'evenodd'});
 for(const f of land.features)g.append(svg('path',{d:landPath(f.geometry)}));
 el.append(g);
 if(point){const [cx,cy]=project(point.longitude,point.latitude);const r=5/zoom;el.append(svg('circle',{cx,cy,r:r*1.8,fill:'none',stroke:'#0d514d','stroke-width':1.6/zoom}),svg('circle',{cx,cy,r,fill:point.value===null?'#737d7a':'#0d514d',stroke:'#fff','stroke-width':1/zoom}));}
}
function status(key){const el=$('global-status');el.dataset.mapStatus=key;el.textContent=el.dataset[key]??'';}
function teardown(){if(map){map.remove();map=null;} $('maplibre-view').hidden=true;$('global-svg').hidden=false;$('global-svg').removeAttribute('hidden');$('map-enhance').disabled=false;}
function syncMap(){if(!map||!map.isStyleLoaded())return;map.getSource('selected')?.setData(pointGeoJSON(point));}
export function renderGlobalMap(next,nextUnit){
 if(next!==state){version++;state=next;layer='temperature';$('global-layer').value=layer;zoom=1;center=[360,180];teardown();}
 unit=nextUnit;point=mapPoint(state,layer);
 $('global-value').textContent=mapValue(point,unit);
 $('global-source').textContent=point?[point.source,point.validTime,point.timezone].filter(Boolean).join(' · '):'—';
 $('global-coords').textContent=point?point.latitude.toFixed(4)+'°, '+point.longitude.toFixed(4)+'°':'—';
 $('global-focus').disabled=!point;
 $('global-layer').disabled=!state||state.sample;
 if(!state)return;
 const id=version;
 if(!land){status('loading');source().then(()=>{if(id===version){paint();status('ready');}}).catch(()=>{if(id===version)status('failed');});}
 else{paint();if(!$('global-status').dataset.mapStatus)status('ready');}
 syncMap();
}
function changeZoom(f){if(map){map.jumpTo({zoom:Math.max(0,Math.min(5,map.getZoom()+Math.log2(f)))});return;}zoom=Math.max(1,Math.min(8,zoom*f));paint();}
$('global-zoom-in').addEventListener('click',()=>changeZoom(2));
$('global-zoom-out').addEventListener('click',()=>changeZoom(.5));
$('global-reset').addEventListener('click',()=>{zoom=1;center=[360,180];if(map)map.jumpTo({center:[0,0],zoom:0});paint();});
$('global-focus').addEventListener('click',()=>{if(!point)return;if(map){map.jumpTo({center:[point.longitude,Math.max(-85,Math.min(85,point.latitude))],zoom:3});return;}zoom=4;center=project(point.longitude,point.latitude);paint();});
$('global-layer').addEventListener('change',()=>{layer=$('global-layer').value;renderGlobalMap(state,unit);});
$('global-svg').addEventListener('keydown',e=>{const d=48/zoom;const delta={ArrowLeft:[-d,0],ArrowRight:[d,0],ArrowUp:[0,-d],ArrowDown:[0,d]}[e.key];if(delta){e.preventDefault();center=[center[0]+delta[0],center[1]+delta[1]];paint();}});
$('map-enhance').addEventListener('click',async()=>{
 if(map)return;const id=version;const button=$('map-enhance');button.disabled=true;
 try{
  await source();if(id!==version)return;
  const probe=await fetch('/vendor/maplibre/maplibre-gl.mjs',{method:'HEAD'});if(!probe.ok)throw Error('Optional assets not installed');
  maplibre??=await import('/vendor/maplibre/maplibre-gl.mjs');
  if(id!==version)return;
  maplibre.setWorkerUrl(location.origin+'/vendor/maplibre/maplibre-gl-worker.mjs?v=6.21.0');
  if(!document.querySelector('#maplibre-css')){const link=document.createElement('link');link.id='maplibre-css';link.rel='stylesheet';link.href='/vendor/maplibre/maplibre-gl.css';document.head.append(link);}
  $('maplibre-view').hidden=false;
  const candidate=new maplibre.Map({container:'maplibre-view',center:[0,0],zoom:0,attributionControl:false,style:{version:8,sources:{land:{type:'geojson',data:land},selected:{type:'geojson',data:pointGeoJSON(point)}},layers:[{id:'water',type:'background',paint:{'background-color':'#d7e8e9'}},{id:'land',type:'fill',source:'land',paint:{'fill-color':'#9cbfab','fill-outline-color':'#648c7d'}},{id:'selected',type:'circle',source:'selected',paint:{'circle-radius':7,'circle-color':['case',['get','available'],'#0d514d','#737d7a'],'circle-stroke-color':'#ffffff','circle-stroke-width':2}}]},maxZoom:5,renderWorldCopies:false});
  map=candidate;
  await new Promise((resolve,reject)=>{const timeout=setTimeout(()=>reject(Error('Map load timed out')),10000);candidate.once('load',()=>{clearTimeout(timeout);resolve();});candidate.once('error',e=>{clearTimeout(timeout);reject(e.error??Error('Map error'));});});
  if(id!==version||map!==candidate)return;
  $('global-svg').setAttribute('hidden','');$('global-svg').hidden=true;candidate.resize();syncMap();status('enhanced');
 }catch{if(id===version){teardown();status('fallback');}}
});
