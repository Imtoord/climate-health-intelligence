import test from 'node:test';
import assert from 'node:assert/strict';
import {parseResearch} from '../web/research-core.js';
const src=(units,scene=false)=>({dataset:'fixture',version:'1',license:'synthetic',period:'2026-01-01',units,...(scene?{scene_id:'fixture-scene'}:{})});
const lst={schema:'chi.landsat-lst.v1',mode:'synthetic',units:'degC',total_cells:6,valid_cells:1,valid_fraction:1/6,mean_c:29.5,mean_reported_uncertainty_k:1,max_uncertainty_k:3,provenance:{mode:'synthetic',product:'Landsat 8/9 Collection 2 Level 2',processing_level:'L2SP',sources:{st_b10:src('raw DN',true),qa_pixel:src('bitmask',true),st_qa:src('raw DN',true)}}};
const pop={schema:'chi.population-aggregation.v1',mode:'synthetic',factor:2,input_cells:8,missing_input_cells:1,output_cells:2,complete_output_cells:1,known_input_population:30,output_population:22,known_population_in_incomplete_blocks:8,provenance:{mode:'synthetic',sources:{population:src('people per cell')}}};

const parse=d=>parseResearch(JSON.stringify(d));
test('accept LST report, retain explicit uncertainty and source',()=>{
 const r=parse(lst);assert.equal(r.kind,'landsat-lst');assert.equal(r.validFraction,1/6);assert.equal(r.meanUncertaintyK,1);assert.equal(r.sources[0].sceneId,'fixture-scene');
 assert.equal(parse({...lst,valid_cells:0,valid_fraction:0,mean_c:null,mean_reported_uncertainty_k:null}).meanC,null);
});
test('reject inconsistent LST data',()=>{
 for(const x of [{units:'K'},{valid_fraction:.9},{mean_reported_uncertainty_k:4},{valid_cells:7},{mean_c:200},{mode:'research-input'}])assert.throws(()=>parse({...lst,...x}));
 const other=structuredClone(lst);other.provenance.sources.st_qa.scene_id='other';assert.throws(()=>parse(other));
});
test('population conservation and missingness',()=>{
 const r=parse(pop);assert.equal(r.kind,'population-aggregation');assert.equal(r.outputPopulation,22);assert.equal(r.excludedKnownPopulation,8);
 for(const x of [{output_population:30},{missing_input_cells:0},{complete_output_cells:2},{factor:3},{known_input_population:-1},{input_cells:9}])assert.throws(()=>parse({...pop,...x}));
 const other=structuredClone(pop);other.provenance.sources.population.units='people per km2';assert.throws(()=>parse(other));
});
