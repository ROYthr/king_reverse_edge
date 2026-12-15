"use strict";
// 运行示例：node verify.cjs 8
// 4 至 8 城逐图计算两个最优值。9 城默认只验证候选上界，追加 exact 可逐图计算。
const n=Number(process.argv[2] || 7), exact=n<9 || process.argv.includes("exact");
if (!Number.isInteger(n)||n<4||n>9) throw Error("n must be between 4 and 9");
const V=Array.from({length:n},(_,i)=>i), M=(1<<n)-1;
const m=n*(n-1)/2, u=[],v=[], id=V.map(()=>[]), weight=V.map(()=>[]);
for (let i=0;i<n;i++) for(let j=i+1;j<n;j++){
  id[i][j]=id[j][i]=u.length;
  weight[i][j]=weight[j][i]=2**u.length;
  u.push(i);v.push(j);
}
const bit=x=>31-Math.clz32(x&-x);
const pop=new Uint8Array(M+1);
for(let i=1;i<=M;i++)pop[i]=1+pop[i&(i-1)];
const size=({4:4,5:12,6:56,7:456,8:6880,9:191536})[n];
const gs=[], inv=new Map(), out=new Uint16Array(size*n);
const dest=new Uint32Array(size*m), map=new Uint8Array(size*m*n);
const opt=new Uint8Array(size*n).fill(255);
const a=new Int32Array(n),d=new Int32Array(n),perm=new Int32Array(n),best=new Int32Array(n);
let code;
function read(g){
  for(let i=0;i<n;i++)a[i]=M^((2<<i)-1);
  let lo=g|0,hi=Math.floor(g/4294967296);
  while(lo){const j=bit(lo);a[u[j]]^=1<<v[j];a[v[j]]^=1<<u[j];lo&=lo-1;}
  while(hi){const j=bit(hi)+32;a[u[j]]^=1<<v[j];a[v[j]]^=1<<u[j];hi&=hi-1;}
}
// 按出度和相对已选点的方向分组，枚举并列的选择，取编码最小者。
function canonical(h,r,z){
  if(z>=code)return;
  if(!r){code=z;for(let j=0;j<n;j++)best[perm[j]]=j;return;}
  let max=-1,poss=0;
  for(let f=r;f;f&=f-1){
    const i=bit(f);let s=d[i];
    for(let j=0;j<h;j++)s=s*2+((a[perm[j]]>>i)&1);
    if(s>max){max=s;poss=0;}
    if(s===max)poss|=1<<i;
  }
  for(;poss;poss&=poss-1){
    const i=bit(poss);perm[h]=i;let w=z;
    for(let j=0;j<h;j++)if((a[i]>>perm[j])&1)w+=weight[j][h];
    canonical(h+1,r^(1<<i),w);
  }
}
// 从全顺向图出发，逐条翻边，枚举同构类并记录每次的重编号。
function graphs(){
  inv.set(0,0);gs.push(0);
  for(let g=0;g<gs.length;g++){
    read(gs[g]);out.set(a,g*n);
    for(let j=0;j<m;j++){
      const k=g*m+j, w=2**j, h=gs[g]+(Math.floor(gs[g]/w)%2?-w:w);
      read(h);for(let i=0;i<n;i++)d[i]=pop[a[i]];
      code=Infinity;canonical(0,M,0);
      let b=inv.get(code);
      if(b===undefined){b=gs.length;inv.set(code,b);gs.push(code);}
      dest[k]=b;
      for(let i=0;i<n;i++)map[k*n+i]=best[i];
    }
  }
  if(gs.length!==size)throw Error("class count "+gs.length);
  console.log("n="+n,"classes="+gs.length,process.uptime());
}
// 规则 A 逐层确定最少天数，出度为 0 也要完成一次合法翻边。
function solveA(){
  let left=size*n;
  for(let t=1;left;t++){
    let count=0;
    for(let g=0;g<size;g++)for(let x=0;x<n;x++){
      const i=g*n+x;if(opt[i]!==255)continue;
      moves:for(let j=0;j<m;j++)if(u[j]!==x&&v[j]!==x){
        const k=g*m+j;
        for(let f=out[i];f;f&=f-1)
          if(opt[dest[k]*n+map[k*n+bit(f)]]>=t)continue moves;
        opt[i]=t;count++;break;
      }
    }
    if(!count)throw Error("unwinnable A");
    left-=count;
  }
  if(opt.some(z=>z>m))throw Error("unexpected A threshold");
  console.log("rule A done",process.uptime());
}
// 候选道路按规则 A 下所需时间排序，只影响搜索速度。
const len=m-n+1, order=new Uint8Array(size*n*len).fill(255);
const score=new Uint8Array(order.length);
function prepare(){
  let sort=new Int32Array(len);
  for(let i=0;i<size*n;i++){
    const x=i%n,g=(i-x)/n;
    if(!out[i])continue;
    let p=0;
    for(let j=0;j<m;j++)if(x!==u[j]&&x!==v[j]){
      const k=g*m+j, b=dest[k]*n;let h=0,s=0;
      for(let f=out[i];f;f&=f-1){
        const w=opt[b+map[k*n+bit(f)]];h=Math.max(h,w);s+=w*w;
      }
      sort[p++]=h*1048576+s*64+j;
    }
    if(p!==len)throw Error("bad candidate list");
    sort.sort();
    for(let j=0;j<len;j++){
      order[i*len+j]=sort[j]&63;
      score[i*len+j]=sort[j]>>20;
    }
  }
}
const permAt=Array.from({length:m+2},()=>new Int8Array(n));
permAt[0].set(V);
const memo=new Map();
let calls=0;
// 规则 B。城市和已使用道路以初图编号存储。当前图的标准编号通过 permAt 转回初图。
function win(g,x,t,lo,hi,depth){
  const i=g*n+x, row=permAt[depth];
  if(t<opt[i])return false;
  if(!out[i]){
    for(let j=0;j<m;j++)if(x!==u[j]&&x!==v[j]){
      const e=id[row[u[j]]][row[v[j]]];
      if(!((e<32?lo:hi)&(1<<e)))return true;
    }
    return false;
  }
  calls++;
  const key=((hi*4294967296+(lo>>>0))*n+row[x]);
  if(memo.has(key))return memo.get(key);
  const nxt=permAt[depth+1];
  for(let r=i*len;r<(i+1)*len;r++){
    if(score[r]>=t)break;
    const j=order[r], e=id[row[u[j]]][row[v[j]]];
    if((e<32?lo:hi)&(1<<e))continue;
    const k=g*m+j,b=dest[k],L=e<32?lo|(1<<e):lo,H=e<32?hi:hi|(1<<e);
    for(let z=0;z<n;z++)nxt[map[k*n+z]]=row[z];
    let ok=true;
    for(let f=out[i];f;f&=f-1){
      if(!win(b,map[k*n+bit(f)],t-1,L,H,depth+1)){ok=false;break;}
    }
    if(ok){memo.set(key,true);return true;}
  }
  memo.set(key,false);return false;
}
function run(){
  graphs();solveA();prepare();
  let maxA=0,maxB=0,gap=-1,top=0,dist=[],hits=[];
  const simple=new Set([0]);
  for(let j=0;j<m;j++)simple.add(dest[j]);
  const D=Math.floor((n-1)/3);
  for(let g=0;g<size;g++){
    let h=0;for(let i=g*n;i<(g+1)*n;i++)h=Math.max(h,opt[i]);
    let b=exact?h:h+D;
    for(;;b++){
      if(b>m)throw Error("B fails, graph "+gs[g]);
      memo.clear();
      let all=true;
      for(let x=0;x<n;x++)if(!win(g,x,b,0,0,0)){all=false;break;}
      if(all)break;
      if(!exact)throw Error("counterexample "+gs[g]);
    }
    maxA=Math.max(maxA,h);maxB=Math.max(maxB,b);
    if(exact && simple.has(g) && b>n) throw Error("single backward edge violation");
    if(exact)dist[b-h]=(dist[b-h]||0)+1;
    if(b-h>gap){gap=b-h;top=0;hits=[];}
    if(b-h===gap){
      top++;
      if(exact && hits.length<20)hits.push({code:gs[g],A:h,B:b,atMostOneBackwardEdge:simple.has(g)});
    }
    if((g+1)%10000===0)console.log("checked",g+1,"elapsed",process.uptime());
  }
  if(exact)console.log(JSON.stringify({n,size,maxA,maxB,gap,top,dist,hits,calls}));
  else console.log({n,size,maxA,verifiedUpperBound:D,calls});
  console.log("seconds",process.uptime());
}
run();

