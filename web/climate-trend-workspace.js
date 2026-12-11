import {climateTrend} from './climate-trend-core.js';
import {syntheticTrendInput,trendChartRows} from './climate-trend-view.js';
import {displayTemperature} from './climate-history-view.js';
import {drawChart,clearChart} from './charts.js';
const $=id=>document.getElementById(id);
const strings={"en":{"title":"Climate trend analysis","note":"Describe historical annual 2 m air temperature changes. Local monthly inputs only; no provider requests or independent validation.","file":"Trend input JSON (up to 1 MiB)","demo":"Load synthetic trend","clear":"Clear trend","export":"Export trend report","empty":"No trend loaded.","loading":"Reading local input…","invalid":"Invalid trend input.","ready":"Local trend analysis ready.","synthetic":"SYNTHETIC — fictional site, not observed data","research":"RESEARCH INPUT — independently unverified","period":"Period","complete":"Complete years","slope":"Fitted change per decade","change":"Fitted endpoint change","r2":"Descriptive R²","chart":"Annual means and fitted historical trend","annual":"Annual means and fitted values","year":"Year","months":"Valid months","mean":"Annual mean","fit":"Fitted value","short":"At least 30 consecutive years required by CHI policy.","missing":"Incomplete annual series; fit withheld.","limits":"Day-weighted complete annual means; OLS describes the selected interval only. No significance tests, confidence interval, extrapolation, attribution or health inference. Source homogeneity and serial dependence are not assessed."},"ar":{"title":"تحليل الاتجاه المناخي","note":"صف التغير التاريخي في متوسط حرارة الهواء السنوي عند مترين. مدخلات شهرية محلية فقط؛ دون طلبات لمزودي البيانات أو تحقق مستقل.","file":"ملف الاتجاه المناخي JSON (حتى 1 ميجابايت)","demo":"تحميل اتجاه اصطناعي","clear":"مسح الاتجاه","export":"تصدير تقرير الاتجاه","empty":"لم تُحمّل بيانات الاتجاه.","loading":"جارٍ قراءة الملف المحلي…","invalid":"مدخل اتجاه مناخي غير صالح.","ready":"التحليل المحلي للاتجاه جاهز.","synthetic":"بيانات اصطناعية — منطقة وهمية وليست رصدًا حقيقيًا","research":"مدخل بحثي — غير متحقق منه مستقلًا","period":"الفترة","complete":"السنوات المكتملة","slope":"التغير المقدّر لكل عقد","change":"التغير المقدّر بين طرفي الفترة","r2":"معامل التحديد الوصفي R²","chart":"المتوسطات السنوية والاتجاه التاريخي المقدّر","annual":"المتوسطات السنوية والقيم المقدّرة","year":"السنة","months":"الأشهر الصالحة","mean":"المتوسط السنوي","fit":"القيمة المقدّرة","short":"تتطلب سياسة CHI ثلاثين سنة متتالية على الأقل.","missing":"السلسلة السنوية غير مكتملة؛ حُجب تقدير الاتجاه.","limits":"متوسطات سنوية مكتملة موزونة بالأيام؛ يصف الانحدار الفترة المختارة فقط. لا اختبارات دلالة أو فترات ثقة أو استقراء أو إسناد سببي أو استنتاج صحي. لم يُقيّم تجانس المصدر أو الارتباط التسلسلي."}};
let lang='en',unit='C',report=null,status='empty',generation=0;
const t=k=>strings[lang][k]??k;
function el(tag,value='',cls){const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;return e;}
function metric(label,value){const e=el('article','','metric');e.append(el('span',label),el('strong',value));return e;}
function fmt(v,diff=false){return v===null?'—':new Intl.NumberFormat(lang,{maximumFractionDigits:3,signDisplay:diff?'exceptZero':'auto'}).format(displayTemperature(v,unit,diff))+' °'+unit;}
function table(rows){const tab=el('table'),head=el('thead'),hr=el('tr'),body=el('tbody');tab.append(el('caption',t('annual')));for(const h of ['year','months','mean','fit']){const th=el('th',t(h));th.scope='col';hr.append(th);}head.append(hr);tab.append(head);for(const a of rows){const tr=el('tr');for(const v of [a.year,a.validMonths+'/12',fmt(a.meanC),fmt(a.fittedC)])tr.append(el('td',String(v)));body.append(tr);}tab.append(body);return tab;}
function render(){
 document.querySelectorAll('[data-trend]').forEach(e=>e.textContent=t(e.dataset.trend));
 $('trend-status').textContent=t(status);$('trend-content').hidden=!report;$('trend-export').disabled=!report;$('trend-clear').disabled=!report&&status==='empty';
 clearChart('trend-chart');$('trend-table').replaceChildren();$('trend-metrics').replaceChildren();$('trend-source').textContent='';$('trend-mode').textContent='';$('trend-reasons').textContent='';
 if(!report)return;
 $('trend-mode').textContent=t(report.mode==='synthetic'?'synthetic':'research');
 $('trend-source').textContent=[report.site.id,report.site.spatialSupport,report.source.dataset,report.source.version,report.source.type,report.source.license,'asOf '+report.asOf].join(' · ');
 const fit=report.fit;
 $('trend-metrics').append(metric(t('period'),report.startYear+' — '+report.endYear),metric(t('complete'),report.completeYears+'/'+report.requestedYears),metric(t('slope'),fmt(fit?.slopeCPerDecade??null,true)),metric(t('change'),fmt(fit?.fittedChangeC??null,true)),metric(t('r2'),fit?.rSquared==null?'—':new Intl.NumberFormat(lang,{maximumFractionDigits:3}).format(fit.rSquared)));
 $('trend-reasons').textContent=report.reasons.map(r=>t(r==='window-shorter-than-30-years'?'short':'missing')).join(' ');
 const rows=trendChartRows(report);
 drawChart('trend-chart',rows,[{key:'mean',label:t('mean')},{key:'temperature',label:t('fit')}],unit,r=>String(r.year??''));
 $('trend-table').append(table(report.annual.map((a,i)=>({...a,fittedC:rows[i].temperature}))));
}
function load(input){report=climateTrend(input);status='ready';render();}
export function translateTrend(next,nextUnit){lang=next;unit=nextUnit;render();}
$('trend-file').addEventListener('change',async()=>{const id=++generation,file=$('trend-file').files?.[0];report=null;status=file?'loading':'empty';render();if(!file)return;try{if(file.size>1048576)throw Error();const raw=await file.text();if(id!==generation)return;load(JSON.parse(raw));}catch{if(id!==generation)return;report=null;status='invalid';render();}});
$('trend-demo').addEventListener('click',()=>{generation++;$('trend-file').value='';load(syntheticTrendInput());});
$('trend-clear').addEventListener('click',()=>{generation++;report=null;status='empty';$('trend-file').value='';render();});
$('trend-export').addEventListener('click',()=>{if(!report)return;const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='chi-climate-trend.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
