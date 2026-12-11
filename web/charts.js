import {chartSeries} from './core.js';
const charts=new Map();
export function clearChart(id){
 const old=charts.get(id);if(old){old.observer?.disconnect();old.chart.destroy();charts.delete(id);}
 document.getElementById(id)?.replaceChildren();
}
export function drawChart(id,rows,definitions,unit,label){
 clearChart(id);const root=document.getElementById(id);
 if(!root||rows.length<2||!globalThis.uPlot)return;
 const data=chartSeries(rows,definitions.map(s=>s.key),unit);
 if(!data.slice(1).some(s=>s.some(v=>v!==null)))return;
 const host=document.createElement('div');host.className='chart-canvas';host.dir='ltr';host.setAttribute('aria-hidden','true');root.append(host);
 const colors=['#11796e','#a15c19','#647ac0'];
 const options={width:Math.max(180,Math.floor(root.clientWidth)),height:220,scales:{x:{time:false}},cursor:{drag:{x:false,y:false}},legend:{show:true},series:[{},...definitions.map((d,i)=>({label:d.label,stroke:colors[i%colors.length],width:2,spanGaps:false,points:{show:rows.length<8}}))],axes:[{stroke:'#526b65',grid:{show:false},values:(_u,values)=>values.map(v=>Number.isInteger(v)?label(rows[v]??{}):'')},{stroke:'#526b65',grid:{stroke:'#d8e5e0'},size:52}]};
 try{
  const chart=new globalThis.uPlot(options,data,host);
  const observer=new ResizeObserver(()=>{const width=Math.floor(root.clientWidth);if(width>=180&&width!==chart.width)chart.setSize({width,height:220});});
  observer.observe(root);charts.set(id,{chart,observer});
 }catch{root.replaceChildren();/* accessible data table remains available */}
}
