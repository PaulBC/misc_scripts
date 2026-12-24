// Smallest automaton for seeds that are not contradicted within K rows below (K = 6 unless built with -DK=...).
//   ./no_contradiction OUT
// OUT: number of states, 16 starting states (for the first two columns, first + 4 x second), then 4 transitions per state, -1 = contradicted.
// One column of a seed is a digit: (A live) + 2 x (B live).  Rows B and 1 to K-1 must obey the still-life rule; row K may be anything.
// Subset construction.  A filling is dropped when another one in the set can do everything it can.  Sets are recognised by 128-bit fingerprints,
// so two different sets could in principle be confused, with negligible probability.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <array>
#include <string>
#include <chrono>
#include <algorithm>
#include <numeric>
using namespace std;typedef uint64_t u64;
#ifndef K
#define K 6
#endif
const int THR=2,C=1<<K,NW=(C*C+63)/64;typedef array<u64,C> Set;
static double now(){return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();}
static u64 m[64][C][C];static bool alive[16][C][C];static vector<u64> sim[16];  // sim[t][u*C+w]: nodes simulated by u (u itself excluded; ties broken by index)
struct OldTab{vector<array<u64,2>>t;size_t n=0;OldTab():t(1<<4){}bool ins(array<u64,2>h){if(!h[0]&&!h[1])h[0]=1;if(n*10>t.size()*7){vector<array<u64,2>>o;o.swap(t);t.assign(o.size()*2,{0,0});n=0;for(auto&x:o)if(x[0]||x[1])ins(x);}
  size_t i=h[0]&(t.size()-1);while(t[i][0]||t[i][1]){if(t[i]==h)return false;i=(i+1)&(t.size()-1);}t[i]=h;n++;return true;}};
static u64 mix(u64 h,u64 x){h^=x+0x9E3779B97F4A7C15ULL+(h<<6)+(h>>2);h*=0xff51afd7ed558ccdULL;return h^h>>32;}
int main(int ac,char**av){if(ac<2){puts("usage: no_contradiction OUT");return 1;}double T0=now();
 for(int t=0;t<64;t++)for(int a=0;a<C;a++)for(int b=0;b<C;b++){u64 r=0;for(int c=0;c<C;c++){int col[3]={(t&3)|a<<2,(t>>2&3)|b<<2,(t>>4&3)|c<<2};bool ok=true;
   for(int i=1;i<=K&&ok;i++){int s=0;for(int j=0;j<3;j++)s+=__builtin_popcount(col[j]>>(i-1)&7);int v=col[1]>>i&1;s-=v;ok=v?(s==2||s==3):s!=3;}if(ok)r|=1ull<<c;}m[t][a][b]=r;}
 memset(alive,1,sizeof alive);for(bool ch=true;ch;){ch=false;static bool in[16][C][C];memset(in,0,sizeof in);
   for(int t=0;t<64;t++)for(int a=0;a<C;a++)for(int b=0;b<C;b++){u64 r=alive[t&15][a][b]?m[t][a][b]:0,k=0;for(u64 x=r;x;x&=x-1){int c=__builtin_ctzll(x);if(alive[t>>2][b][c]){k|=1ull<<c;in[t>>2][b][c]=1;}}m[t][a][b]=k;}
   for(int t=0;t<16;t++)for(int a=0;a<C;a++)for(int b=0;b<C;b++)if(alive[t][a][b]){bool o=false;for(int l=0;l<4;l++)o|=m[t|l<<4][a][b]!=0;if(!o||!in[t][a][b]){alive[t][a][b]=0;ch=true;}}}
 int nn=0;for(auto&a:alive)for(auto&b:a)for(bool x:b)nn+=x;
 // greatest simulation: R[t] row u = bitset of v (v<=u) : for every letter and successor v' of v there is a successor u' of u with v'<=u'
 vector<u64>R[16];for(int t=0;t<16;t++){R[t].assign((size_t)C*C*C,0);for(int u=0;u<C*C;u++)if(alive[t][u/C][u%C])for(int a=0;a<C;a++)for(int b=0;b<C;b++)if(alive[t][a][b])R[t][(size_t)u*C+a]|=1ull<<b;}
 int it=0;for(bool ch=true;ch;it++){ch=false;
   // for u=(a,b), letter l: cover = union over successors (b,c) of R[t'][(b,c)] ; v=(a2,b2) ok if all its successors (b2,c2) lie in cover
   #pragma omp parallel for schedule(dynamic) reduction(|:ch)
   for(int t=0;t<16;t++)for(int u=0;u<C*C;u++){if(!alive[t][u/C][u%C])continue;u64*row=&R[t][(size_t)u*C];
     for(int l=0;l<4;l++){int tr=t|l<<4,t2=tr>>2;Set cov;cov.fill(0);for(u64 x=m[tr][u/C][u%C];x;x&=x-1){const u64*q=&R[t2][(size_t)((u%C)*C+__builtin_ctzll(x))*C];for(int i=0;i<C;i++)cov[i]|=q[i];}
       for(int a=0;a<C;a++)for(u64 x=row[a];x;x&=x-1){int b=__builtin_ctzll(x);if(m[tr][a][b]&~cov[b]){row[a]&=~(1ull<<b);ch=true;}}}}}
 long pairs=0;for(int t=0;t<16;t++){sim[t]=R[t];for(int u=0;u<C*C;u++)if(alive[t][u/C][u%C])for(int a=0;a<C;a++)for(u64 x=R[t][(size_t)u*C+a];x;x&=x-1){int b=__builtin_ctzll(x),v=a*C+b;bool back=R[t][(size_t)v*C+u/C]>>(u%C)&1;if(v==u||(back&&v<u))sim[t][(size_t)u*C+a]&=~(1ull<<b);else pairs++;}R[t].clear();R[t].shrink_to_fit();}
 printf("K=%d: %d nodes, %ld dominated pairs (%d passes, %.0fs)\n",K,nn,pairs,it,now()-T0);fflush(stdout);

 struct E{u64 a,b;int id;};struct HT{vector<E>t;size_t n=0;HT():t(1<<22,E{0,0,-1}){}int get(u64 a,u64 b,int nid){if(n*10>t.size()*7){vector<E>o;o.swap(t);t.assign(o.size()*2,E{0,0,-1});for(auto&e:o)if(e.id>=0){size_t i=e.a&(t.size()-1);while(t[i].id>=0)i=(i+1)&(t.size()-1);t[i]=e;}}
   size_t i=a&(t.size()-1);while(t[i].id>=0){if(t[i].a==a&&t[i].b==b)return t[i].id;i=(i+1)&(t.size()-1);}t[i]=E{a,b,nid};n++;return nid;}}tab;
 auto norm=[&](int tt,Set&s){for(int a=0;a<C;a++)for(u64 x=s[a];x;x&=x-1){int b=__builtin_ctzll(x);if(!(s[a]>>b&1))continue;const u64*q=&sim[tt][(size_t)(a*C+b)*C];for(int i=0;i<C;i++)s[i]&=~q[i];x&=s[a]|(1ull<<b);}};
 auto fp=[&](int tt,const Set&s){u64 h1=mix(tt,1),h2=mix(tt,77);for(u64 x:s){h1=mix(h1,x);h2=mix(h2,x*0xD6E8FEB86659FD93ULL+3);}return array<u64,2>{h1,h2};};
 struct St{uint8_t tt;uint32_t len;size_t off;};vector<St>cur,nxt;vector<uint16_t>cs,ns;vector<array<int,4>>tr;int st[16];int ids=0;size_t base=0;
 for(int t=0;t<16;t++){Set s;bool any=false;for(int a=0;a<C;a++){s[a]=0;for(int b=0;b<C;b++)if(alive[t][a][b])s[a]|=1ull<<b;any|=s[a]!=0;}st[t]=-1;if(!any)continue;norm(t,s);auto h=fp(t,s);int id=tab.get(h[0],h[1],ids);st[t]=id;if(id==ids){ids++;size_t o=cs.size();for(int a=0;a<C;a++)for(u64 x=s[a];x;x&=x-1)cs.push_back(a*C+__builtin_ctzll(x));cur.push_back({(uint8_t)t,(uint32_t)(cs.size()-o),o});}}
 int w=2;bool done=false;
 for(;!cur.empty();w++){if(w%10==0)printf("width %d: %zu new, %d states, %.0fs\n",w,cur.size(),ids,now()-T0);fflush(stdout);
  nxt.clear();ns.clear();tr.resize(base+cur.size());const size_t CH=100000;
  for(size_t c0=0;c0<cur.size();c0+=CH){size_t c1=min(cur.size(),c0+CH);struct O{array<u64,2>h;size_t off;uint32_t len;uint8_t tt;bool live;};vector<O>out((c1-c0)*4);vector<uint16_t>os[THR];
   #pragma omp parallel for schedule(static) num_threads(THR)
   for(int th=0;th<THR;th++)for(size_t i=c0+(c1-c0)*th/THR;i<c0+(c1-c0)*(th+1)/THR;i++){auto&x=cur[i];for(int l=0;l<4;l++){O&o=out[(i-c0)*4+l];int t=x.tt|l<<4;Set s;s.fill(0);for(uint32_t j=0;j<x.len;j++){int u=cs[x.off+j];s[u%C]|=m[t][u/C][u%C];}bool any=false;for(u64 y:s)any|=y!=0;o.live=any;if(!any)continue;norm(t>>2,s);o.tt=t>>2;o.h=fp(t>>2,s);o.off=os[th].size();for(int a=0;a<C;a++)for(u64 y=s[a];y;y&=y-1)os[th].push_back(a*C+__builtin_ctzll(y));o.len=os[th].size()-o.off;}}
   for(int th=0;th<THR;th++)for(size_t i=c0+(c1-c0)*th/THR;i<c0+(c1-c0)*(th+1)/THR;i++)for(int l=0;l<4;l++){O&o=out[(i-c0)*4+l];int id=-1;if(o.live){id=tab.get(o.h[0],o.h[1],ids);if(id==ids){ids++;size_t f=ns.size();ns.insert(ns.end(),os[th].begin()+o.off,os[th].begin()+o.off+o.len);nxt.push_back({o.tt,o.len,f});}}tr[base+i][l]=id;}}
  base+=cur.size();cur.swap(nxt);cs.swap(ns);}
 done=cur.empty();printf("%d states before merging\n",ids);fflush(stdout);if(!done)return 1;
 // merge equivalent states
 int n=ids;auto&d=tr;d.resize(n);
 vector<int>c(n,0),o(n),c2(n);iota(o.begin(),o.end(),0);int nc=1;for(int it=0;;it++){auto key=[&](int i){array<int,5>k;k[0]=c[i];for(int l=0;l<4;l++)k[l+1]=d[i][l]<0?-1:c[d[i][l]];return k;};vector<pair<u64,u64>>h(n);
   #pragma omp parallel for
   for(int i=0;i<n;i++){auto k=key(i);u64 a=1469598103934665603ull,b=1099511628211ull;for(int x:k){a=(a^(u64)(x+7))*0x9E3779B97F4A7C15ull;a^=a>>29;b=(b+(u64)(x+3))*0xBF58476D1CE4E5B9ull;b^=b>>31;}h[i]={a,b};}
   sort(o.begin(),o.end(),[&](int a,int b){return h[a]<h[b];});int m=0;for(int j=0;j<n;j++){if(j&&h[o[j]]!=h[o[j-1]])m++;c2[o[j]]=m;}m++;c=c2;if(m==nc)break;nc=m;}
 vector<array<int,4>>M(nc);for(int i=0;i<n;i++)for(int l=0;l<4;l++)M[c[i]][l]=d[i][l]<0?-1:c[d[i][l]];FILE*f=fopen(av[1],"w");fprintf(f,"%d\n",nc);for(int t=0;t<16;t++)fprintf(f,"%d ",st[t]<0?-1:c[st[t]]);fprintf(f,"\n");for(auto&e:M)fprintf(f,"%d %d %d %d\n",e[0],e[1],e[2],e[3]);fclose(f);printf("minimal: %d states\n",nc);}
