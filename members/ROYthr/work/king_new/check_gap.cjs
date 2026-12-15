"use strict";
// Replay proof streams, using the order convention of cert/check.cpp.
// node replay.cjs [path to cert] [3|4]
const fs=require("node:fs"), path=require("node:path");
const dir=process.argv[2]||"cert";
const file=(name)=>fs.readFileSync(path.join(dir,name));
const b=Number(process.argv[3]||3);
if(b!==3 && b!==4)throw Error('b must be 3 or 4');
const lines=file("s"+b+".txt").toString("ascii").trim().split(/\r?\n/);
const ab=file("s"+b+".ad");
let bb=file("s"+b+".bd"),ln=0,ia=0,ib=0,bterms=0,anodes=0;
let stars=0,roots=0,pruned=0,exceptions=[],uniqueA=new Map();
function check(c,msg="failure"){if(!c)throw Error(msg+" tree="+ln+" A="+ia+" B="+ib)}
const pc=new Uint8Array(65536);
for(let i=1;i<pc.length;i++)pc[i]=1+pc[i&(i-1)];
const next=m=>31-Math.clz32(m&-m);
const has=(a,i)=>(a>>i)&1;
const initial=n=>Array.from({length:n},(_,i)=>(1<<n)-(2<<i));
function flip(a,i,j){a[i]^=1<<j;a[j]^=1<<i}
function replayA(k,r,edges,e,ref,start){
 const cores=initial(k),parts=Array(r).fill(0);
 for(let [i,j] of edges)if(j<k)flip(cores,i,j);else if(i<k)parts[j-k]|=1<<i;
 const init=cores.concat(parts.filter(Boolean).sort((a,b)=>a-b));
 const desc=[k,start,e,...init].join(",");
 if(uniqueA.has(ref)){check(uniqueA.get(ref)===desc,"reused A");return}
 check(ref===uniqueA.size+1&&start>=0&&(start<k||init.indexOf(start-k,k)>=0),"A root");uniqueA.set(ref,desc);
 const seen=new Set();
 const loss=(f,x)=>{let w=k-pc[f[x]];for(let j=k;j<f.length;j++)w+=has(f[j],x);return 2*w};
 function visit(f,t,x){
   check(t<=25&&x>=0&&x!==k&&x<k+(1<<k),"A time/state");
   check(x<k||f.indexOf(x-k,k)>=0,"A missing tail");
   let score=3*(t-e)+2, sx=x<k?f[x]:x-k;
   const diff=x<k?score-loss(f,x):-999;
   if(diff>=0)return;
   let ok=0,nways=0;
   for(let u=sx;u;u&=u-1){
     let y=next(u),z=score+3-loss(f,y);
     if(z>=2||(z>=0&&++ok>=2))return;
     if(diff+9<4)continue;
     let w=0;
     for(let m=f[y];m;m&=m-1)w+=has(f[next(m)],x);
     for(let j=k;j<f.length;j++)w+=has(f[j],x)*(1-has(f[j],y));
     if(w>=3||(w>=2&&++nways>=2))return;
   }
   const key=String.fromCharCode(t,x,...f);
   if(seen.has(key))return;
   seen.add(key);anodes++;
   function reply(h){
     const y=ab[ia++];
     check(y<h.length,"A byte");
     if(y<k){check(has(x<k?h[x]:sx,y),"A core reply");visit(h,t+1,y)}
     else{check(x<k&&h[y]>0&&!has(h[y],x),"A tail reply");visit(h,t+1,k+h[y])}
   }
   reply(f);
   for(let i=0;i<k;i++)if(i!==x){
     for(let j=i+1;j<k;j++)if(j!==x){
       let h=f.slice();flip(h,i,j);reply(h)
     }
     for(let j=k;j<f.length;j++){
       const mask=f[j];
       if(j>k&&mask===f[j-1])continue;
       if(x===k+mask&&mask!==f[j+1])continue;
       const h=f.slice();h.splice(j,1);
       let newm=mask^(1<<i);
       if(newm){let p=k;while(p<h.length&&h[p]<=newm)p++;h.splice(p,0,newm)}
       reply(h)
     }
     let h=f.slice(),p=k;while(p<h.length&&h[p]<=1<<i)p++;h.splice(p,0,1<<i);reply(h);
   }
 }
 visit(init,0,start)
}
let maxReserve=0;
function replayB(k,r,arcs,e,extra=false){
 const m=k+r,g=initial(m+1),edges=[];
 check(k>=5&&k<=(extra?11:9)&&r<=8&&e>=0&&e<=4&&k*(k-1)/2>k+e&&48>=3*k+2*r+2*e+2,"B reserves");
 maxReserve=Math.max(maxReserve,3*k+2*r+2*e+2);
 g[m]=((2<<m)-1)^((1<<k)-1);
 for(let i=0;i<k;i++)for(let j=i+1;j<k;j++)if(!extra||i===1||j===i+1)edges.push([i,j]);
 for(let [i,j] of arcs){flip(g,i,j);if(j>=k)edges.push([i,j])}
 check(edges.length<63);
 const seen=new Set();
 function tail(){for(let i=k;i<m;i++)if(g[i]&((1<<i)-1))return false;return true}
 function done(x,time){
    let f=1<<x,reach=f,core=(1<<k)-1;
    while(f){let i=next(f);f&=f-1;f|=g[i]&~reach&core;reach|=f}
    if(pc[reach]>time)return false;
    // All internal outdegrees must be distinct for a transitive tournament.
    let used=0;for(let w=reach;w;w&=w-1)used|=1<<pc[g[next(w)]&reach];
    return pc[used]===pc[reach];
 }
 function visit(t,x,prev,lo,hi){
   if(x>=k&&tail())return;
   check(t<k+e,"B out of time");
   const pr=x===m&&prev>=k?prev:m;
   const key=String.fromCharCode(t,x,pr,lo,lo>>>16,hi,hi>>>16);
   if(seen.has(key))return;
   seen.add(key);
   let action=bb[ib++],go=g[x]&(pr===m?-1:~(1<<pr));
   check(action<=edges.length+1,"B byte");
   if(!action){bterms++;check(!go||(x<k&&tail()&&done(x,k+e-t)),"B terminal");return}
   let i,j;
   if(action>1){
     const d=action-2;[i,j]=edges[d];
     check(i!==x&&j!==x&&!has(d<32?lo:hi,d),"B illegal");
     if(d<32)lo|=1<<d;else hi|=1<<d;flip(g,i,j)
   }
   for(;go;go&=go-1)visit(t+1,next(go),x,lo,hi);
   if(action>1)flip(g,i,j)
 }
 for(let p=0;p<=m;p++)visit(0,p,m,0,0)
}
const known=new Map();
function minimum(k,P){
 let inner=P.filter(p=>p[1]<k), key=k+":"+inner.join(".");
 if(known.has(key))return known.get(key);
 let g=initial(k);for(let [x,y] of inner)flip(g,x,y);
 const cost=new Uint8Array(1<<k);
 for(let s=1;s<1<<k;s++){let low=99;
  for(let o=s;o;o&=o-1){let x=next(o);low=Math.min(low,cost[s^(1<<x)]+pc[g[x]&s])}
  cost[s]=low
 }
 let ok=cost.at(-1)===inner.length;
 known.set(key,ok);return ok
}
function branch(k,r,p,ceiling){
 if(!minimum(k,p)){pruned++;return}
 check(k<=9);
 while(true){
  const row=lines[ln++].trim().split(/\s+/),label=row.shift();
  const [x,y,e,id,start,...a]=row.map(Number);
  check(x===k&&y===r&&e>=0&&e<=ceiling&&a.join(",")===p.join(","),"tree record");
  if(label==="B"){check(e<ceiling);replayB(k,r,p,e);if(e===0)return;ceiling=e;continue}
  check(e&&e===ceiling);
  if(label==="A"){replayA(k,r,p,e,id,start);return}
  if(label==="X"){check(b===4&&k===9&&e===2);exceptions.push([r,p]);return}
  check(label==="D");
  branch(k+1,r,p.map(pair=>pair.map(v=>v+(v>=k))),e);
  if(r>0)branch(k+1,r-1,p,e);
  return
 }
}
for(let r=0;r<=2*b;r++){
 let edges=[],p=[];
 for(let i=0;i<5+r;i++)for(let j=i+1;j<5+r;j++)edges.push([i,j]);
 function choose(h,mask){
   if(p.length===b){
     if((mask>>5)!==(1<<r)-1||!minimum(5,p))return;
     roots++;
     if(b===4&&p[0].some(v=>p.every(edge=>edge.includes(v)))){stars++;return}
     branch(5,r,p.slice(),b);return
   }
   for(let j=h;j<=edges.length-b+p.length;j++){let [x,y]=edges[j];p.push(edges[j]);choose(j+1,mask|(1<<x)|(1<<y));p.pop()}
 }
 choose(0,0)
}
check(ln===lines.length&&ia===ab.length&&ib===bb.length,"end");
let totalB=ib;
if(b===4){
 const required=[[2,[[0,2],[1,8],[1,9],[1,10]]],[3,[[0,2],[1,9],[1,10],[1,11]]]];
 for(let z=9;z<=11;z++)required.push([3,[[1,6],...[9,10,11].filter(u=>u!==z).map(u=>[1,u]),[8,z]]]);
 check(exceptions.map(a=>JSON.stringify(a)).sort().join(";")===required.map(a=>JSON.stringify(a)).sort().join(";"),"residual cases");
 bb=file("extra.bd");ib=0;
 for(let k=10;k<=11;k++)for(let u=0;u<2;u++)replayB(k,2,[[1,6],[1,k-1],[1,k+u],[8,k+1-u]],1,true);
 check(ib===bb.length,"extra");totalB+=ib;
}
console.log(JSON.stringify({b,roots,stars,pruned,uniqueA:uniqueA.size,anodes,Aactions:ia,Bnodes:totalB,bterms,exceptions,maxReserve,seconds:process.uptime()},null,2))

