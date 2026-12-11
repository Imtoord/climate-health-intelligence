/** Bounded, read-only adapters for documented public catalogues. */
const COLLECTIONS=new Set(['sentinel-2-c1-l2a','landsat-c2-l2']);
const number=(value,lo,hi)=>typeof value==='number'&&Number.isFinite(value)&&value>=lo&&value<=hi?value:null;
function coordinate(q,name,lo,hi){const raw=q.get(name);if(raw===null||raw.trim()===''||number(Number(raw),lo,hi)===null)throw new RangeError('Invalid coordinates');return Number(raw);}
function year(q){const v=q.get('year');if(!/^\d{4}$/.test(v??'')||number(Number(v),2015,2030)===null)throw new RangeError('Invalid year');return Number(v);}
function iso(q){const v=q.get('iso3');if(!/^[A-Z]{3}$/.test(v??''))throw new RangeError('Invalid country code');return v;}
export function sourceRequest(route,q,now=new Date()){
 if(route==='/api/v1/geo/scenes'){
  const lat=coordinate(q,'lat',-90,90),lon=coordinate(q,'lon',-180,180);
  const collection=q.get('collection')??'sentinel-2-c1-l2a';
  if(!COLLECTIONS.has(collection))throw new RangeError('Invalid collection');
  const start=new Date(now.getTime()-30*86400000).toISOString(),end=now.toISOString();
  const url=new URL('https://earth-search.aws.element84.com/v1/search');
  // Exact point intersection avoids antimeridian bounding-box errors.
  url.search=new URLSearchParams({collections:collection,intersects:JSON.stringify({type:'Point',coordinates:[lon,lat]}),datetime:start+'/'+end,limit:'12'});
  return {url,kind:'scenes',collection,start,end};
 }
 if(route==='/api/v1/geo/population'){
  const code=iso(q),dataYear=year(q);
  const url=new URL('https://api.worldpop.org/v3/countries/'+code);
  url.search=new URLSearchParams({year:String(dataYear)});
  return {url,kind:'population',code,dataYear};
 }
 if(route==='/api/v1/geo/country-search'){
  const name=(q.get('q')??'').trim();
  if(name.length<2||name.length>60)throw new RangeError('Invalid country query');
  const url=new URL('https://api.worldpop.org/v3/search');url.search=new URLSearchParams({q:name,limit:'15'});
  return {url,kind:'countries'};
 }
 throw new RangeError('Invalid route');
}
const text=(v,max=200)=>typeof v==='string'&&v.length>0&&v.length<=max?v:null;
export function normalizeSource(request,doc){
 if(!doc||typeof doc!=='object'||Array.isArray(doc))throw new Error('Invalid provider document');
 if(request.kind==='scenes'){
  if(!Array.isArray(doc.features))throw new Error('Invalid STAC collection');
  const seen=new Set(),rows=[];
  for(const f of doc.features.slice(0,12)){
   const id=text(f?.id),p=f?.properties;
   if(!id||seen.has(id)||f.collection!==request.collection||!p)continue;
   const timestamp=Date.parse(p.datetime);
   if(!Number.isFinite(timestamp)||timestamp<Date.parse(request.start)||timestamp>Date.parse(request.end))continue;
   seen.add(id);rows.push({id,collection:f.collection,datetime:new Date(timestamp).toISOString(),platform:text(p.platform,80),cloudCover:number(p['eo:cloud_cover'],0,100)});
  }
  return {schema:'chi.scene-catalog.v1',source:'Element 84 Earth Search',collection:request.collection,window:{start:request.start,end:request.end},items:rows,limitedPage:true,limitation:'Scene catalogue metadata only. Cloud cover is scene-wide, not a local measurement. No imagery downloaded.'};
 }
 if(request.kind==='countries'){
  if(!Array.isArray(doc.results))throw new Error('Invalid country search');
  const seen=new Set(),countries=[];
  for(const r of doc.results.slice(0,15)){
   if(r?.type!=='country'||!(/^[A-Z]{3}$/.test(r.iso3??''))||!text(r.name)||seen.has(r.iso3))continue;
   seen.add(r.iso3);countries.push({iso3:r.iso3,name:r.name});
  }
  return {schema:'chi.country-search.v1',countries};
 }
 if(doc.iso3!==request.code||doc.data_year!==request.dataYear||!text(doc.name))throw new Error('Unexpected country response');
 const population=number(doc.total_population,0,1e11);
 if(population===null)throw new Error('Missing population estimate');
 return {schema:'chi.country-population.v1',source:'WorldPop Global2',iso3:doc.iso3,name:doc.name,year:doc.data_year,population,areaKm2:number(doc.area_km2,0,1e9),density:number(doc.population_density,0,1e9),limitation:'National modeled estimate, not a city population, exposure count or census.'};
}
export async function fetchSource(request,fetcher=fetch){
 const res=await fetcher(request.url,{signal:AbortSignal.timeout(10000),redirect:'error',headers:{Accept:'application/json'}});
 if(!res.ok)throw new Error('Provider unavailable');
 const length=Number(res.headers.get('content-length'));if(length>2_000_000)throw new Error('Response too large');
 const reader=res.body?.getReader();if(!reader)throw new Error('Empty response');
 let bytes=0;const decoder=new TextDecoder();let body='';
 try{while(true){const {done,value}=await reader.read();if(done)break;bytes+=value.byteLength;if(bytes>2_000_000)throw new Error('Response too large');body+=decoder.decode(value,{stream:true});}body+=decoder.decode();}
 finally{await reader.cancel().catch(()=>{});}
 return normalizeSource(request,JSON.parse(body));
}
