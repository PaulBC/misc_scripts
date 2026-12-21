// Frieze graph: strips of k+2 rows read column by column.
// rows: A=0, B=1 (the top pair), then k rows below (2..k+1).  Rule enforced on rows 1..k; row 0 and row k+1 unchecked.
// column = top letter t (bit0 = A, bit1 = B) and lower part c (bit i = row i+2).  node = two adjacent columns.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <array>
#include <string>
#include <chrono>
using namespace std;
#ifndef K
#define K 4
#endif
const int C=1<<K;
typedef array<uint32_t,C> Set;                 // Set[c0] bit c1
static double now(){return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();}
static uint32_t rawm[64][C][C];                // [t0+4t1+16t2][c0][c1] -> allowed c2
struct Graph{ bool alive[16][C][C]; uint32_t m[64][C][C]; // m = raw masked by alive targets
  int nodes()const{int n=0;for(auto&a:alive)for(auto&b:a)for(bool x:b)n+=x;return n;}
  void trim(){ bool ch=true; while(ch){ch=false;
    static bool in[16][C][C],out[16][C][C]; memset(in,0,sizeof in);memset(out,0,sizeof out);
    for(int t=0;t<64;t++)for(int a=0;a<C;a++)for(int b=0;b<C;b++)if(alive[t&15][a][b]){uint32_t r=rawm[t][a][b];
      for(;r;r&=r-1){int c=__builtin_ctz(r);if(alive[t>>2][b][c]){out[t&15][a][b]=1;in[t>>2][b][c]=1;}}}
    for(int t=0;t<16;t++)for(int a=0;a<C;a++)for(int b=0;b<C;b++)if(alive[t][a][b]&&!(in[t][a][b]&&out[t][a][b])){alive[t][a][b]=0;ch=true;}}
    for(int t=0;t<64;t++)for(int a=0;a<C;a++)for(int b=0;b<C;b++){uint32_t r=0; if(alive[t&15][a][b])for(int c=0;c<C;c++)if((rawm[t][a][b]>>c&1)&&alive[t>>2][b][c])r|=1u<<c; m[t][a][b]=r;}
  }
  Set start(int tt)const{Set s;for(int a=0;a<C;a++){s[a]=0;for(int b=0;b<C;b++)if(alive[tt][a][b])s[a]|=1u<<b;}return s;}
  bool step(int tt,const Set&s,int l,Set&r)const{int t=tt|l<<4;r.fill(0);uint32_t any=0;
    for(int a=0;a<C;a++)for(uint32_t x=s[a];x;x&=x-1){int b=__builtin_ctz(x);r[b]|=m[t][a][b];any|=m[t][a][b];}return any;}
};
static void initraw(){ for(int t=0;t<64;t++)for(int a=0;a<C;a++)for(int b=0;b<C;b++){uint32_t r=0;for(int c=0;c<C;c++){
    int col[3]={(t&3)|a<<2,(t>>2&3)|b<<2,(t>>4&3)|c<<2};bool ok=true;
    for(int i=1;i<=K&&ok;i++){int s=0;for(int j=0;j<3;j++)s+=__builtin_popcount(col[j]>>(i-1)&7);int v=col[1]>>i&1;s-=v;ok=v?(s==2||s==3):s!=3;}
    if(ok)r|=1u<<c;}rawm[t][a][b]=r;}}
static void full(Graph&g){memset(g.alive,1,sizeof g.alive);g.trim();}
struct Key{int tt;Set s;bool operator==(const Key&o)const{return tt==o.tt&&s==o.s;}};
struct H{size_t operator()(const Key&k)const{uint64_t h=k.tt+1;for(uint32_t x:k.s){h=(h^x)*0x9E3779B97F4A7C15ULL;h^=h>>29;}return h;}};
struct DFA{vector<array<int,4>>d;int st[16];};  // -1 = dead; st[t0+4t1] after two letters
static bool determinize(const Graph&g,DFA&D,size_t cap,vector<Key>*keep=0){unordered_map<Key,int,H>id;vector<Key>q;
  auto get=[&](const Key&k){auto p=id.emplace(k,(int)q.size());if(p.second)q.push_back(k);return p.first->second;};
  for(int t=0;t<16;t++){Key k{t,g.start(t)};bool any=false;for(auto x:k.s)any|=x!=0;D.st[t]=any?get(k):-1;}
  D.d.clear();for(size_t i=0;i<q.size();i++){if(q.size()>cap)return false;array<int,4>e;for(int l=0;l<4;l++){Key n;Key cur=q[i];n.tt=cur.tt>>2|l<<2;e[l]=g.step(cur.tt,cur.s,l,n.s)?get(n):-1;}D.d.push_back(e);}
  if(keep)*keep=q;return true;}
static DFA minimize(const DFA&D){int n=D.d.size();vector<int>c(n,0);int nc=1;   // all live states accept; Moore refinement
  for(;;){unordered_map<string,int>m;vector<int>c2(n);for(int i=0;i<n;i++){int k[5]={c[i]};for(int l=0;l<4;l++)k[l+1]=D.d[i][l]<0?-1:c[D.d[i][l]];
      c2[i]=m.emplace(string((char*)k,sizeof k),(int)m.size()).first->second;}
    int x=m.size();c=c2;if(x==nc)break;nc=x;}
  DFA M;M.d.resize(nc);for(int i=0;i<n;i++)for(int l=0;l<4;l++)M.d[c[i]][l]=D.d[i][l]<0?-1:c[D.d[i][l]];
  for(int t=0;t<16;t++)M.st[t]=D.st[t]<0?-1:c[D.st[t]];return M;}
