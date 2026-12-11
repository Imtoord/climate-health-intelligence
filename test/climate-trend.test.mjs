import test from 'node:test';
import {climateTrend} from '../research/climate_trend_core.mjs';
function fixture(n=30,slope=.04){
 const rows=[];
 for(let y=1991;y<1991+n;y++)for(let m=1;m<=12;m++)rows.push({month:`${y}-${String(m).padStart(2,'0')}`,value:15+(y-1991)*slope});
 return {schema:'chi.climate-trend-input.v1',mode:'synthetic',variable:'temperature_2m',units:'degC',timeSupport:'UTC-calendar-month-mean',site:{id:'fictional-site',spatialSupport:'synthetic cell'},source:{dataset:'fixture',version:'1',license:'synthetic',type:'synthetic'},startYear:1991,endYear:1990+n,asOf:`${1991+n}-01-01`,rows};
}
test("known positive and negative trends and in-range fit", ()=>{for(const slope of [.04,-.03]){const r=climateTrend(fixture(30,slope));if(r.status!=='descriptive-fit'||Math.abs(r.fit.slopeCPerDecade-10*slope)>1e-10||Math.abs(r.fit.fittedChangeC-29*slope)>1e-10||r.fit.fitted.length!==30||r.fit.fitted[29].year!==2020||Math.abs(r.fit.rSquared-1)>1e-10)throw Error('incorrect fit');}});
test("constant series", ()=>{const r=climateTrend(fixture(30,0));if(r.fit.slopeCPerYear!==0||r.fit.rSquared!==null)throw Error('constant series');});
test("insufficient time window", ()=>{const r=climateTrend(fixture(29));if(r.fit!==null||!r.reasons.includes('window-shorter-than-30-years'))throw Error('short period');});
test("missing and null values remain missing", ()=>{const d=fixture();d.rows=d.rows.filter(r=>r.month!=='2000-02');d.rows.find(r=>r.month==='2010-01').value=null;const r=climateTrend(d);if(r.fit!==null||r.completeYears!==28||r.annual.find(a=>a.year===2000).meanC!==null||!r.reasons.includes('incomplete-annual-series'))throw Error('missingness');});
test("day weighting includes leap years", ()=>{const d=fixture(30,0);d.rows.forEach(r=>r.value=r.month.endsWith('-02')?10:0);const r=climateTrend(d);if(Math.abs(r.annual.find(a=>a.year===2000).meanC-290/366)>1e-10||Math.abs(r.annual.find(a=>a.year===2001).meanC-280/365)>1e-10)throw Error('weighting');});
test("reject invalid metadata, calendar, duplicate, nonfinite and outside-window rows", ()=>{const edits=[d=>d.units='K',d=>d.asOf='2020-12-31',d=>d.asOf='2021-02-30',d=>d.source.type='station',d=>d.rows[0].month='1991-13',d=>d.rows[0].month='1990-12',d=>d.rows[0].value=Infinity,d=>d.rows[0]=d.rows[1],d=>d.site.id='',d=>d.startYear=1900];for(const edit of edits){const d=fixture();edit(d);let rejected=false;try{climateTrend(d)}catch{rejected=true}if(!rejected)throw Error('invalid input accepted');}});
