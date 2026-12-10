import {parseResearch,MAX_FILE_BYTES,ndviStats,ndviColor,researchPreview} from './research-core.js';
const $=id=>document.getElementById(id),ns='http://www.w3.org/2000/svg';
let report=null,status='',generation=0,language='en',unit='C';
const strings={
 en:{researchTitle:'Scientific research workspace',researchNote:'Open local output from the CHI research tools. Files stay in this browser and are not attached to the selected city. Imported metadata is not independently verified.',researchFile:'Research JSON or GeoJSON file (up to 4 MB)',researchClear:'Clear',researchExport:'Export separate research preview',researchInvalid:'Invalid or unsupported research file.',researchReady:'Local research file loaded.',researchSynthetic:'SYNTHETIC — not observed data',researchInput:'RESEARCH INPUT — source not independently verified',researchSource:'Source',researchMethod:'Method',researchCoverage:'Valid native cells',researchMean:'Mean NDVI',researchMin:'Minimum',researchMax:'Maximum',researchGrid:'Native grid',researchCRS:'Source CRS',researchPreview:'Native-cell preview',researchLegend:'NDVI bands (display only); gray background = no displayed value.',researchDisclaimer:'Environmental research only. No medical assessment, work clearance or official warning.',researchEmpty:'No valid cells to display.'},
 ar:{researchTitle:'مساحة البحث العلمي',researchNote:'افتح مخرجات أدوات CHI البحثية محليًا. تبقى الملفات في المتصفح ولا ترتبط بالمدينة المختارة. لم يتم التحقق المستقل من بيانات المصدر المستوردة.',researchFile:'ملف JSON أو GeoJSON بحثي (حتى 4 ميجابايت)',researchClear:'مسح',researchExport:'تصدير المعاينة البحثية منفصلة',researchInvalid:'ملف بحثي غير صالح أو غير مدعوم.',researchReady:'تم تحميل الملف البحثي محليًا.',researchSynthetic:'بيانات محاكاة — ليست رصدًا حقيقيًا',researchInput:'مدخل بحثي — المصدر غير متحقق منه مستقلًا',researchSource:'المصدر',researchMethod:'المنهجية',researchCoverage:'الخلايا الأصلية الصالحة',researchMean:'متوسط NDVI',researchMin:'الأدنى',researchMax:'الأقصى',researchGrid:'الشبكة الأصلية',researchCRS:'نظام الإحداثيات الأصلي',researchPreview:'معاينة الخلايا الأصلية',researchLegend:'فئات NDVI للعرض فقط؛ الخلفية الرمادية تعني عدم وجود قيمة معروضة.',researchDisclaimer:'للبحث البيئي فقط. ليس تقييمًا طبيًا أو تصريح عمل أو تحذيرًا رسميًا.',researchEmpty:'لا توجد خلايا صالحة للعرض.'}
};
const t=k=>strings[language][k]??k;
function el(tag,value,cls){const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;return e;}
function metric(label,value){const e=el('article','','metric');e.append(el('span',label),el('strong',value));return e;}
function render(){
 const root=$('research-values'),svg=$('research-svg'),metadata=$('research-meta');
 root.replaceChildren();svg.replaceChildren();metadata.replaceChildren();svg.hidden=true;svg.setAttribute('hidden','');
 $('research-status').textContent=status?t(status):'';$('research-mode').textContent=report?t(report.mode==='synthetic'?'researchSynthetic':'researchInput'):'';
 $('research-export').disabled=!report;$('research-clear').disabled=!report&&!status;
 const fmt=v=>Number.isFinite(v)?new Intl.NumberFormat(language,{maximumFractionDigits:3}).format(v):'—';
 if(!report)return;
 if(report.kind==='thermal'){
  const temp=v=>v===null?'—':fmt(unit==='F'?v*9/5+32:v)+' °'+unit;
  root.append(metric('UTCI',temp(report.utci)),metric('WBGT',temp(report.wbgt)));
  metadata.append(el('p',t('researchSource')+': '+report.source),el('p',t('researchMethod')+': '+report.method));return;
 }
 const stats=ndviStats(report);
 root.append(metric(t('researchCoverage'),report.validCells+'/'+report.totalCells),metric(t('researchMean'),fmt(stats.mean)),metric(t('researchMin'),fmt(stats.min)),metric(t('researchMax'),fmt(stats.max)));
 metadata.append(el('p',t('researchGrid')+': '+report.gridWidth+' × '+report.gridHeight));
 if(report.mode!=='synthetic')metadata.append(el('p',t('researchCRS')+': '+report.sourceCRS));
 for(const s of report.sources)metadata.append(el('p',[s.key,s.dataset,s.version,s.period,s.license,s.units].join(' · ')));
 const preview=researchPreview(report);
 if(!preview){metadata.append(el('p',t('researchEmpty')));return;}
 svg.hidden=false;svg.removeAttribute('hidden');svg.setAttribute('viewBox',preview.viewBox.join(' '));svg.setAttribute('aria-label',t('researchPreview'));
 for(const c of preview.cells){const shape=document.createElementNS(ns,'polygon');shape.setAttribute('points',c.points.map(p=>p.join(',')).join(' '));shape.setAttribute('fill',ndviColor(c.ndvi));const title=document.createElementNS(ns,'title');title.textContent='NDVI '+fmt(c.ndvi)+' · '+c.row+', '+c.col;shape.append(title);svg.append(shape);}
}
export function translateResearch(lang,nextUnit){language=lang;unit=nextUnit;document.querySelectorAll('[data-research]').forEach(e=>e.textContent=t(e.dataset.research));render();}
$('research-file').addEventListener('change',async()=>{
 const id=++generation,file=$('research-file').files?.[0];report=null;status='';render();
 if(!file)return;
 try{if(file.size>MAX_FILE_BYTES)throw Error('Too large');const parsed=parseResearch(await file.text());if(id!==generation)return;report=parsed;status='researchReady';}
 catch{if(id!==generation)return;report=null;status='researchInvalid';}render();
});
$('research-clear').addEventListener('click',()=>{generation++;report=null;status='';$('research-file').value='';render();});
$('research-export').addEventListener('click',()=>{
 if(!report)return;
 const payload={schema:'chi.local-research-preview.v1',data:report,limitation:'Imported, unverified research output; not attached to weather or health assessment.'};
 const url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}));
 const a=document.createElement('a');a.href=url;a.download='chi-research-preview.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
