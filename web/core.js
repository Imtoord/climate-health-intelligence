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
