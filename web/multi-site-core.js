import {climateHistory} from './climate-history-core.js';
import {syntheticClimateInput} from './climate-history-view.js';
function check(ok){if(!ok)throw Error('Incompatible climate inputs');}
export function compareSites(inputs){
 check(Array.isArray(inputs)&&inputs.length>=2&&inputs.length<=5);
 const sites=inputs.map(climateHistory),ref=sites[0];
 check(new Set(sites.map(s=>s.site.id)).size===sites.length);
 for(const s of sites){
  check(['mode','variable','units','timeSupport','asOf','start','end'].every(k=>s[k]===ref[k]));
  check(['dataset','version','license','type'].every(k=>s.source[k]===ref.source[k])&&s.site.spatialSupport===ref.site.spatialSupport);
 }
 const months=ref.rows.map((row,i)=>{
  const values=sites.map(s=>({siteId:s.site.id,valueC:s.rows[i].valueC,baselineC:s.rows[i].baselineC,anomalyC:s.rows[i].anomalyC}));
  return {month:row.month,days:row.days,common:values.every(v=>Number.isFinite(v.anomalyC)),values};
 });
 const annual=ref.annual.map(a=>{
  const rows=months.filter(r=>r.month.startsWith(String(a.year)+'-'));
  const paired=rows.filter(r=>r.common),complete=rows.length===12&&paired.length===12;
  const days=paired.reduce((n,r)=>n+r.days,0);
  const values=sites.map((s,i)=>({siteId:s.site.id,meanC:complete?paired.reduce((n,r)=>n+r.days*r.values[i].valueC,0)/days:null,anomalyC:complete?paired.reduce((n,r)=>n+r.days*r.values[i].anomalyC,0)/days:null}));
  return {year:a.year,requestedMonths:rows.length,commonMonths:paired.length,values};
 });
 return {schema:'chi.multi-site-climate.v1',mode:ref.mode,variable:ref.variable,units:ref.units,timeSupport:ref.timeSupport,source:ref.source,spatialSupport:ref.site.spatialSupport,asOf:ref.asOf,start:ref.start,end:ref.end,baseline:ref.baseline,sites:sites.map(s=>({id:s.site.id,normals:s.normals})),months,annual,limitations:'Each site uses its own 1991–2020 monthly reference. Only common paired months support comparison; annual comparison requires twelve common months. Source and spatial support are operator-attested; no geographic verification, trends, rankings or health inference.'};
}
export function syntheticSites(){
 return [0,1,2].map(i=>{
  const input=syntheticClimateInput();input.site.id='fictional-site-'+(i+1);
  input.rows=input.rows.map(r=>({month:r.month,value:r.value===null?(i===0?null:20+i):r.value+i*4+(r.month>='2021-01'?i*.5:0)}));
  return input;
 });
}
