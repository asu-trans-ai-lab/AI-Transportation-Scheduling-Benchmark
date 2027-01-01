// A traffic light solved by a walk through its phase-time network, with the queues carried along and a floor under every plan.
//
//     g++ -O3 -march=native -fopenmp -o phase_time_walk solvers/phase_time_walk.cpp
//     phase_time_walk FILE QMAX KEEP TEAM TEAM ...          started by solvers/phase_time_walk_fast.py, which writes FILE and picks the teams
//
// Node: phase p is green at step t and has served its shortest green. Arc: one more step of green, or a change with clearance and shortest green.
// A plan is dropped if another plan at the same node has no more waiting so far and no longer queue in any lane group.
// It is also dropped if its waiting so far plus a floor is no better than the best plan known. The floor: split the lane groups into small teams.
// For each team alone the best light plan from this node on, with its queues, is found backwards and exactly. No plan can serve a team better than
// that, so the sum over the teams is a lower bound for the rest of the way.
// TEAM: numbers of lane groups, from 0, with commas. QMAX: queues above this count as QMAX in the floor (still a lower bound).
// KEEP 0: every plan is covered, the result is the best one. KEEP n: only the best n plans of a node stay, no proof.
// Environment: UB = waiting of a known plan + 1, in steps; ROOT = 1: only the lower bound at the start.
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;typedef array<short,14> Q;struct Lab{int c;Q q;int from;short p,t;};const int BIG=500000000;
int P,T,M;int cl[16][16],mg[16][16],cap_[14];bool on_[14][16];vector<vector<int>> a;
struct Team{vector<int> m;vector<int> w,mx;int S;vector<int> V;inline int id(const short*q)const{int z=0;for(size_t i=0;i<m.size();i++)z+=min((int)q[m[i]],mx[i])*w[i];return z;}};
int main(int n,char**v){ifstream in(v[1]);int QM=atoi(v[2]);size_t KEEP=atoll(v[3]);int UB=getenv("UB")?atoi(getenv("UB")):BIG;in>>P>>T>>M;for(int i=0;i<P;i++)for(int j=0;j<P;j++)in>>cl[i][j];for(int i=0;i<P;i++)for(int j=0;j<P;j++)in>>mg[i][j];a.assign(M,vector<int>(T));for(int m=0;m<M;m++){in>>cap_[m];for(int p=0;p<P;p++){int x;in>>x;on_[m][p]=x;}for(int&x:a[m])in>>x;}
 vector<Team> G;double t0=omp_get_wtime();
 // one group over one move: queue after, waiting on the way (move r==p: stay one step)
 int QT=QM+1;vector<vector<int>> nq(M),nc(M);auto ix=[&](int t,int p,int r,int q){return ((t*P+p)*P+r)*QT+q;};
 #pragma omp parallel for
 for(int m=0;m<M;m++){nq[m].resize((size_t)T*P*P*QT);nc[m]=nq[m];for(int t=0;t<T;t++)for(int p=0;p<P;p++)for(int r=0;r<P;r++)for(int q0=0;q0<QT;q0++){int q=q0,c=0;auto st=[&](int u,bool g){if(u>=T)return;q+=a[m][u];if(g)q-=min(q,cap_[m]);c+=q;};if(p==r)st(t,on_[m][p]);else{for(int u=t;u<t+cl[p][r];u++)st(u,on_[m][p]&&on_[m][r]);for(int u=t+cl[p][r];u<t+cl[p][r]+mg[p][r];u++)st(u,on_[m][r]);}nq[m][ix(t,p,r,q0)]=q;nc[m][ix(t,p,r,q0)]=c;}}
 double root=0;for(int i=4;i<n;i++){Team g;stringstream s(v[i]);string x;while(getline(s,x,','))g.m.push_back(stoi(x));g.S=1;for(size_t j=0;j<g.m.size();j++){int tot=0;for(int y:a[g.m[j]])tot+=y;g.mx.push_back(min(QM,tot));g.w.push_back(g.S);g.S*=g.mx.back()+1;}g.V.assign((size_t)T*P*g.S,BIG);int K=g.m.size();
  for(int t=T-1;t>=0;t--){
   #pragma omp parallel for collapse(2) schedule(static)
   for(int p=0;p<P;p++)for(int s0=0;s0<g.S;s0++){int q[4];for(int j=0,z=s0;j<K;j++){q[j]=z%(g.mx[j]+1);z/=g.mx[j]+1;}int b=BIG;for(int r=0;r<P;r++){int e=r==p?t+1:t+cl[p][r]+mg[p][r],c=0,z=0;bool left=false;for(int j=0;j<K;j++){int k=ix(t,p,r,q[j]);c+=nc[g.m[j]][k];int y=nq[g.m[j]][k];left|=y>0;z+=min(y,g.mx[j])*g.w[j];}if(e>=T){if(left)continue;}else c+=g.V[((size_t)e*P+r)*g.S+z];b=min(b,c);}g.V[((size_t)t*P+p)*g.S+s0]=min(b,BIG);}}
  G.push_back(move(g));auto&h=G.back();int b=BIG;for(int p=0;p<P;p++){int c=0;short q[14]={0};for(int m:h.m){int x=0;for(int u=0;u<mg[p][p];u++){x+=a[m][u];if(on_[m][p])x-=min(x,cap_[m]);c+=x;}q[m]=x;}b=min(b,c+h.V[((size_t)mg[p][p]*P+p)*h.S+h.id(q)]);}root+=b;fprintf(stderr,"team %s floor %d  (%.0f s)\n",v[i],b*2,omp_get_wtime()-t0);}
 fprintf(stderr,"lower bound at the start %.0f car seconds, %.1f s\n",root*2,omp_get_wtime()-t0);if(getenv("ROOT"))return 0;
 vector<vector<vector<int>>> at(T+1,vector<vector<int>>(P));vector<Lab> L;L.reserve(1<<20);long made=0,kept=0;int best=UB,bl=-1,cutmin=BIG;
 auto run=[&](Lab&x,int t0,int t1,int p,int r){for(int t=t0;t<min(t1,T);t++)for(int m=0;m<M;m++){int q=x.q[m]+a[m][t];if(on_[m][p]&&(r<0||on_[m][r]))q-=min(q,cap_[m]);x.q[m]=q;x.c+=q;}};
 auto fl=[&](const Lab&x,int t,int p){long z=0;for(auto&g:G)z+=g.V[((size_t)t*P+p)*g.S+g.id(&x.q[0])];return (int)min(z,(long)BIG);};
 auto put=[&](Lab x,int t,int p){made++;x.p=p;x.t=min(t,T);if(t>=T){for(int m=0;m<M;m++)if(x.q[m])return;if(x.c<best){best=x.c;L.push_back(x);bl=L.size()-1;}return;}if(x.c+fl(x,t,p)>=best)return;at[t][p].push_back(L.size());L.push_back(x);};
 for(int p=0;p<P;p++){Lab x;x.c=0;x.q.fill(0);x.from=-1;run(x,0,mg[p][p],p,-1);put(x,mg[p][p],p);}
 for(int t=0;t<T;t++)for(int p=0;p<P;p++){auto&w=at[t][p];if(w.empty())continue;sort(w.begin(),w.end(),[&](int i,int j){return L[i].c<L[j].c||(L[i].c==L[j].c&&L[i].q<L[j].q);});vector<int> k;for(int i:w){if(L[i].c+fl(L[i],t,p)>=best)continue;bool d=false;for(int j:k){bool le=true;for(int m=0;m<M&&le;m++)le=L[j].q[m]<=L[i].q[m];if(le){d=true;break;}}if(!d)k.push_back(i);}
   if(KEEP&&k.size()>KEEP){nth_element(k.begin(),k.begin()+KEEP,k.end(),[&](int i,int j){return L[i].c+fl(L[i],t,p)<L[j].c+fl(L[j],t,p);});k.resize(KEEP);}kept+=k.size();
   for(int i:k){Lab x=L[i];x.from=i;run(x,t,t+1,p,-1);put(x,t+1,p);for(int r=0;r<P;r++)if(r!=p){Lab y=L[i];y.from=i;int c=cl[p][r],g=mg[p][r];run(y,t,t+c,p,r);run(y,t+c,t+c+g,r,-1);put(y,t+c+g,r);}}w.clear();w.shrink_to_fit();if(L.size()>200000000){fprintf(stderr,"memory\n");return 1;}}
 fprintf(stderr,"labels made %ld kept %ld, %.1f s\n",made,kept,omp_get_wtime()-t0);printf("%d\n",best);if(bl<0)return 0;vector<array<int,2>> w;for(int i=bl;i>=0;i=L[i].from)w.push_back({L[i].p,L[i].t});reverse(w.begin(),w.end());vector<array<int,3>> pl;int s=0;for(size_t i=0;i<w.size();i++)if(i&&w[i][0]!=w[i-1][0]){pl.push_back({w[i-1][0],s,w[i-1][1]});s=w[i-1][1]+cl[w[i-1][0]][w[i][0]];}pl.push_back({w.back()[0],s,T});for(auto&x:pl)printf("%d %d %d\n",x[0],x[1],x[2]);}
