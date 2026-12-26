/* Original, deterministic synthetic fixtures. Nothing is copied from the benchmark. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.EvidenceModel=factory()})(typeof globalThis==='object'?globalThis:this,function(){
'use strict';
const setups=[{id:'A',name:'Setup A',desc:'Balanced retrieval',color:'#3b765c'},{id:'B',name:'Setup B',desc:'Focused index',color:'#cf8a49'},{id:'C',name:'Setup C',desc:'Deep retrieval',color:'#537b9f'},{id:'D',name:'Setup D',desc:'Broad retrieval',color:'#9180af'}];
const range=(a,b)=>Array.from({length:Math.max(0,b-a+1)},(_,i)=>a+i);
const fixtures={
'closing':{title:'Closing prices',description:'Synthetic price lookup queries at different delays after close.',slices:['5s','5m','1h'],labels:{'5s':'+5 sec','5m':'+5 min','1h':'+1 hr'},total:100},
'sec':{title:'Same-day SEC filings',description:'Synthetic document lookup queries for same-day filings.',slices:['all'],labels:{all:'Same day'},total:60},
'historical':{title:'Historical research',description:'Synthetic financial research by source complexity.',slices:['all','single','multi'],labels:{all:'All sources',single:'Single source',multi:'Multi source'},total:120}};
function scores(ids,n,shift=0){const order=ids.slice().sort((a,b)=>((a*37+shift*11)%101)-((b*37+shift*11)%101));const good=new Set(order.slice(0,n));return ids.map(id=>({id,correct:good.has(id)}))}
function splitScore(ids,cohort,total,sharedCorrect,shift){const set=new Set(cohort),both=ids.filter(i=>set.has(i)),rest=ids.filter(i=>!set.has(i));return [...scores(both,sharedCorrect,shift),...scores(rest,total-sharedCorrect,shift)]}
function dataset(kind='closing',slice='5m'){
if(!fixtures[kind]||!fixtures[kind].slices.includes(slice))throw new Error('Unknown dataset or slice');
let ids, correct, costs,latencies, shared=null;
if(kind==='closing'){
ids=[range(1,80),range(41,100),range(10,74),range(15,86)];
correct={'5s':[24,17,19,21],'5m':[60,30,45,49],'1h':[73,49,56,63]}[slice];costs=[5.32,7.18,6.10,9.58];latencies=[258,202,3600,872];
if(slice==='5m')shared=[20,26];
}else if(kind==='sec'){
ids=[range(1,35),range(15,49),range(5,49),range(36,60)];correct=[25,22,32,16];costs=[4.08,4.29,5.65,4.95];latencies=[325,238,1920,610];
}else{
ids=[range(1,100),range(31,120),range(12,107),range(5,118)];correct=[74,70,71,79]; costs=[12.70,13.20,15.80,16.33];latencies=[280,227,3400,1010]
}
let universe=range(1,fixtures[kind].total);
let rows=setups.map((setup,i)=>{
let answers=shared&&i<2?splitScore(ids[i],range(41,80),correct[i],shared[i],i):scores(ids[i],correct[i],i+2);
if(kind==='historical'&&slice!=='all'){
const single=slice==='single';answers=answers.filter(a=>single?a.id<=80:a.id>80)
}
return {...setup,answers,cost:costs[i],latency:latencies[i]};
});
if(kind==='historical'&&slice!=='all'){
universe=slice==='single'?range(1,80):range(81,120);
rows=rows.map((row,i)=>({...row,cost:slice==='single'?[7.41,8.76,9.29,10.10][i]:[5.29,4.44,6.51,6.23][i],latency:slice==='single'?[244,218,2900,940][i]:[351,240,3950,1100][i]}));
}
return {kind,slice,universe,rows};
}
function measure(answers,total){const n=answers.length,c=answers.filter(a=>a.correct).length;return {n,c,accuracy:n?100*c/n:null,coverage:total?100*n/total:null}}
function available(row,total){return measure(row.answers,total)}
function compare(data,pair,basis){const chosen=pair.map(id=>data.rows.find(r=>r.id===id)).filter(Boolean);if(chosen.length!==2||chosen[0].id===chosen[1].id)return {rows:[],cohort:[],comparable:false};const second=new Set(chosen[1].answers.map(a=>a.id));const cohort=chosen[0].answers.filter(a=>second.has(a.id)).map(a=>a.id).sort((a,b)=>a-b);const set=new Set(cohort);const rows=chosen.map(r=>({...r,score:basis==='shared'?measure(r.answers.filter(a=>set.has(a.id)),cohort.length):available(r,data.universe.length)}));return {rows,cohort,comparable:basis!=='shared'||cohort.length>0}}
const fmt=n=>n===null?'—':(Number.isInteger(n)?n.toFixed(0):n.toFixed(1))+'%';
const ms=n=>n>=1000?(n/1000).toFixed(2).replace(/0$/,'').replace(/\.$/,'')+' s':n+' ms';
return {fixtures,setups,dataset,measure,available,compare,fmt,ms};
});
