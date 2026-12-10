import test from 'node:test';import assert from 'node:assert/strict';
import {mapPoint,mapValue,project,landPath,pointGeoJSON} from '../web/map-core.js';
test('map point represents only modeled point, synthetic data never placed',()=>{
 const state={sample:false,p:{latitude:10,longitude:20},weather:{current:{temperature_2m:0,time:'2026-12-10T00:00'},timezone:'UTC'}};
 assert.equal(mapValue(mapPoint(state,'temperature'),'F'),'32°F');
 assert.equal(mapPoint({...state,sample:true},'temperature'),null);
 assert.equal(mapPoint(state,'aqi').value,null);
 assert.equal(pointGeoJSON(mapPoint(state,'temperature')).features.length,1);
 assert.deepEqual(pointGeoJSON(null).features,[]);
 assert.equal(mapPoint({...state,p:{latitude:91,longitude:0}},'temperature'),null);
});
test('projection and valid local geometry path',()=>{
 assert.deepEqual(project(-180,90),[0,0]);assert.deepEqual(project(180,-90),[720,360]);
 assert.match(landPath({type:'Polygon',coordinates:[[[0,0],[1,0],[0,1],[0,0]]]}),/^M360\.00 180\.00 L362\.00/);
 assert.equal(landPath({type:'Point',coordinates:[0,0]}),'');
});
