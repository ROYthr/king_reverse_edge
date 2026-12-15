"""Read-only checks of published files. Python 3.10+, no search. Call with directory containing the six original archives."""
import csv, hashlib, sys, pathlib, zipfile, collections, subprocess, tempfile
if not __debug__: raise RuntimeError('Run without -O')
base=pathlib.Path(sys.argv[1]).resolve()
def archive(name):return zipfile.ZipFile(base/('king-'+name+'.zip'))
a,b,c,d,e,f=[archive(n) for n in ['gap-verification','gap-supplement-verification','gap-supplement-data','gap-11-verification','exact-verification','lock-verification']]
def digest(z,fn):
 h=hashlib.sha256()
 with z.open(fn) as fp:
  for part in iter(lambda:fp.read(1048576),b''):h.update(part)
 return h.hexdigest()
def table(z,path):return [tuple(map(int,l.split())) for l in z.read(path).decode('ascii').splitlines() if l.strip()]
for z in [a,b,c,d,e,f]:
 print(pathlib.Path(z.filename).name,len(z.infolist()),'files')
 if 'SHA256SUMS.txt' in z.namelist():
  manifest=z.read('SHA256SUMS.txt').decode('utf-8-sig').splitlines(); cnt=0
  for l in manifest:
   if not l.strip(): continue
   sha,path=l.split(maxsplit=1);assert digest(z,path.strip())==sha,path; cnt+=1
  print('manifest PASS',cnt)
for fn in ['10.keys','10.vals']:
 h=digest(c,'goal/'+fn);assert h==digest(e,'overlap/'+fn);print('shared table',fn,h)
for fn,unit in [('10.keys',8),('10.vals',20),('s10.bin',2),('b10.bin',2)]:assert c.getinfo('goal/'+fn).file_size==9733056*unit
T=table(e,'mech/targets.tsv');P=table(e,'mech/points.tsv');S=table(e,'mech/switches.tsv');F=table(b,'goal/failures1.tsv');r={x[:4] for x in T}
assert len(T)==len(r)==len(F)==31 and len({x[0] for x in T})==31
for z,path in [(d,'ten/roots.tsv'),(d,'eleven/roots.tsv'),(e,'mech/roots.tsv'),(e,'eleven/roots.tsv')]: assert sorted(table(z,path))==sorted(r)
assert {(v[0],v[1],v[2],v[4]) for v in F}==r and all(v[6]==v[4]+1 and v[7]==v[9]==0 and v[10]==v[11]==1 for v in F)
assert len(P)==310 and len(S)==44 and collections.Counter(v[3] for v in T)=={13:20,14:11}
assert len({i for i,n,_,_ in S})==12 and len({(i,edge) for i,n,edge,_ in S})==22 and all({u[1] for u in S if (u[0],u[2])==(i,edge)}=={10,11} for i,n,edge,_ in S)
maxpoints=0;solo=[];data=[]
for i,key,x,D,y,z,t in T:
 vals={v:h for j,k,v,h in P if j==i and k==key};assert set(vals)==set(range(1,11))
 assert vals[x]==D and vals[y]==max(vals.values())==D+1
 W=[v for v in vals if vals[v]==D+1];maxpoints+=len(W)
 if len(W)==1:solo.append((i,y))
 g=next(v for v in F if v[0]==i);data.append([i,key,x,D,y,z,t,g[3],g[-1],g[5],g[6],' '.join(map(str,sorted(W))),sum(i==j and n==10 for j,n,_,_ in S)])
assert maxpoints==156 and solo==[(6991680,4)]
print('crosswalk PASS',len(T),'points',len(P),'switches',len(S),'worst',maxpoints,'unique',solo)
with open('roots.csv','w',newline='',encoding='utf-8-sig') as fp:
 w=csv.writer(fp);w.writerow('id key x D y z day tA_x tB_x tA_G S_G worst_vertices switch_pairs'.split());w.writerows(data)
print('derived totals',len(T)*33,'strict excess proved',len(T)*2,'undecided',len(T),'strict equality proved',len(T)*30,'old point shifts',len(P)*3)
if '--replay' in sys.argv:
 for z,runs in [(d,['check_roots.py','ten/replay.py','ten/replay_ten.py']),(e,['initial/count.py','mech/replay_switches.py','budget/replay_chain.py','budget/replay_triangle.py','budget/replay_tail_upper.py ../mech ../mech','overlap/replay_upper.py']),(f,['6967145/replay.py','6991680/replay_upper.py'])]:
  with tempfile.TemporaryDirectory() as td:
   for entry in z.infolist():
    if entry.file_size<7000000 and entry.filename.endswith(('.tsv','.py','.txt','.gz','.in')):z.extract(entry,td)
   for run in runs:
    name,*args=run.split();fn=pathlib.Path(td)/name;print('>>>',run,flush=True)
    subprocess.run([sys.executable,'-B',fn.name,*args],cwd=fn.parent,check=True)
print('ALL REQUESTED CHECKS PASSED')
