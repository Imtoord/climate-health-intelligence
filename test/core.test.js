import test from 'node:test';import assert from 'node:assert/strict';import {validCoordinates,temperature,aqiCategory,locationURL,forecastURLs,forecastRows,locationLabel,heatIndex,usablePayload,hourlyRows} from '../web/core.js';
test('coordinate validation',()=>{assert.equal(validCoordinates(90,-180),true);for(const [a,b] of [[91,0],[0,181],[NaN,0],['1',0]])assert.equal(validCoordinates(a,b),false);assert.throws(()=>forecastURLs(91,0));});
test('temperature conversion and missing values',()=>{assert.equal(temperature(0,'F'),'32°F');assert.equal(temperature(-40,'F'),'-40°F');assert.equal(temperature(null),'—');});
test('AQI boundaries and missing values',()=>{for(const [v,c] of [[0,'good'],[50,'good'],[51,'moderate'],[100,'moderate'],[101,'sensitive'],[151,'unhealthy'],[201,'veryUnhealthy'],[301,'hazardous'],[null,'unknown'],[-1,'unknown']])assert.equal(aqiCategory(v),c);});
test('safe global provider URLs',()=>{assert.equal(locationURL('القاهرة & test','ar').searchParams.get('name'),'القاهرة & test');const u=forecastURLs(-33.9,151.2);assert.equal(u.weather.searchParams.get('timezone'),'auto');assert.equal(u.air.hostname,'air-quality-api.open-meteo.com');});
test('forecast missing values',()=>{assert.deepEqual(forecastRows({time:['2027-01-01'],temperature_2m_max:[0]}),[{date:'2027-01-01',max:0,min:null}]);assert.deepEqual(forecastRows(null),[]);assert.equal(locationLabel({name:'Paris',country:'France'}),'Paris, France');});

test('NWS heat index rounded reference case and guard',()=>{assert.ok(Math.abs(heatIndex((90-32)*5/9,70)*9/5+32-105)<1);assert.equal(heatIndex(null,50),null);assert.equal(heatIndex(30,101),null);assert.equal(heatIndex(50,50),null);});
test('payload validation preserves zero and rejects missing data',()=>{for(const v of [null,{},[],{error:true},{current:{us_aqi:null}}])assert.equal(usablePayload(v,'air'),false);assert.equal(usablePayload({current:{us_aqi:0}},'air'),true);assert.equal(usablePayload({daily:{time:['2027-01-01']}},'weather'),true);});

test('hourly forecast preserves zeros and nulls and excludes past rows',()=>{const data={time:['2027-01-01T00:00','2027-01-01T01:00','2027-01-01T02:00'],us_aqi:[1,0,null]};assert.deepEqual(hourlyRows(data,'2027-01-01T01:00',['us_aqi']),[{time:'2027-01-01T01:00',us_aqi:0},{time:'2027-01-01T02:00',us_aqi:null}]);assert.deepEqual(hourlyRows(data,null,['us_aqi']),[]);});

import {mapLinks,archiveURL,archiveRows,archiveSummary,environmentalReport} from '../web/core.js';
test('map bounding boxes are valid worldwide and polar embedding is disabled',()=>{
 assert.equal(mapLinks(100,0),null);
 const u=new URL(mapLinks(1,179.99).embed);const b=u.searchParams.get('bbox').split(',').map(Number);assert.ok(b[0]<b[2]&&b[2]<=180);
 assert.equal(mapLinks(89,0).embed,null);
 assert.equal(new URL(mapLinks(-33.8,151.2).external).hostname,'www.openstreetmap.org');
});
test('archive requests a reproducible thirty-day ERA5 window',()=>{
 const u=archiveURL(1,2,new Date('2026-12-10T00:00:00Z'));assert.equal(u.searchParams.get('start_date'),'2026-11-03');assert.equal(u.searchParams.get('end_date'),'2026-12-02');assert.equal(u.searchParams.get('models'),'era5');assert.throws(()=>archiveURL(91,0));
});
test('archive preserves zeros, rejects negative rainfall and counts missing days',()=>{
 const rows=archiveRows({time:['2026-11-03','2026-11-04','2026-11-04','bad'],temperature_2m_mean:[0,null,12,1],precipitation_sum:[0,-1,3,1]});assert.equal(rows.length,2);assert.deepEqual(archiveSummary(rows),{days:2,temperatureDays:1,precipitationDays:1,mean:0,precipitation:0});assert.equal(archiveSummary([]).mean,null);
});
test('report distinguishes simulated from live data and keeps SI units',()=>{
 const s={p:{name:'X',latitude:1,longitude:2},sample:true,weather:{current:{temperature_2m:30,relative_humidity_2m:50}}};
 const demo=environmentalReport(s);assert.equal(demo.mode,'synthetic-demo');assert.equal(demo.location,null);assert.deepEqual(demo.sources,[]);assert.equal(demo.units.temperature,'C');
 const live=environmentalReport({...s,sample:false});assert.equal(live.location.latitude,1);assert.equal(live.mode,'modeled-estimates');assert.equal(environmentalReport(null),null);
});

import {nasaPowerURL,nasaPowerRows,chartSeries} from '../web/core.js';
test('NASA requests a bounded UTC historical interval',()=>{const url=nasaPowerURL(-33,151,new Date('2026-12-10T00:00:00Z'));assert.equal(url.hostname,'power.larc.nasa.gov');assert.equal(url.searchParams.get('start'),'20261012');assert.equal(url.searchParams.get('end'),'20261110');assert.equal(url.searchParams.get('time-standard'),'UTC');assert.throws(()=>nasaPowerURL(91,0));});
test('NASA requires known units, preserves zero and rejects fill values',()=>{const doc={header:{fill_value:-999},parameters:{T2M:{units:'C'},RH2M:{units:'%'},PRECTOTCORR:{units:'mm/day'}},properties:{parameter:{T2M:{20261101:0,20261102:-999,20261031:10},RH2M:{20261101:50,20261102:101},PRECTOTCORR:{20261101:0,20261102:1}}}};const rows=nasaPowerRows(doc,'20261101','20261130');assert.deepEqual(rows,[{date:'2026-11-01',temperature:0,humidity:50,rain:0},{date:'2026-11-02',temperature:null,humidity:null,rain:1}]);doc.parameters.T2M.units='F';assert.equal(nasaPowerRows(doc,'20261101','20261130')[0].temperature,null);assert.deepEqual(nasaPowerRows({},'20261101','20261130'),[]);});
test('chart series preserve missing gaps and convert temperatures only',()=>{assert.deepEqual(chartSeries([{max:0,us_aqi:0},{max:null,us_aqi:55}],['max','us_aqi'],'F'),[[0,1],[32,null],[0,55]]);});

import {COMPARISON_MODELS,comparisonRequests,comparisonRows,comparisonCoverage,dataProvenance} from '../web/core.js';
test('comparison requests explicit global models and a common 24-hour UTC grid',()=>{
 const r=comparisonRequests(1,2,new Date('2026-12-10T08:25:00Z'));
 assert.equal(r.times.length,24);assert.equal(r.times[1]-r.times[0],3600);
 for(const k of COMPARISON_MODELS){assert.equal(r.urls[k].searchParams.get('models'),k);assert.equal(r.urls[k].searchParams.get('timezone'),'GMT');assert.equal(r.urls[k].searchParams.get('start_hour'),'2026-12-10T09:00');assert.equal(r.urls[k].searchParams.get('end_hour'),'2026-12-11T08:00');}
 assert.throws(()=>comparisonRequests(91,2));
});
test('comparison matches UTC times and preserves zeros and missing values',()=>{
 const {times}=comparisonRequests(1,2,new Date('2026-12-10T00:00:00Z'));
 const payload=(t,v,unit='°C',offset=0)=>({utc_offset_seconds:offset,hourly_units:{temperature_2m:unit},hourly:{time:t,temperature_2m:v}});
 const rows=comparisonRows({gfs_global:payload([times[1],times[0]],[20,0]),icon_global:payload([times[0],times[2]],[4,30]),ecmwf_ifs025:payload([times[0]],[80],'°F')},times);
 assert.equal(rows[0].gfs_global,0);assert.equal(rows[0].spread,4);assert.equal(rows[0].ecmwf_ifs025,null);
 assert.equal(rows[1].spread,null);assert.equal(rows[2].availableModels,1);assert.equal(rows[3].availableModels,0);
 assert.deepEqual(comparisonCoverage(rows),{hours:24,comparableHours:1,allModelsHours:0,modelHours:{gfs_global:2,icon_global:2,ecmwf_ifs025:0}});
 const duplicate=comparisonRows({gfs_global:payload([times[0],times[0]],[1,2]),icon_global:payload([times[0]],[3],'°C',3600)},times);
 assert.equal(duplicate[0].availableModels,0);
});
test('provenance does not invent issue time, resolution, or synthetic retrieval',()=>{
 const weather={timezone:'UTC',current:{time:'2026-12-10T10:00'}};
 const model=dataProvenance({weather,sample:false,retrieved:'2026-12-10T10:15Z'})[0];
 assert.equal(model.type,'modeled-estimate');assert.equal(model.modelIssueTime,null);assert.equal(model.nativeResolution,null);assert.equal(model.validTime,'2026-12-10T10:00');
 const demo=dataProvenance({weather,sample:true,retrieved:'should not appear'})[0];assert.equal(demo.type,'synthetic');assert.equal(demo.retrievedUTC,null);assert.deepEqual(dataProvenance(null),[]);
});
test('model comparison charts convert temperature and preserve gaps',()=>{assert.deepEqual(chartSeries([{gfs_global:0,icon_global:null},{gfs_global:10,icon_global:20}],['gfs_global','icon_global'],'F'),[[0,1],[32,50],[null,68]]);});
