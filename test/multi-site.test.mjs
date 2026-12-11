import test from 'node:test';
import assert from 'node:assert/strict';
import {compareSites,syntheticSites} from '../web/multi-site-core.js';
test('distinct local normals and common annual cohort',()=>{
 const r=compareSites(syntheticSites());
 assert.equal(r.sites.length,3);assert.equal(r.months.length,60);
 assert.equal(r.annual[2].commonMonths,11);assert.ok(r.annual[2].values.every(v=>v.anomalyC===null&&v.meanC===null));
 assert.equal(r.annual[4].commonMonths,12);
 assert.ok(Math.abs(r.annual[4].values[2].anomalyC-2.25)<1e-10);
 assert.equal(r.months.find(m=>m.month==='2023-07').common,false);
 assert.notEqual(r.months.find(m=>m.month==='2023-07').values[1].anomalyC,null);
});
test('reject inconsistent source, period, support, repeated site and mixed mode',()=>{
 for(const edit of [d=>d.source.version='2',d=>d.start='2022-01',d=>d.asOf='2026-02-01',d=>d.site.spatialSupport='point',d=>d.site.id='fictional-site-1',d=>{d.mode='research-input';d.source.type='station';}]){
  const inputs=syntheticSites();edit(inputs[1]);assert.throws(()=>compareSites(inputs));
 }
 assert.throws(()=>compareSites([syntheticSites()[0]]));
});
test('missing baseline suppresses common cohort, no zero fill',()=>{
 const inputs=syntheticSites();inputs[1].rows=inputs[1].rows.filter(r=>r.month!=='2000-02');
 const r=compareSites(inputs);assert.equal(r.months[1].common,false);assert.equal(r.annual[0].commonMonths,11);assert.equal(r.annual[0].values[0].anomalyC,null);
});
