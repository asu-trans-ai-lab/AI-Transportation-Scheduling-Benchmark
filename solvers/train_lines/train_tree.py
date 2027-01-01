# train_tree.py: lower bound and proof for a line where trains wait only at passing points (30 December 2026).
#  LP over whole train runs (HiGHS); a 1-train DP in rail2.cpp makes new runs under prices on (block, minute);
#  rows with multiplier 1/2 inside 1 section; branching on who goes first on a single-track block, or on leaving before/after a minute.
# build: g++ -O3 -march=native -shared -fPIC -o rail2.so rail2.cpp
# run:   NSHD=<case folder> UBT=<best known total delay> [CUT=<group values>] python3 train_tree.py LIMIT SECONDS PROCESSES OUT [open nodes file]
#   LIMIT: the tree looks for every plan with total delay <= LIMIT (best known - 1 for a proof). <case folder>/start.csv: any valid plan.
#   END ... open 0: no plan with total delay <= LIMIT exists, or the best one is printed as PLAN.

import os,sys,glob,time,json,math,subprocess,itertools,collections,csv,pickle,ctypes
import numpy as np, highspy
WK=os.path.dirname(os.path.abspath(__file__))  # folder of rail2.so

DD=os.environ['NSHD'];UBT0=int(os.environ['UBT'])
TT=1500
def P_(a): return a.ctypes.data_as(ctypes.c_void_p)
RL=ctypes.CDLL(WK+'/rail2.so');RL2=RL
B_=sum(1 for l in csv.DictReader(open(DD+'/input_link.csv')))   # number of blocks
NTR=RL.init(DD.encode(),TT);nb=ctypes.c_int();CAPB=np.zeros(64,np.int32);REL=np.zeros(NTR,np.int32);FREE=np.zeros(NTR,np.int32);DIR=np.zeros(NTR,np.int32);NH=np.zeros(NTR,np.int32);LEN=np.zeros((NTR,20),np.int32)
HOPOF=np.zeros((NTR,B_),np.int32);OFF=np.zeros((NTR,B_),np.int32);TAU=np.zeros((NTR,B_),np.int32)
RL.info(ctypes.byref(nb),P_(CAPB),P_(REL),P_(FREE),P_(DIR),P_(NH),P_(LEN),None,P_(HOPOF),P_(OFF),P_(TAU));CAPB=CAPB[:B_]
IDS=[t['train_id'] for t in sorted(csv.DictReader(open(DD+'/input_train_info.csv')),key=lambda t:(int(float(t['entry'])),t['train_id']))]
NZ=int(NH[0]);assert (NH==NZ).all()   # number of sections between passing points; every train runs the whole line
SEC=[[int(b) for b in range(B_) if HOPOF[0][b]==z] for z in range(NZ)];HZ=np.array([[z if DIR[i] else NZ-1-z for z in range(NZ)] for i in range(NTR)]);INF=highspy.kHighsInf
GR={}   # least delay of trains a..b alone (optional file: a b value), only used to limit the delay of 1 train
if os.environ.get('CUT'):
    for l in open(os.environ['CUT']): a_,b_,v_=map(int,l.split());GR[tuple(range(a_,b_+1))]=v_


def partV(S0,S1,ex=()):  # best sum of group values on disjoint groups inside S0..S1-1 without trains in ex
    V=[0]*(NTR+1)
    for e in range(S0,S1):
        V[e+1]=V[e]
        for S,v in GR.items():
            if S[-1]==e and S[0]>=S0 and S==tuple(range(S[0],e+1)) and not any(x in S for x in ex): V[e+1]=max(V[e+1],V[S[0]]+v)
    return V[S1]

def readplan(fn):
    dep=np.full((NTR,20),-1,np.int32);ix={t:i for i,t in enumerate(IDS)};en={}
    for r in csv.DictReader(open(fn)): en[ix[r['train_id']],int(r['resource'][1:].split('-')[0])-1]=int(r['entry'])
    for (i,b),e in en.items():
        if OFF[i][b]==0: dep[i][HOPOF[i][b]]=e
    return dep

def delay(i,dep): return int(dep[NH[i]-1]+LEN[i][NH[i]-1]-REL[i]-FREE[i])

UBT=UBT0
DM=np.array([UBT-1-partV(0,NTR,(i,)) for i in range(NTR)],np.int32)
def mask_at(PL_,t0):
    al=np.zeros((NTR,20,TT),np.uint8);fin=[];past=0
    for i in range(NTR):
        for h in range(NH[i]):
            if PL_[i][h]<t0: al[i,h,PL_[i][h]]=1
            else: al[i,h,t0:]=1
        if PL_[i][NH[i]-1]+LEN[i][NH[i]-1]<=t0: fin.append(i);past+=delay(i,PL_[i])
    return al,fin,past

def poolmip(cols,tl=60,ub=None,start=None,thr=4,log=False):   # cols: list of (i, departures)
    cols=list({(i,)+tuple(int(x) for x in d[:NH[i]]):(i,np.array(d)) for i,d in cols}.values());h=highspy.Highs();h.setOptionValue('output_flag',log);h.setOptionValue('threads',thr);h.setOptionValue('time_limit',float(tl))
    E=np.array([],np.int32),np.array([],float);n=len(cols);W=np.array([i for i,d in cols]);D=np.array([delay(i,d) for i,d in cols]);ST=np.array([[d[HOPOF[i][b]]+OFF[i][b] for b in range(B_)] for i,d in cols]);EN=ST+TAU[W]+2
    R_=[(1.,1.,np.flatnonzero(W==i)) for i in range(NTR)]
    for b in range(B_):
        ev=np.unique(ST[:,b]);prev=None
        for t in ev:
            cl=np.flatnonzero((ST[:,b]<=t)&(EN[:,b]>t))
            if len(set(W[cl]))>CAPB[b]: R_.append((-INF,float(CAPB[b]),cl))
    for j in range(n): h.addCol(float(D[j]),0.,1.,0,*E)
    h.changeColsIntegrality(n,np.arange(n,dtype=np.int32),np.array([highspy.HighsVarType.kInteger]*n))
    for lo,up,cl in R_: h.addRow(lo,up,len(cl),cl.astype(np.int32),np.ones(len(cl)))
    if ub is not None: h.setOptionValue('objective_bound',float(ub))
    if start is not None:
        s=highspy.HighsSolution();v=np.zeros(n);k={(i,)+tuple(int(x) for x in d[:NH[i]]):q for q,(i,d) in enumerate(cols)}
        for i in range(NTR): v[k[(i,)+tuple(int(x) for x in start[i][:NH[i]])]]=1
        s.col_value=v.tolist();h.setSolution(s)
    h.run();inf=h.getInfo();x=np.array(h.getSolution().col_value);J=np.flatnonzero(x>.5);P=np.full((NTR,20),-1,np.int32)
    for j in J: P[W[j]]=cols[j][1]
    return inf.objective_function_value,inf.mip_dual_bound,P,n,len(R_)

def fullmask(dm=None):
    dm=DM if dm is None else dm;al=np.zeros((NTR,20,TT),np.uint8)
    for i in range(NTR):
        c=0
        for h in range(NH[i]): al[i,h,REL[i]+c:REL[i]+c+dm[i]+1]=1;c+=LEN[i][h]
    return al
class LPN:
    """LP over train runs: 1 row per train, rows on (block, minute), rows of the 1/2 type inside a section, group rows. Masks forbid departures."""
    def __init__(s,plans,groups=None,al=None,t0=0,dm=None):
        s.t0=t0;s.al=fullmask(dm) if al is None else al;s.dm=(DM if dm is None else np.asarray(dm)).astype(np.int32).copy();s.h=highspy.Highs();s.h.setOptionValue('output_flag',False);s.h.setOptionValue('threads',1)
        s.gr=list((groups or {}).items());E=np.array([],np.int32),np.array([],float)
        for i in range(NTR): s.h.addRow(1.,INF,0,*E)
        for S,v in s.gr: s.h.addRow(float(v),INF,0,*E)
        s.nr0=NTR+len(s.gr);s.cr={};s.cuts=[];s.cset=set();s.na=NTR+len(s.gr)
        for i in range(NTR): s.h.addCol(2000.,0.,INF,1,np.array([i],np.int32),np.array([1.]))
        for g in range(len(s.gr)): s.h.addCol(50.,0.,INF,1,np.array([NTR+g],np.int32),np.array([1.]))
        s.ing=[[g for g,(S,v) in enumerate(s.gr) if i in S] for i in range(NTR)];s.W=np.zeros(0,np.int32);s.D=np.zeros(0,np.int32);s.seen={};s.ST=np.zeros((0,B_),np.int32);s.EN=np.zeros((0,B_),np.int32);s.DPz=np.zeros((0,NZ),np.int32);s.ok=np.zeros(0,bool)
        s.pr=np.zeros((B_,TT));s.gam=np.zeros(len(s.gr));s.sig=np.zeros(0);s.lb=-1e9;s.ncg=0
        for p in plans: s.add([(i,p[i]) for i in range(NTR)])
    def allowed(s,DPz,W,al):
        if not len(W): return np.zeros(0,bool)
        r=np.ones(len(W),bool)
        for h in range(NZ):
            z=np.where(DIR[W]>0,h,NZ-1-h);r&=al[W,h,DPz[np.arange(len(W)),z]]>0
        return r
    def setmask(s,al):
        s.al=al;s.ok=s.allowed(s.DPz,s.W,al);n=len(s.W);s.h.changeColsBounds(n,np.arange(s.na,s.na+n,dtype=np.int32),np.zeros(n),np.where(s.ok,INF,0.))
    def add(s,L):
        n=0
        for i,d in L:
            k=(i,)+tuple(int(x) for x in d[:NH[i]])
            if k in s.seen: continue
            s.seen[k]=len(s.W);st=d[HOPOF[i]]+OFF[i];en=st+TAU[i]+2;dl=delay(i,d);z_=d[HZ[i]];ix=[i];v=[1.]
            if dl>0:
                for g in s.ing[i]: ix.append(NTR+g);v.append(float(dl))
            if s.cr:
                m=(st[s.crb]<=s.crt)&(s.crt<en[s.crb]);q=s.crr[m];ix+=q.tolist();v+=[1.]*len(q)
            for c in s.cuts:
                a=c['cf'][i,z_[c['z']]]
                if a: ix.append(c['row']);v.append(float(a))
            s.h.addCol(float(dl),0.,INF,len(ix),np.array(ix,np.int32),np.array(v));s.W=np.append(s.W,i).astype(np.int32);s.D=np.append(s.D,dl).astype(np.int32);s.ST=np.vstack([s.ST,st]);s.EN=np.vstack([s.EN,en]);s.DPz=np.vstack([s.DPz,z_]);s.ok=np.append(s.ok,True);n+=1
        return n
    def sep(s,x,lim=250):
        J=np.flatnonzero(x>1e-7);occ=np.zeros((B_,TT+1))
        for b in range(B_): np.add.at(occ[b],s.ST[J,b],x[J]);np.add.at(occ[b],s.EN[J,b],-x[J])
        occ=np.cumsum(occ,1)[:,:TT]-CAPB[:,None];occ[:,:s.t0]=0;C=[]
        for b,t in np.argwhere(occ>1e-4):
            v=occ[b];t=int(t);b=int(b)
            if (b,t) not in s.cr and v[t]>=v[t-1] and v[t]>=v[t+1] and not(v[t]==v[t-1] and v[t-1]>1e-4 and (b,t-1) not in s.cr): C.append((v[t],b,t))
        C.sort(reverse=True)
        for _,b,t in C[:lim]:
            cl=np.flatnonzero((s.ST[:,b]<=t)&(s.EN[:,b]>t));r=s.h.getNumRow();s.h.addRow(-INF,float(CAPB[b]),len(cl),(cl+s.na).astype(np.int32),np.ones(len(cl)));s.cr[b,t]=r
        if C: k=list(s.cr);s.crb=np.array([q[0] for q in k]);s.crt=np.array([q[1] for q in k]);s.crr=np.array([s.cr[q] for q in k])
        return len(C)
    def sepcuts(s,x,thr=.04,keep=12,maxq=4,mx=80):
        if len(x)<len(s.W): x=np.concatenate([x,np.zeros(len(s.W)-len(x))])
        J=np.flatnonzero(x>1e-6);new=[]
        for z in range(NZ):
            it=collections.defaultdict(float)
            for j in J: it[int(s.W[j]),int(s.DPz[j,z])]+=x[j]
            it=[(k,v) for k,v in it.items() if k[1]>=s.t0-60]
            if len(it)<3: continue
            ti=np.array([k[0] for k,v in it],np.int32);si=np.array([k[1] for k,v in it],np.int32);wi=np.array([v for k,v in it]);out=np.zeros(64*keep,np.int32);vi=np.zeros(keep);bl=np.array(SEC[z],np.int32)
            n=RL.sephalf(len(it),P_(ti),P_(si),P_(wi),len(bl),P_(bl),max(s.t0,1),ctypes.c_double(thr),keep,maxq,P_(out),P_(vi))
            for q in range(n): new.append((vi[q],z,out[64*q:64*q+64].copy()))
        new.sort(key=lambda t:-t[0]);k=0
        for v,z,o in new[:mx]: k+=s.addcut(z,o,x,thr/4)
        return k
    def addcut(s,z,o,x=None,tol=0):
        key=(z,)+tuple(o.tolist())
        if key in s.cset: return 0
        cf=np.zeros((NTR,TT),np.int8);rhs=RL.coefs(P_(o),P_(cf));a=cf[s.W,s.DPz[:,z]];cl=np.flatnonzero(a)
        if x is not None and float((a*x).sum())<rhs+tol: return 0
        s.cset.add(key);r=s.h.getNumRow();s.h.addRow(-INF,float(rhs),len(cl),(cl+s.na).astype(np.int32),a[cl].astype(float));s.cuts.append(dict(z=z,cf=cf,rhs=rhs,row=r,o=o));return 1
    def purge(s,keepn=10**9,tol=1e-7):   # new LP with only the cuts that carry a price
        L=[c for c,g in zip(s.cuts,s.sig) if g>tol];return L
    def exarr(s,sig):
        ex=np.zeros((NTR,20,TT),np.float32);zz=np.arange(NTR)
        for c,g in zip(s.cuts,sig):
            if g>1e-9: ex[zz,HZ[:,c['z']]]+=(g*c['cf']).astype(np.float32)
        return ex
    def lag(s,pr,gam,sig,marg=False,al=None):
        w=np.array([1-sum(gam[g] for g in s.ing[i]) for i in range(NTR)],dtype=np.float64);val=np.zeros(NTR);dep=np.zeros((NTR,20),np.int32);al=s.al if al is None else al;c=np.ascontiguousarray(pr,dtype=np.float64)
        ex=s.exarr(sig) if len(sig) and sig.max()>1e-9 else None;e_=None if ex is None else P_(ex)
        if marg: mm=np.full((NTR,20,TT),1e15);RL.marg2(P_(c),P_(w),P_(s.dm),P_(al),e_,P_(val),P_(mm))
        else: RL.price2(P_(c),P_(w),P_(s.dm),P_(al),e_,P_(val),P_(dep))
        L=val.sum()+sum(gam[g]*v for g,(S,v) in enumerate(s.gr))-(pr*CAPB[:,None]).sum()-sum(g*c_['rhs'] for g,c_ in zip(sig,s.cuts))
        return (L,val,mm) if marg else (L,val,dep)
    def cg(s,tl=60,alpha=.5,stop=1e18,eps=2e-3):
        t0=time.time();s.lb=-1e9;s.sig=np.zeros(len(s.cuts)) if len(s.sig)!=len(s.cuts) else s.sig;first=True
        while True:
            s.ncg+=1;s.h.run();sol=s.h.getSolution();z=s.h.getInfo().objective_function_value;y=np.array(sol.row_dual);x=np.array(sol.col_value);s.art=x[:s.na].sum();x=x[s.na:];s.x=x;s.z=z
            pi=y[:NTR];gm=np.maximum(y[NTR:s.nr0],0);pr=np.zeros((B_,TT))
            if s.cr: pr[s.crb,s.crt]=np.maximum(-y[s.crr],0)
            sg=np.array([max(-y[c['row']],0) for c in s.cuts]);ns=s.sep(x);n=0
            for a_ in ((alpha,0.) if s.lb>-1e8 and not ns else (0.,)):
                p2=a_*s.pr+(1-a_)*pr;g2=a_*s.gam+(1-a_)*gm;s2=a_*s.sig+(1-a_)*sg;L,val,dep=s.lag(p2,g2,s2)
                if (val>1e14).any(): s.lb=1e9;return 'infeasible'
                if L>s.lb: s.lb=L;s.pr=p2;s.gam=g2;s.sig=s2
                w=1-np.array([sum(gm[g] for g in s.ing[i]) for i in range(NTR)],dtype=float);act=[(c,g) for c,g in zip(s.cuts,sg) if g>1e-9];add=[]
                for i in range(NTR):
                    d=dep[i];st=d[HOPOF[i]]+OFF[i];en=st+TAU[i]+2;rc=w[i]*delay(i,d)-pi[i]+sum(pr[b,st[b]:en[b]].sum() for b in range(B_))+sum(g*c['cf'][i,d[HZ[i][c['z']]]] for c,g in act)
                    if rc<-1e-6: add.append((i,d))
                n=s.add(add)
                if n: break
            if s.lb>=stop: return 'stop'
            if not ns and not n: return 'optimal'
            if s.art<1e-7 and z-s.lb<eps and not ns: return 'close'
            if time.time()-t0>tl: return 'time'
    def cutloop(s,tl=60,rounds=1000,verb=1,stop=1e18,thr=.04,maxq=4,keep=12,mingain=0):
        t0=time.time();r=s.cg(tl,stop=stop);last=s.lb;hist=[s.lb]
        for k in range(rounds):
            if time.time()-t0>tl or s.lb>=stop or r=='infeasible': break
            n=s.sepcuts(s.x,thr,keep,maxq)
            if not n: break
            r=s.cg(max(.5,tl-(time.time()-t0)),stop=stop);hist.append(s.lb)
            if verb and k%verb==0: print(f'{time.time()-t0:.1f}s round {k} rows {len(s.cuts)} LP {s.z:.3f} lower bound {s.lb:.3f} runs {len(s.W)}',flush=True)
            if mingain and len(hist)>4 and hist[-1]-hist[-5]<mingain: break
        return s.lb
PL=readplan(DD+'/start.csv')

import multiprocessing as mp, heapq, zlib
C1=[b for b in range(B_) if CAPB[b]==1];SB=[HOPOF[0][b] if DIR[0] else NZ-1-HOPOF[0][b] for b in range(B_)]
PS=int(os.environ.get('PS',4));SLIM=int(os.environ.get('SLIM',900));MX=int(os.environ.get('MX',40))
class LPO(LPN):
    def __init__(s,plans,al=None,dm=None):
        s.oi=np.zeros(0,int);s.oj=np.zeros(0,int);s.ob=np.zeros(0,int);s.ot=np.zeros(0,int);s.ow=np.zeros(0,int);s.okey=set();s.oact=np.zeros(0,bool);s.og=np.zeros(0);s.act=set();s.cx=0
        super().__init__(plans,None,al,0,dm)
    def add(s,L):
        n=0;xs=[];
        for i,d in L:
            k=(i,)+tuple(int(x) for x in d[:NH[i]])
            if k in s.seen: continue
            s.seen[k]=len(s.W);st=d[HOPOF[i]]+OFF[i];en=st+TAU[i]+2;dl=delay(i,d);z_=d[HZ[i]];ix=[np.array([i])];v=[np.ones(1)]
            if s.cr: q=s.crr[(st[s.crb]<=s.crt)&(s.crt<en[s.crb])];ix.append(q);v.append(np.ones(len(q)))
            if len(s.oi): q=s.ow[((s.oi==i)&(st[s.ob]>=s.ot+1))|((s.oj==i)&(st[s.ob]<=s.ot+TAU[s.oi,s.ob]+2))];ix.append(q);v.append(np.ones(len(q)))
            if s.cuts: a=s.CF[np.arange(len(s.cuts)),i,z_[s.CZ]];q=np.flatnonzero(a);ix.append(s.CR[q]);v.append(a[q].astype(float))
            ix=np.concatenate(ix).astype(np.int32);v=np.concatenate(v)
            s.h.addCol(float(dl),0.,INF,len(ix),ix,v);s.W=np.append(s.W,i).astype(np.int32);s.D=np.append(s.D,dl).astype(np.int32);xs.append((st,en,z_));n+=1
        if n: s.ST=np.vstack([s.ST]+[a for a,b,c in xs]);s.EN=np.vstack([s.EN]+[b for a,b,c in xs]);s.DPz=np.vstack([s.DPz]+[c for a,b,c in xs]);s.ok=np.append(s.ok,np.ones(n,bool))
        return n
    def node(s,al,orders):
        s.setmask(al);s.act=set(orders)
        if len(s.oi):
            a=np.array([(int(i),int(j),int(b)) in s.act for i,j,b in zip(s.oi,s.oj,s.ob)]);n=len(a);ch=np.flatnonzero(a!=s.oact)
            for r in ch: s.h.changeRowBounds(int(s.ow[r]),-INF,1. if a[r] else INF)
            s.oact=a
        s.og=np.zeros(len(s.oi))
    def sepo(s,x):
        n=0;J=np.flatnonzero(x>1e-7);W=s.W[J];xx=x[J];lo=np.full((NTR,B_),10**6);hi=np.full((NTR,B_),-1);np.minimum.at(lo,W,s.ST[J]);np.maximum.at(hi,W,s.ST[J])
        ac=np.array(list(s.act)).reshape(-1,3);ac=ac[hi[ac[:,0],ac[:,2]]>lo[ac[:,1],ac[:,2]]-TAU[ac[:,0],ac[:,2]]-2]   # only pairs that can break their order
        for i,j,b in ac.tolist():
            a=J[W==i];c=J[W==j];ea=s.ST[a,b];ec=s.ST[c,b]-TAU[i,b]-2;ti=np.unique(np.concatenate([ea-1,ec]));  # row at t: enter(i)>=t+1, enter(j)-tau-2<=t
            v=np.array([x[a][ea>=t+1].sum()+x[c][ec<=t].sum() for t in ti])-1;q=int(v.argmax()) if len(v) else -1
            if q>=0 and v[q]>1e-4:
                t=int(ti[q])
                if (i,j,b,t) in s.okey: continue
                s.okey.add((i,j,b,t));cl=np.flatnonzero(((s.W==i)&(s.ST[:,b]>=t+1))|((s.W==j)&(s.ST[:,b]-TAU[i,b]-2<=t)));r=s.h.getNumRow();s.h.addRow(-INF,1.,len(cl),(cl+s.na).astype(np.int32),np.ones(len(cl)))
                s.oi=np.append(s.oi,i);s.oj=np.append(s.oj,j);s.ob=np.append(s.ob,b);s.ot=np.append(s.ot,t);s.ow=np.append(s.ow,r);s.oact=np.append(s.oact,True);s.og=np.append(s.og,0.);n+=1
        return n
    def packcuts(s):
        s.CF=np.array([c['cf'] for c in s.cuts]);s.CZ=np.array([c['z'] for c in s.cuts]);s.CR=np.array([c['row'] for c in s.cuts])
    def exo(s,sig,og):
        ac=len(sig) and sig.max()>1e-9;ao=len(og) and og.max()>1e-9
        if not ac and not ao: return None
        ex=np.zeros((NTR,20,TT),np.float32)
        if ac:
            for c,g in zip(s.cuts,sig):
                if g>1e-9: ex[np.arange(NTR),HZ[:,c['z']]]+=(g*c['cf']).astype(np.float32)
        if ao:
            for r in np.flatnonzero(og>1e-9):
                i,j,b,t,g=s.oi[r],s.oj[r],s.ob[r],s.ot[r],og[r];a=t+1-OFF[i,b];ex[i,HOPOF[i,b],max(a,0):]+=g;c=t+TAU[i,b]+2-OFF[j,b]
                if c>=0: ex[j,HOPOF[j,b],:c+1]+=g
        return ex
    def lagr(s,pr,sig,og,marg=False,al=None):
        w=np.ones(NTR);val=np.zeros(NTR);dep=np.zeros((NTR,20),np.int32);al=s.al if al is None else al;c=np.ascontiguousarray(pr,dtype=np.float64);ex=s.exo(sig,og);e_=None if ex is None else P_(ex)
        if marg: mm=np.full((NTR,20,TT),1e15);RL.marg2(P_(c),P_(w),P_(s.dm),P_(al),e_,P_(val),P_(mm));dep=mm
        else: RL.price2(P_(c),P_(w),P_(s.dm),P_(al),e_,P_(val),P_(dep))
        return val.sum()-(pr*CAPB[:,None]).sum()-sum(g*c_['rhs'] for g,c_ in zip(sig,s.cuts))-og.sum(),val,dep
    def cg(s,tl=60,alpha=.5,stop=1e18,eps=5e-3):
        t0=time.time();s.lb=-1e9;s.sig=np.concatenate([s.sig,np.zeros(len(s.cuts)-len(s.sig))]);lastc=False
        while True:
            s.ncg+=1;s.h.setOptionValue('simplex_strategy',PS if lastc else 1);t9=time.time();s.h.run();s.tlp=getattr(s,'tlp',0)+time.time()-t9;sol=s.h.getSolution();z=s.h.getInfo().objective_function_value;y=np.array(sol.row_dual);x=np.array(sol.col_value);s.art=x[:s.na].sum();x=x[s.na:];s.x=x;s.z=z
            pi=y[:NTR];pr=np.zeros((B_,TT))
            if s.cr: pr[s.crb,s.crt]=np.maximum(-y[s.crr],0)
            sg=np.maximum(-y[s.CR],0) if s.cuts else np.zeros(0);og=np.where(s.oact,np.maximum(-y[s.ow],0),0.) if len(s.oi) else np.zeros(0)
            nc=len(s.oi);ns=s.sep(x);ns+=s.sepo(x) if s.act else 0;og=np.append(og,np.zeros(len(s.oi)-nc));n=0
            for a_ in ((alpha,0.) if s.lb>-1e8 and not ns else (0.,)):
                p2=a_*s.pr+(1-a_)*pr;s2=a_*s.sig+(1-a_)*sg;o2=a_*s.og+(1-a_)*og;L,val,dep=s.lagr(p2,s2,o2)
                if (val>1e14).any(): s.lb=1e9;return 'infeasible'
                if L>s.lb: s.lb=L;s.pr=p2;s.sig=s2;s.og=o2
                add=[];ac=np.flatnonzero(sg>1e-9);ao=np.flatnonzero(og>1e-9);cp=np.concatenate([np.zeros((B_,1)),np.cumsum(pr,1)],1)
                for i in range(NTR):
                    d=dep[i];st=d[HOPOF[i]]+OFF[i];en=st+TAU[i]+2;rc=delay(i,d)-pi[i]+(cp[np.arange(B_),np.minimum(en,TT)]-cp[np.arange(B_),st]).sum()
                    if len(ac): rc+=(sg[ac]*s.CF[ac,i,d[HZ[i][s.CZ[ac]]]]).sum()
                    if len(ao): rc+=og[ao][((s.oi[ao]==i)&(st[s.ob[ao]]>=s.ot[ao]+1))|((s.oj[ao]==i)&(st[s.ob[ao]]<=s.ot[ao]+TAU[s.oi[ao],s.ob[ao]]+2))].sum()
                    if rc<-1e-6: add.append((i,d))
                n=s.add(add)
                if n: break
            lastc=n>0 and not ns
            if s.lb>=stop: return 'stop'
            if not ns and not n: return 'optimal'
            if s.art<1e-7 and z-s.lb<eps and not ns: return 'close'
            if time.time()-t0>tl: return 'time'
    def full(s): x=s.x;return np.concatenate([x,np.zeros(len(s.W)-len(x))])
def slim(m,keep,cuts=None):   # new LP with the most useful columns and rows
    x=m.full();rc=np.array(m.h.getSolution().col_dual)[m.na:];rc=np.concatenate([rc,np.zeros(len(m.W)-len(rc))]);rc=np.where(m.ok,rc,rc+5);q=np.argsort(rc-1e3*(x>1e-7))[:keep]
    n=LPO([],m.al,m.dm);y=m.pr
    for b,t in m.cr:
        if m.pr[b,t]>1e-7: r=n.h.getNumRow();n.h.addRow(-INF,float(CAPB[b]),0,np.array([],np.int32),np.array([],float));n.cr[b,t]=r
    if n.cr: k=list(n.cr);n.crb=np.array([a[0] for a in k]);n.crt=np.array([a[1] for a in k]);n.crr=np.array([n.cr[a] for a in k])
    inv={v:k for k,v in m.seen.items()};n.add([(inv[j][0],np.array(list(inv[j][1:])+[0]*(20-len(inv[j])+1),np.int32)) for j in q]);n.pr=m.pr.copy()
    addc(n,cuts or ());return n
def addc(m,cuts):
    k=0
    for z,o in cuts: k+=m.addcut(int(z),np.frombuffer(o,np.int32).copy())
    if k: m.packcuts()
    return k
IDX=np.arange(TT)
def windows(al):   # earliest and latest departure per train and hop, made consistent along the run
    E=np.zeros((NTR,NZ),int);L=np.zeros((NTR,NZ),int)
    for i in range(NTR):
        lo=REL[i]
        for h in range(NZ):
            q=np.flatnonzero(al[i,h,lo:]);
            if not len(q): return None
            E[i,h]=lo+q[0];lo=E[i,h]+LEN[i][h]
        hi=TT-1
        for h in range(NZ-1,-1,-1):
            q=np.flatnonzero(al[i,h,:hi+1])
            if not len(q): return None
            L[i,h]=q[-1];hi=L[i,h]-(LEN[i][h-1] if h else 0)
            if L[i,h]<E[i,h]: return None
    return E,L
def tighten(al,orders):
    """orders that the windows force on single-track blocks, and windows that the orders force. None: no plan"""
    al=al.copy();orders=set(orders)
    for _ in range(6):
        w=windows(al)
        if w is None: return None
        E,L=w;ch=False;I=np.arange(NTR)
        for i in range(NTR):
            for h in range(NZ): al[i,h,:E[i,h]]=0;al[i,h,L[i,h]+1:]=0
        for b in C1:
            e=E[I,HOPOF[:,b]]+OFF[:,b];l=L[I,HOPOF[:,b]]+OFF[:,b];o=TAU[:,b]+2
            for i in range(NTR):
                for j in range(i+1,NTR):
                    ij=e[i]+o[i]<=l[j];ji=e[j]+o[j]<=l[i]
                    if not ij and not ji: return None
                    if not ij and l[j]+o[j]>e[i] and (j,i,b) not in orders:
                        if (i,j,b) in orders: return None
                        orders.add((j,i,b));ch=True
                    if not ji and l[i]+o[i]>e[j] and (i,j,b) not in orders:
                        if (j,i,b) in orders: return None
                        orders.add((i,j,b));ch=True
            for (i,j,c) in orders:
                if c!=b: continue
                t=e[i]+o[i]
                if t>e[j]: al[j,HOPOF[j,b],:t-OFF[j,b]]=0;ch=True
                t=l[j]-o[i]
                if t<l[i]: al[i,HOPOF[i,b],max(t-OFF[i,b]+1,0):]=0;ch=True
        if not ch: break
    return al,frozenset(o for o in orders)
def cands(m,x,orders,no,nt):
    J=np.flatnonzero(x>1e-6);W=m.W[J];xx=x[J];C=[];done={(min(i,j),max(i,j),b) for i,j,b in orders}
    by=[J[W==i] for i in range(NTR)];fr=[i for i in range(NTR) if len(by[i])>1]
    for b in C1:
        e=[m.ST[by[i],b] for i in range(NTR)]
        for i in range(NTR):
            for j in range(i+1,NTR):
                if (i not in fr and j not in fr) or (i,j,b) in done or e[i].max()+TAU[i,b]+2<=e[j].min() or e[j].max()+TAU[j,b]+2<=e[i].min(): continue
                def viol(p,q):
                    eq=e[q]-TAU[p,b]-2;ti=np.concatenate([e[p]-1,eq]);return max(x[by[p]][e[p]>=t+1].sum()+x[by[q]][eq<=t].sum() for t in ti)-1
                u,v=viol(i,j),viol(j,i)
                if min(u,v)>.02: C.append((min(u,v)+.2*max(u,v),('o',i,j,b)))
    C.sort(reverse=True);A=[c for _,c in C[:no]];C=[]
    for i in fr:
        best=None
        for h in range(NZ):
            z=h if DIR[i] else NZ-1-h;d=m.DPz[by[i],z];q=np.argsort(d);d=d[q];c=np.cumsum(x[by[i]][q])
            for k in range(len(d)-1):
                if d[k+1]>d[k]:
                    v=min(c[k],1-c[k])*min(d[k+1]-d[k],25)**.5
                    if best is None or v>best[0]+1e-9: best=(v,('t',i,h,int(d[k]+d[k+1])//2))
        if best: C.append(best)
    C.sort(reverse=True);return A+[c for _,c in C[:nt]]
def kids(al,orders,c):
    if c[0]=='o': _,i,j,b=c;return [(al,orders|{(i,j,b)}),(al,orders|{(j,i,b)})]
    _,i,h,s=c;A=al.copy();A[i,h,s+1:]=0;B=al.copy();B[i,h,:s+1]=0;return [(A,orders),(B,orders)]
K2=int(os.environ.get('K2',2))
def quick(m,al,orders):
    m.node(al,orders)
    for k in range(2):
        m.h.run();x=np.array(m.h.getSolution().col_value)[m.na:]
        if k==1 or not (m.sep(x)+(m.sepo(x) if m.act else 0)): break
    return m.h.getInfo().objective_function_value
def process(m,al,orders,T,no=5,nt=5,tl=6,tb=float(os.environ.get('TB',1.0)),cr=int(os.environ.get('CR',6))):
    """1 node: bound, price fixing, branching. returns lb, children [(lb, al, orders)], plan or None"""
    st=tighten(al,orders)
    if st is None: return 1e9,[],None,m
    al,orders=st;lb=-1e9;lost=0
    for rep in range(5):
        m.node(al,orders);r=m.cg(tl,stop=T+1e-6);lb=max(lb,m.lb)
        if lb>T+1e-6: return lb,[],None,m
        x=m.full()
        if m.art<1e-7 and x[x>1e-7].min()>1-1e-6 and r in('optimal','close') :
            P=np.zeros((NTR,20),np.int32);inv={v:k for k,v in m.seen.items()}
            for j in np.flatnonzero(x>.5): k=inv[j];P[k[0],:len(k)-1]=k[1:]
            return m.z,[],P,m
        if rep==0 or lost>.05:
            for k in range(cr if rep==0 else 2):
                l0=m.lb
                if not m.sepcuts(m.full(),.04,12,4,MX): break
                m.packcuts();m.cg(tl,stop=T+1e-6);lb=max(lb,m.lb)
                if lb>T+1e-6: return lb,[],None,m
                if m.lb-l0<.6: break
            x=m.full()
        if rep==0 and SLIM and (len(m.W)>SLIM*1.4 or len(m.cuts)>80):
            m.pc=[(c['z'],c['o'].astype(np.int32).tobytes()) for c,g in zip(m.cuts,m.sig) if g>1e-6];m=slim(m,SLIM,m.pc);m.pc=[];m.node(al,orders);m.cg(tl,stop=T+1e-6);lb=max(lb,m.lb);x=m.full()
            if lb>T+1e-6: return lb,[],None,m
        L,val,mm=m.lagr(m.pr,m.sig,m.og,True);a2=al&(L-val[:,None,None]+mm<=T+1e-6);n0,n1=int(al.sum()),int(a2.sum());st=tighten(a2.astype(np.uint8),orders)
        if st is None: return 1e9,[],None,m
        a2,o2=st;cut=m.allowed(m.DPz,m.W,a2);lost=x[~cut].sum();newo=len(o2)-len(orders);al,orders=a2,o2
        if lost<1e-6 and not newo: break
    m.setmask(al);m.pc=[(c['z'],c['o'].astype(np.int32).tobytes()) for c,g in zip(m.cuts,m.sig) if g>1e-6]
    C=cands(m,x,orders,no,nt);best=None
    if not C: return lb,[(lb,al,orders)],None,m
    if K2 and len(C)>K2:   # first a quick look at every question with the train runs at hand, then the full bound for the best few
        R=[]
        for c in C:
            g=[]
            for A,O in kids(al,orders,c):
                st=tighten(A,O);g.append(T+1-lb if st is None else min(max(quick(m,*st)-lb,0),T+1-lb))
            R.append((max(g[0],.01)*max(g[1],.01),c))
        R.sort(key=lambda t:-t[0]);C=[c for _,c in R[:K2]]
    for c in C:
        K=[]
        for A,O in kids(al,orders,c):
            st=tighten(A,O)
            if st is None: K.append((1e9,None,None));continue
            m.node(*st);m.cg(tb,stop=T+1e-6);K.append((max(lb,m.lb),st[0],st[1]))
        g=[min(k[0],T+1)-lb for k in K];sc=max(g[0],.01)*max(g[1],.01)
        if best is None or sc>best[0]: best=(sc,c,K)
        if min(g)>=T+1-lb-1e-9: break
    return lb,[k for k in best[2] if k[0]<=T+1e-6],None,m
def pk(al): return zlib.compress(np.packbits(al).tobytes(),1)
def unpk(z): return np.unpackbits(np.frombuffer(zlib.decompress(z),np.uint8))[:NTR*20*TT].reshape(NTR,20,TT).copy()
def worker(q,r,T,root):
    m=LPO([PL]);no,nt=int(os.environ.get('NO',4)),int(os.environ.get('NT',4))
    if root:
        d=pickle.load(open(root,'rb'));m.add(d['cols'])
        for z,o in d['cuts']: m.addcut(z,o)
        m.packcuts()
    while True:
        j=q.get()
        if j is None: return
        k,al,o,cu,T=j;t=time.time();m.pc=list(cu)
        try:
            addc(m,cu);lb,K,P,m=process(m,unpk(al),frozenset(o),T,no,nt);r.put((k,lb,[(l,pk(a),tuple(c),tuple(m.pc)) for l,a,c in K],P,time.time()-t,(len(m.W),len(m.cuts))))
            if len(m.W)>int(os.environ.get('CMAX',2600)) or len(m.cuts)>int(os.environ.get('QMAX',350)): m=slim(m,1000,m.pc)
        except Exception as e:
            import traceback;traceback.print_exc();r.put((k,'err',None,None,0,0));m=LPO([PL])
def run(T,secs,nw,out,root=None,start=None):
    q=mp.Queue();r=mp.Queue();W=[mp.Process(target=worker,args=(q,r,T,root),daemon=True) for _ in range(nw)];[w.start() for w in W]
    heap=[tuple(h)+((),)*(6-len(h)) for h in (start or [(0.,0,pk(fullmask()),(),0)])];heapq.heapify(heap);n=max(h[1] for h in heap)+1;busy={};DV=int(os.environ.get('DIVE',1));dv=None;nx=None   # DIVE=1: 1 process always follows the most promising child, to find plans early
    done=0;t0=time.time();last=0;UB=T+1;bp=None
    while heap or busy:
        while heap and heap[0][0]>T+1e-6: heap=[]
        while heap and len(busy)<nw and time.time()-t0<secs:
            f=None
            if DV and dv is None:
                if nx is not None:
                    j=[i for i,h in enumerate(heap) if h[1]==nx]
                    if j: f=heap[j[0]];heap[j[0]]=heap[-1];heap.pop();heapq.heapify(heap)
                if f is None: f=heapq.heappop(heap)
                dv=f[1];nx=None
            else: f=heapq.heappop(heap)
            busy[f[1]]=f;q.put((f[1],f[2],f[3],f[5],T))
        if not busy: break
        k,lb,K,P,dt,nc=r.get();f=busy.pop(k);done+=1
        if lb=='err':
            if dv==k: dv=None
            heapq.heappush(heap,f);continue
        if P is not None and lb<UB-1e-6: UB=round(lb);T=UB-1;bp=P;print('PLAN',UB,flush=True);np.save(out+'.plan.npy',P)
        best=None
        for l,a,c,u in K:
            heapq.heappush(heap,(max(l,f[0]),n,a,c,f[4]+1,u))
            if best is None or l<best[0]: best=(l,n)
            n+=1
        if dv==k: dv=None;nx=best[1] if best else None
        if time.time()-last>15:
            last=time.time();lo=min([h[0] for h in heap]+[b[0] for b in busy.values()] or [T+1]);print(f'{time.time()-t0:.0f}s done {done} open {len(heap)+len(busy)} lower bound {lo:.2f} last {lb:.1f} depth {f[4]} {dt:.1f}s columns {nc}',flush=True)
            pickle.dump(heap+list(busy.values()),open(out+'.open','wb'))
    [q.put(None) for _ in W];lo=min([h[0] for h in heap] or [T+1]);print('END',done,'open',len(heap),'lower bound',lo,'UB',UB,round(time.time()-t0),flush=True);pickle.dump(heap,open(out+'.open','wb'));return heap

if __name__=='__main__': run(int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),sys.argv[4],start=pickle.load(open(sys.argv[5],'rb')) if len(sys.argv)>5 else None)
