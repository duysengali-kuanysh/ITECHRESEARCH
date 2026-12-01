let datasetId=null, overview=null, pageStart=0, sortState={column:null,asc:true}, allRows=[];
const $=id=>document.getElementById(id);
async function api(path, options={}) {
  const res=await fetch('/api'+path,options); const data=await res.json();
  if(!res.ok) throw new Error(data.error||'Request failed'); return data;
}
function notice(msg){$('notice').textContent=msg;$('notice').classList.remove('hidden');}
function clearNotice(){$('notice').classList.add('hidden');}
function fmt(v){return v===null||v===undefined?'—':typeof v==='number'?Number(v.toFixed(4)).toLocaleString():String(v)}
function setOptions(id,cols){$(id).innerHTML=cols.map(c=>`<option value="${esc(c)}">${esc(c)}</option>`).join('')}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function table(el,headers,rows){el.innerHTML='<thead><tr>'+headers.map(h=>`<th>${esc(h)}</th>`).join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>`<td>${esc(fmt(v))}</td>`).join('')+'</tr>').join('')+'</tbody>'}
async function upload(file){
  if(!file)return;clearNotice();
  const fd=new FormData();fd.append('file',file);
  try{const d=await api('/upload',{method:'POST',body:fd});datasetId=d.dataset_id;overview=d.overview;
    $('empty-state').classList.add('hidden');$('workspace').classList.remove('hidden');
    renderOverview(d);await loadPage(0);configureColumns();switchView('overview');
  }catch(e){notice(e.message)}
}
function renderOverview(d){
  $('dataset-name').textContent=d.overview.filename;
  const vals=[['Rows',d.overview.rows,'Records in dataset'],['Columns',d.overview.columns,'Available fields'],['Missing values',d.overview.missing,'Null or empty cells'],['Duplicate rows',d.overview.duplicate_rows,'Exact duplicate records']];
  $('metrics').innerHTML=vals.map(v=>`<div class="metric"><div class="metric-label">${v[0]}</div><div class="metric-value">${Number(v[1]).toLocaleString()}</div><div class="metric-foot">${v[2]}</div></div>`).join('');
  table($('profile-table'),['Column','Data type','Missing','Unique'],d.overview.column_info.map(c=>[c.name,c.dtype,c.missing,c.unique]));
  renderDescribe(d.description);
}
function renderDescribe(desc){table($('describe-table'),desc.length?Object.keys(desc[0]):['Summary'],desc.map(o=>Object.values(o)))}
async function loadPage(start){
  const d=await api(`/${datasetId}/data?start=${start}&limit=50`);pageStart=start;allRows=d.rows;
  const query=$('table-search').value.toLowerCase();
  const rows=allRows.filter(r=>r.some(v=>String(v??'').toLowerCase().includes(query)));
  let indexes=d.columns.map((_,i)=>i);
  if(sortState.column!==null)rows.sort((a,b)=>{let x=a[sortState.column],y=b[sortState.column];return (x>y?1:x<y?-1:0)*(sortState.asc?1:-1)});
  $('data-table').innerHTML='<thead><tr>'+d.columns.map((c,i)=>`<th data-col="${i}">${esc(c)} ↕</th>`).join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>`<td>${esc(fmt(v))}</td>`).join('')+'</tr>').join('')+'</tbody>';
  $('data-table').querySelectorAll('th').forEach(th=>th.onclick=()=>{let i=+th.dataset.col;sortState={column:i,asc:sortState.column===i?!sortState.asc:true};loadPage(pageStart)});
  $('page-info').textContent=`${Math.min(start+1,d.total)}–${Math.min(start+d.rows.length,d.total)} of ${d.total}`;
  $('prev-page').disabled=start===0;$('next-page').disabled=start+50>=d.total;
}
function configureColumns(){
  const cols=overview.column_info.map(c=>c.name), numeric=overview.column_info.filter(c=>['int64','float64','int32','float32'].some(t=>c.dtype.includes(t))).map(c=>c.name);
  ['transform-column','group-column','reshape-index','reshape-columns','reshape-values','chart-column'].forEach(id=>setOptions(id,cols));
  ['stats-column','group-metric'].forEach(id=>setOptions(id,numeric.length?numeric:cols));
  $('corr-columns').innerHTML=numeric.map(c=>`<option value="${esc(c)}">${esc(c)}</option>`).join('');
}
function switchView(name){document.querySelectorAll('.view').forEach(v=>v.classList.add('hidden'));$('view-'+name).classList.remove('hidden');document.querySelectorAll('.nav').forEach(n=>n.classList.toggle('active',n.dataset.view===name));$('page-title').textContent=({overview:'Overview',explorer:'Data explorer',numpy:'NumPy analytics',pandas:'Pandas operations',charts:'Visualizations'})[name]}
function replaceDataset(d){datasetId=d.dataset_id;overview=d.overview;renderOverview(d);configureColumns();loadPage(0);notice('Operation complete. The transformed dataset is now active.');}
document.querySelectorAll('.nav').forEach(n=>n.onclick=()=>switchView(n.dataset.view));
$('file-input').onchange=e=>upload(e.target.files[0]);$('empty-file').onchange=e=>upload(e.target.files[0]);
$('prev-page').onclick=()=>loadPage(Math.max(0,pageStart-50));$('next-page').onclick=()=>loadPage(pageStart+50);
$('table-search').oninput=()=>loadPage(pageStart);
$('run-stats').onclick=async()=>{try{let d=await api(`/${datasetId}/numpy/stats`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({column:$('stats-column').value})});$('stats-result').innerHTML=Object.entries(d).filter(([k])=>k!=='percentiles').map(([k,v])=>`<div class="result"><small>${esc(k)}</small><b>${esc(fmt(v))}</b></div>`).join('')+Object.entries(d.percentiles).map(([k,v])=>`<div class="result"><small>${k}th percentile</small><b>${fmt(v)}</b></div>`).join('')}catch(e){notice(e.message)}};
$('run-corr').onclick=async()=>{try{let cols=[...$('corr-columns').selectedOptions].map(o=>o.value);let d=await api(`/${datasetId}/numpy/correlation`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({columns:cols})});table($('corr-result'),['Column',...d.columns],d.columns.map((c,i)=>[c,...d.values[i]]))}catch(e){notice(e.message)}};
$('run-matrix').onclick=async()=>{try{let body={operation:$('matrix-op').value,a:JSON.parse($('matrix-a').value),b:JSON.parse($('matrix-b').value)};let d=await api('/numpy/matrix',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});$('matrix-result').textContent=JSON.stringify(d,null,2)}catch(e){notice(e.message)}};
$('apply-transform').onclick=async()=>{try{let action=$('transform-action').value,p={column:$('transform-column').value};if(action==='sort'){p.ascending=true}else if(action==='filter'){p.operator=$('transform-operator').value;p.value=$('transform-value').value}else if(action==='fill_missing'){p.value=$('transform-value').value}else if(action==='astype'){p.dtype=$('transform-value').value||'string'}let d=await api(`/${datasetId}/transform`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action,params:p})});replaceDataset(d)}catch(e){notice(e.message)}};
$('transform-action').onchange=()=>{$('transform-extra').style.display=['filter','fill_missing','astype'].includes($('transform-action').value)?'flex':'none'};
$('run-group').onclick=async()=>{try{let d=await api(`/${datasetId}/groupby`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({column:$('group-column').value,metric:$('group-metric').value,operation:$('group-operation').value})});table($('group-result'),['Group','Value'],d.data.map(x=>[x.label,x.value]))}catch(e){notice(e.message)}};
$('run-reshape').onclick=async()=>{try{let action=$('reshape-action').value,p={index:$('reshape-index').value,columns:$('reshape-columns').value,values:$('reshape-values').value};if(action==='melt')p={id_vars:[p.index],var_name:'variable',value_name:'value'};let d=await api(`/${datasetId}/reshape`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action,params:p})});replaceDataset(d)}catch(e){notice(e.message)}};
$('draw-chart').onclick=async()=>{try{let kind=$('chart-kind').value,col=$('chart-column').value,d=await api(`/${datasetId}/chart?kind=${kind}&column=${encodeURIComponent(col)}`);drawChart(d,kind)}catch(e){notice(e.message)}};
function drawChart(data,kind){
 const c=$('chart-canvas'),ctx=c.getContext('2d'),w=c.width,h=c.height;ctx.clearRect(0,0,w,h);ctx.fillStyle='#0b1524';ctx.fillRect(0,0,w,h);
 const vals=data.values.map(Number),max=Math.max(1,...vals),pad=55,bottom=h-45,plotH=h-90,step=(w-2*pad)/Math.max(vals.length,1);
 ctx.strokeStyle='#293a50';ctx.fillStyle='#8294ad';ctx.font='13px Manrope';ctx.beginPath();ctx.moveTo(pad,25);ctx.lineTo(pad,bottom);ctx.lineTo(w-20,bottom);ctx.stroke();
 if(kind==='pie'){let total=vals.reduce((a,b)=>a+b,0)||1,angle=-Math.PI/2;vals.forEach((v,i)=>{let next=angle+v/total*Math.PI*2;ctx.beginPath();ctx.moveTo(w/2,h/2);ctx.arc(w/2,h/2,Math.min(h,w)*.34,angle,next);ctx.closePath();ctx.fillStyle=`hsl(${i*37+190} 65% 62%)`;ctx.fill();angle=next});}
 else if(kind==='line'||kind==='scatter'){ctx.beginPath();vals.forEach((v,i)=>{let x=pad+i*step+step/2,y=bottom-v/max*plotH;if(i===0||kind==='scatter')ctx.moveTo(x,y);else ctx.lineTo(x,y)});ctx.strokeStyle='#76d9d2';ctx.lineWidth=3;ctx.stroke();vals.forEach((v,i)=>{let x=pad+i*step+step/2,y=bottom-v/max*plotH;ctx.beginPath();ctx.arc(x,y,4,0,Math.PI*2);ctx.fillStyle='#91aaff';ctx.fill()})}
 else vals.forEach((v,i)=>{let bw=Math.max(2,step*.66),bh=v/max*plotH,x=pad+i*step+(step-bw)/2;ctx.fillStyle=`hsl(${190+i*7} 65% 62%)`;ctx.fillRect(x,bottom-bh,bw,bh)});
 ctx.fillStyle='#8799b1';ctx.font='11px DM Mono';ctx.fillText(kind.toUpperCase()+' · '+data.values.length+' points',pad,18);
}
