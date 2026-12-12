export const methods=['original','constant','boundary'];
export const methodNames={original:'Source order',constant:'Constant term',boundary:'Probe order'};
export const statusNames={1:'Completed',2:'Target precision',3:'Pruned by global bound',4:'Depth limit',5:'No further split',6:'Resource limit'};
export function label(item){return item.reference?statusNames[item.reference.status]:'Initially invalid';}
export function filterCases(cases,{query='',group='all',state='all'}={}){
 const text=query.trim().toLowerCase();
 return cases.filter(c=>(group==='all'||c.group===group)&&(!text||`${c.id} ${c.name}`.toLowerCase().includes(text))&&(state==='all'||state==='initial'&&!c.reference||state==='limited'&&[4,5,6].includes(c.reference?.status)||Number(state)===c.reference?.status));
}
export function runningBounds(batch){let bound=1;return [1,...batch.queries.map(q=>bound=Math.min(bound,q.lower))];}
export function queryPacket(item,coordinates,family,time,notes,index){
 return {format:'step-ledger-query-review-v1',id:item.id,group:item.group,family,source_row_zero_based:item.row??null,source_file:index.groups[item.group]?.member??null,source_file_sha256:index.groups[item.group]?.sha256??null,coordinate_hash:item.coordinate_hash??null,coordinates,initial:item.initial,reference:item.reference??null,analytic_first_zero:item.analytic_first_zero??null,illustrated_time:time,notes,native_run:index.native_run,native_head:index.native_head,scope:index.scope};
}
export function batchPacket(batch,cursor,index){return {format:'step-ledger-batch-review-v1',batch,cursor,running_bounds:runningBounds(batch),native_run:index.native_run,native_head:index.native_head,scope:'Authored batch of released queries, not an established simultaneous original timestep. Recorded cost excludes Python communication and full simulation work.'};}
