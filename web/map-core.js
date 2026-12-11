import {validCoordinates,temperature} from './core.js';
export const MAP_LAYERS=Object.freeze(['temperature','aqi']);
export function mapPoint(state,layer){
 if(!state||state.sample||!validCoordinates(state.p?.latitude,state.p?.longitude)||!MAP_LAYERS.includes(layer))return null;
 const d=layer==='temperature'?state.weather:state.air;
 const v=layer==='temperature'?d?.current?.temperature_2m:d?.current?.us_aqi;
 const value=Number.isFinite(v)&&(layer==='temperature'?v>=-100&&v<=80:v>=0&&v<=10000)?v:null;
 return {latitude:state.p.latitude,longitude:state.p.longitude,value,layer,validTime:d?.current?.time??null,timezone:d?.timezone??null,source:layer==='temperature'?'Open-Meteo':'Open-Meteo / CAMS'};
}
export function mapValue(point,unit='C'){
 if(!point||point.value===null)return '—';
 return point.layer==='temperature'?temperature(point.value,unit):String(point.value)+' US AQI';
}
export function project(lon,lat){return [(lon+180)*2,(90-lat)*2];}
export function landPath(geometry){
 if(!geometry||!['Polygon','MultiPolygon'].includes(geometry.type))return '';
 const polys=geometry.type==='Polygon'?[geometry.coordinates]:geometry.coordinates;
 return polys.flatMap(p=>p.map(r=>r.map(([x,y],i)=>{const [a,b]=project(x,y);return (i?'L':'M')+a.toFixed(2)+' '+b.toFixed(2);}).join(' ')+' Z')).join(' ');
}
export function pointGeoJSON(point){
 return {type:'FeatureCollection',features:point?[{type:'Feature',geometry:{type:'Point',coordinates:[point.longitude,point.latitude]},properties:{available:point.value!==null}}]:[]};
}
