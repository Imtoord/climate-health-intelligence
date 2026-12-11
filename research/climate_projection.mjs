import {readFileSync,statSync,writeFileSync} from 'node:fs';
import {climateProjection} from '../web/climate-projection-core.js';
const [input,output,...extra]=process.argv.slice(2);
if(!input||extra.length)throw Error('Usage: node research/climate_projection.mjs input.json [new-output.json]');
if(statSync(input).size>1048576)throw Error('Input exceeds 1 MiB');
const result=JSON.stringify(climateProjection(JSON.parse(readFileSync(input,'utf8'))),null,2)+'\n';
if(output)writeFileSync(output,result,{flag:'wx'});else process.stdout.write(result);
