/** Offline, operator-attested matched model summary. */
export function climateProjection(input){
 const check=(ok,msg)=>{if(!ok)throw Error(msg);};
 const label=v=>typeof v==='string'&&v.length>=1&&v.length<=240&&v.trim()===v;
 const token=v=>typeof v==='string'&&/^[A-Za-z0-9_.-]{1,100}$/.test(v);
 const stamp=(y,m)=>`${y}-${String(m).padStart(2,'0')}`;
 const {mode,experiment,target,region,members}=input??{};
 const periods={'near':[2021,2040],'mid':[2041,2060],'long':[2081,2100]};
 check(input?.schema==='chi.climate-projection-input.v1'&&['synthetic','research-input'].includes(mode)&&input.variable==='tas'&&input.table==='Amon'&&input.units==='K','Invalid projection contract');
 check((mode==='synthetic'?experiment==='fictional-scenario':['ssp119','ssp126','ssp245','ssp370','ssp585'].includes(experiment))&&Object.hasOwn(periods,target),'Invalid scenario or target');
 check(region&&label(region.id)&&label(region.spatialSupport)&&label(region.aggregationMethod),'Invalid declared spatial support');
 check(Array.isArray(members)&&members.length>=1&&members.length<=10,'Select one to ten models');
 const ids=new Set(),[start,end]=periods[target];
 function summarize(rows,a,b,calendar){
  check(Array.isArray(rows)&&rows.length<=(b-a+1)*12,'Invalid monthly series size');
  const data=new Map();
  for(const r of rows){
   check(r&&typeof r.month==='string'&&/^\d{4}-(0[1-9]|1[0-2])$/.test(r.month)&&r.month>=stamp(a,1)&&r.month<=stamp(b,12)&&!data.has(r.month)&&(r.valueK===null||typeof r.valueK==='number'&&Number.isFinite(r.valueK)&&r.valueK>=173.15&&r.valueK<=353.15),'Invalid monthly row');
   data.set(r.month,r.valueK);
  }
  let sum=0,days=0,validMonths=0;
  for(let y=a;y<=b;y++)for(let m=1;m<=12;m++){
   const v=data.get(stamp(y,m));
   const d=calendar==='360_day'?30:['noleap','365_day'].includes(calendar)&&m===2?28:new Date(Date.UTC(y,m,0)).getUTCDate();
   if(Number.isFinite(v)){sum+=v*d;days+=d;validMonths++;}
  }
  const expectedMonths=(b-a+1)*12;
  return {validMonths,expectedMonths,meanK:validMonths===expectedMonths?sum/days:null,validDays:days};
 }
 const models=members.map(m=>{
  check(m&&token(m.sourceId)&&!ids.has(m.sourceId)&&token(m.variantLabel)&&/^r[0-9]+i[0-9]+p[0-9]+f[0-9]+$/.test(m.variantLabel)&&token(m.gridLabel)&&['360_day','noleap','365_day','standard','gregorian','proleptic_gregorian'].includes(m.calendar),'Invalid or repeated model');
  check(m.historicalExperiment==='historical'&&m.scenarioExperiment===experiment&&m.parentSourceId===m.sourceId&&m.parentVariantLabel===m.variantLabel&&m.historicalGridLabel===m.gridLabel&&m.historicalCalendar===m.calendar&&m.spatialSupport===region.spatialSupport&&m.aggregationMethod===region.aggregationMethod,'Unmatched model lineage or spatial method');
  check(label(m.historicalVersion)&&label(m.scenarioVersion)&&label(m.historicalDataset)&&label(m.scenarioDataset)&&label(m.historicalLicense)&&label(m.scenarioLicense)&&(mode==='synthetic'?m.sourceId.startsWith('fictional-')&&m.historicalLicense==='synthetic'&&m.scenarioLicense==='synthetic':!m.sourceId.startsWith('fictional-')&&m.historicalLicense!=='synthetic'&&m.scenarioLicense!=='synthetic'),'Invalid provenance');
  ids.add(m.sourceId);
  const historical=summarize(m.historical,1995,2014,m.calendar),scenario=summarize(m.scenario,start,end,m.calendar);
  return {sourceId:m.sourceId,variantLabel:m.variantLabel,gridLabel:m.gridLabel,calendar:m.calendar,historicalExperiment:m.historicalExperiment,scenarioExperiment:m.scenarioExperiment,parentSourceId:m.parentSourceId,parentVariantLabel:m.parentVariantLabel,historicalVersion:m.historicalVersion,scenarioVersion:m.scenarioVersion,historicalDataset:m.historicalDataset,scenarioDataset:m.scenarioDataset,historicalLicense:m.historicalLicense,scenarioLicense:m.scenarioLicense,historical,scenario,changeC:historical.meanK===null||scenario.meanK===null?null:scenario.meanK-historical.meanK};
 });
 const complete=models.filter(m=>m.changeC!==null);
 const changes=complete.map(m=>m.changeC).sort((a,b)=>a-b);
 const n=changes.length,mid=Math.floor(n/2);
 const summary=n===models.length&&n>=2?{modelCount:n,minimumC:changes[0],maximumC:changes[n-1],medianC:n%2?changes[mid]:(changes[mid-1]+changes[mid])/2,equalModelMeanC:changes.reduce((s,v)=>s+v,0)/n}:null;
 return {schema:'chi.climate-projection.v1',kind:mode==='synthetic'?'fictional-fixture-not-projection':'operator-attested-conditional-model-summary',mode,experiment,variable:'tas',table:'Amon',units:'K',changeUnits:'degC',region:{id:region.id,spatialSupport:region.spatialSupport,aggregationMethod:region.aggregationMethod},baseline:{start:1995,end:2014},target:{name:target,start,end},models,requestedModels:models.length,completeModels:n,summary,limitations:'Operator-attested monthly area aggregates; no file-level provenance, spatial alignment, model independence, time bounds or branch lineage independently verified. Calendar-day weighted full 20-year windows; no imputation. One declared member per source; descriptive equal-model statistics only when all selected models are complete and at least two are available. Range is not a confidence interval or assessed IPCC projection. No probability, bias correction, downscaling, forecast, attribution or health inference.'};
}
