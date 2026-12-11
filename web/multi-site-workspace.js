import {compareSites,syntheticSites} from './multi-site-core.js';
import {displayTemperature} from './climate-history-view.js';
const $=id=>document.getElementById(id);
const strings={en:{title:'Multi-site climate comparison',note:'Compare two to five sites with the same source, version, spatial support and time window. Each site uses its own 1991–2020 reference. Files remain local.',file:'Select 2–5 monthly input JSON files (1 MiB each)',demo:'Load fictional sites',clear:'Clear comparison',export:'Export comparison',year:'Target year',ready:'Local comparison ready.',invalid:'Invalid or incompatible climate inputs.',empty:'No comparison loaded.',synthetic:'SYNTHETIC — fictional sites',research:'RESEARCH INPUT — independently unverified',common:'Common paired months',site:'Site',mean:'Annual air temperature',anomaly:'Annual anomaly',month:'Month',matched:'Common month?',yes:'Yes',no:'No',annual:'Annual comparison — all 12 common months required',monthly:'Monthly anomalies — unmatched months suppressed',limits:'Metadata and spatial support are operator-attested. Annual comparison is withheld if any site lacks a paired month. No ranking, health risk, trend or geographic verification.'},ar:{title:'المقارنة المناخية بين المناطق',note:'قارن منطقتين إلى خمس مناطق بنفس المصدر والإصدار والدعم المكاني والفترة. لكل منطقة مرجعها الخاص خلال 1991–2020. تبقى الملفات محلية.',file:'اختر 2–5 ملفات JSON شهرية (1 ميجابايت لكل ملف)',demo:'تحميل مناطق اصطناعية',clear:'مسح المقارنة',export:'تصدير المقارنة',year:'السنة المستهدفة',ready:'المقارنة المحلية جاهزة.',invalid:'مدخلات مناخية غير صالحة أو غير متوافقة.',empty:'لم تُحمّل مقارنة.',synthetic:'بيانات اصطناعية — مناطق وهمية',research:'مدخل بحثي — غير متحقق منه مستقلًا',common:'الأشهر المشتركة المقترنة',site:'المنطقة',mean:'متوسط حرارة الهواء السنوي',anomaly:'الانحراف السنوي',month:'الشهر',matched:'شهر مشترك؟',yes:'نعم',no:'لا',annual:'المقارنة السنوية — يلزم اكتمال 12 شهرًا مشتركًا',monthly:'الانحرافات الشهرية — تُحجب الأشهر غير المشتركة',limits:'المصدر والدعم المكاني يحددهما مقدم البيانات. تُحجب المقارنة السنوية عند نقص شهر مقترن في أي منطقة. لا تصنيف للمناطق أو مخاطر صحية أو اتجاهات أو تحقق جغرافي.'}};
let lang='en',unit='C',report=null,year=null,status='empty',generation=0;
const t=k=>strings[lang][k]??k;
function el(tag,text){const e=document.createElement(tag);e.textContent=text;return e;}
const fmt=(v,diff=false)=>v===null?'—':new Intl.NumberFormat(lang,{maximumFractionDigits:2,signDisplay:diff?'exceptZero':'auto'}).format(displayTemperature(v,unit,diff))+' °'+unit;
function table(caption,headers,rows){const wrap=el('div','');wrap.className='table-scroll';const tab=el('table',''),head=el('thead',''),hr=el('tr',''),body=el('tbody','');tab.append(el('caption',caption));for(const h of headers){const th=el('th',h);th.scope='col';hr.append(th);}head.append(hr);tab.append(head);for(const row of rows){const tr=el('tr','');for(const v of row)tr.append(el('td',String(v)));body.append(tr);}tab.append(body);wrap.append(tab);return wrap;}
function render(){
 document.querySelectorAll('[data-multi]').forEach(e=>e.textContent=t(e.dataset.multi));
 $('multi-status').textContent=t(status);$('multi-content').hidden=!report;$('multi-export').disabled=!report;$('multi-clear').disabled=!report&&status==='empty';
 $('multi-results').replaceChildren();$('multi-mode').textContent='';$('multi-source').textContent='';$('multi-coverage').textContent='';
 const sel=$('multi-year');sel.replaceChildren();if(!report)return;
 $('multi-mode').textContent=t(report.mode==='synthetic'?'synthetic':'research');
 for(const a of report.annual){const o=el('option',String(a.year));o.value=String(a.year);sel.append(o);}sel.value=String(year);
 const a=report.annual.find(a=>a.year===year);
 $('multi-coverage').textContent=t('common')+': '+a.commonMonths+'/'+a.requestedMonths;
 $('multi-source').textContent=[report.source.dataset,report.source.version,report.source.type,report.source.license,report.spatialSupport,report.start+' — '+report.end,'asOf '+report.asOf].join(' · ');
 const rows=report.months.filter(r=>r.month.startsWith(String(year)+'-'));
 $('multi-results').append(table(t('annual'),[t('site'),t('mean'),t('anomaly')],a.values.map(v=>[v.siteId,fmt(v.meanC),fmt(v.anomalyC,true)])),table(t('monthly'),[t('month'),t('matched'),...report.sites.map(s=>s.id)],rows.map(r=>[r.month,t(r.common?'yes':'no'),...r.values.map(v=>r.common?fmt(v.anomalyC,true):'—')])));
}
function load(inputs){report=compareSites(inputs);year=report.annual.at(-1).year;status='ready';render();}
export function translateMulti(next,nextUnit){lang=next;unit=nextUnit;render();}
$('multi-files').addEventListener('change',async()=>{const id=++generation,files=Array.from($('multi-files').files??[]);report=null;status='empty';render();if(!files.length)return;try{if(files.length<2||files.length>5||files.some(f=>f.size>1048576))throw Error();const inputs=await Promise.all(files.map(async f=>JSON.parse(await f.text())));if(id!==generation)return;load(inputs);}catch{if(id!==generation)return;report=null;status='invalid';render();}});
$('multi-demo').addEventListener('click',()=>{generation++;$('multi-files').value='';load(syntheticSites());});
$('multi-clear').addEventListener('click',()=>{generation++;report=null;year=null;status='empty';$('multi-files').value='';render();});
$('multi-year').addEventListener('change',()=>{if(report){year=Number($('multi-year').value);render();}});
$('multi-export').addEventListener('click',()=>{if(!report)return;const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='chi-multi-site-climate.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
