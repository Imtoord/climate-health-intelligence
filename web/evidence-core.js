/** Versioned, curated lexical retrieval; not generative AI or medical guidance. */
const TOPICS=Object.freeze(['heat','air','planning','satellite','population','data','forecast']);
const HOSTS=new Set(['www.who.int','wmo.int','www.weather.gov','www.usgs.gov','hub.worldpop.org','power.larc.nasa.gov','open-meteo.com']);
const string=(v,n)=>typeof v==='string'&&v.trim().length>0&&v.length<=n;
const bilingual=v=>v&&string(v.en,1000)&&string(v.ar,1000);
export const EVIDENCE_TOPICS=TOPICS;
export function validateEvidence(d){
 if(d?.schema!=='chi.evidence.v1'||!string(d.version,50)||!Array.isArray(d.entries)||d.entries.length<1||d.entries.length>200)throw Error('Invalid evidence index');
 const seen=new Set();
 for(const e of d.entries){
  if(!e||!string(e.id,80)||!/^[a-z0-9-]+$/.test(e.id)||seen.has(e.id)||!string(e.publisher,100)||!TOPICS.includes(e.topic)||!bilingual(e.title)||!bilingual(e.summary)||!bilingual(e.limitations)||!/^\d{4}-\d{2}-\d{2}$/.test(e.reviewed)||!Array.isArray(e.keywords)||e.keywords.length>40||!e.keywords.every(k=>string(k,80)))throw Error('Invalid entry');
  const url=new URL(e.url);
  if(url.protocol!=='https:'||!HOSTS.has(url.hostname)||url.username||url.password||url.port||url.hash)throw Error('Unapproved source');
  seen.add(e.id);
 }
 return d;
}
export function normalizeEvidence(value){
 return String(value).normalize('NFKC').toLowerCase().replace(/[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]/gu,'').replace(/[أإآٱ]/gu,'ا').replace(/ى/gu,'ي').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
}
const STOP=new Set(['a','an','the','and','or','of','to','for','in','is','what','how','about','من','في','عن','ما','هو','هي','و','على','كيف','ماذا']);
const tokenize=s=>normalizeEvidence(s).split(' ').filter(t=>t.length>1&&!STOP.has(t));
export function searchEvidence(index,query='',topic='all'){
 if(typeof query!=='string'||query.length>160||!['all',...TOPICS].includes(topic))throw RangeError('Invalid query or topic');
 const entries=index.entries.filter(e=>topic==='all'||e.topic===topic);
 if(!query.trim())return entries;
 const terms=[...new Set(tokenize(query))].slice(0,16);if(!terms.length)return [];
 const phrase=terms.join(' ');
 const hits=[];
 for(const e of entries){
  const title=normalizeEvidence(e.title.en+' '+e.title.ar);
  const keys=normalizeEvidence(e.keywords.join(' '));
  const body=normalizeEvidence(e.summary.en+' '+e.summary.ar+' '+e.limitations.en+' '+e.limitations.ar+' '+e.publisher);
  const sets=[new Set(title.split(' ')),new Set(keys.split(' ')),new Set(body.split(' '))];
  let score=0,matched=0;
  for(const t of terms){
   const weight=sets[0].has(t)?5:sets[1].has(t)?4:sets[2].has(t)?1:0;
   if(weight){matched++;score+=weight;}
  }
  if(!matched)continue;
  if(terms.length>1&&(title.includes(phrase)||keys.includes(phrase)))score+=5;
  hits.push({entry:e,matched,score});
 }
 return hits.sort((a,b)=>b.matched-a.matched||b.score-a.score||a.entry.id.localeCompare(b.entry.id,'en')).map(h=>h.entry).slice(0,12);
}
