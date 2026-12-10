/** Local research report validation. Treat all imported metadata as unverified. */
export const MAX_FILE_BYTES=4*1024*1024;
const finite=Number.isFinite;
const text=(v,n=300)=>typeof v==='string'&&v.trim().length>0&&v.length<=n;
const mode=v=>v==='synthetic'||v==='research-input';
const object=v=>v&&typeof v==='object'&&!Array.isArray(v);
const integer=(v,min,max)=>Number.isSafeInteger(v)&&v>=min&&v<=max;
function requireThat(ok){if(!ok)throw new Error('Invalid research report');}
export function parseResearch(raw){
 requireThat(typeof raw==='string'&&raw.length<=MAX_FILE_BYTES);
 const d=JSON.parse(raw);requireThat(object(d));
 if(d.schema==='chi.grid-colocation.v1'){
  requireThat(mode(d.mode)&&d.units==='degC'&&integer(d.reference_year,1900,2100)&&typeof d.scene_date==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(d.scene_date)&&d.scene_date.slice(0,4)===String(d.reference_year));
  const date=new Date(d.scene_date+'T00:00:00Z');
  requireThat(finite(date.getTime())&&date.toISOString().slice(0,10)===d.scene_date);
  const n=d.total_cells,p=d.known_population_cells,s=d.valid_surface_cells,c=d.common_cells;
  requireThat(integer(n,1,1000000)&&integer(p,0,n)&&integer(s,0,n)&&integer(c,Math.max(0,p+s-n),Math.min(p,s)));
  const known=d.known_population,covered=d.covered_population,uncovered=d.uncovered_known_population;
  requireThat([known,covered,uncovered].every(x=>finite(x)&&x>=0)&&known<=p*1e9&&covered<=c*1e9&&uncovered<=(p-c)*1e9&&covered<=known&&uncovered<=known&&Math.abs(known-covered-uncovered)<=Math.max(1e-8,known*1e-12));
  requireThat(known===0?d.known_population_coverage===null:finite(d.known_population_coverage)&&Math.abs(d.known_population_coverage-covered/known)<=1e-9);
  const temp=v=>finite(v)&&v>=-125&&v<=101;
  requireThat(c===0?d.common_cell_mean_c===null:temp(d.common_cell_mean_c));
  requireThat(covered===0?d.population_weighted_surface_mean_c===null:temp(d.population_weighted_surface_mean_c));
  const src=(manifest,key,units,scene=false)=>{
   requireThat(object(manifest)&&manifest.mode===d.mode&&object(manifest.sources));
   const v=manifest.sources[key];
   requireThat(object(v)&&['dataset','version','license','period','units'].every(k=>text(v[k]))&&v.units===units&&(!scene||text(v.scene_id)&&v.period===d.scene_date));
   return {key,dataset:v.dataset,version:v.version,license:v.license,period:v.period,units:v.units,...(scene?{sceneId:v.scene_id}:{})};
  };
  const population=src(d.provenance,'population','people per cell'),surface=src(d.provenance,'surface_temperature','degC',true);
  requireThat(population.period===String(d.reference_year)&&d.provenance.sources.population.reference_year===d.reference_year);
  const up=d.upstream_surface_provenance;
  requireThat(object(up)&&up.product==='Landsat 8/9 Collection 2 Level 2'&&up.processing_level==='L2SP');
  const upstream=[src(up,'st_b10','raw DN',true),src(up,'qa_pixel','bitmask',true),src(up,'st_qa','raw DN',true)];
  requireThat(upstream.every(x=>x.sceneId===surface.sceneId));
  return {kind:'grid-colocation',mode:d.mode,units:'degC',referenceYear:d.reference_year,sceneDate:d.scene_date,totalCells:n,knownPopulationCells:p,validSurfaceCells:s,commonCells:c,knownPopulation:known,coveredPopulation:covered,uncoveredKnownPopulation:uncovered,knownPopulationCoverage:known===0?null:covered/known,commonCellMeanC:d.common_cell_mean_c,weightedSurfaceMeanC:d.population_weighted_surface_mean_c,sources:[population,surface,...upstream]};
 }
 if(d.schema==='chi.landsat-lst.v1'||d.schema==='chi.population-aggregation.v1'){
  requireThat(mode(d.mode)&&object(d.provenance)&&d.provenance.mode===d.mode&&object(d.provenance.sources));
  const source=(key,units,scene=false)=>{
   const s=d.provenance.sources[key];
   requireThat(object(s)&&['dataset','version','license','period','units'].every(k=>text(s[k]))&&s.units===units&&(!scene||text(s.scene_id)));
   return {key,dataset:s.dataset,version:s.version,license:s.license,period:s.period,units:s.units,...(scene?{sceneId:s.scene_id}:{})};
  };
  if(d.schema==='chi.landsat-lst.v1'){
   const n=d.total_cells,v=d.valid_cells;
   requireThat(d.units==='degC'&&d.provenance.product==='Landsat 8/9 Collection 2 Level 2'&&d.provenance.processing_level==='L2SP'&&integer(n,1,1000000)&&integer(v,0,n)&&finite(d.valid_fraction)&&Math.abs(d.valid_fraction-v/n)<=1e-9);
   requireThat(finite(d.max_uncertainty_k)&&d.max_uncertainty_k>0&&d.max_uncertainty_k<=100);
   requireThat(v===0?d.mean_c===null&&d.mean_reported_uncertainty_k===null:finite(d.mean_c)&&d.mean_c>=-125&&d.mean_c<=101&&finite(d.mean_reported_uncertainty_k)&&d.mean_reported_uncertainty_k>=0&&d.mean_reported_uncertainty_k<=d.max_uncertainty_k+1e-8);
   const sources=[source('st_b10','raw DN',true),source('qa_pixel','bitmask',true),source('st_qa','raw DN',true)];
   requireThat(sources.every(s=>s.sceneId===sources[0].sceneId&&s.period===sources[0].period));
   return {kind:'landsat-lst',mode:d.mode,units:'degC',totalCells:n,validCells:v,validFraction:v/n,meanC:d.mean_c,meanUncertaintyK:d.mean_reported_uncertainty_k,maxUncertaintyK:d.max_uncertainty_k,sources};
  }
  const n=d.input_cells,m=d.missing_input_cells,b=d.output_cells,c=d.complete_output_cells,f=d.factor;
  requireThat(integer(f,2,32)&&integer(n,1,1000000)&&integer(m,0,n)&&integer(b,1,n)&&b*f*f===n&&integer(c,0,b));
  requireThat(b-c<=m&&m<=(b-c)*f*f);
  const known=d.known_input_population,out=d.output_population,excluded=d.known_population_in_incomplete_blocks;
  requireThat([known,out,excluded].every(x=>finite(x)&&x>=0&&x<=1e15)&&Math.abs(known-out-excluded)<=Math.max(1e-8,known*1e-12)&&known<=(n-m)*1e9&&out<=c*f*f*1e9&&excluded<=((b-c)*f*f-m)*1e9);
  return {kind:'population-aggregation',mode:d.mode,factor:f,inputCells:n,missingInputCells:m,outputCells:b,completeOutputCells:c,knownPopulation:known,outputPopulation:out,excludedKnownPopulation:excluded,sources:[source('population','people per cell')]};
 }
 if(d.schema==='chi.thermal-research.v1'){
  requireThat(mode(d.mode)&&text(d.source)&&d.units==='C'&&text(d.method_version));
  requireThat([d.utci,d.wbgt].every(v=>v===null||finite(v)&&v>=-100&&v<=100));
  return {kind:'thermal',mode:d.mode,source:d.source,method:d.method_version,utci:d.utci,wbgt:d.wbgt};
 }
 if(d.schema==='chi.backtest-result.v1'){
  requireThat(mode(d.mode)&&d.variable==='temperature_2m'&&d.units==='C'&&integer(d.lead_hours,1,168));
  requireThat(object(d.site)&&text(d.site.id,200)&&text(d.site.spatial_support,200)&&object(d.reference)&&['station','reanalysis','synthetic'].includes(d.reference.type)&&text(d.reference.source,200)&&text(d.reference.version,200)&&(d.mode==='synthetic')===(d.reference.type==='synthetic'));
  const stamps=[d.start,d.end,d.as_of];requireThat(stamps.every(s=>typeof s==='string'&&s.endsWith('Z')&&Number.isFinite(Date.parse(s)))&&Date.parse(d.start)<Date.parse(d.end)&&Date.parse(d.end)<=Date.parse(d.as_of));
  const n=d.reference_count,c=d.common_count,b=d.baseline_count;
  requireThat(integer(n,1,8784)&&integer(c,0,n)&&integer(b,0,c)&&Array.isArray(d.models)&&d.models.length>=1&&d.models.length<=8&&Array.isArray(d.results)&&d.results.length===d.models.length);
  const metrics=(m,total,exact)=>{
   requireThat(object(m)&&integer(m.pairs,0,total)&&m.missing_pairs===total-m.pairs&&(!exact||m.pairs===total));
   for(const k of ['mae','rmse','bias'])requireThat(m.pairs===0?m[k]===null:finite(m[k])&&Math.abs(m[k])<=180&&(k==='bias'||m[k]>=0));
   if(m.pairs)requireThat(Math.abs(m.bias)<=m.mae+1e-8&&m.mae<=m.rmse+1e-8);
   return {pairs:m.pairs,missing_pairs:m.missing_pairs,mae:m.mae,rmse:m.rmse,bias:m.bias};
  };
  const seen=new Set(),models=d.models.map(m=>{
   requireThat(object(m)&&typeof m.id==='string'&&/^[A-Za-z0-9_.-]{1,64}$/.test(m.id)&&!seen.has(m.id)&&text(m.source,200)&&text(m.version,200));seen.add(m.id);
   return {id:m.id,source:m.source,version:m.version};
  });
  const results=models.map(m=>{
   const matches=d.results.filter(r=>r?.model===m.id);requireThat(matches.length===1);const r=matches[0],individual=metrics(r.individual,n,false);
   requireThat(individual.pairs>=c&&finite(r.coverage)&&Math.abs(r.coverage-individual.pairs/n)<1e-9);
   return {model:m.id,coverage:r.coverage,individual,common:metrics(r.common,c,true),baseline_matched:metrics(r.baseline_matched,b,true)};
  });
  return {kind:'backtest',mode:d.mode,units:'C',leadHours:d.lead_hours,start:d.start,end:d.end,asOf:d.as_of,site:{id:d.site.id,spatialSupport:d.site.spatial_support},reference:{type:d.reference.type,source:d.reference.source,version:d.reference.version},models,referenceCount:n,commonCount:c,baselineCount:b,persistence:metrics(d.persistence,b,true),results};
 }
 if(d.schema==='chi.calibration-result.v1'){
  requireThat(mode(d.mode)&&d.variable==='temperature_2m'&&d.units==='C'&&integer(d.lead_hours,1,168));
  requireThat(object(d.site)&&text(d.site.id,200)&&text(d.site.spatial_support,200)&&object(d.reference)&&['station','reanalysis','synthetic'].includes(d.reference.type)&&text(d.reference.source,200)&&text(d.reference.version,200)&&(d.mode==='synthetic')===(d.reference.type==='synthetic'));
  const stamps=[d.start,d.training_freeze,d.end,d.as_of];
  requireThat(stamps.every(s=>typeof s==='string'&&s.endsWith('Z')&&Number.isFinite(Date.parse(s)))&&Date.parse(d.start)<Date.parse(d.training_freeze)&&Date.parse(d.training_freeze)+d.lead_hours*3600000<Date.parse(d.end)&&Date.parse(d.end)<=Date.parse(d.as_of));
  const n=d.training_reference_count,t=d.test_reference_count,c=d.common_test_count;
  requireThat(integer(n,30,8784)&&integer(t,10,8784)&&n+t<=8784&&integer(c,10,t)&&Array.isArray(d.models)&&d.models.length>=1&&d.models.length<=8&&Array.isArray(d.results)&&d.results.length===d.models.length);
  const seen=new Set(),models=d.models.map(m=>{
   requireThat(object(m)&&typeof m.id==='string'&&/^[A-Za-z0-9_.-]{1,64}$/.test(m.id)&&!seen.has(m.id)&&text(m.source,200)&&text(m.version,200));seen.add(m.id);
   return {id:m.id,source:m.source,version:m.version};
  });
  const metrics=(m,bounded=false)=>{
   requireThat(object(m)&&m.pairs===c&&m.missing_pairs===0&&['mae','rmse','bias'].every(k=>finite(m[k])&&Math.abs(m[k])<=1e12&&(k==='bias'||m[k]>=0)));
   const tolerance=1e-8*Math.max(1,m.rmse);
   requireThat(Math.abs(m.bias)<=m.mae+tolerance&&m.mae<=m.rmse+tolerance&&(!bounded||m.rmse<=180+1e-8));
   return {pairs:c,mae:m.mae,rmse:m.rmse,bias:m.bias};
  };
  const results=models.map(m=>{
   const matches=d.results.filter(r=>r?.model===m.id);requireThat(matches.length===1);const r=matches[0],p=r.coefficients;
   requireThat(integer(r.training_pairs,30,n)&&finite(r.test_coverage)&&r.test_coverage>=c/t-1e-9&&r.test_coverage<=1&&Math.abs(r.test_coverage*t-Math.round(r.test_coverage*t))<1e-8);
   requireThat(object(p)&&finite(p.mean_bias)&&Math.abs(p.mean_bias)<=180);
   const linear=p.slope!==null;
   requireThat(linear?finite(p.slope)&&finite(p.intercept)&&Math.abs(p.slope)<=1e12&&Math.abs(p.intercept)<=1e12&&object(r.linear)&&integer(r.linear_out_of_domain,0,c):p.intercept===null&&r.linear===null&&r.linear_out_of_domain===null);
   requireThat(integer(r.bias_out_of_domain,0,c));
   return {model:m.id,trainingPairs:r.training_pairs,testCoverage:r.test_coverage,coefficients:{meanBias:p.mean_bias,slope:p.slope,intercept:p.intercept},raw:metrics(r.raw,true),biasCorrected:metrics(r.bias_corrected),linear:linear?metrics(r.linear):null,biasOutOfDomain:r.bias_out_of_domain,linearOutOfDomain:r.linear_out_of_domain};
  });
  return {kind:'calibration',mode:d.mode,units:'C',leadHours:d.lead_hours,start:d.start,end:d.end,asOf:d.as_of,trainingFreeze:d.training_freeze,site:{id:d.site.id,spatialSupport:d.site.spatial_support},reference:{type:d.reference.type,source:d.reference.source,version:d.reference.version},models,trainingReferenceCount:n,testReferenceCount:t,commonTestCount:c,results};
 }
 const m=d.chi;
 requireThat(d.type==='FeatureCollection'&&object(m)&&m.schema==='chi.ndvi-layer.v1'&&mode(m.mode)&&object(m.provenance)&&m.provenance.mode===m.mode&&text(m.source_crs)&&Array.isArray(m.source_transform)&&m.source_transform.length===6&&m.source_transform.every(finite));
 const [a,b,c,e,f,g]=m.source_transform;
 requireThat(finite(a*f-b*e)&&a*f-b*e!==0&&integer(m.grid_width,1,2500)&&integer(m.grid_height,1,2500)&&m.grid_width*m.grid_height<=2500&&m.total_cells===m.grid_width*m.grid_height);
 requireThat(Array.isArray(d.features)&&d.features.length<=m.total_cells&&m.valid_cells===d.features.length);
 const src=m.provenance.sources;
 requireThat(object(src)&&Object.keys(src).length>=2&&Object.keys(src).length<=12);
 const sources=Object.entries(src).map(([key,v])=>{
  requireThat(text(key,80)&&object(v)&&['dataset','version','license','period','units'].every(k=>text(v[k])));
  return {key,dataset:v.dataset,version:v.version,license:v.license,period:v.period,units:v.units};
 });
 const seen=new Set();
 const cells=d.features.map(feature=>{
  const p=feature?.properties,g=feature?.geometry;
  requireThat(feature?.type==='Feature'&&object(p)&&integer(p.row,0,m.grid_height-1)&&integer(p.col,0,m.grid_width-1)&&finite(p.ndvi)&&p.ndvi>=-1&&p.ndvi<=1);
  const id=p.row+':'+p.col;requireThat(!seen.has(id));seen.add(id);
  requireThat(g?.type==='Polygon'&&Array.isArray(g.coordinates)&&g.coordinates.length===1);
  const ring=g.coordinates[0];
  requireThat(Array.isArray(ring)&&ring.length===5&&ring.every(v=>Array.isArray(v)&&v.length===2&&v.every(finite)&&Math.abs(v[0])<=180&&Math.abs(v[1])<=90));
  requireThat(ring[0][0]===ring[4][0]&&ring[0][1]===ring[4][1]&&ring.slice(1).every((v,i)=>Math.abs(v[0]-ring[i][0])<=180));
  const area=ring.slice(1).reduce((sum,v,i)=>sum+ring[i][0]*v[1]-v[0]*ring[i][1],0);
  requireThat(finite(area)&&area!==0);
  return {row:p.row,col:p.col,ndvi:p.ndvi,...(m.mode==='research-input'?{ring}: {})};
 });
 return {kind:'ndvi',mode:m.mode,sourceCRS:m.source_crs,gridWidth:m.grid_width,gridHeight:m.grid_height,totalCells:m.total_cells,validCells:cells.length,sources,cells};
}
export function ndviStats(d){
 const v=d.cells.map(c=>c.ndvi);
 return {mean:v.length?v.reduce((a,b)=>a+b,0)/v.length:null,min:v.length?Math.min(...v):null,max:v.length?Math.max(...v):null,coverage:d.validCells/d.totalCells};
}
export function ndviColor(v){
 if(v<-.2)return '#805834';
 if(v<.2)return '#dfc98b';
 if(v<.5)return '#89af66';
 return '#176345';
}
export function researchPreview(d){
 if(d.kind!=='ndvi')return null;
 if(d.mode==='synthetic')return {viewBox:[0,0,d.gridWidth,d.gridHeight],cells:d.cells.map(c=>({...c,points:[[c.col,c.row],[c.col+1,c.row],[c.col+1,c.row+1],[c.col,c.row+1]]}))};
 if(!d.cells.length)return null;
 const points=d.cells.flatMap(c=>c.ring),xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);
 const minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);
 const cos=Math.max(.01,Math.cos((minY+maxY)/2*Math.PI/180));
 const width=(maxX-minX)*cos,height=maxY-minY;
 if(!(width>0&&height>0)||maxX-minX>180)return null;
 return {viewBox:[0,0,width,height],cells:d.cells.map(c=>({...c,points:c.ring.map(([x,y])=>[(x-minX)*cos,maxY-y])}))};
}
