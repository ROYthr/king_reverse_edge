#include<bits/stdc++.h>
using namespace std;
#ifndef NN
#define NN 7
#endif
const int n=NN,m=n*(n-1)/2,M=(1<<n)-1;
using ll=unsigned long long;
using vec=array<int,n>;
int bit[n][n], p[m],q[m]; ll legal[n],inc[n];
vec adj(ll g){vec a;for(int i=0;i<n;i++)a[i]=M-((2<<i)-1);while(g){int j=__builtin_ctzll(g);g&=g-1;a[p[j]]^=1<<q[j];a[q[j]]^=1<<p[j];}return a;}
void setup(){int c=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){p[c]=i;q[c]=j;bit[i][j]=bit[j][i]=c;inc[i]|=1LL<<c;inc[j]|=1LL<<c;for(int k=0;k<n;k++)if(k!=i&&k!=j)legal[k]|=1LL<<c;c++;}}
#define FOR(i,b) for(int mask##i=(b),i=0;mask##i&&((i=__builtin_ctz(mask##i)),true);mask##i&=mask##i-1)
#define LOOP(i,b) for(ll mask##i=(b),i=0;mask##i&&((i=__builtin_ctzll(mask##i)),true);mask##i&=mask##i-1)
#define REP(i,n) for(int i=0;i<(n);i++)
struct Canon{
vec a,d,perm,best; ll code=~0ULL;
void search(int h,int r,ll z){
if(z>=code)return;
if(!r){code=z;best=perm;return;}
int opt=-1,poss=0;
FOR(i,r){int sc=d[i];REP(j,h)sc=sc*2+((a[perm[j]]>>i)&1);if(sc>opt){opt=sc;poss=0;}if(sc==opt)poss|=1<<i;}
FOR(i,poss){perm[h]=i;ll b=z;REP(j,h)if(a[i]>>perm[j]&1)b|=1LL<<bit[j][h];search(h+1,r^(1<<i),b);}}
Canon(ll g){a=adj(g);REP(i,n)d[i]=__builtin_popcount(a[i]);search(0,M,0);vec u=best;REP(i,n)best[u[i]]=i;}
};
struct Tag{int idx;vec perm;};
vector<ll> gs; unordered_map<ll,int> inv;unordered_map<ll,Tag> tags;
Tag trans(ll g){auto it=tags.find(g);if(it!=tags.end())return it->second;Canon c(g);auto [it2,ok]=inv.emplace(c.code,gs.size());if(ok)gs.push_back(c.code);return tags[g]={it2->second,c.best};}
vector<vec> A;
int beta(ll g){auto a=adj(g);int w[1<<n]={};for(int u=1;u<=M;u++){int v=100;FOR(i,u)v=min(v,w[u^(1<<i)]+__builtin_popcount(a[i]&u));w[u]=v;}return w[M];}
vector<array<Tag,m>> edges;
void init(){setup();trans(0);for(int i=0;i<gs.size();i++){array<Tag,m> v;REP(j,m)v[j]=trans(gs[i]^(1LL<<j));edges.push_back(v);}
cerr<<gs.size()<<" graphs "<<clock()<<endl;
vec big;big.fill(100);A.assign(gs.size(),big);
for(int h=1;h<100;h++){bool ch=0;REP(i,gs.size()){vec a=adj(gs[i]);REP(x,n)if(A[i][x]==100){LOOP(j,legal[x]){
auto &t=edges[i][j];bool ok=true;FOR(y,a[x])if(A[t.idx][t.perm[y]]>=h){ok=false;break;}if(ok){A[i][x]=h;ch=1;break;}
}}}if(!ch)break;}}
struct Hkey{size_t operator()(ll h)const{return h*0x9e3779b97f4a7c15ULL>>8;}};
ll start;long long visits=0,limit=2000000;
unordered_map<ll,int,Hkey> dead;
int hi[n];
bool win(ll g,int x,int t,Tag c,bool root=false){
if(A[c.idx][c.perm[x]]>t)return false;
ll r=g^start,l=legal[x]&~r;if(l==0)return false;
vec a=adj(g);if(!a[x])return true;
ll key=r*n+x;if(dead.count(key))return false;
if(++visits>limit)throw 1;
struct Trial{Tag nxt;int e,h,w;bool operator<(const Trial&z)const{return h<z.h||(h==z.h&&w<z.w);}}tr[m];int len=0;
LOOP(i,l){
auto &e=edges[c.idx][bit[c.perm[p[i]]][c.perm[q[i]]]];int h=0,w=0;
FOR(y,a[x]){int k=A[e.idx][e.perm[c.perm[y]]];h=max(h,k);w+=k*k;}
if(h<t){Tag d;d.idx=e.idx;REP(z,n)d.perm[z]=e.perm[c.perm[z]];tr[len++]={d,(int)i,h,w};}}
sort(tr,tr+len);
REP(j,len){auto &e=tr[j];bool ok=true;int s=a[x];while(s){int z=-1,k=0;FOR(y,s)if(A[e.nxt.idx][e.nxt.perm[y]]>k){k=A[e.nxt.idx][e.nxt.perm[y]];z=y;}
s^=1<<z;if(!win(g^(1LL<<e.e),z,t-1,e.nxt)){ok=false;break;}}
if(ok)return true;}
dead.emplace(key,t);return false;
}
int H(int i){return *max_element(A[i].begin(),A[i].end());}
void show(ll g){
start=g;auto c=trans(g);vec a=adj(g);int h=H(c.idx);cout<<g<<" "<<beta(g)<<" "<<h<<" ";visits=0;
int b=h;try{for(;b<100;b++){dead.clear();bool ok=true;REP(x,n)if(!win(g,x,b,c,true)){ok=false;break;}if(ok)break;}}catch(int){b=-b;}
cout<<b<<" ";REP(i,n)cout<<__builtin_popcount(a[i]);cout<<" ";REP(i,n)cout<<hex<<A[c.idx][c.perm[i]]<<dec;cout<<" "<<visits<<" ";LOOP(j,g)cout<<p[j]<<q[j]<<",";cout<<endl;}
int main(int argc,char**argv){
init();int md=0;REP(i,gs.size())REP(j,m){md=max(md,H(i)-H(edges[i][j].idx));}
cerr<<"maxD "<<md<<endl;
if(argc>=2)limit=atoll(argv[1]);
if(argc>=3){for(int i=2;i<argc;i++)show(atoll(argv[i]));return 0;}
for(auto g:gs)show(g);}

