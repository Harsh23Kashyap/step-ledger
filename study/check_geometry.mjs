import fs from 'node:fs';import assert from 'node:assert/strict';import {makeElement,edgeSamples} from '../website/geometry.mjs';
const controls=JSON.parse(fs.readFileSync(new URL('../inputs/controls.json',import.meta.url)));const families={};
for(const c of controls.filter(c=>c.map==='identity')){
 const n=c.dimension,nodes=[];for(let i=0;i<c.control_coordinates.length;i+=2*n)nodes.push(Array.from({length:n},(_,j)=>c.control_coordinates[i+2*j]));
 families[`${n}-${c.simplex_dimension}-${c.order}`]={n,s:c.simplex_dimension,p:c.order,nodes};
}
let evaluations=0,maxError=0;
for(const c of controls){
 const family=families[`${c.dimension}-${c.simplex_dimension}-${c.order}`],element=makeElement(family,c.control_coordinates);
 for(const time of [0,.125,.25,.375,.5,.625,.75,.875,1])for(const point of [...family.nodes,Array(family.n).fill(.125)]){
  const actual=element.evaluate(point,time);
  let expected=1;
  if(c.map==='single_flip')expected=1-2*time;
  if(c.map==='double_flip')expected=(1-3*time)*(1-1.5*time);
  if(c.map==='curved_boundary')expected=1-2*time*point[0];
  const error=Math.abs(actual.determinant-expected);maxError=Math.max(error,maxError);assert(error<1e-8,c.id);evaluations++;
 }
 const edges=edgeSamples(element,family.n,family.s,.25);assert(edges.every(edge=>edge.length===25&&edge.flat().every(Number.isFinite)));
}
console.log(JSON.stringify({controls:controls.length,families:Object.keys(families).length,evaluations,maxAbsoluteDeterminantError:maxError,passed:true,scope:'Viewer interpolation only; finite numerical checks do not certify validity.'}));
