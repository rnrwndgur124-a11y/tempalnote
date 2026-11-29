const O=['傳說級','獨特級','史詩級','稀有級','普通級'],C={'傳說級':'#ffd77a','獨特級':'#ff8fa8','史詩級':'#c49bff','稀有級':'#7fbaff','普通級':'#b9c2d0'};
const $=s=>document.querySelector(s);let tot={},n=0,best=[];
function pick(tb){const x=Math.random()*100;let a=0,last=null;for(const g of O){for(const [nm,p] of (tb[g]||[])){a+=p;last=[g,nm];if(x<a)return last}}return last}
function pull(k){const tb=T[$('#bn').value];const out=[];for(let i=0;i<k;i++){const r=pick(tb);out.push(r);tot[r[0]]=(tot[r[0]]||0)+1;if(r[0]==='傳說級'||r[0]==='獨特級')best.push(r)}n+=k;
 const show=k<=11?out:out.filter(r=>r[0]!=='普通級'&&r[0]!=='稀有級').slice(0,60);
 $('#res').replaceChildren(...show.map(r=>{const d=document.createElement('div');d.style.borderLeft='4px solid '+C[r[0]];d.textContent=r[1]+' · '+r[0];return d}));
 if(k>11&&!show.length)$('#res').textContent='史詩級以上一張都沒有…';
 $('#sum').textContent='累計 '+n.toLocaleString()+' 次 · '+O.filter(g=>tot[g]).map(g=>g+' '+tot[g].toLocaleString()).join(' · ');
 $('#best').textContent=best.length?'獨特級以上：'+best.slice(-20).map(r=>r[1]).join('、'):''}
document.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>pull(+b.dataset.k));
$('#rs').onclick=()=>{tot={};n=0;best=[];$('#res').replaceChildren();$('#sum').textContent='';$('#best').textContent=''};
