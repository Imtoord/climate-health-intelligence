import test from 'node:test';import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';import {retrieve,buildResearchBrief,verifyPacket,retrievalMetrics} from '../web/research-pipeline.js';
const index=JSON.parse(readFileSync(new URL('../web/data/evidence.json',import.meta.url),'utf8'));
test('source-bound bilingual brief, exact citation consistency and no query export',()=>{
 const packet=buildResearchBrief(index,'air','جودة الهواء');
 assert.equal(packet.status,'evidence-found');assert.equal(packet.sources.length,1);assert.equal(packet.sources[0].id,'who-air');
 assert.equal(packet.sources[0].summary.ar,index.entries.find(e=>e.id==='who-air').summary.ar);
 assert.equal(packet.reviewStatus,'human-review-required');assert.ok(verifyPacket(index,packet,'air','جودة الهواء'));
 assert.equal(Object.hasOwn(packet,'query'),false);assert.equal(Object.hasOwn(packet,'focus'),false);
 for(const mutate of [d=>d.sources[0].url='https://example.com',d=>d.sources[0].summary.en='invented',d=>d.indexVersion='stale',d=>d.reviewStatus='approved',d=>d.sources.push(d.sources[0])]){const d=structuredClone(packet);mutate(d);assert.equal(verifyPacket(index,d,'air','جودة الهواء'),false);}
});
test('no match and invalid topic do not fabricate evidence',()=>{
 const p=buildResearchBrief(index,'forecast','zzzz-no-such-reference');assert.equal(p.status,'no-match');assert.deepEqual(p.sources,[]);
 assert.throws(()=>buildResearchBrief(index,'all','heat'));assert.throws(()=>buildResearchBrief(index,'air','x'.repeat(161)));
});
test('editor-authored bilingual retrieval fixtures',()=>{
 const cases=[['heat','heat index',['nws-index']],['air','جودة الهواء',['who-air']],['satellite','NDVI',['usgs-qa','usgs-sr']],['population','سكان',['worldpop-grid']],['forecast','ensemble',['openmeteo-ensemble']]];
 for(const [topic,q,expected] of cases){const ids=retrieve(index,topic,q).map(e=>e.id);const result=retrievalMetrics(ids,expected);assert.equal(result.recall,1,q);assert.ok(result.precision>0,q);}
 assert.deepEqual(retrievalMetrics([],[],5),{k:5,returned:0,relevant:0,hits:0,precision:null,recall:null,abstained:true});
 assert.throws(()=>retrievalMetrics(['a','a'],['a']));
});
