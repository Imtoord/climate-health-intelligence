/** Fictional baseline and sensitivity cases. */
export function syntheticScenarioInput(){
 const site={id:'fictional-sensitivity-site',spatialSupport:'synthetic grid cell'};
 const source={dataset:'synthetic monthly sensitivity fixture',version:'1',license:'synthetic',type:'synthetic',spatialSupport:site.spatialSupport,timeSupport:'UTC-calendar-month-mean'};
 return {schema:'chi.environmental-sensitivity-input.v1',mode:'synthetic',site,baselineYear:2024,asOf:'2025-01-01',sources:{temperature:{...source,variable:'temperature_2m',units:'degC'},pm25:{...source,variable:'pm2_5',units:'ug/m3'}},rows:Array.from({length:12},(_,i)=>({month:'2024-'+String(i+1).padStart(2,'0'),temperature:20,pm25:20})),scenarios:[{id:'unchanged',label:'Unchanged',temperatureDeltaC:0,pm25ChangePercent:0},{id:'warmer',label:'Warmer / lower PM2.5',temperatureDeltaC:2,pm25ChangePercent:-25},{id:'cooler',label:'Cooler / higher PM2.5',temperatureDeltaC:-1,pm25ChangePercent:25}]};
}

export function scenarioDraft(cases){
 return cases.map(c=>({id:c.id,label:c.label,temperatureDeltaC:String(c.temperatureDeltaC),pm25ChangePercent:String(c.pm25ChangePercent)}));
}
export function scenarioAssumptions(drafts){
 const numeric=v=>{if(typeof v!=='string'||!v.trim()||!Number.isFinite(Number(v)))throw Error('Invalid assumption');return Number(v);};
 return drafts.map(d=>({id:d.id,label:d.label,temperatureDeltaC:numeric(d.temperatureDeltaC),pm25ChangePercent:numeric(d.pm25ChangePercent)}));
}
export function scenarioSeries(report,id){
 const c=report.cases.find(c=>c.id===id);
 if(!c)throw Error('Unknown case');
 return report.baseline.monthly.map((b,i)=>({month:b.month,mean:b.temperature,temperature:c.monthly[i].temperature,baselinePM:b.pm25,casePM:c.monthly[i].pm25}));
}
export function newScenarioDraft(drafts,label){
 if(drafts.length>=5)throw Error('Too many cases');
 let n=1;while(drafts.some(d=>d.id==='case-'+n))n++;
 return {id:'case-'+n,label,temperatureDeltaC:'0',pm25ChangePercent:'0'};
}
