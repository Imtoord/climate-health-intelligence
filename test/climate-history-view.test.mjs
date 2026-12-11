import test from 'node:test';
import assert from 'node:assert/strict';
import {climateHistory} from '../web/climate-history-core.js';
import {syntheticClimateInput,displayTemperature,climateYear} from '../web/climate-history-view.js';
test('demo spans five target years with explicit missing month',()=>{
 const d=syntheticClimateInput(),r=climateHistory(d);
 assert.equal(d.mode,'synthetic');assert.equal(r.annual.length,5);
 const y=climateYear(r,2023);
 assert.equal(y.rows.length,12);assert.equal(y.rows[6].anomalyC,null);assert.equal(y.annual.pairedMonths,11);assert.equal(y.annual.anomalyC,null);
 assert.ok(Math.abs(climateYear(r,2025).annual.anomalyC-1.25)<1e-12);
 assert.throws(()=>climateYear(r,1990));
});
test('Fahrenheit differences do not add 32, null remains null',()=>{
 assert.equal(displayTemperature(10,'F'),50);assert.equal(displayTemperature(2,'F',true),3.6);
 assert.equal(displayTemperature(-2,'F',true),-3.6);assert.equal(displayTemperature(null,'F'),null);
 assert.throws(()=>displayTemperature(2,'K'));
});
