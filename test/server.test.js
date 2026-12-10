import test from 'node:test';import assert from 'node:assert/strict';import {spawn} from 'node:child_process';
test('HTTP allowlist and headers',async t=>{
 const child=spawn(process.execPath,['server.mjs'],{stdio:['ignore','pipe','pipe']});t.after(()=>child.kill());
 await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('startup timeout')),5000);child.stdout.once('data',()=>{clearTimeout(timer);resolve();});child.once('error',reject);child.once('exit',()=>{clearTimeout(timer);reject(Error('server exited'));});});
 const base='http://127.0.0.1:8080';const r=await fetch(base);assert.equal(r.status,200);assert.match(await r.text(),/ClimateHealth/);assert.equal(r.headers.get('x-content-type-options'),'nosniff');assert.match(r.headers.get('content-security-policy'),/frame-ancestors 'none'/);
 assert.equal((await fetch(base+'/package.json')).status,404);assert.equal((await fetch(base+'/app.js',{method:'POST'})).status,404);assert.equal((await fetch(base+'/core.js')).status,200);
 assert.equal((await fetch(base+'/global-map.js')).status,200);
 const land=await (await fetch(base+'/data/world-land.json')).json();assert.equal(land.type,'FeatureCollection');assert.equal(land.features.length,127);
 assert.equal(await (await fetch(base,{method:'HEAD'})).text(),'');
 assert.equal((await fetch(base+'/api/v1/geo/scenes?lat=100&lon=0')).status,400);
 assert.equal((await fetch(base+'/api/v1/geo/population?iso3=KEN&year=2031')).status,400);
 assert.equal((await fetch(base+'/api/v1/geo/country-search?q=x')).status,400);
 assert.equal((await fetch(base+'/api/v1/geo/scenes',{method:'POST'})).status,405);
});
