import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {PUBLIC_ASSETS,OFFLINE_CACHE,OFFLINE_PREFIX,publicAsset} from '../web/pwa-assets.js';
const origin='https://chi.invalid';
test('all offline assets exist and are distinct, local public files',()=>{
 assert.equal(new Set(PUBLIC_ASSETS).size,PUBLIC_ASSETS.length);
 assert.ok(OFFLINE_CACHE.startsWith(OFFLINE_PREFIX));
 for(const path of PUBLIC_ASSETS){
  assert.ok(publicAsset(origin+path,'GET',origin));
  assert.ok(existsSync(new URL('../web'+(path==='/'?'/index.html':path),import.meta.url)),path);
 }
 const manifest=JSON.parse(readFileSync(new URL('../web/manifest.webmanifest',import.meta.url),'utf8'));
 assert.equal(manifest.start_url,'/');assert.equal(manifest.scope,'/');assert.equal(manifest.display,'standalone');
 for(const icon of manifest.icons)assert.ok(PUBLIC_ASSETS.includes(icon.src));
});
test('no queries, API, identity, user content, non-GET or external resources',()=>{
 for(const path of ['/api/v1/observations/latest','/institution/login','/institution/callback','/health/live','/?location=private','/data/evidence.json?foo=1','/user-file.json','/vendor/maplibre/maplibre-gl.mjs'])assert.equal(publicAsset(origin+path,'GET',origin),false,path);
 assert.equal(publicAsset(origin+'/','POST',origin),false);
 assert.equal(publicAsset('https://other.invalid/app.js','GET',origin),false);
});
