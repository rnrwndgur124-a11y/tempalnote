const $=s=>document.querySelector(s);const v=i=>Math.max(0,+($(i).value||0));const K='tn_zh_trade';
try{const o=JSON.parse(localStorage.getItem(K)||'{}');for(const k in o)if($(k))$(k).value=o[k]}catch(e){}
function c(){const o={};['#p','#f','#w','#a1','#n1','#a2','#n2','#a3','#n3'].forEach(i=>o[i]=$(i).value);try{localStorage.setItem(K,JSON.stringify(o))}catch(e){}
 const p=v('#p'),f=v('#f'),w=v('#w'),hf=$('#f').value!=='';let t='';
 if(p&&hf)t='實收 <b>'+Math.floor(p-p*f/100).toLocaleString()+'</b>（手續費 '+Math.ceil(p*f/100).toLocaleString()+'）';
 if(w&&hf&&f<100)t+=(t?'<br>':'')+'想實收 '+w.toLocaleString()+' → 要上架 <b>'+Math.ceil(w/(1-f/100)).toLocaleString()+'</b>';
 $('#o1').innerHTML=t||'—';
 const L=[['#a1','#n1','A'],['#a2','#n2','B'],['#a3','#n3','C']].map(([a,b,nm])=>[nm,v(a),v(b)]).filter(x=>x[1]&&x[2]).map(x=>[x[0],x[1]/x[2]]).sort((a,b)=>a[1]-b[1]);
 $('#o2').innerHTML=L.length?L.map((x,i)=>(i?'':'最便宜 → ')+x[0]+' 每個 <b>'+x[1].toLocaleString(undefined,{maximumFractionDigits:2})+'</b>').join('<br>'):'—'}
document.querySelectorAll('input').forEach(i=>i.oninput=c);c();
