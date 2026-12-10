/** Local monthly temperature research; no provider calls or trend inference. */
const text=v=>typeof v==='string'&&v.trim()===v&&v.length>0&&v.length<=200;
const validMonth=v=>typeof v==='string'&&/^(19[0-9]{2}|20[0-9]{2}|2100)-(0[1-9]|1[0-2])$/.test(v);
const validDate=v=>typeof v==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(v)&&Number.isFinite(Date.parse(v+'T00:00:00Z'))&&new Date(v+'T00:00:00Z').toISOString().slice(0,10)===v;
const month=(y,m)=>String(y)+'-'+String(m).padStart(2,'0');
const mean=values=>values.reduce((a,b)=>a+b,0)/values.length;
const days=(y,m)=>new Date(Date.UTC(y,m,0)).getUTCDate();
function check(v){if(!v)throw new Error('Invalid monthly climate input');}
export function climateHistory(input){
 check(input&&typeof input==='object'&&input.schema==='chi.climate-monthly-input.v1'&&['synthetic','research-input'].includes(input.mode)&&input.variable==='temperature_2m'&&input.units==='degC'&&input.timeSupport==='UTC-calendar-month-mean');
 const site=input.site,source=input.source;
 check(site&&text(site.id)&&text(site.spatialSupport)&&source&&text(source.dataset)&&text(source.version)&&text(source.license)&&['synthetic','station','reanalysis'].includes(source.type)&&(source.type==='synthetic')===(input.mode==='synthetic'));
 check(validDate(input.asOf)&&validMonth(input.start)&&validMonth(input.end)&&input.start>='2021-01'&&input.start<=input.end&&input.end<input.asOf.slice(0,7));
 const first=Number(input.start.slice(0,4)),last=Number(input.end.slice(0,4));
 check(last-first<=49&&Array.isArray(input.rows)&&input.rows.length<=960);
 const map=new Map();
 for(const r of input.rows){
  check(r&&validMonth(r.month)&&r.month>='1991-01'&&r.month<=input.end&&!map.has(r.month)&&(r.value===null||Number.isFinite(r.value)&&r.value>=-100&&r.value<=80));
  map.set(r.month,r.value);
 }
 const normals=Array.from({length:12},(_,i)=>{
  const values=Array.from({length:30},(_,j)=>map.get(month(1991+j,i+1))).filter(Number.isFinite);
  return {month:i+1,validYears:values.length,expectedYears:30,meanC:values.length===30?mean(values):null};
 });
 const rows=[];
 for(let y=first;y<=last;y++)for(let m=1;m<=12;m++){
  const stamp=month(y,m);if(stamp<input.start||stamp>input.end)continue;
  const value=map.get(stamp)??null,normal=normals[m-1].meanC;
  rows.push({month:stamp,days:days(y,m),valueC:value,baselineC:normal,anomalyC:value===null||normal===null?null:value-normal});
 }
 const annual=[];
 for(let y=first;y<=last;y++){
  const subset=rows.filter(r=>r.month.startsWith(String(y)+'-'));
  const valid=subset.filter(r=>Number.isFinite(r.anomalyC));
  const complete=subset.length===12&&valid.length===12;
  const weight=k=>complete?subset.reduce((sum,r)=>sum+r[k]*r.days,0)/subset.reduce((sum,r)=>sum+r.days,0):null;
  annual.push({year:y,requestedMonths:subset.length,pairedMonths:valid.length,meanC:weight('valueC'),matchedBaselineC:weight('baselineC'),anomalyC:weight('anomalyC')});
 }
 return {schema:'chi.climate-history.v1',mode:input.mode,variable:'temperature_2m',units:'degC',timeSupport:input.timeSupport,site:{id:site.id,spatialSupport:site.spatialSupport},source:{dataset:source.dataset,version:source.version,license:source.license,type:source.type},asOf:input.asOf,start:input.start,end:input.end,baseline:{start:'1991-01',end:'2020-12',policy:'all-30-years-required-per-calendar-month'},normals,rows,annual,limitations:'Operator-attested monthly means. Fixed same-calendar-month reference, not a certified WMO normal. Annual values require all 12 paired months and use target-year day weights. No trend, forecast, causal attribution or health inference.'};
}
