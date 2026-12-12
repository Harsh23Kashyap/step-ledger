import {makeElement,edgeSamples,topology} from './geometry.mjs';
import {methods,methodNames,statusNames,label,filterCases,runningBounds,queryPacket,batchPacket} from './engine.mjs';
const $=id=>document.getElementById(id),NS='http://www.w3.org/2000/svg';
let index,batches,selected,coordinates,element,family,trace,frameBounds,limit=24,requestId=0,time=0,rotation=35,undo=null,animation=null,batchTimer=null,method='constant',cursor=0,currentBatch;
const bundles=new Map();
const number=x=>x===null||x===undefined?'Unavailable':Math.abs(x)>0&&(Math.abs(x)<.0001||Math.abs(x)>99999)?x.toExponential(3):Number(x.toFixed(6)).toString();
function node(tag,text,className){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(className)e.className=className;return e;}
function svg(tag,attributes={},text){const e=document.createElementNS(NS,tag);for(const [key,value] of Object.entries(attributes))e.setAttribute(key,value);if(text!==undefined)e.textContent=text;return e;}
function readLocal(key){try{return localStorage.getItem(key)||'';}catch{return '';}}
function saveNote(){if(!selected)return;try{localStorage.setItem('step-ledger:'+selected.id,$('case-notes').value);$('note-state').textContent='Saved on this browser.';}catch{$('note-state').textContent='Browser storage is unavailable. Export to keep your note.';}}
function stopMotion(){if(animation)cancelAnimationFrame(animation);animation=null;$('play-motion').textContent='Play motion';}
function stopBatch(){if(batchTimer)clearInterval(batchTimer);batchTimer=null;$('play-batch').textContent='Play order';}
function table(headers,rows,caption){const wrapper=node('div',undefined,'table-wrap'),t=node('table');t.append(node('caption',caption));const head=node('thead'),tr=node('tr');headers.forEach(text=>{const th=node('th',text);th.scope='col';tr.append(th);});head.append(tr);t.append(head);const body=node('tbody');for(const values of rows){const row=node('tr');values.forEach(value=>row.append(node('td',String(value))));body.append(row);}t.append(body);wrapper.append(t);return wrapper;}
function samplePoints(){return [...family.nodes,Array.from({length:family.n},(_,d)=>d<family.s?1/(family.s+1):.5)];}
function sampledMinimum(t){return Math.min(...samplePoints().map(point=>element.evaluate(point,t).determinant));}
function prepareGeometry(){
 family=index.families[selected.family];element=makeElement(family,coordinates);
 trace=Array.from({length:51},(_,i)=>({t:i/50,value:sampledMinimum(i/50)}));
 const points=[];for(const t of [0,.25,.5,.75,1])points.push(...edgeSamples(element,family.n,family.s,t,25).flat());
 const center=Array.from({length:family.n},(_,d)=>(Math.max(...points.map(p=>p[d]))+Math.min(...points.map(p=>p[d])))/2);
 frameBounds={center,radius:Math.max(...points.map(point=>Math.hypot(...point.map((x,d)=>x-center[d]))),1e-12)*1.06};
}
function renderGeometry(){
 if(!element)return;
 const shape=$('shape'),width=Math.max(280,shape.clientWidth||720),height=Math.max(270,Math.min(385,width*.53));shape.setAttribute('viewBox',`0 0 ${width} ${height}`);shape.style.aspectRatio=`${width}/${height}`;shape.querySelector('rect').setAttribute('width',width);shape.querySelector('rect').setAttribute('height',height);
 let viewBounds=frameBounds;if(selected.group!=='control'){const points=[...edgeSamples(element,family.n,family.s,0,25).flat(),...edgeSamples(element,family.n,family.s,time,25).flat()];const center=Array.from({length:family.n},(_,d)=>(Math.max(...points.map(p=>p[d]))+Math.min(...points.map(p=>p[d])))/2);viewBounds={center,radius:Math.max(...points.map(point=>Math.hypot(...point.map((x,d)=>x-center[d]))),1e-12)*1.06};}
 const scale=Math.min((width-65)/2,(height-65)/2)/viewBounds.radius;
 function project(point){let p=point.map((x,d)=>x-viewBounds.center[d]);if(family.n===3){const yaw=rotation*Math.PI/180,pitch=.38,x=p[0]*Math.cos(yaw)-p[2]*Math.sin(yaw),z=p[0]*Math.sin(yaw)+p[2]*Math.cos(yaw);p=[x,p[1]*Math.cos(pitch)-z*Math.sin(pitch)];}return [width/2+p[0]*scale,height/2-p[1]*scale];}
 for(const [id,t] of [['ghost-shape',0],['current-shape',time]]){const g=$(id);g.replaceChildren();for(const edge of edgeSamples(element,family.n,family.s,t)){const d=edge.map((p,i)=>(i?'L':'M')+project(p).map(x=>x.toFixed(3)).join(',')).join(' ');g.append(svg('path',{d}));}}
 const dots=$('node-points');dots.replaceChildren();for(const point of family.nodes){const [cx,cy]=project(element.evaluate(point,time).position);dots.append(svg('circle',{cx,cy,r:3.6}));}
 const minimum=sampledMinimum(time);$('current-shape').classList.toggle('negative',minimum<0);$('geometry-state').textContent=`Wireframe at t=${time.toFixed(3)}. Minimum node/center sample: ${number(minimum)}. Interiors can differ.${selected.group!=='control'?' View auto-fits the initial and current frames.':''}`;
 const preview=$('hero-shape');preview.setAttribute('viewBox',shape.getAttribute('viewBox'));preview.replaceChildren(...Array.from(shape.children).filter(e=>e.tagName.toLowerCase()!=='defs').map(e=>{const clone=e.cloneNode(true);clone.classList.add('preview-'+e.id);clone.removeAttribute('id');clone.querySelectorAll('[id]').forEach(n=>n.removeAttribute('id'));return clone;}));const currentBox=$('current-shape').getBBox(),ghostBox=$('ghost-shape').getBBox();const x=Math.min(currentBox.x,ghostBox.x),y=Math.min(currentBox.y,ghostBox.y),right=Math.max(currentBox.x+currentBox.width,ghostBox.x+ghostBox.width),bottom=Math.max(currentBox.y+currentBox.height,ghostBox.y+ghostBox.height),pad=Math.max(right-x,bottom-y,1)*.22;preview.setAttribute('viewBox',`${x-pad} ${y-pad} ${right-x+2*pad} ${bottom-y+2*pad}`);preview.querySelectorAll('circle').forEach(c=>c.setAttribute('r',Math.max(right-x,bottom-y,1)*.012));preview.querySelector('rect')?.remove();preview.querySelector('text')?.remove();$('hero-caption').textContent=`${$('case-name').textContent} · t=${time.toFixed(3)}`;
 $('time-value').value=time.toFixed(3);$('time').value=String(time);
 const ref=selected.reference;
 $('prefix-status').textContent=!ref?'The native checker classified the initial state as invalid. No dynamic cutoff was computed.':ref.lower===1?'The saved checker returned the full interval. Rendering remains a separate numerical illustration.':time<ref.lower?`Within the saved prefix ending at ${number(ref.lower)}. Review its termination status before using the result.`:time===ref.lower?'At the recorded lower cutoff. This frame is not an independent validity certificate.':`Beyond the recorded lower cutoff ${number(ref.lower)}. This is an illustration, not an approved step.`;
 $('next-frame').disabled=time>=1;
 drawJacobian();
}
function chartBase(target,height){const width=Math.max(260,target.clientWidth||640);target.setAttribute('viewBox',`0 0 ${width} ${height}`);target.style.aspectRatio=`${width}/${height}`;target.replaceChildren();return {width,height,left:48,right:18,top:20,bottom:32};}
function drawJacobian(){
 if(!trace)return;const target=$('jacobian-plot'),c=chartBase(target,170),values=trace.map(p=>p.value),low=Math.min(0,...values),high=Math.max(0,...values),span=high-low||1;
 const x=t=>c.left+t*(c.width-c.left-c.right),y=v=>c.height-c.bottom-(v-low)/span*(c.height-c.top-c.bottom);
 target.append(svg('path',{d:`M${c.left} ${y(0)}H${c.width-c.right}`,class:'grid-line'}));
 target.append(svg('path',{d:trace.map((p,i)=>(i?'L':'M')+x(p.t)+','+y(p.value)).join(' '),class:'plot-line'}));
 for(const t of [0,.5,1])target.append(svg('text',{x:x(t),y:c.height-9,'text-anchor':'middle',class:'plot-label'},String(t)));
 for(const value of [low,high])target.append(svg('text',{x:c.left-7,y:y(value)+4,'text-anchor':'end',class:'plot-label'},number(value)));
 if(selected.reference)target.append(svg('path',{d:`M${x(selected.reference.lower)} ${c.top}V${c.height-c.bottom}`,class:'cutoff-line'}));
 target.append(svg('circle',{cx:x(time),cy:y(sampledMinimum(time)),r:4,fill:'#a13923'}));
 $('plot-caption').textContent=`Floating-point node/center samples across time; not a minimum proof. ${selected.reference?'Dashed red line: saved lower cutoff.':'No dynamic cutoff for this record.'}`;
}
function renderCases(){
 const rows=filterCases(index.cases,{query:$('search').value,group:$('collection').value,state:$('case-state').value});$('case-count').textContent=`${rows.length} matching records · showing ${Math.min(limit,rows.length)}`;$('case-list').replaceChildren();
 for(const item of rows.slice(0,limit)){const button=node('button',item.id);button.setAttribute('aria-current',String(item.id===selected?.id));button.append(node('small',item.group==='control'?item.name:label(item)));if(item.group==='control')button.append(node('small',label(item)));button.addEventListener('click',()=>{saveNote();selectCase(item);});$('case-list').append(button);}
 if(!rows.length)$('case-list').append(node('p','No matching records. Clear the search or change a filter.','small'));
 $('more-cases').hidden=rows.length<=limit;
}
async function sourceCoordinates(item){
 if(item.coordinates)return item.coordinates;
 const group=index.groups[item.group];
 if(!bundles.has(item.group)){
  const response=await fetch(group.file,{cache:'no-store'});if(!response.ok)throw new Error('Source bundle unavailable');const bytes=await response.arrayBuffer();
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');if(hash!==group.runtime_sha256)throw new Error('Source bundle hash mismatch');bundles.set(item.group,JSON.parse(new TextDecoder().decode(bytes)));
 }
 const cp=bundles.get(item.group)[item.id];if(!Array.isArray(cp))throw new Error('Coordinates missing');return cp;
}
async function selectCase(item){
 const ticket=++requestId;stopMotion();selected=item;coordinates=null;element=null;trace=null;time=0;undo=null;$('undo-notes').disabled=true;
 $('case-id').textContent=item.id;$('case-name').textContent=item.group==='control'?item.name.replace(/\b\w/g,x=>x.toUpperCase()):item.group.replaceAll('-',' ')+' / query '+item.row;
 const ref=item.reference;$('status-badge').textContent=label(item);$('status-badge').className='badge '+(!ref||[4,5,6].includes(ref.status)?'limited':'');
 family=index.families[item.family];$('family-label').textContent=`${family.n}D ${family.s===family.n?'simplex':family.s===1?'tensor-product':'prism'} element, order ${family.p}. ${item.group==='control'?'Independently authored analytic control.':'Released source query; zero-based row '+item.row+'.'}`;
 $('lower-bound').textContent=ref?number(ref.lower):'Not computed';$('upper-bound').textContent=!ref?'Initially invalid':ref.status===1?'Full interval completed':ref.status===2?`${number(ref.lower)} to ${number(ref.upper_or_sentinel)}`:`Unresolved: ${statusNames[ref.status]}`;
 $('case-notes').value=readLocal('step-ledger:'+item.id);$('note-state').textContent='';$('shape').hidden=true;$('jacobian-plot').hidden=true;$('geometry-state').textContent='Loading this geometry…';$('retry-geometry').hidden=true;for(const id of ['play-motion','next-frame','reset-frame','export-case'])$(id).disabled=true;
 $('case-details').replaceChildren();const details=$('case-details');details.append(node('p',index.scope));
 if(item.group!=='control'){details.append(node('p','Source file: '+index.groups[item.group].member),node('p','Source file SHA-256: '+index.groups[item.group].sha256),node('p','Selected coordinate hash: '+item.coordinate_hash));}
 else details.append(node('p','Known analytic first zero: '+(item.analytic_first_zero===1?'no zero in this interval for this control':number(item.analytic_first_zero))+'. This is an authored oracle, not a source-query symbolic result.'));
 details.append(node('p',`Native run ${index.native_run}; source commit ${index.source_commit}. Initial status ${item.initial.validity===0?'confirmed valid':'classified invalid'}.`));
 if(ref)details.append(node('p',`Visited ${ref.visited} domains; spatial depth ${ref.space_depth}, time depth ${ref.time_depth}. Native kernel ${number(ref.kernel_ns/1000)} µs in this recorded run.`));
 renderCases();
 try{const cp=await sourceCoordinates(item);if(ticket!==requestId)return;coordinates=cp;prepareGeometry();$('shape').hidden=false;$('jacobian-plot').hidden=false;$('rotation-label').hidden=family.n!==3;
  details.append(table(['Node',...Array.from({length:family.n},(_,d)=>'Axis '+(d+1)+' at t=0'),...Array.from({length:family.n},(_,d)=>'Axis '+(d+1)+' at t=1')],family.nodes.map((_,i)=>[i,...Array.from({length:family.n},(_,d)=>number(cp[i*2*family.n+2*d])),...Array.from({length:family.n},(_,d)=>number(cp[i*2*family.n+2*d+1]))]),'Saved geometry coordinates (display rounded; exports retain full numbers)'));
  for(const id of ['play-motion','next-frame','reset-frame','export-case'])$(id).disabled=false;renderGeometry();
 }catch(error){if(ticket!==requestId)return;$('geometry-state').textContent='This geometry could not be loaded or verified. Retry the selected record.';$('retry-geometry').hidden=false;}
}
function batchRows(){const group=$('batch-source').value,block=Number($('batch-number').value);return batches.filter(b=>b.member===index.groups[group].member&&b.block===block);}
function renderBatch(){
 stopBatch();cursor=0;currentBatch=batchRows().find(b=>b.method===method);if(!currentBatch)return;
 document.querySelectorAll('[data-method]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.method===method)));
 $('batch-context').textContent=`${currentBatch.size} eligible queries in this authored block. All three orderings returned cutoff ${number(currentBatch.global_lower)}; the completed per-query minimum agrees.`;
 $('batch-bars').replaceChildren();const rows=batchRows(),max=Math.max(...rows.map(b=>b.visited),1);
 for(const b of rows){const row=node('div',undefined,'cost-row '+(b.method===method?'active':'')),heading=node('div');heading.append(node('span',methodNames[b.method]),node('strong',b.visited+' domains'));const bar=node('div',undefined,'work-bar'),fill=node('span');fill.style.width=(100*b.visited/max)+'%';bar.append(fill);row.append(heading,bar,node('small',`${number((b.kernel_ns+b.feature_ns+b.sort_ns)/1e6)} ms recorded cost; ${number(b.feature_ns/1e6)} ms features`));$('batch-bars').append(row);}
 $('batch-table').replaceChildren(table(['Position','Source query','Cutoff before','Returned lower','Visited','Status'],currentBatch.queries.map((q,i)=>[i+1,q.id,number(q.cutoff_before),number(q.lower),q.visited,statusNames[q.status]]),'Recorded order and native responses'));
 drawBatch();
}
function drawBatch(){
 if(!currentBatch)return;const target=$('batch-plot'),c=chartBase(target,245),max=currentBatch.size,x=i=>c.left+i/max*(c.width-c.left-c.right),y=value=>c.height-c.bottom-value*(c.height-c.top-c.bottom),colors={original:'#696d5a',constant:'#3546a5',boundary:'#a13923'};
 for(const value of [0,.5,1]){target.append(svg('path',{d:`M${c.left} ${y(value)}H${c.width-c.right}`,class:'grid-line'}),svg('text',{x:c.left-10,y:y(value)+4,'text-anchor':'end',class:'plot-label'},String(value)));}
 for(const row of batchRows()){const bounds=runningBounds(row);target.append(svg('path',{d:bounds.map((v,i)=>(i?'L':'M')+x(i)+','+y(v)).join(' '),fill:'none',stroke:colors[row.method],'stroke-width':row.method===method?3.2:1.4,'stroke-dasharray':row.method===method?'none':'4 4'}));}
 const bounds=runningBounds(currentBatch);target.append(svg('circle',{cx:x(cursor),cy:y(bounds[cursor]),r:5,fill:colors[method]}));
 for(const step of [0,Math.floor(max/2),max])target.append(svg('text',{x:x(step),y:c.height-9,'text-anchor':'middle',class:'plot-label'},String(step)));
 $('batch-step-status').textContent=`${methodNames[method]}: ${cursor} of ${max} queries processed. Running cutoff ${number(bounds[cursor])}. Curves: gray source order, blue constant term, red probe order.`;
 $('next-query').disabled=cursor===max;
}
function download(packet,name){const url=URL.createObjectURL(new Blob([JSON.stringify(packet,null,2)+'\n'],{type:'application/json'}));const link=node('a');link.href=url;link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(url),10000);}
async function load(){
 $('loading').hidden=false;$('loading').textContent='Loading saved study records…';$('retry-index').hidden=true;
 try{const responses=await Promise.all(['data/index.json','data/batches.json'].map(path=>fetch(path,{cache:'no-store'})));if(responses.some(r=>!r.ok))throw new Error('Evidence unavailable');[index,batches]=await Promise.all(responses.map(r=>r.json()));if(index.cases.length!==3631||batches.length!==672)throw new Error('Evidence size mismatch');
  $('collection').querySelectorAll('option:not([value=control]):not([value=all])').forEach(o=>o.remove());$('batch-source').replaceChildren();$('batch-number').replaceChildren();
  for(const [key,group] of Object.entries(index.groups)){$('collection').append(new Option(group.member.replace('meshes/','').replace('.hdf5',''),key));$('batch-source').append(new Option(group.member.replace('meshes/','').replace('.hdf5',''),key));}
  for(let i=0;i<16;i++)$('batch-number').append(new Option('Block '+(i+1)+' (index '+i+')',String(i)));
  $('application').hidden=false;$('loading').hidden=true;await selectCase(index.cases.find(c=>c.id==='control:2-2-2:double_flip'));renderBatch();
 }catch(error){$('loading').textContent='Study records could not be loaded. Check your connection and retry.';$('retry-index').hidden=false;}
}
$('retry-index').addEventListener('click',load);$('retry-geometry').addEventListener('click',()=>{saveNote();selectCase(selected);});
for(const id of ['search','collection','case-state'])$(id).addEventListener(id==='search'?'input':'change',()=>{limit=24;renderCases();});$('more-cases').addEventListener('click',()=>{limit+=24;renderCases();});
function preset(id){saveNote();$('search').value='';$('case-state').value='all';const item=index.cases.find(c=>c.id===id);$('collection').value=item.group;limit=24;selectCase(item);}
$('hidden-flip').addEventListener('click',()=>preset('control:2-2-2:double_flip'));$('curved-example').addEventListener('click',()=>preset('control:2-2-2:curved_boundary'));$('source-example').addEventListener('click',()=>preset(index.cases.find(c=>c.group==='armadillo-p3'&&c.reference).id));
$('time').addEventListener('input',()=>{stopMotion();time=Number($('time').value);renderGeometry();});$('rotation').addEventListener('input',()=>{rotation=Number($('rotation').value);renderGeometry();});
$('next-frame').addEventListener('click',()=>{stopMotion();time=Math.min(1,Math.round((time+.05)*1000)/1000);renderGeometry();});$('reset-frame').addEventListener('click',()=>{stopMotion();time=0;renderGeometry();});
$('play-motion').addEventListener('click',()=>{if(animation){stopMotion();return;}if(matchMedia('(prefers-reduced-motion:reduce)').matches){$('geometry-state').textContent='Reduced motion is enabled. Use the slider or Next frame for static inspection.';return;}time=0;const start=performance.now();$('play-motion').textContent='Pause motion';function frame(now){time=Math.min(1,(now-start)/4200);renderGeometry();if(time<1)animation=requestAnimationFrame(frame);else stopMotion();}animation=requestAnimationFrame(frame);});
$('save-notes').addEventListener('click',saveNote);$('clear-notes').addEventListener('click',()=>{undo=$('case-notes').value;$('case-notes').value='';saveNote();$('undo-notes').disabled=false;});$('undo-notes').addEventListener('click',()=>{if(undo!==null){$('case-notes').value=undo;saveNote();undo=null;$('undo-notes').disabled=true;}});
$('export-case').addEventListener('click',()=>{saveNote();download(queryPacket(selected,coordinates,family,time,$('case-notes').value,index),'step-ledger-'+selected.id.replaceAll(':','-').replaceAll('/','-')+'.json');});
for(const id of ['batch-source','batch-number'])$(id).addEventListener('change',renderBatch);document.querySelectorAll('[data-method]').forEach(b=>b.addEventListener('click',()=>{method=b.dataset.method;renderBatch();}));
$('next-query').addEventListener('click',()=>{stopBatch();cursor=Math.min(currentBatch.size,cursor+1);drawBatch();});$('reset-batch').addEventListener('click',()=>{stopBatch();cursor=0;drawBatch();});
$('play-batch').addEventListener('click',()=>{if(batchTimer){stopBatch();return;}if(matchMedia('(prefers-reduced-motion:reduce)').matches){$('batch-step-status').textContent='Reduced motion is enabled. Use Next query to inspect static steps.';return;}cursor=0;drawBatch();$('play-batch').textContent='Pause order';batchTimer=setInterval(()=>{cursor++;drawBatch();if(cursor===currentBatch.size)stopBatch();},450);});
$('export-batch').addEventListener('click',()=>download(batchPacket(currentBatch,cursor,index),`step-ledger-${$('batch-source').value}-block-${currentBatch.block}-${method}.json`));
const dialog=$('ui-editor-modal');$('edit-notes').addEventListener('click',()=>{$('editor-text').value=$('case-notes').value;dialog.showModal();});$('apply-note').addEventListener('click',()=>{$('case-notes').value=$('editor-text').value;saveNote();});
let large=false;$('font-size').addEventListener('click',()=>{large=!large;document.documentElement.style.setProperty('--font-scale',large?'1.2':'1');$('font-size').textContent=large?'A−':'A+';$('font-size').setAttribute('aria-label',large?'Reset text size':'Increase text size');renderGeometry();drawBatch();});
document.addEventListener('visibilitychange',()=>{if(document.hidden){stopMotion();stopBatch();}});
new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stopMotion();}).observe($('shape'));
new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stopBatch();}).observe($('batch-plot'));
let resizeFrame;new ResizeObserver(()=>{cancelAnimationFrame(resizeFrame);resizeFrame=requestAnimationFrame(()=>{renderGeometry();drawBatch();});}).observe($('element-desk'));
load();
