/** Browser reference workspace. No model inference, external requests or answer generation. */
import {validateEvidence,searchEvidence,EVIDENCE_TOPICS} from './evidence-core.js';
export const DATA_REQUIREMENTS=Object.freeze({
 'local-observation':Object.freeze(['verified-observations','location','valid-time','units','provenance']),
 'forecast-evaluation':Object.freeze(['forecast-runs','reference-observations','location','evaluation-period','lead-time']),
 'institution-facts':Object.freeze(['authorized-institution-records','record-date','human-review']),
 'individual-or-official-decision':Object.freeze(['qualified-human-review','authorized-workflow'])
});
export const MODES=Object.freeze(['discovery','curated-reference',...Object.keys(DATA_REQUIREMENTS)]);
const baseFields=['schema','mode','topic','language','indexVersion'];
const fieldsMatch=(r,extra=[])=>Object.keys(r).length===baseFields.length+extra.length&&[...baseFields,...extra].every(k=>Object.hasOwn(r,k));
export function researchScope(index,request){
 validateEvidence(index);
 if(!request||typeof request!=='object'||Array.isArray(request)||request.schema!=='chi.browser-research-request.v1'||request.indexVersion!==index.version||!MODES.includes(request.mode)||!EVIDENCE_TOPICS.includes(request.topic)||!['en','ar'].includes(request.language))throw Error('Invalid research scope');
 const {mode,topic,language}=request;
 const base={schema:'chi.browser-research-scope.v1',indexVersion:index.version,method:'local-lexical-reference-workspace',mode,topic,language,reviewStatus:'human-review-required',answerGenerated:false,candidates:[],sources:[],requiredInputs:[]};
 if(mode==='discovery'){
  if(!fieldsMatch(request,['query'])||typeof request.query!=='string'||request.query.length>160||!request.query.trim())throw Error('Invalid discovery query');
  const candidates=searchEvidence(index,request.query,topic).slice(0,5).map(e=>({id:e.id,title:{en:e.title.en,ar:e.title.ar},publisher:e.publisher}));
  return {...base,status:candidates.length?'related-candidates-only':'no-match',candidates};
 }
 if(mode==='curated-reference'){
  if(!fieldsMatch(request,['sourceId'])||typeof request.sourceId!=='string')throw Error('Invalid reference request');
  const e=index.entries.find(e=>e.id===request.sourceId&&e.topic===topic);
  if(!e)return {...base,status:'abstained'};
  return {...base,status:'curated-reference-only',sources:[{id:e.id,topic:e.topic,publisher:e.publisher,url:e.url,reviewed:e.reviewed,title:{en:e.title.en,ar:e.title.ar},summary:{en:e.summary.en,ar:e.summary.ar},limitations:{en:e.limitations.en,ar:e.limitations.ar}}]};
 }
 if(!fieldsMatch(request))throw Error('Data-dependent inputs are not verified by this workspace');
 return {...base,status:'abstained',requiredInputs:[...DATA_REQUIREMENTS[mode]]};
}
