/** Offline descriptive climate trend; no inference or provider access. */
export function climateTrend(input){
 const check=(ok,message)=>{if(!ok)throw new Error(message);};
 const label=v=>typeof v==='string'&&v.length>0&&v.length<=200&&v===v.trim();
 const year=v=>Number.isInteger(v)&&v>=1900&&v<=2100;
 const stamp=(y,m)=>`${y}-${String(m).padStart(2,'0')}`;
 const avg=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
 check(input&&input.schema==='chi.climate-trend-input.v1'&&['synthetic','research-input'].includes(input.mode)&&input.variable==='temperature_2m'&&input.units==='degC'&&input.timeSupport==='UTC-calendar-month-mean','Invalid trend input contract');
 const {startYear,endYear,asOf,site,source}=input;
 check(year(startYear)&&year(endYear)&&endYear>=startYear&&endYear-startYear+1<=100,'Invalid trend period');
 check(typeof asOf==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(asOf)&&Number.isFinite(Date.parse(asOf+'T00:00:00Z'))&&new Date(asOf+'T00:00:00Z').toISOString().slice(0,10)===asOf&&stamp(endYear,12)<asOf.slice(0,7),'Invalid as-of or incomplete final year');
 check(site&&label(site.id)&&label(site.spatialSupport)&&source&&label(source.dataset)&&label(source.version)&&label(source.license)&&['synthetic','station','reanalysis'].includes(source.type)&&(source.type==='synthetic')===(input.mode==='synthetic'),'Invalid source or site');
 check(Array.isArray(input.rows)&&input.rows.length<=(endYear-startYear+1)*12,'Invalid monthly series size');
 const data=new Map();
 for(const r of input.rows){
  check(r&&typeof r.month==='string'&&/^\d{4}-(0[1-9]|1[0-2])$/.test(r.month)&&r.month>=stamp(startYear,1)&&r.month<=stamp(endYear,12)&&!data.has(r.month)&&(r.value===null||Number.isFinite(r.value)&&r.value>=-100&&r.value<=80),'Invalid or duplicate monthly row');
  data.set(r.month,r.value);
 }
 const annual=[];
 for(let y=startYear;y<=endYear;y++){
  let weighted=0,days=0,validMonths=0;
  for(let m=1;m<=12;m++){
   const value=data.get(stamp(y,m)),d=new Date(Date.UTC(y,m,0)).getUTCDate();
   if(Number.isFinite(value)){weighted+=d*value;days+=d;validMonths++;}
  }
  annual.push({year:y,validMonths,meanC:validMonths===12?weighted/days:null});
 }
 const completeYears=annual.filter(a=>a.meanC!==null).length;
 const reasons=[];
 if(annual.length<30)reasons.push('window-shorter-than-30-years');
 if(completeYears!==annual.length)reasons.push('incomplete-annual-series');
 let fit=null;
 if(!reasons.length){
  const x=annual.map(a=>a.year-startYear),y=annual.map(a=>a.meanC);
  const mx=avg(x),my=avg(y);
  const xx=x.reduce((sum,v)=>sum+(v-mx)**2,0);
  const slope=x.reduce((sum,v,i)=>sum+(v-mx)*(y[i]-my),0)/xx;
  const intercept=my-slope*mx;
  const fitted=x.map((v,i)=>({year:annual[i].year,valueC:intercept+slope*v}));
  const total=y.reduce((sum,v)=>sum+(v-my)**2,0);
  const residual=y.reduce((sum,v,i)=>sum+(v-fitted[i].valueC)**2,0);
  fit={method:'ordinary-least-squares',slopeCPerYear:slope,slopeCPerDecade:10*slope,fittedChangeC:slope*(endYear-startYear),fittedStartC:intercept,rSquared:total===0?null:Math.max(0,Math.min(1,1-residual/total)),fitted};
 }
 return {schema:'chi.climate-trend.v1',mode:input.mode,variable:input.variable,units:input.units,timeSupport:input.timeSupport,site:{id:site.id,spatialSupport:site.spatialSupport},source:{dataset:source.dataset,version:source.version,license:source.license,type:source.type},asOf,startYear,endYear,requestedYears:annual.length,completeYears,annual,status:fit?'descriptive-fit':'insufficient-data',reasons,fit,limitations:'Operator-attested monthly means; no source or homogeneity verification. CHI requires at least 30 consecutive complete annual means as a conservative product policy, not a universal scientific rule. OLS is descriptive over this selected period only; no significance, confidence interval, extrapolation, attribution, geographic generalization or health inference. Serial dependence and structural breaks are not assessed.'};
}
