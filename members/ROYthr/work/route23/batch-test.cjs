// Node.js, no dependencies. Exhaustive verification within each specified family.
{
"use strict";
// All labelled edge subsets on six vertices with R >= 5.
// An adversary may forbid any three distinct vertices in order.
const n=6, edges=[],inc=Array(n).fill(0);
for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){let e=edges.length;edges.push([i,j]);inc[i]|=1<<e;inc[j]|=1<<e}
const N=1<<edges.length,pop=new Uint8Array(N),deg=new Uint8Array(N),cap=new Uint8Array(N);
for(let s=1;s<N;s++){
 pop[s]=1+pop[s&(s-1)];deg[s]=Math.max(...inc.map(e=>pop[s&e]));
 cap[s]=Math.max(Math.ceil(pop[s]/3),Math.ceil(deg[s]/2));
}
let total=0,sets=0;
function check(S,known,r,h,d){
 if(!d){
    total++;
    if(cap[S]>=r)throw Error("No decrease");
    return;
 }
 for(let x=0;x<n;x++)if(!(known>>x&1)){
  let f=S&~inc[x],a=h<0?0:f&inc[h];if(!a)a=f;
  if(!a)check(S,known|(1<<x),r,h,d-1);
  while(a){let e=a&-a;a^=e;check(S^e,known|(1<<x),r,h,d-1)}
 }
}
for(let S=1;S<N;S++){
 let r=cap[S];if(r<5)continue;
 let h=inc.findIndex(m=>pop[S&m]>=2*r-1);
 check(S,0,r,h,3);sets++;
}
console.log({sets,total});
}
{
"use strict";
// All subgraphs of the indicated 11-vertex star with five extra chain edges, high-degree cases only.
// An adversary may forbid any three distinct vertices in order.
const n=11, edges=[],inc=Array(n).fill(0);
for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(!i||j==i+1&&i<=5){let e=edges.length;edges.push([i,j]);inc[i]|=1<<e;inc[j]|=1<<e}
const N=1<<edges.length,pop=new Uint8Array(N),deg=new Uint8Array(N),cap=new Uint8Array(N);
for(let s=1;s<N;s++){
 pop[s]=1+pop[s&(s-1)];deg[s]=Math.max(...inc.map(e=>pop[s&e]));
 cap[s]=Math.max(Math.ceil(pop[s]/3),Math.ceil(deg[s]/2));
}
let total=0,sets=0;
function check(S,known,r,h,d){
 if(!d){
    total++;
    if(cap[S]>=r)throw Error("No decrease");
    return;
 }
 for(let x=0;x<n;x++)if(!(known>>x&1)){
  let f=S&~inc[x],a=h<0?0:f&inc[h];if(!a)a=f;
  if(!a)check(S,known|(1<<x),r,h,d-1);
  while(a){let e=a&-a;a^=e;check(S^e,known|(1<<x),r,h,d-1)}
 }
}
for(let S=1;S<N;S++){
 let r=cap[S];if(r<5||deg[S]<2*r-1)continue;
 let h=inc.findIndex(m=>pop[S&m]>=2*r-1);
 check(S,0,r,h,3);sets++;
}
console.log({sets,total});
}

