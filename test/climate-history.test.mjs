import test from 'node:test';
import assert from 'node:assert/strict';
import {climateHistory} from '../web/climate-history-core.js';
function fixture(){
 const rows=[];
 for(let y=1991;y<=2020;y++)for(let m=1;m<=12;m++)rows.push({month:y+'-'+String(m).padStart(2,'0'),value:m});
 for(let m=1;m<=12;m++)rows.push({month:'2024-'+String(m).padStart(2,'0'),value:m+2});
 return {schema:'chi.climate-monthly-input.v1',mode:'synthetic',variable:'temperature_2m',units:'degC',timeSupport:'UTC-calendar-month-mean',site:{id:'fixture',spatialSupport:'synthetic grid cell'},source:{dataset:'fixture',version:'1',license:'synthetic',type:'synthetic'},asOf:'2025-01-01',start:'2024-01',end:'2024-12',rows};
}
test('same-calendar-month anomalies and complete leap-year weights',()=>{
 const r=climateHistory(fixture());
 assert.equal(r.normals.length,12);assert.equal(r.normals[11].meanC,12);
 assert.equal(r.rows[1].days,29);assert.ok(r.rows.every(x=>x.anomalyC===2));
 assert.equal(r.annual[0].pairedMonths,12);assert.equal(r.annual[0].anomalyC,2);
 assert.ok(Math.abs(r.annual[0].meanC-r.annual[0].matchedBaselineC-2)<1e-12);
});
test('missing reference month suppresses its baseline, not other months',()=>{
 const d=fixture();d.rows=d.rows.filter(x=>x.month!=='2000-02');
 const r=climateHistory(d);assert.equal(r.normals[1].validYears,29);assert.equal(r.normals[1].meanC,null);
 assert.equal(r.rows[1].anomalyC,null);assert.equal(r.rows[0].anomalyC,2);
 assert.equal(r.annual[0].pairedMonths,11);assert.equal(r.annual[0].anomalyC,null);
});
test('explicit null and absent target month stay missing; zero valid',()=>{
 const d=fixture();d.rows=d.rows.filter(x=>x.month!=='2024-02');d.rows.find(x=>x.month==='2024-03').value=null;d.rows.find(x=>x.month==='2024-04').value=0;
 const r=climateHistory(d);assert.equal(r.rows[1].valueC,null);assert.equal(r.rows[2].anomalyC,null);
 assert.equal(r.rows[3].anomalyC,-4);assert.equal(r.annual[0].pairedMonths,10);assert.equal(r.annual[0].meanC,null);
});
test('partial year is not reported as annual climate statistic',()=>{
 const d=fixture();d.start='2024-05';const r=climateHistory(d);
 assert.equal(r.rows.length,8);assert.equal(r.annual[0].requestedMonths,8);assert.equal(r.annual[0].anomalyC,null);
});
test('reject invalid calendar, duplicate, source type, units and incomplete month',()=>{
 for(const change of [{units:'K'},{asOf:'2025-02-30'},{asOf:'2024-12-31'},{start:'2020-01'},{end:'2024-13'},{source:{...fixture().source,type:'station'}}])assert.throws(()=>climateHistory({...fixture(),...change}));
 const d=fixture();d.rows.push(d.rows[0]);assert.throws(()=>climateHistory(d));
 const e=fixture();e.rows[0].value=Infinity;assert.throws(()=>climateHistory(e));
});
