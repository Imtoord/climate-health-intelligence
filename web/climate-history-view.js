/** Pure presentation helpers. Synthetic data never represent a real site. */
export function syntheticClimateInput(){
 const rows=[];
 for(let year=1991;year<=2020;year++)for(let m=1;m<=12;m++)rows.push({month:year+'-'+String(m).padStart(2,'0'),value:18+8*Math.sin((m-4)*Math.PI/6)});
 for(let year=2021;year<=2025;year++)for(let m=1;m<=12;m++)rows.push({month:year+'-'+String(m).padStart(2,'0'),value:year===2023&&m===7?null:18+8*Math.sin((m-4)*Math.PI/6)+(year-2020)*.25});
 return {schema:'chi.climate-monthly-input.v1',mode:'synthetic',variable:'temperature_2m',units:'degC',timeSupport:'UTC-calendar-month-mean',site:{id:'fictional-climate-site',spatialSupport:'synthetic grid cell'},source:{dataset:'synthetic monthly fixture',version:'1',license:'synthetic',type:'synthetic'},asOf:'2026-01-01',start:'2021-01',end:'2025-12',rows};
}
export function displayTemperature(value,unit,difference=false){
 if(!['C','F'].includes(unit))throw Error('Invalid display unit');
 if(value===null)return null;
 if(!Number.isFinite(value))throw Error('Invalid temperature');
 return unit==='F'?value*1.8+(difference?0:32):value;
}
export function climateYear(report,year){
 if(!Number.isSafeInteger(year)||!report.annual.some(r=>r.year===year))throw Error('Invalid year');
 const rows=report.rows.filter(r=>r.month.startsWith(String(year)+'-'));
 const scale=Math.max(1,...rows.filter(r=>r.anomalyC!==null).map(r=>Math.abs(r.anomalyC)));
 return {rows,annual:report.annual.find(r=>r.year===year),scale};
}
