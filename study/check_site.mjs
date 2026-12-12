import fs from 'node:fs';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {filterCases,runningBounds,queryPacket,batchPacket,methods} from '../website/engine.mjs';
const read=p=>JSON.parse(fs.readFileSync(p));
for(const seal of ['FREEZE.json','FIRST_RESULTS_SEAL.json'])for(const [path,hash]of Object.entries(read(seal)))assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex'),hash,path);
const index=read('website/data/index.json'),batches=read('website/data/batches.json');
const outcomes=fs.readFileSync('results/first-outcomes.jsonl','utf8').trim().split('\n').map(JSON.parse);
const byId=new Map(outcomes.filter(r=>['control','source'].includes(r.kind)).map(r=>[r.id,r]));
assert.equal(index.cases.length,3631);assert.equal(batches.length,672);
const bundles={};for(const [key,group]of Object.entries(index.groups)){const bytes=fs.readFileSync('website/'+group.file);assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),group.runtime_sha256);bundles[key]=JSON.parse(bytes);}
for(const item of index.cases){const original=byId.get(item.id);assert.deepEqual(item.initial,original.initial);assert.deepEqual(item.reference??null,original.reference??null);const cp=item.coordinates??bundles[item.group][item.id];assert(cp.every(Number.isFinite));const family=index.families[item.family];assert.equal(cp.length,2*family.n*family.nodes.length);const packet=queryPacket(item,cp,family,.5,'Review',index);assert.deepEqual(packet.reference,item.reference??null);assert.deepEqual(packet.coordinates,cp);}
for(const state of ['all','initial','limited','1','2'])assert.equal(filterCases(index.cases,{state}).length,index.cases.filter(c=>state==='all'||state==='initial'&&!c.reference||state==='limited'&&[4,5,6].includes(c.reference?.status)||Number(state)===c.reference?.status).length);
let states=0;for(const batch of batches){const original=outcomes.find(r=>r.kind==='batch'&&r.member===batch.member&&r.block===batch.block&&r.method===batch.method);assert.deepEqual(batch,original);const bounds=runningBounds(batch);assert.equal(bounds.at(-1),batch.global_lower);for(let cursor=0;cursor<=batch.size;cursor++){assert.deepEqual(batchPacket(batch,cursor,index).batch,batch);states++;}}
for(const method of methods){const rows=batches.filter(b=>b.method===method);assert.equal(rows.length,224);assert.equal(rows.reduce((s,b)=>s+b.visited,0),index.summary.methods[method].visited);}
console.log(JSON.stringify({cases:index.cases.length,bundles:Object.keys(bundles).length,batches:batches.length,export_cursor_states:states,frozen_science:'unchanged'}));
