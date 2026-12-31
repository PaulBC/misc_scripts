// How many columns past its end does a seed need, if it repeats for ever to the left?  Exact.  See README.md.
//
//   g++ -std=c++17 -O3 -march=native -fopenmp repeat_left.cpp -o repeat_left
//   ./repeat_left 9                        every window of 1 to 9 digits that doesn't end in a blank column
//   ./repeat_left 113210221 3302           just these windows
//
// The seed is the window over and over, ending at column 0, with blank columns to the right.  For each limit r, columns r+1 and on are dead, and the columns are followed leftwards
// as sets of slices until a set comes up again at the same point of the window.  Then it can go on for ever.  If a set is empty, the limit r is too small.
//   at least:  rows B to K-1 are stable, with anything allowed below.  Fewer columns than this can't work at any depth.
//   enough:    dead below row K.  When the two agree, the answer is exact.
// Compile with -DK=8 to look 8 rows deep instead of 6.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <algorithm>
#include <chrono>
#include <ctime>
#include <fstream>
#include <map>
#include <omp.h>
using namespace std;typedef uint64_t u64;typedef uint32_t u32;
#include <unordered_set>
#include <set>
#ifndef K
#define K 6
#endif
#ifndef k0
#define k0 4
#endif
const int C=1<<K,W=(C+63)/64;typedef vector<u64> S;  // S[y*W..] = mask of x
static vector<u64> TO,TF;                            // [t][y][z] -> mask of x
static inline u64*at(vector<u64>&T,int t,int y,int z){return &T[(((size_t)t*C+y)*C+z)*W];}
static void build(){TO.assign((size_t)64*C*C*W,0);TF=TO;const int R=K+3;vector<u64>side(1<<(K+2)),mid(1<<(K+2)),own(1<<(K+2));
 for(u32 c=0;c<side.size();c++)for(int r=1;r<=K+2;r++){int a=c>>(r-1)&1,b=c>>r&1,d=c>>(r+1)&1;side[c]|=(u64)(a+b+d)<<4*r;mid[c]|=(u64)(a+d)<<4*r;own[c]|=(u64)b<<4*r;}
 u64 oo=0,of=0;for(int r=1;r<=K+2;r++){if(r<=K)oo|=1ull<<4*r;of|=1ull<<4*r;}   // open: rows B..K-1 ; finished: rows B..K+1
 #pragma omp parallel for schedule(dynamic)
 for(int t=0;t<64;t++)for(int y=0;y<C;y++)for(int z=0;z<C;z++){u32 b=(t>>2&3)|y<<2,e=(t>>4)|z<<2;u64*o=at(TO,t,y,z),*f=at(TF,t,y,z);u64 s0=mid[b]+side[e];
  for(int x=0;x<C;x++){u64 d=((s0+side[(t&3)|x<<2])|own[b])^of*3;u64 th=~(d|d>>1|d>>2|d>>3)&of,bad=th^own[b];if(!(bad&oo))o[x>>6]|=1ull<<(x&63);if(!(bad&of))f[x>>6]|=1ull<<(x&63);}}}
static void fwd(vector<u64>&T,int t,const S&a,S&o){fill(o.begin(),o.end(),0);for(int y=0;y<C;y++){const u64*p=&a[y*W];bool any=false;for(int w=0;w<W;w++)any|=p[w]!=0;if(!any)continue;for(int z=0;z<C;z++){const u64*m=at(T,t,y,z);u64 h=0;for(int w=0;w<W;w++)h|=p[w]&m[w];if(h)o[z*W+(y>>6)]|=1ull<<(y&63);}}}
static void back(vector<u64>&T,int t,const S&n,S&o){fill(o.begin(),o.end(),0);for(int y=0;y<C;y++)for(int z=0;z<C;z++)if(n[z*W+(y>>6)]>>(y&63)&1){const u64*m=at(T,t,y,z);for(int w=0;w<W;w++)o[y*W+w]|=m[w];}}

static u64 hs(const S&a){u64 x=1469598103934665603ull;for(u64 v:a){x^=v;x*=0x9E3779B97F4A7C15ull;x^=x>>31;}return x;}
static bool works(vector<u64>&T,const string&w,int r){const int Z=C*W;S E(Z,0),t(Z);E[0]=1;for(int i=0;i<r;i++){back(T,0,E,t);E.swap(t);}   // slice (1,2)
 int m=w.size();auto dg=[&](int c){return w[m-1-((-c)%m)]-48;};int a=0,b=0;   // digits above columns 1,2 ; dg(0) is the last digit
 set<u64>seen;for(int c=0;;c--){int p=dg(c);back(T,p|a<<2|b<<4,E,t);E.swap(t);b=a;a=p;u64 any=0;for(u64 x:E)any|=x;if(!any)return false;if((-c)%m==m-1&&!seen.insert(hs(E)).second)return true;}}
static pair<int,int>need(const string&w){const int MOST=9;int r=0;while(r<=MOST&&!works(TO,w,r))r++;int q=r;while(q<=MOST&&!works(TF,w,q))q++;return{r,q};}
static string show(int r){return r>9?"-":to_string(r);}
int main(int c,char**v){if(c<2){puts("./repeat_left LONGEST | WINDOW ...");return 1;}build();
 if(c==2&&strlen(v[1])<=2&&atoi(v[1])>0&&atoi(v[1])<=12){int MM=atoi(v[1]);puts("(at least, enough): windows.  - means more than 9; (-,-) is a seed that isn't possible");
  for(int m=1;m<=MM;m++){vector<string>L;for(int x=0;x<1<<2*m;x++){string w;for(int i=m;i--;)w+=char(48+(x>>2*i&3));bool prim=true;for(int d=1;d<m&&prim;d++)if(m%d==0){bool e=true;for(int i=d;i<m;i++)e&=w[i]==w[i-d];if(e)prim=false;}if(prim&&w.back()!='0')L.push_back(w);}
   vector<pair<int,int>>A(L.size());
   #pragma omp parallel for schedule(dynamic,4)
   for(size_t i=0;i<L.size();i++)A[i]=need(L[i]);
   map<pair<int,int>,int>h;map<pair<int,int>,string>ex;for(size_t i=0;i<L.size();i++){h[A[i]]++;if(!ex.count(A[i]))ex[A[i]]=L[i];}
   printf("%d columns, %zu windows:",m,L.size());for(auto&k:h)printf("  (%s,%s) %d, such as %s",show(k.first.first).c_str(),show(k.first.second).c_str(),k.second,ex[k.first].c_str());puts("");fflush(stdout);}
  return 0;}
 for(int i=1;i<c;i++){string w=v[i];if(w.find_first_not_of("0123")!=string::npos){printf("%s: not digits 0-3\n",v[i]);continue;}auto a=need(w);if(a.first>9)printf("%s not possible\n",v[i]);else printf("%s at least %d, enough within %d rows: %s\n",v[i],a.first,K,show(a.second).c_str());}}
