import {validateEvidence} from './evidence-core.js';
import {buildDecisionDraft,verifyDecisionDraft} from './decision-core.js';
const $=id=>document.getElementById(id);
let lang='en',context=null,index=null,draft=null,busy=false,error=false,generation=0;
const messages={
 en:{title:'Decision intelligence workspace',note:'Prepare a research planning worksheet using the current dashboard context and curated evidence. It does not authorize actions or issue warnings.',topic:'Planning topic',heat:'Heat preparedness',air:'Air quality planning',planning:'Environmental preparedness',build:'Prepare decision draft',export:'Download draft',idle:'No draft prepared.',loading:'Preparing local worksheet…',error:'Draft unavailable. Check the local evidence index.',review:'Human review required — not approved',modeled:'Modeled estimates',synthetic:'Synthetic example — not real conditions',only:'Planning only — no environmental data',location:'Location',retrieved:'Retrieved (UTC)',missing:'Missing data',none:'No missing fields detected; validation is still required.',value:'Value',time:'Valid time / timezone',source:'Source',temperature:'Air temperature',humidity:'Humidity',aqi:'US AQI',pm25:'PM2.5',pm10:'PM10',context:'Context', 'missing-value':'Value unavailable','missing-time-support':'Time metadata unavailable','missing-retrieval':'Retrieval time unavailable',tasks:'Proposed review tasks (not reviewed)',references:'Supporting references',limits:'Limitations',units:'Units follow the request contract; independent verification is required.', 'review-official-guidance':'Review current official local guidance.', 'verify-environmental-data':'Verify source, timestamps, units and local coverage.', 'review-heat-plan':'Review the organization’s heat preparedness plan with qualified staff.', 'review-air-plan':'Review the organization’s air quality plan with qualified staff.', 'review-communication-plan':'Review communication and preparedness arrangements with relevant authorities.', 'assign-review-responsibility':'Identify an authorized reviewer and document responsibility.', 'define-evaluation':'Define evaluation criteria before any implementation.',index:'Evidence index',open:'Open source'},
 ar:{title:'مساحة دعم القرارات',note:'أعد مسودة تخطيط بحثية باستخدام سياق لوحة البيانات الحالية والأدلة المنتقاة. لا تمنح المسودة تصريحًا باتخاذ إجراء ولا تصدر تحذيرات.',topic:'موضوع التخطيط',heat:'الاستعداد للحرارة',air:'التخطيط لجودة الهواء',planning:'الاستعداد البيئي',build:'إعداد مسودة قرار',export:'تنزيل المسودة',idle:'لم تُعد مسودة بعد.',loading:'جارٍ إعداد المسودة المحلية…',error:'تعذر إعداد المسودة. تحقق من فهرس الأدلة المحلي.',review:'مراجعة بشرية مطلوبة — غير معتمدة',modeled:'تقديرات نموذجية',synthetic:'مثال محاكى — لا يمثل ظروفًا حقيقية',only:'تخطيط فقط — لا توجد بيانات بيئية',location:'الموقع',retrieved:'وقت الجلب (UTC)',missing:'البيانات الناقصة',none:'لا توجد حقول ناقصة مكتشفة؛ لا يزال التحقق مطلوبًا.',value:'القيمة',time:'وقت الصلاحية / المنطقة الزمنية',source:'المصدر',temperature:'حرارة الهواء',humidity:'الرطوبة',aqi:'مؤشر جودة الهواء الأمريكي',pm25:'PM2.5',pm10:'PM10',context:'السياق','missing-value':'القيمة غير متاحة','missing-time-support':'بيانات الوقت غير متاحة','missing-retrieval':'وقت الجلب غير متاح',tasks:'مهام مراجعة مقترحة (لم تراجع)',references:'المراجع الداعمة',limits:'القيود',units:'الوحدات وفق عقد الطلب؛ يلزم التحقق المستقل.', 'review-official-guidance':'راجع الإرشادات الرسمية المحلية الحالية.', 'verify-environmental-data':'تحقق من المصدر والتوقيت والوحدات والتغطية المحلية.', 'review-heat-plan':'راجع خطة استعداد المؤسسة للحرارة مع مختصين مؤهلين.', 'review-air-plan':'راجع خطة المؤسسة لجودة الهواء مع مختصين مؤهلين.', 'review-communication-plan':'راجع ترتيبات التواصل والاستعداد مع الجهات المختصة.', 'assign-review-responsibility':'حدد مراجعًا مخولًا ووثّق المسؤولية.', 'define-evaluation':'حدد معايير التقييم قبل أي تنفيذ.',index:'فهرس الأدلة',open:'افتح المصدر'}
};
const t=k=>messages[lang][k]??k;
function el(tag,value,cls){const node=document.createElement(tag);node.textContent=value;if(cls)node.className=cls;return node;}
function render(){
 const root=$('decision-results');root.replaceChildren();
 $('decision-build').disabled=busy;$('decision-export').disabled=!draft||busy;
 $('decision-status').textContent=busy?t('loading'):error?t('error'):draft?t('review'):t('idle');
 if(!draft)return;
 const c=draft.context;
 root.append(el('p',t(c.mode==='synthetic'?'synthetic':c.mode==='modeled-estimate'?'modeled':'only'),'eyebrow'));
 if(c.location)root.append(el('p',t('location')+': '+(c.location.label??'—')));
 if(c.retrievedUTC)root.append(el('p',t('retrieved')+': '+c.retrievedUTC));
 const table=el('table',''),head=el('thead',''),tr=el('tr','');for(const k of ['topic','value','time','source']){const th=el('th',t(k));th.scope='col';tr.append(th);}head.append(tr);table.append(head);
 const body=el('tbody',''),fmt=new Intl.NumberFormat(lang,{maximumFractionDigits:2});
 for(const v of c.values){const row=el('tr','');for(const value of [t(v.id),v.value===null?'—':fmt.format(v.value)+' '+v.units,[v.validTime,v.timezone].filter(Boolean).join(' · ')||'—',v.source??'—'])row.append(el('td',value));body.append(row);}
 table.append(body);const wrap=el('div','','table-scroll');wrap.append(table);root.append(wrap,el('p',t('units'),'notice'),el('h4',t('missing')));
 if(c.values.length&&draft.gaps.length){const ul=el('ul','');for(const g of draft.gaps)ul.append(el('li',t(g.field)+': '+t(g.reason)));root.append(ul);}else root.append(el('p',t('none')));
 root.append(el('h4',t('tasks')));const tasks=el('ul','');for(const item of draft.tasks)tasks.append(el('li',t(item.id)));root.append(tasks,el('h4',t('references')),el('p',t('index')+': '+draft.indexVersion,'evidence-meta'));
 for(const e of draft.sources){const article=el('article','','evidence-card');article.append(el('h4',e.title[lang]),el('p',e.publisher+' · '+e.id,'evidence-meta'),el('p',e.summary[lang]),el('p',t('limits')+': '+e.limitations[lang]));const a=el('a',t('open'));a.href=e.url;a.rel='noopener noreferrer';a.target='_blank';article.append(a);root.append(article);}
}
function invalidate(){generation++;draft=null;error=false;busy=false;render();}
export function updateDecisionContext(next){if(next!==context){context=next;invalidate();}}
export function translateDecision(next){lang=next;document.querySelectorAll('[data-decision]').forEach(e=>e.textContent=t(e.dataset.decision));render();}
$('decision-topic').addEventListener('change',invalidate);
$('decision-build').addEventListener('click',async()=>{
 if(busy)return;const token=++generation,topic=$('decision-topic').value,snapshot=context;busy=true;draft=null;error=false;render();
 try{if(!index){const r=await fetch('/data/evidence.json',{credentials:'same-origin',signal:AbortSignal.timeout(8000)});if(!r.ok)throw Error('Unavailable');const s=await r.text();if(s.length>512000)throw Error('Oversized index');index=validateEvidence(JSON.parse(s));}
 if(token!==generation)return;draft=buildDecisionDraft(index,topic,snapshot);if(!verifyDecisionDraft(index,draft,topic,snapshot))throw Error('Consistency check failed');
 }catch{if(token!==generation)return;draft=null;error=true;}if(token===generation){busy=false;render();}
});
$('decision-export').addEventListener('click',()=>{
 if(!draft||!verifyDecisionDraft(index,draft,$('decision-topic').value,context)){invalidate();return;}
 const url=URL.createObjectURL(new Blob([JSON.stringify(draft,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='chi-decision-draft.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
