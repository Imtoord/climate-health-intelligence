/** Fixed-baseline sensitivity analysis; not a projection or health model. */
export function environmentalScenarios(input){
 const check=(ok,msg)=>{if(!ok)throw Error(msg);};
 const label=v=>typeof v==='string'&&v.length>0&&v.length<=200&&v.trim()===v;
 const bounded=(v,min,max)=>typeof v==='number'&&Number.isFinite(v)&&v>=min&&v<=max;
 const stamp=(y,m)=>`${y}-${String(m).padStart(2,'0')}`;
 const {mode,site,baselineYear,asOf,sources,rows,scenarios}=input??{};
 check(input?.schema==='chi.environmental-sensitivity-input.v1'&&['synthetic','research-input'].includes(mode),'Invalid sensitivity input');
 check(Number.isInteger(baselineYear)&&baselineYear>=1900&&baselineYear<=2100,'Invalid baseline year');
 check(typeof asOf==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(asOf)&&Number.isFinite(Date.parse(asOf+'T00:00:00Z'))&&new Date(asOf+'T00:00:00Z').toISOString().slice(0,10)===asOf&&asOf.slice(0,7)>stamp(baselineYear,12),'Baseline year must be completed as of input date');
 check(site&&label(site.id)&&label(site.spatialSupport),'Invalid site');
 const specs={temperature:{variable:'temperature_2m',units:'degC',min:-100,max:80},pm25:{variable:'pm2_5',units:'ug/m3',min:0,max:10000}};
 const cleanSources={};
 for(const [key,spec] of Object.entries(specs)){
  const s=sources?.[key];
  check(s&&s.variable===spec.variable&&s.units===spec.units&&s.timeSupport==='UTC-calendar-month-mean'&&s.spatialSupport===site.spatialSupport&&label(s.dataset)&&label(s.version)&&label(s.license)&&['synthetic','station','reanalysis','modeled'].includes(s.type)&&(s.type==='synthetic')===(mode==='synthetic'),'Invalid source metadata: '+key);
  cleanSources[key]={variable:s.variable,units:s.units,timeSupport:s.timeSupport,spatialSupport:s.spatialSupport,dataset:s.dataset,version:s.version,license:s.license,type:s.type};
 }
 check(Array.isArray(rows)&&rows.length<=12,'Invalid baseline rows');
 const data=new Map();
 for(const r of rows){
  check(r&&typeof r.month==='string'&&r.month.startsWith(baselineYear+'-')&&/^\d{4}-(0[1-9]|1[0-2])$/.test(r.month)&&!data.has(r.month),'Invalid or duplicate baseline month');
  for(const [key,spec] of Object.entries(specs))check(r[key]===null||bounded(r[key],spec.min,spec.max),'Invalid baseline value: '+key);
  data.set(r.month,{temperature:r.temperature,pm25:r.pm25});
 }
 check(Array.isArray(scenarios)&&scenarios.length>=1&&scenarios.length<=5,'Select one to five sensitivity cases');
 const ids=new Set();
 const assumptions=scenarios.map(s=>{
  check(s&&typeof s.id==='string'&&/^[a-zA-Z0-9_-]{1,40}$/.test(s.id)&&!ids.has(s.id)&&label(s.label)&&bounded(s.temperatureDeltaC,-10,10)&&bounded(s.pm25ChangePercent,-100,100),'Invalid or duplicate sensitivity case');
  ids.add(s.id);
  return {id:s.id,label:s.label,temperatureDeltaC:s.temperatureDeltaC,pm25ChangePercent:s.pm25ChangePercent};
 });
 const baseline=Array.from({length:12},(_,i)=>{const month=stamp(baselineYear,i+1),r=data.get(month);return {month,days:new Date(Date.UTC(baselineYear,i+1,0)).getUTCDate(),temperature:r?.temperature??null,pm25:r?.pm25??null};});
 const summarize=series=>Object.fromEntries(Object.keys(specs).map(key=>{
  const valid=series.filter(r=>Number.isFinite(r[key]));
  return [key,{validMonths:valid.length,expectedMonths:12,mean:valid.length===12?valid.reduce((sum,r)=>sum+r[key]*r.days,0)/valid.reduce((sum,r)=>sum+r.days,0):null}];
 }));
 const baselineAnnual=summarize(baseline);
 const cases=assumptions.map(a=>{
  const monthly=baseline.map(r=>{
   const temperature=r.temperature===null?null:r.temperature+a.temperatureDeltaC;
   const pm25=r.pm25===null?null:r.pm25*(1+a.pm25ChangePercent/100);
   check(temperature===null||bounded(temperature,specs.temperature.min,specs.temperature.max),'Perturbed temperature outside supported input bounds');
   check(pm25===null||bounded(pm25,specs.pm25.min,specs.pm25.max),'Perturbed PM2.5 outside supported input bounds');
   return {month:r.month,days:r.days,temperature,pm25};
  });
  const annual=summarize(monthly);
  for(const key of Object.keys(specs))annual[key].difference=annual[key].mean===null||baselineAnnual[key].mean===null?null:annual[key].mean-baselineAnnual[key].mean;
  return {...a,monthly,annual};
 });
 return {schema:'chi.environmental-sensitivity.v1',kind:'hypothetical-sensitivity-not-projection',mode,site:{id:site.id,spatialSupport:site.spatialSupport},baselineYear,asOf,sources:cleanSources,baseline:{monthly:baseline,annual:baselineAnnual},cases,limitations:'Arithmetic sensitivity only: uniform additive temperature perturbation and uniform proportional PM2.5 perturbation on a fixed baseline calendar year. Bounds are product guards, not scientific likelihood ranges. No coupled physics, future dates, emissions pathway, SSP/CMIP6 projection, probability, AQI, exposure, health outcome, regulatory compliance or causal intervention effect. Metadata and monthly completeness are operator-attested, not independently verified. Annual means require all twelve valid months per variable; missing values remain null.'};
}
