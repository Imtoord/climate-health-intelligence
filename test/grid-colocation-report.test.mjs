import test from 'node:test';
import assert from 'node:assert/strict';
import {parseResearch} from '../web/research-core.js';
const src=(units,period,extra={})=>({dataset:'fixture',version:'1',license:'synthetic',units,period,...extra});
function fixture(){
 const day='2026-01-01',scene={scene_id:'fixture-scene'};
 return {schema:'chi.grid-colocation.v1',mode:'synthetic',units:'degC',reference_year:2026,scene_date:day,total_cells:4,known_population_cells:3,valid_surface_cells:3,common_cells:2,known_population:60,covered_population:40,uncovered_known_population:20,known_population_coverage:2/3,common_cell_mean_c:31,population_weighted_surface_mean_c:33,provenance:{mode:'synthetic',sources:{population:src('people per cell','2026',{reference_year:2026}),surface_temperature:src('degC',day,scene)}},upstream_surface_provenance:{mode:'synthetic',product:'Landsat 8/9 Collection 2 Level 2',processing_level:'L2SP',sources:{st_b10:src('raw DN',day,scene),qa_pixel:src('bitmask',day,scene),st_qa:src('raw DN',day,scene)}}};
}
const parse=d=>parseResearch(JSON.stringify(d));
test('spatial overlap report: validated summaries only',()=>{
 const r=parse({...fixture(),coordinates:[1,2],privateField:'ignored'});
 assert.equal(r.kind,'grid-colocation');assert.equal(r.knownPopulationCoverage,2/3);assert.equal(r.weightedSurfaceMeanC,33);
 assert.equal(r.sources.length,5);assert.equal(r.coordinates,undefined);assert.equal(r.privateField,undefined);
});
test('reject invalid intersection, accounting, coverage, units and time',()=>{
 for(const change of [{common_cells:1},{common_cells:4},{covered_population:61},{uncovered_known_population:19},{known_population_coverage:1},{units:'K'},{scene_date:'2026-02-30'},{reference_year:2025},{population_weighted_surface_mean_c:120}]){
  assert.throws(()=>parse({...fixture(),...change}));
 }
 const d=fixture();d.upstream_surface_provenance.sources.qa_pixel.scene_id='other';assert.throws(()=>parse(d));
});
test('zero denominators remain null and missing values not zero',()=>{
 const d={...fixture(),known_population:0,covered_population:0,uncovered_known_population:0,known_population_coverage:null,population_weighted_surface_mean_c:null};
 assert.equal(parse(d).weightedSurfaceMeanC,null);
 assert.throws(()=>parse({...d,known_population_coverage:0}));
 assert.throws(()=>parse({...d,population_weighted_surface_mean_c:0}));
 const empty={...d,known_population_cells:0,valid_surface_cells:4,common_cells:0,common_cell_mean_c:null};
 assert.equal(parse(empty).commonCellMeanC,null);
 assert.throws(()=>parse({...empty,common_cell_mean_c:0}));
});
