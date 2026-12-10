export function validCoordinates(lat,lon){return Number.isFinite(lat)&&Number.isFinite(lon)&&Math.abs(lat)<=90&&Math.abs(lon)<=180;}
export function temperature(value,unit='C'){return Number.isFinite(value)?Math.round(unit==='F'?value*9/5+32:value)+'°'+unit:'—';}
export function aqiCategory(value){if(!Number.isFinite(value)||value<0)return 'unknown';if(value<=50)return 'good';if(value<=100)return 'moderate';if(value<=150)return 'sensitive';if(value<=200)return 'unhealthy';if(value<=300)return 'veryUnhealthy';return 'hazardous';}
export function locationLabel(p){return [...new Set([p.name,p.admin1,p.country].filter(Boolean))].join(', ');}
export function locationURL(name,lang){const url=new URL('https://geocoding-api.open-meteo.com/v1/search');url.search=new URLSearchParams({name,language:lang,count:'8',format:'json'});return url;}
export function forecastURLs(lat,lon){if(!validCoordinates(lat,lon))throw new RangeError('Invalid coordinates');const common={latitude:String(lat),longitude:String(lon),timezone:'auto'};const weather=new URL('https://api.open-meteo.com/v1/forecast');weather.search=new URLSearchParams({...common,current:'temperature_2m,relative_humidity_2m,apparent_temperature',hourly:'temperature_2m,relative_humidity_2m',daily:'temperature_2m_max,temperature_2m_min',forecast_days:'7'});const air=new URL('https://air-quality-api.open-meteo.com/v1/air-quality');air.search=new URLSearchParams({...common,current:'us_aqi,pm2_5,pm10',hourly:'us_aqi,pm2_5,pm10',forecast_days:'3'});return {weather,air};}
export function forecastRows(daily){if(!Array.isArray(daily?.time))return [];return daily.time.map((date,i)=>({date,max:daily.temperature_2m_max?.[i]??null,min:daily.temperature_2m_min?.[i]??null}));}

/** NWS shaded heat index. Conservative prototype input guard. */
export function heatIndex(c,r){
 if(!Number.isFinite(c)||!Number.isFinite(r)||r<0||r>100||c<0||c>43.3)return null;
 const t=c*9/5+32;
 let hi=(t+0.5*(t+61+(t-68)*1.2+r*0.094))/2;
 if(hi>=80){
  if(t<80)return null;
  hi=-42.379+2.04901523*t+10.14333127*r-0.22475541*t*r-0.00683783*t*t-0.05481717*r*r+0.00122874*t*t*r+0.00085282*t*r*r-0.00000199*t*t*r*r;
  if(r<13&&t>=80&&t<=112)hi-=(13-r)/4*Math.sqrt((17-Math.abs(t-95))/17);
  if(r>85&&t>=80&&t<=87)hi+=(r-85)/10*(87-t)/5;
 }
 return (hi-32)*5/9;
}
export function usablePayload(data,kind){
 if(!data||typeof data!=='object'||Array.isArray(data)||data.error)return false;
 const keys=kind==='weather'?['temperature_2m','relative_humidity_2m','apparent_temperature']:['us_aqi','pm2_5','pm10'];
 return keys.some(k=>Number.isFinite(data.current?.[k]))||kind==='weather'&&Array.isArray(data.daily?.time)&&data.daily.time.length>0;
}

export function hourlyRows(hourly,currentTime,keys,limit=24){
 if(!Array.isArray(hourly?.time)||typeof currentTime!=='string')return [];
 return hourly.time.flatMap((time,i)=>typeof time==='string'&&time>=currentTime?[{time,...Object.fromEntries(keys.map(k=>[k,Number.isFinite(hourly[k]?.[i])?hourly[k][i]:null]))}]:[]).slice(0,limit);
}

/** OSM map is opt-in; near Web Mercator poles use an external geographic link only. */
export function mapLinks(lat,lon){
 if(!validCoordinates(lat,lon))return null;
 const l=Math.max(-85,Math.min(85,lat));
 const external=new URL('https://www.openstreetmap.org/');external.search=new URLSearchParams({mlat:String(lat),mlon:String(lon)});external.hash='map=10/'+l+'/'+lon;
 if(Math.abs(lat)>84.8)return {external:external.href,embed:null};
 const west=Math.max(-180,lon-.15),east=Math.min(180,lon+.15),south=lat-.1,north=lat+.1;
 const embed=new URL('https://www.openstreetmap.org/export/embed.html');embed.search=new URLSearchParams({bbox:[west,south,east,north].join(','),layer:'mapnik',marker:[lat,lon].join(',')});
 return {external:external.href,embed:embed.href};
}
export function archiveURL(lat,lon,now=new Date()){
 if(!validCoordinates(lat,lon)||!(now instanceof Date)||!Number.isFinite(now.getTime()))throw new RangeError('Invalid coordinates or date');
 const date=offset=>new Date(now.getTime()-offset*86400000).toISOString().slice(0,10);
 const url=new URL('https://archive-api.open-meteo.com/v1/archive');
 url.search=new URLSearchParams({latitude:String(lat),longitude:String(lon),start_date:date(37),end_date:date(8),timezone:'auto',models:'era5',daily:'temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum'});return url;
}
export function archiveRows(daily){
 if(!Array.isArray(daily?.time))return [];
 const seen=new Set(),finite=v=>Number.isFinite(v)?v:null;
 return daily.time.flatMap((date,i)=>{
  if(typeof date!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(date)||seen.has(date))return [];
  seen.add(date);const rain=finite(daily.precipitation_sum?.[i]);
  return [{date,mean:finite(daily.temperature_2m_mean?.[i]),max:finite(daily.temperature_2m_max?.[i]),min:finite(daily.temperature_2m_min?.[i]),precipitation:rain!==null&&rain>=0?rain:null}];
 }).sort((a,b)=>a.date.localeCompare(b.date));
}
export function archiveSummary(rows){
 const valid=rows.filter(r=>Number.isFinite(r.mean)),rain=rows.filter(r=>Number.isFinite(r.precipitation));
 return {days:rows.length,temperatureDays:valid.length,precipitationDays:rain.length,mean:valid.length?valid.reduce((s,r)=>s+r.mean,0)/valid.length:null,precipitation:rain.length?rain.reduce((s,r)=>s+r.precipitation,0):null};
}
/** Versioned portable report, with explicit source/units and no personal health information. */
export function environmentalReport(state,archive=null){
 if(!state)return null;
 const {weather,air,p,sample,retrieved}=state;
 return {schema:'chi.environmental-report.v1',mode:sample?'synthetic-demo':'modeled-estimates',location:!sample&&validCoordinates(p?.latitude,p?.longitude)?{label:locationLabel(p),latitude:p.latitude,longitude:p.longitude}:null,retrievedUTC:retrieved??null,units:{temperature:'C',humidity:'%',particulates:'µg/m³',precipitation:'mm',aqi:'US AQI'},sources:sample?[]:['https://open-meteo.com/en/docs','https://open-meteo.com/en/docs/air-quality-api',...(archive?['https://open-meteo.com/en/docs/historical-weather-api']:[])],weather:weather?{timezone:weather.timezone??null,current:weather.current??null,daily:forecastRows(weather.daily),shadedHeatIndexC:heatIndex(weather.current?.temperature_2m,weather.current?.relative_humidity_2m)}:null,air:air?{timezone:air.timezone??null,current:air.current??null}:null,archive:!sample&&archive?{model:'ERA5 reanalysis',timezone:archive.timezone??null,rows:archive.rows,summary:archiveSummary(archive.rows)}:null,limitations:['Model estimates are not local measurements.','Not an official warning or clinical assessment.','Thirty days do not establish climate trends.']};
}

export function nasaPowerURL(lat,lon,now=new Date()){
 if(!validCoordinates(lat,lon)||!(now instanceof Date)||!Number.isFinite(now.getTime()))throw new RangeError('Invalid coordinates or date');
 const date=offset=>new Date(now.getTime()-offset*86400000).toISOString().slice(0,10).replaceAll('-','');
 const url=new URL('https://power.larc.nasa.gov/api/temporal/daily/point');
 url.search=new URLSearchParams({latitude:String(lat),longitude:String(lon),start:date(59),end:date(30),community:'AG',parameters:'T2M,RH2M,PRECTOTCORR',format:'JSON','time-standard':'UTC'});
 return url;
}
export function nasaPowerRows(doc,start,end){
 if(!/^\d{8}$/.test(start)||!/^\d{8}$/.test(end)||start>end)return [];
 const series=doc?.properties?.parameter;
 if(!series||typeof series!=='object')return [];
 const fill=doc?.header?.fill_value;
 const valid=(v,min,max)=>Number.isFinite(v)&&v!==fill&&v>=min&&v<=max?v:null;
 const expected={T2M:['C','°C'],RH2M:['%'],PRECTOTCORR:['mm/day']};
 const read=(k,d,min,max)=>expected[k].includes(doc?.parameters?.[k]?.units)?valid(series[k]?.[d],min,max):null;
 const dates=new Set(Object.keys(expected).flatMap(k=>Object.keys(series[k]??{})));
 return [...dates].filter(d=>/^\d{8}$/.test(d)&&d>=start&&d<=end).sort().map(d=>({date:d.slice(0,4)+'-'+d.slice(4,6)+'-'+d.slice(6,8),temperature:read('T2M',d,-100,80),humidity:read('RH2M',d,0,100),rain:read('PRECTOTCORR',d,0,2000)}));
}
export function chartSeries(rows,keys,unit='C'){
 const tempKeys=new Set(['temperature_2m','min','max','mean','temperature','heat','gfs_global','icon_global','ecmwf_ifs025']);
 const result=[rows.map((_,i)=>i)];
 for(const key of keys)result.push(rows.map(row=>Number.isFinite(row[key])?(unit==='F'&&tempKeys.has(key)?row[key]*9/5+32:row[key]):null));
 return result;
}

/** Named global model comparison: common UTC valid time, not a probabilistic ensemble. */
export const COMPARISON_MODELS=Object.freeze(['gfs_global','icon_global','ecmwf_ifs025']);
export function comparisonRequests(lat,lon,now=new Date()){
 if(!validCoordinates(lat,lon)||!(now instanceof Date)||!Number.isFinite(now.getTime()))throw new RangeError('Invalid coordinates or date');
 const first=Math.ceil(now.getTime()/3600000)*3600;
 const times=Array.from({length:24},(_,i)=>first+i*3600);
 const stamp=t=>new Date(t*1000).toISOString().slice(0,16);
 const urls=Object.fromEntries(COMPARISON_MODELS.map(model=>{
  const u=new URL('https://api.open-meteo.com/v1/forecast');
  u.search=new URLSearchParams({latitude:String(lat),longitude:String(lon),models:model,hourly:'temperature_2m',temperature_unit:'celsius',timezone:'GMT',timeformat:'unixtime',start_hour:stamp(times[0]),end_hour:stamp(times.at(-1))});
  return [model,u];
 }));
 return {times,urls};
}
export function comparisonRows(documents,times){
 if(!Array.isArray(times)||times.length!==24||times.some((t,i)=>!Number.isSafeInteger(t)||(i&&t!==times[i-1]+3600)))throw new RangeError('Invalid UTC grid');
 const allowed=new Set(times), maps={};
 for(const model of COMPARISON_MODELS){
  const d=documents?.[model],h=d?.hourly,m=new Map(),duplicates=new Set();
  if(d?.utc_offset_seconds===0&&d?.hourly_units?.temperature_2m==='°C'&&Array.isArray(h?.time)&&Array.isArray(h.temperature_2m)){
   h.time.slice(0,96).forEach((t,i)=>{
    if(!allowed.has(t))return;
    if(m.has(t)){duplicates.add(t);return;}
    const v=h.temperature_2m[i];m.set(t,Number.isFinite(v)&&v>=-100&&v<=80?v:null);
   });
  }
  for(const t of duplicates)m.delete(t);
  maps[model]=m;
 }
 return times.map(timestamp=>{
  const values=Object.fromEntries(COMPARISON_MODELS.map(k=>[k,maps[k].get(timestamp)??null]));
  const finite=Object.values(values).filter(Number.isFinite);
  return {time:new Date(timestamp*1000).toISOString(),...values,availableModels:finite.length,min:finite.length>=2?Math.min(...finite):null,max:finite.length>=2?Math.max(...finite):null,spread:finite.length>=2?Math.max(...finite)-Math.min(...finite):null};
 });
}
export function comparisonCoverage(rows){
 return {hours:rows.length,comparableHours:rows.filter(r=>r.availableModels>=2).length,allModelsHours:rows.filter(r=>r.availableModels===3).length,modelHours:Object.fromEntries(COMPARISON_MODELS.map(k=>[k,rows.filter(r=>Number.isFinite(r[k])).length]))};
}
export function dataProvenance(state){
 if(!state)return [];
 const entries=[];
 for(const [key,d] of [['weather',state.weather],['air',state.air]]){
  if(!d)continue;
  entries.push({dataset:key,source:state.sample?'Synthetic fixture':key==='weather'?'Open-Meteo weather forecast':'Open-Meteo / CAMS air quality',type:state.sample?'synthetic':'modeled-estimate',validTime:typeof d.current?.time==='string'?d.current.time:null,timeZone:typeof d.timezone==='string'?d.timezone:null,retrievedUTC:state.sample?null:state.retrieved??null,modelIssueTime:null,nativeResolution:null});
 }
 return entries;
}
