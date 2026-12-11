/** Fictional dashboard metadata only. Not authentication or authorization. */
export const DEMO_ORGS=Object.freeze(['north','coast']);
export const DEMO_ROLES=Object.freeze(['viewer','editor','reviewer','admin']);
export const DEMO_TOPICS=Object.freeze(['heat','air','planning']);
const rows=Object.freeze([
 Object.freeze({id:'DEMO-001',organization:'north',topic:'heat',status:'human-review-required',created:'2026-12-01',version:'demo-v1'}),
 Object.freeze({id:'DEMO-002',organization:'north',topic:'air',status:'human-review-required',created:'2026-12-03',version:'demo-v1'}),
 Object.freeze({id:'DEMO-003',organization:'north',topic:'planning',status:'human-review-required',created:'2026-12-05',version:'demo-v1'}),
 Object.freeze({id:'DEMO-004',organization:'north',topic:'heat',status:'human-review-required',created:'2026-12-07',version:'demo-v1'}),
 Object.freeze({id:'DEMO-005',organization:'coast',topic:'air',status:'human-review-required',created:'2026-12-04',version:'demo-v1'}),
 Object.freeze({id:'DEMO-006',organization:'coast',topic:'planning',status:'human-review-required',created:'2026-12-08',version:'demo-v1'})
]);
export function previewDashboard(org='north',role='viewer',topic='all'){
 if(!DEMO_ORGS.includes(org)||!DEMO_ROLES.includes(role)||!['all',...DEMO_TOPICS].includes(topic))throw RangeError('Invalid preview selection');
 const all=rows.filter(r=>r.organization===org);
 return {mode:'synthetic',organization:org,role,topic,total:all.length,pending:all.length,
  byTopic:Object.fromEntries(DEMO_TOPICS.map(t=>[t,all.filter(r=>r.topic===t).length])),
  visible:all.filter(r=>topic==='all'||r.topic===topic).sort((a,b)=>b.created.localeCompare(a.created)),
  capabilities:{read:true,create:role==='editor'||role==='admin',audit:role==='admin',approve:false}};
}
