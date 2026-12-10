import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {researchScope,DATA_REQUIREMENTS} from '../web/research-copilot-core.js';
const index=JSON.parse(readFileSync(new URL('../web/data/evidence.json',import.meta.url),'utf8'));
const req=(mode,topic='heat',extra={})=>({schema:'chi.browser-research-request.v1',indexVersion:index.version,mode,topic,language:'en',...extra});
test('discovery is candidate-only even for unsupported local measurements',()=>{
 for(const query of ['heat index','heat index yesterday in Cairo','مؤشر الحرارة','zzznomatch']){
  const r=researchScope(index,req('discovery','heat',{query}));
  assert.equal(r.answerGenerated,false);assert.deepEqual(r.sources,[]);assert.ok(!Object.hasOwn(r,'query'));
  assert.ok(['related-candidates-only','no-match'].includes(r.status));
  assert.ok(r.candidates.every(e=>!Object.hasOwn(e,'summary')));
 }
});
test('explicit reference is exact, topic and version bound',()=>{
 const r=researchScope(index,req('curated-reference','heat',{sourceId:'nws-index'}));
 assert.equal(r.status,'curated-reference-only');assert.equal(r.answerGenerated,false);
 assert.deepEqual(r.sources[0].summary,index.entries.find(e=>e.id==='nws-index').summary);
 assert.equal(researchScope(index,req('curated-reference','air',{sourceId:'nws-index'})).status,'abstained');
 assert.throws(()=>researchScope(index,req('curated-reference','heat',{sourceId:'nws-index',query:'invent'})));
 assert.throws(()=>researchScope(index,req('discovery','heat',{query:'heat',indexVersion:'old'})));
});
test('all dependent modes abstain and reject arbitrary supplied evidence',()=>{
 for(const [mode,required] of Object.entries(DATA_REQUIREMENTS)){
  const r=researchScope(index,req(mode));assert.equal(r.status,'abstained');assert.deepEqual(r.requiredInputs,required);assert.equal(r.answerGenerated,false);assert.deepEqual(r.sources,[]);
  assert.throws(()=>researchScope(index,req(mode,'heat',{temperature:40})));
 }
 assert.throws(()=>researchScope(index,req('discovery','heat',{query:' '})));
 assert.throws(()=>researchScope(index,req('discovery','heat',{query:'a'.repeat(161)})));
});
