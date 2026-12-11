import {climateHistory} from './climate-history-core.js';
import {syntheticClimateInput,displayTemperature,climateYear} from './climate-history-view.js';
const $=id=>document.getElementById(id);
const strings={
 en:{title:'Climate Time Machine',note:'Compare monthly 2 m air temperature with the same calendar month in 1991–2020. Local files only; no provider requests or independent data validation.',file:'Monthly input JSON (up to 1 MiB)',demo:'Load synthetic climate example',clear:'Clear climate data',export:'Export climate report',year:'Target year',ready:'Local climate analysis ready.',invalid:'Invalid climate input.',synthetic:'SYNTHETIC — not observed data',research:'RESEARCH INPUT — not independently verified',annual:'Annual anomaly',paired:'Paired months',normal:'Complete reference months',chart:'Monthly anomalies relative to 1991–2020',missing:'Missing or incomplete reference',month:'Month',target:'Target mean',baseline:'Reference mean',anomaly:'Anomaly',coverage:'Reference years',annualTable:'Annual comparisons (complete years only)',limits:'Missing values stay missing. Annual summaries need 12 paired months; differences use target-year day weights. Reference completeness is a CHI research policy, not a certified WMO normal. No trend or health inference.',source:'Source',noData:'No data loaded.'},
 ar:{title:'آلة الزمن المناخية',note:'قارن حرارة الهواء الشهرية عند مترين بمتوسط الشهر نفسه خلال 1991–2020. الملفات محلية فقط؛ لا توجد طلبات لمزود البيانات أو تحقق مستقل.',file:'ملف المدخلات الشهرية JSON (حتى 1 ميجابايت)',demo:'تحميل مثال مناخي اصطناعي',clear:'مسح البيانات المناخية',export:'تصدير التقرير المناخي',year:'السنة المستهدفة',ready:'التحليل المناخي المحلي جاهز.',invalid:'مدخل مناخي غير صالح.',synthetic:'بيانات اصطناعية — ليست رصدًا حقيقيًا',research:'مدخل بحثي — غير متحقق منه مستقلًا',annual:'الانحراف السنوي',paired:'الأشهر المقترنة',normal:'الأشهر المرجعية المكتملة',chart:'الانحرافات الشهرية عن 1991–2020',missing:'بيانات مفقودة أو مرجع غير مكتمل',month:'الشهر',target:'متوسط الفترة',baseline:'المتوسط المرجعي',anomaly:'الانحراف',coverage:'سنوات المرجع',annualTable:'المقارنات السنوية (السنوات المكتملة فقط)',limits:'تبقى القيم المفقودة مجهولة. تتطلب المقارنة السنوية 12 شهرًا مقترنًا، وتستخدم أوزان أيام السنة المستهدفة. اكتمال المرجع سياسة بحثية خاصة بالمشروع وليس معيارًا معتمدًا من WMO. لا استنتاج لاتجاه مناخي أو خطر صحي.',source:'المصدر',noData:'لم تُحمّل بيانات.'}
};
let lang='en',unit='C',report=null,status='noData',generation=0,year=null;
const t=k=>strings[lang][k]??k;
function el(tag,value,cls){const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;return e;}
function metric(label,value){const e=el('article','','metric');e.append(el('span',label),el('strong',value));return e;}
const fmt=(v,diff=false)=>v===null?'—':new Intl.NumberFormat(lang,{maximumFractionDigits:2,signDisplay:diff?'exceptZero':'auto'}).format(displayTemperature(v,unit,diff))+' °'+unit;
function table(caption,headers,rows){
 const wrap=el('div','','table-scroll'),tab=el('table',''),head=el('thead',''),hr=el('tr',''),body=el('tbody','');
 tab.append(el('caption',caption));for(const h of headers){const th=el('th',h);th.scope='col';hr.append(th);}head.append(hr);tab.append(head);
 for(const values of rows){const tr=el('tr','');for(const v of values)tr.append(el('td',String(v)));body.append(tr);}tab.append(body);wrap.append(tab);return wrap;
}
function render(){
 document.querySelectorAll('[data-climate]').forEach(e=>e.textContent=t(e.dataset.climate));
 $('climate-status').textContent=t(status);$('climate-content').hidden=!report;$('climate-export').disabled=!report;$('climate-clear').disabled=!report&&status==='noData';
 if(!report){$('climate-metrics').replaceChildren();$('climate-chart').replaceChildren();$('climate-tables').replaceChildren();$('climate-source').textContent='';$('climate-mode').textContent='';$('climate-year').replaceChildren();return;}
 $('climate-mode').textContent=t(report.mode==='synthetic'?'synthetic':'research');
 const sel=$('climate-year');sel.replaceChildren(...report.annual.map(a=>{const o=el('option',String(a.year));o.value=String(a.year);return o;}));sel.value=String(year);
 const v=climateYear(report,year);
 $('climate-source').textContent=t('source')+': '+[report.site.id,report.site.spatialSupport,report.source.dataset,report.source.version,report.source.type,report.source.license,report.start+' — '+report.end,'asOf '+report.asOf].join(' · ');
 $('climate-metrics').replaceChildren(metric(t('annual'),fmt(v.annual.anomalyC,true)),metric(t('paired'),v.annual.pairedMonths+'/'+v.annual.requestedMonths),metric(t('normal'),report.normals.filter(n=>n.meanC!==null).length+'/12'));
 const chart=$('climate-chart');chart.replaceChildren();
 for(const r of v.rows){
  const row=el('div','','climate-bar-row'),stamp=el('span',r.month),track=el('div','','climate-track'),value=el('span',fmt(r.anomalyC,true));
  if(r.anomalyC===null){track.append(el('span',t('missing'),'climate-missing'));}
  else{const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 200 16');svg.setAttribute('aria-hidden','true');svg.setAttribute('preserveAspectRatio','none');const width=Math.abs(r.anomalyC)/v.scale*96;const rect=document.createElementNS(ns,'rect');rect.setAttribute('x',String(r.anomalyC<0?100-width:100));rect.setAttribute('width',String(width));rect.setAttribute('height','12');rect.setAttribute('y','2');rect.setAttribute('class',r.anomalyC<0?'climate-negative':'climate-positive');const line=document.createElementNS(ns,'line');line.setAttribute('x1','100');line.setAttribute('x2','100');line.setAttribute('y1','0');line.setAttribute('y2','16');line.setAttribute('class','climate-zero');svg.append(rect,line);track.append(svg);}
  row.append(stamp,track,value);chart.append(row);
 }
 $('climate-tables').replaceChildren(table(t('chart'),[t('month'),t('target'),t('baseline'),t('anomaly'),t('coverage')],v.rows.map(r=>[r.month,fmt(r.valueC),fmt(r.baselineC),fmt(r.anomalyC,true),report.normals[Number(r.month.slice(5))-1].validYears+'/30'])),table(t('annualTable'),[t('year'),t('paired'),t('target'),t('baseline'),t('anomaly')],report.annual.map(r=>[r.year,r.pairedMonths+'/12',fmt(r.meanC),fmt(r.matchedBaselineC),fmt(r.anomalyC,true)])));
}
function load(input){report=climateHistory(input);year=report.annual.at(-1).year;status='ready';render();}
export function translateClimate(next,nextUnit){lang=next;unit=nextUnit;render();}
$('climate-file').addEventListener('change',async()=>{const id=++generation,file=$('climate-file').files?.[0];report=null;status='noData';render();if(!file)return;try{if(file.size>1048576)throw Error();const raw=await file.text();if(id!==generation)return;load(JSON.parse(raw));}catch{if(id!==generation)return;report=null;status='invalid';render();}});
$('climate-demo').addEventListener('click',()=>{generation++;$('climate-file').value='';load(syntheticClimateInput());});
$('climate-clear').addEventListener('click',()=>{generation++;report=null;year=null;status='noData';$('climate-file').value='';render();});
$('climate-year').addEventListener('change',()=>{if(report){year=Number($('climate-year').value);render();}});
$('climate-export').addEventListener('click',()=>{if(!report)return;const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='chi-climate-history.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
