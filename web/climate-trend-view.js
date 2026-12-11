/** Fictional data and chart adapters; scientific logic stays in the shared core. */
export function syntheticTrendInput(){
 const rows=[];
 for(let year=1991;year<=2025;year++)for(let m=1;m<=12;m++)rows.push({month:year+'-'+String(m).padStart(2,'0'),value:18+(year-1991)*.035+.15*Math.sin((year-1991)*1.8)});
 return {schema:'chi.climate-trend-input.v1',mode:'synthetic',variable:'temperature_2m',units:'degC',timeSupport:'UTC-calendar-month-mean',site:{id:'fictional-trend-site',spatialSupport:'synthetic grid cell'},source:{dataset:'synthetic annual variation fixture',version:'1',license:'synthetic',type:'synthetic'},startYear:1991,endYear:2025,asOf:'2026-01-01',rows};
}
export function trendChartRows(report){
 const fit=new Map((report.fit?.fitted??[]).map(r=>[r.year,r.valueC]));
 return report.annual.map(a=>({year:a.year,mean:a.meanC,temperature:fit.get(a.year)??null}));
}
