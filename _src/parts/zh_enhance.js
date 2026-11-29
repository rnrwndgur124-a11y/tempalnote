const $=s=>document.querySelector(s);
function R(eq,b,n){if(eq==='p')return b?PB[n]:[PK[n-1],0,0,100-PK[n-1]];const a=eq==='s'?SG:N;if(!b)return [a[n-1],0,0,100-a[n-1]];return (eq==='s'&&n<=7)?[70,30,0,0]:BL[n]}
function calc(eq,b,f,t){const al=[],be=[],ia=[],ib=[],P=[];for(const k of [t,t+1]){al[k]=0;be[k]=0;ia[k]=0;ib[k]=0;P[k]=1}
 for(let n=t-1;n>=0;n--){const r=R(eq,b,n+1).map(x=>x/100);const a1=r[0],a2=r[1],st=r[2],d=r[3];const j=Math.min(n+2,t);const k=1-st;
  al[n]=(1+a1*al[n+1]+a2*al[j])/k;be[n]=(a1*be[n+1]+a2*be[j]+d)/k;
  ia[n]=(a1*ia[n+1]+a2*ia[j]+(eq==='p'?0:d))/k;ib[n]=(a1*ib[n+1]+a2*ib[j]+d)/k;
  P[n]=(a1*P[n+1]+a2*P[j])/k}
 const A0=al[0]/(1-be[0]),I0=ia[0]/(1-ib[0]);return {A:al[f]+be[f]*A0,I:ia[f]+ib[f]*I0,P:P[f]}}
const fmt=x=>x>=100?Math.round(x).toLocaleString():x.toFixed(1);
let lv=0,cnt=0,broke=0;
function upd(){const eq=$('#eq').value,b=$('#md').value==='b',f=+$('#from').value,t=+$('#to').value;
 if(t<=f){$('#res').textContent='目標必須高於目前等級'}else{const r=calc(eq,b,f,t);
  $('#res').innerHTML='平均強化 <b>'+fmt(r.A)+'</b> 次'+(eq==='p'?'<br><small>十字鎬失敗會重置為 +0，不會損毀</small>':'　·　平均損毀 <b>'+fmt(r.I)+'</b> 件裝備<br><small>一件裝備不損毀直接到達的機率 '+(r.P*100).toPrecision(3)+'%</small>')}
 const nr=lv>=12?null:R(eq,b,lv+1);$('#nx').textContent=!nr?'已達 +12':'下一次成功 '+nr[0]+'%'+(nr[1]?' · +2 '+nr[1]+'%':'')+(nr[2]?' · 維持 '+nr[2]+'%':'')+' · '+(eq==='p'?'重置':'損毀')+' '+nr[3]+'%'}
function hit(){if(lv>=12)return;const eq=$('#eq').value,b=$('#md').value==='b';const r=R(eq,b,lv+1);const x=Math.random()*100;cnt++;let m;
 if(x<r[0]){lv++;m='成功！ +'+lv}else if(x<r[0]+r[1]){lv=Math.min(12,lv+2);m='大成功！ +'+lv}else if(x<r[0]+r[1]+r[2]){m='維持 +'+lv}else{m=eq==='p'?'失敗… 重置為 +0':'損毀… 換新裝備從 +0 開始';lv=0;broke++}
 $('#lv').textContent='+'+lv;const li=document.createElement('li');li.textContent=cnt+'. '+m;$('#log').prepend(li);$('#st').textContent='強化 '+cnt+' 次 · '+(eq==='p'?'重置 ':'損毀 ')+broke+' 次';upd()}
$('#go').onclick=hit;$('#rs').onclick=()=>{lv=0;cnt=0;broke=0;$('#lv').textContent='+0';$('#log').replaceChildren();$('#st').textContent='';upd()};
['#eq','#md','#from','#to'].forEach(i=>$(i).onchange=()=>{if(i==='#eq'||i==='#md'){lv=0;$('#lv').textContent='+0'}upd()});upd();
