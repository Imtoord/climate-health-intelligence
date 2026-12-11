/** Fictional baseline and sensitivity cases. */
export function syntheticScenarioInput(){
 const site={id:'fictional-sensitivity-site',spatialSupport:'synthetic grid cell'};
 const source={dataset:'synthetic monthly sensitivity fixture',version:'1',license:'synthetic',type:'synthetic',spatialSupport:site.spatialSupport,timeSupport:'UTC-calendar-month-mean'};
 return {schema:'chi.environmental-sensitivity-input.v1',mode:'synthetic',site,baselineYear:2024,asOf:'2025-01-01',sources:{temperature:{...source,variable:'temperature_2m',units:'degC'},pm25:{...source,variable:'pm2_5',units:'ug/m3'}},rows:Array.from({length:12},(_,i)=>({month:'2024-'+String(i+1).padStart(2,'0'),temperature:20,pm25:20})),scenarios:[{id:'unchanged',label:'Unchanged',temperatureDeltaC:0,pm25ChangePercent:0},{id:'warmer',label:'Warmer / lower PM2.5',temperatureDeltaC:2,pm25ChangePercent:-25},{id:'cooler',label:'Cooler / higher PM2.5',temperatureDeltaC:-1,pm25ChangePercent:25}]};
}
