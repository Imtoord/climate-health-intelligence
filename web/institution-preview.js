import {previewDashboard} from './institution-preview-core.js';
const $=id=>document.getElementById(id);
let language='en',active=false;
const strings={
 en:{title:'Institutional dashboard preview',description:'Explore a fictional organization workspace. All records and role examples are synthetic; no accounts, real access permissions or institutional data are connected.',open:'Open demonstration',close:'Close demonstration',org:'Example organization',north:'Demo organization North',coast:'Demo organization Coast',role:'Illustrative role',viewer:'Viewer',editor:'Editor',reviewer:'Reviewer',admin:'Admin',topic:'Topic filter',all:'All topics',heat:'Heat preparedness',air:'Air quality',planning:'Environmental planning',total:'Example drafts',pending:'Awaiting human review',visible:'Matching drafts',capabilities:'Illustrative permission matrix',read:'Read draft metadata',create:'Create draft metadata',audit:'Read creation audit',approve:'Approve / publish',allowed:'Role permits in proposed design',denied:'Not permitted in proposed design',id:'Reference',date:'Created (UTC date)',status:'Review status',version:'Evidence version',review:'Human review required',empty:'No fictional drafts match this filter.',table:'Fictional draft register',note:'Read-only demonstration. Changing the illustrative role or organization does not authenticate anyone, grant access or update a record.'},
 ar:{title:'معاينة لوحة المؤسسات',description:'استكشف مساحة مؤسسة وهمية. جميع السجلات والأدوار أمثلة محاكاة؛ لا توجد حسابات أو صلاحيات حقيقية أو بيانات مؤسسات متصلة.',open:'فتح العرض التجريبي',close:'إغلاق العرض التجريبي',org:'المؤسسة التجريبية',north:'مؤسسة الشمال التجريبية',coast:'مؤسسة الساحل التجريبية',role:'الدور التوضيحي',viewer:'مشاهد',editor:'محرر',reviewer:'مراجع',admin:'مدير',topic:'تصفية الموضوع',all:'كل الموضوعات',heat:'الاستعداد للحرارة',air:'جودة الهواء',planning:'التخطيط البيئي',total:'المسودات التجريبية',pending:'بانتظار مراجعة بشرية',visible:'المسودات المطابقة',capabilities:'مصفوفة صلاحيات توضيحية',read:'قراءة بيانات المسودات',create:'إنشاء بيانات المسودات',audit:'قراءة سجل الإنشاء',approve:'الاعتماد / النشر',allowed:'يسمح به الدور في التصميم المقترح',denied:'غير مسموح في التصميم المقترح',id:'المرجع',date:'تاريخ الإنشاء (UTC)',status:'حالة المراجعة',version:'إصدار الأدلة',review:'مراجعة بشرية مطلوبة',empty:'لا توجد مسودات وهمية مطابقة لهذا الفلتر.',table:'سجل المسودات الوهمية',note:'عرض للقراءة فقط. تغيير الدور أو المؤسسة لا يسجل دخول أي شخص ولا يمنح صلاحية أو يعدل سجلًا.'}
};
const t=k=>strings[language][k]??k;
function el(tag,value,cls){const node=document.createElement(tag);node.textContent=value;if(cls)node.className=cls;return node;}
function render(){
 $('institution-open').textContent=t(active?'close':'open');$('institution-open').setAttribute('aria-expanded',String(active));
 $('institution-demo').hidden=!active;const root=$('institution-preview-results');root.replaceChildren();if(!active)return;
 const d=previewDashboard($('institution-org').value,$('institution-role').value,$('institution-topic').value);
 const metrics=el('div','','metrics');
 for(const [key,val] of [['total',d.total],['pending',d.pending],['visible',d.visible.length]]){
  const m=el('div','','metric');m.append(el('strong',String(val)),el('span',t(key)));metrics.append(m);
 }
 root.append(metrics);
 const topics=el('div','','institution-topic-counts');
 for(const [key,val] of Object.entries(d.byTopic)){const item=el('div','','institution-topic-count');item.append(el('span',t(key)),el('strong',String(val)));topics.append(item);}
 root.append(topics,el('h3',t('capabilities')));
 const capabilities=el('dl','','institution-capabilities');for(const [k,v] of Object.entries(d.capabilities)){capabilities.append(el('dt',t(k)),el('dd',t(v?'allowed':'denied'),v?'permitted':'restricted'));}root.append(capabilities);
 const table=el('table',''),head=el('thead',''),tr=el('tr','');table.append(el('caption',t('table')));
 for(const k of ['id','topic','date','status','version']){const th=el('th',t(k));th.scope='col';tr.append(th);}
 head.append(tr);table.append(head);const body=el('tbody','');for(const r of d.visible){const row=el('tr','');for(const value of [r.id,t(r.topic),r.created,t('review'),r.version])row.append(el('td',value));body.append(row);}table.append(body);
 if(!d.visible.length)root.append(el('p',t('empty')));
 else{const wrap=el('div','','table-scroll');wrap.append(table);root.append(wrap);}
 $('institution-count').textContent=t('visible')+': '+d.visible.length;
}
export function translateInstitution(next){language=next;document.querySelectorAll('[data-institution]').forEach(e=>e.textContent=t(e.dataset.institution));render();}
$('institution-open').addEventListener('click',()=>{active=!active;render();if(!active)$('institution-count').textContent='';});
for(const id of ['institution-org','institution-role','institution-topic'])$(id).addEventListener('change',render);
