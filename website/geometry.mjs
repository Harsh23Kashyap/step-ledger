// Numerical geometry for the viewer. These samples are not validity certificates.
export function monomials(n,s,p){
 const result=[];
 function visit(prefix){if(prefix.length===n){if(prefix.slice(0,s).reduce((a,b)=>a+b,0)<=p)result.push(prefix);return;}
  for(let k=0;k<=p;k++)visit([...prefix,k]);}
 visit([]);return result;
}
const power=(point,exponents)=>exponents.reduce((v,e,i)=>v*point[i]**e,1);
function solve(matrix,values){
 const n=matrix.length,a=matrix.map((row,i)=>[...row,...values[i]]),width=a[0].length;
 for(let j=0;j<n;j++){
  let pivot=j;for(let i=j+1;i<n;i++)if(Math.abs(a[i][j])>Math.abs(a[pivot][j]))pivot=i;
  if(Math.abs(a[pivot][j])<1e-14)throw new Error('Singular reference interpolation');
  [a[pivot],a[j]]=[a[j],a[pivot]];
  const scale=a[j][j];for(let k=j;k<width;k++)a[j][k]/=scale;
  for(let i=0;i<n;i++)if(i!==j){const factor=a[i][j];for(let k=j;k<width;k++)a[i][k]-=factor*a[j][k];}
 }
 return a.map(row=>row.slice(n));
}
export function makeElement(family,coordinates){
 const {n,s,p,nodes}=family,exponents=monomials(n,s,p);
 if(exponents.length!==nodes.length||coordinates.length!==nodes.length*n*2)throw new Error('Geometry dimensions do not match');
 const matrix=nodes.map(node=>exponents.map(e=>power(node,e)));
 const values=nodes.map((_,i)=>Array.from({length:2*n},(_,j)=>coordinates[i*2*n+j]));
 const coefficients=solve(matrix,values);
 function evaluate(point,time){
  const position=Array(n).fill(0),jacobian=Array.from({length:n},()=>Array(n).fill(0));
  exponents.forEach((exponent,k)=>{
   const basis=power(point,exponent);
   for(let axis=0;axis<n;axis++){
    const c=coefficients[k][axis*2]*(1-time)+coefficients[k][axis*2+1]*time;
    position[axis]+=c*basis;
    for(let d=0;d<n;d++)if(exponent[d]){
     const derivative=exponent.reduce((v,e,i)=>v*point[i]**(e-(i===d?1:0)),exponent[d]);
     jacobian[axis][d]+=c*derivative;
    }
   }
  });
  const j=jacobian;
  const determinant=n===2?j[0][0]*j[1][1]-j[0][1]*j[1][0]:j[0][0]*(j[1][1]*j[2][2]-j[1][2]*j[2][1])-j[0][1]*(j[1][0]*j[2][2]-j[1][2]*j[2][0])+j[0][2]*(j[1][0]*j[2][1]-j[1][1]*j[2][0]);
  return {position,determinant};
 }
 return {evaluate};
}
export function topology(n,s){
 if(n===2&&s===2)return {corners:[[0,0],[1,0],[0,1]],edges:[[0,1],[1,2],[2,0]]};
 if(n===2)return {corners:[[0,0],[1,0],[1,1],[0,1]],edges:[[0,1],[1,2],[2,3],[3,0]]};
 if(s===3)return {corners:[[0,0,0],[1,0,0],[0,1,0],[0,0,1]],edges:[[0,1],[1,2],[2,0],[0,3],[1,3],[2,3]]};
 if(s===2)return {corners:[[0,0,0],[1,0,0],[0,1,0],[0,0,1],[1,0,1],[0,1,1]],edges:[[0,1],[1,2],[2,0],[3,4],[4,5],[5,3],[0,3],[1,4],[2,5]]};
 return {corners:[[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]],edges:[[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]]};
}
export function edgeSamples(element,n,s,time,count=25){
 const {corners,edges}=topology(n,s);
 return edges.map(([a,b])=>Array.from({length:count},(_,i)=>element.evaluate(corners[a].map((x,d)=>x+(corners[b][d]-x)*i/(count-1)),time).position));
}
