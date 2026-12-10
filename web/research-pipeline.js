/** Deterministic evidence packet pipeline. No LLM, network, or autonomous actions. */
import {validateEvidence,searchEvidence,EVIDENCE_TOPICS,normalizeEvidence} from './evidence-core.js';
export const MAX_BRIEF_SOURCES=5;
export function retrieve(index,topic,focus=''){
 validateEvidence(index);
 if(!EVIDENCE_TOPICS.includes(topic)||typeof focus!=='string'||focus.length>160)throw RangeError('Select a supported research topic');
 return searchEvidence(index,focus,topic).slice(0,MAX_BRIEF_SOURCES);
}
function sourceRecord(e){
 return {id:e.id,publisher:e.publisher,topic:e.topic,url:e.url,reviewed:e.reviewed,title:{en:e.title.en,ar:e.title.ar},summary:{en:e.summary.en,ar:e.summary.ar},limitations:{en:e.limitations.en,ar:e.limitations.ar}};
}
export function assemble(index,topic,focus=''){
 const hits=retrieve(index,topic,focus);
 return {schema:'chi.research-brief.v1',method:'deterministic-extractive',indexVersion:index.version,topic,status:hits.length?'evidence-found':'no-match',reviewStatus:'human-review-required',sources:hits.map(sourceRecord),limitations:'Curated CHI summaries, lexical retrieval only; not a systematic review, independent scientific validation, individual health assessment or official warning.'};
}
export function verifyPacket(index,packet,topic,focus=''){
 try{
  // Compare all fields against the exact recomputed source-bound packet.
  const expected=assemble(index,topic,focus);
  return JSON.stringify(packet)===JSON.stringify(expected);
 }catch{return false;}
}
export function buildResearchBrief(index,topic,focus=''){
 const packet=assemble(index,topic,focus);
 if(!verifyPacket(index,packet,topic,focus))throw Error('Evidence consistency check failed');
 return packet;
}
export function retrievalMetrics(retrieved,relevant,k=5){
 if(!Array.isArray(retrieved)||!Array.isArray(relevant)||!Number.isInteger(k)||k<1||k>12||retrieved.some(x=>typeof x!=='string')||relevant.some(x=>typeof x!=='string')||new Set(retrieved).size!==retrieved.length||new Set(relevant).size!==relevant.length)throw RangeError('Invalid relevance labels');
 const top=retrieved.slice(0,k),truth=new Set(relevant),hits=top.filter(x=>truth.has(x)).length;
 return {k,returned:top.length,relevant:truth.size,hits,precision:top.length?hits/top.length:null,recall:truth.size?hits/truth.size:null,abstained:top.length===0};
}
