/** Local environmental planning worksheet, not a warning or decision authority. */
import {validateEvidence} from './evidence-core.js';
import {validCoordinates,locationLabel} from './core.js';
const TOPICS=Object.freeze({
 heat:{sources:['who-heat','who-hhap','nws-index','wmo-warning'],tasks:['review-official-guidance','verify-environmental-data','review-heat-plan','assign-review-responsibility','define-evaluation']},
 air:{sources:['who-air','wmo-warning'],tasks:['review-official-guidance','verify-environmental-data','review-air-plan','assign-review-responsibility','define-evaluation']},
 planning:{sources:['who-hhap','who-air','wmo-warning'],tasks:['review-official-guidance','verify-environmental-data','review-communication-plan','assign-review-responsibility','define-evaluation']}
});
export const DECISION_TOPICS=Object.freeze(Object.keys(TOPICS));
const text=(v,n=200)=>typeof v==='string'&&v.trim()&&v.length<=n?v:null;
const number=(v,lo,hi)=>typeof v==='number'&&Number.isFinite(v)&&v>=lo&&v<=hi?v:null;
const FIELDS=[
 ['temperature','weather','temperature_2m','C',-100,80],
 ['humidity','weather','relative_humidity_2m','%',0,100],
 ['aqi','air','us_aqi','US AQI',0,10000],
 ['pm25','air','pm2_5','µg/m³',0,10000],
 ['pm10','air','pm10','µg/m³',0,10000]
];
export function decisionContext(state){
 const mode=!state?'planning-only':state.sample?'synthetic':'modeled-estimate';
 const location=mode==='modeled-estimate'&&validCoordinates(state.p?.latitude,state.p?.longitude)?{label:text(locationLabel(state.p)),latitude:state.p.latitude,longitude:state.p.longitude}:null;
 const retrieved=mode==='modeled-estimate'?text(state.retrieved,80):null;
 const values=FIELDS.map(([id,group,key,units,lo,hi])=>{
  const doc=state?.[group],value=number(doc?.current?.[key],lo,hi);
  return {id,value,units,source:!doc?null:mode==='synthetic'?'Synthetic fixture':group==='weather'?'Open-Meteo weather':'Open-Meteo / CAMS',validTime:text(doc?.current?.time,80),timezone:text(doc?.timezone,100),unitsVerified:false};
 });
 return {mode,location,retrievedUTC:retrieved,values};
}
function sourceRecord(e){return {id:e.id,publisher:e.publisher,url:e.url,reviewed:e.reviewed,title:{en:e.title.en,ar:e.title.ar},summary:{en:e.summary.en,ar:e.summary.ar},limitations:{en:e.limitations.en,ar:e.limitations.ar}};}
export function buildDecisionDraft(index,topic,state=null){
 validateEvidence(index);
 if(!DECISION_TOPICS.includes(topic))throw RangeError('Unsupported planning topic');
 const rule=TOPICS[topic],context=decisionContext(state);
 const ids=topic==='heat'?['temperature','humidity']:topic==='air'?['aqi','pm25','pm10']:FIELDS.map(f=>f[0]);
 context.values=context.values.filter(v=>ids.includes(v.id));
 const sources=rule.sources.map(id=>{const e=index.entries.find(x=>x.id===id);if(!e)throw Error('Required evidence missing');return sourceRecord(e);});
 const gaps=[];
 for(const v of context.values){if(v.value===null)gaps.push({field:v.id,reason:'missing-value'});else if(!v.validTime||!v.timezone)gaps.push({field:v.id,reason:'missing-time-support'});}
 if(context.mode==='modeled-estimate'&&!context.retrievedUTC)gaps.push({field:'context',reason:'missing-retrieval'});
 return {schema:'chi.decision-draft.v1',topic,indexVersion:index.version,reviewStatus:'human-review-required',context,gaps,sources,tasks:rule.tasks.map(id=>({id,status:'not-reviewed'})),limitations:['Planning worksheet only. No operational instruction, personal health advice, risk score or official warning.','Provider units follow the dashboard request contract and are not independently verified.','No local measurements, population exposure, authority approval or readiness assessment inferred.']};
}
export function verifyDecisionDraft(index,draft,topic,state=null){
 try{return JSON.stringify(draft)===JSON.stringify(buildDecisionDraft(index,topic,state));}catch{return false;}
}
