import test from 'node:test';
import assert from 'node:assert/strict';
import {environmentalScenarios} from '../web/environmental-scenario-core.js';
import {syntheticScenarioInput,scenarioDraft,scenarioAssumptions,scenarioSeries,newScenarioDraft} from '../web/environmental-scenario-view.js';
test('editable assumptions preserve zero and reject blank/nonfinite',()=>{const d=scenarioDraft(syntheticScenarioInput().scenarios);assert.deepEqual(scenarioAssumptions(d),syntheticScenarioInput().scenarios);d[0].temperatureDeltaC='';assert.throws(()=>scenarioAssumptions(d));d[0].temperatureDeltaC='Infinity';assert.throws(()=>scenarioAssumptions(d));});
test('series keeps variable-specific missingness and rejects unknown case',()=>{const d=syntheticScenarioInput();d.rows[0].pm25=null;const r=environmentalScenarios(d),s=scenarioSeries(r,'warmer');assert.equal(s[0].temperature,22);assert.equal(s[0].baselinePM,null);assert.equal(s[0].casePM,null);assert.equal(s[1].casePM,15);assert.throws(()=>scenarioSeries(r,'unknown'));});
test('new cases get unique ids and obey maximum',()=>{const d=scenarioDraft(syntheticScenarioInput().scenarios);d[0].id='case-1';d.push(newScenarioDraft(d,'Four'));assert.equal(d[3].id,'case-2');d.push(newScenarioDraft(d,'Five'));assert.throws(()=>newScenarioDraft(d,'Six'));});
