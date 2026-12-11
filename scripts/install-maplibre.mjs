// Optional local assets; npm verifies tarball integrity, no install scripts executed.
import {mkdtemp, mkdir,copyFile,rm,readFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
const version='6.21.0', temp=await mkdtemp(join(tmpdir(),'chi-maplibre-'));
try{
 const npm=process.platform==='win32'?'npm.cmd':'npm';
 const output=execFileSync(npm,['pack','maplibre-gl@'+version,'--ignore-scripts','--json','--pack-destination',temp],{encoding:'utf8',shell:process.platform==='win32'});
 const packed=JSON.parse(output)[0];
 if(packed.version!==version||packed.name!=='maplibre-gl'||!/^maplibre-gl-6\.21\.0\.tgz$/.test(packed.filename))throw Error('Unexpected package');
 // Extract only explicitly selected files, never execute package contents.
 const paths=['package/package.json','package/dist/maplibre-gl.mjs','package/dist/maplibre-gl-worker.mjs','package/dist/maplibre-gl.css','package/LICENSE.txt'];
 execFileSync('tar',['-xzf',join(temp,packed.filename),'-C',temp,...paths]);
 const metadata=JSON.parse(await readFile(join(temp,'package/package.json'),'utf8'));
 if(metadata.version!==version)throw Error('Unexpected version');
 const target=new URL('../web/vendor/maplibre/',import.meta.url);
 await mkdir(target,{recursive:true});
 for(const file of paths.slice(1)){await copyFile(join(temp,file),new URL(file.split('/').at(-1),target));}
 console.log('Installed optional MapLibre '+version+'; npm integrity: '+packed.integrity);
}finally{await rm(temp,{recursive:true,force:true});}
