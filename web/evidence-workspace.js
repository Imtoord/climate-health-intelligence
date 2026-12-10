import {validateEvidence,searchEvidence} from './evidence-core.js';
const $=id=>document.getElementById(id);
let lang='en',index=null,status='idle',query='',topic='all';
const strings={
 en:{title:'Scientific evidence library',note:'Search curated CHI summaries of official sources. Results are lexical matches, not AI-generated answers or scientific confidence scores.',load:'Load evidence library',query:'Search evidence (Arabic or English)',topic:'Topic',all:'All topics',heat:'Heat',air:'Air quality',planning:'Planning & early warning',satellite:'Satellite research',population:'Population',data:'Data sources',forecast:'Forecast verification',search:'Search',loading:'Loading local evidence…',error:'Evidence library unavailable.',empty:'No matching reference. Try a different term or topic.',count:'Matching references',summary:'CHI summary',limits:'Limitations',reviewed:'Source checked',source:'Open original source',version:'Index version',disclaimer:'Educational and research evidence only. Local official guidance and expert review remain necessary.'},
 ar:{title:'مكتبة الأدلة العلمية',note:'ابحث في ملخصات CHI للمصادر الرسمية. النتائج مطابقة نصية وليست إجابات مولدة بالذكاء الاصطناعي أو درجات ثقة علمية.',load:'تحميل مكتبة الأدلة',query:'ابحث بالعربية أو الإنجليزية',topic:'الموضوع',all:'جميع الموضوعات',heat:'الحرارة',air:'جودة الهواء',planning:'التخطيط والإنذار المبكر',satellite:'أبحاث الأقمار الصناعية',population:'السكان',data:'مصادر البيانات',forecast:'تقييم التوقعات',search:'بحث',loading:'جارٍ تحميل الأدلة المحلية…',error:'مكتبة الأدلة غير متاحة.',empty:'لا توجد مراجع مطابقة. جرّب كلمة أو موضوعًا آخر.',count:'المراجع المطابقة',summary:'ملخص CHI',limits:'القيود',reviewed:'تاريخ مراجعة المصدر',source:'افتح المصدر الأصلي',version:'إصدار الفهرس',disclaimer:'أدلة تعليمية وبحثية فقط. تظل الإرشادات الرسمية المحلية ومراجعة الخبراء ضرورية.'}
};
const t=k=>strings[lang][k]??k;
function el(tag,content,cls){const e=document.createElement(tag);e.textContent=content;if(cls)e.className=cls;return e;}
function render(){
 const root=$('evidence-results'),message=$('evidence-status');root.replaceChildren();
 $('evidence-load').disabled=status==='loading';$('evidence-load').hidden=!!index;
 $('evidence-query').disabled=!index;$('evidence-topic').disabled=!index;$('evidence-search').disabled=!index;
 message.textContent=status==='loading'?t('loading'):status==='error'?t('error'):'';
 if(!index)return;
 const entries=searchEvidence(index,query,topic);
 message.textContent=t('count')+': '+entries.length+' · '+t('version')+': '+index.version;
 if(!entries.length){root.append(el('p',t('empty')));return;}
 for(const e of entries){
  const card=el('article','','evidence-card');
  card.append(el('p',e.publisher+' · '+t(e.topic),'eyebrow'),el('h3',e.title[lang]),el('p',t('summary')+': '+e.summary[lang]),el('p',t('limits')+': '+e.limitations[lang],'evidence-limit'),el('p',t('reviewed')+': '+e.reviewed,'evidence-meta'));
  const link=el('a',t('source'));link.href=e.url;link.target='_blank';link.rel='noopener noreferrer';card.append(link);root.append(card);
 }
}
export function translateEvidence(next){lang=next;document.querySelectorAll('[data-evidence]').forEach(e=>e.textContent=t(e.dataset.evidence));render();}
$('evidence-load').addEventListener('click',async()=>{
 if(status==='loading'||index)return;
 status='loading';render();
 try{const r=await fetch('/data/evidence.json',{signal:AbortSignal.timeout(8000),credentials:'same-origin'});if(!r.ok)throw Error('Unavailable');const body=await r.text();if(body.length>512000)throw Error('Index too large');index=validateEvidence(JSON.parse(body));status='ready';}catch{status='error';}render();
});
$('evidence-form').addEventListener('submit',e=>{e.preventDefault();if(!index)return;query=$('evidence-query').value.slice(0,160);topic=$('evidence-topic').value;render();});
$('evidence-topic').addEventListener('change',()=>{if(!index)return;topic=$('evidence-topic').value;query=$('evidence-query').value.slice(0,160);render();});
