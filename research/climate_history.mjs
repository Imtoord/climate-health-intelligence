import {readFileSync,statSync,writeFileSync} from 'node:fs';
import {climateHistory} from '../web/climate-history-core.js';
const [input,output]=process.argv.slice(2);
if(!input||process.argv.length>4)throw Error('Usage: node research/climate_history.mjs input.json [new-output.json]');
if(statSync(input).size>1048576)throw Error('Input exceeds 1 MiB');
const result=JSON.stringify(climateHistory(JSON.parse(readFileSync(input,'utf8'))),null,2)+'\n';
if(output)writeFileSync(output,result,{flag:'wx'});else process.stdout.write(result);
