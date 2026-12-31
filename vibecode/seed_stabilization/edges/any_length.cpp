// Is a limit of R columns past the end enough for every seed, of any length?  See README.md.
//
//   g++ -std=c++17 -O3 -march=native -fopenmp any_length.cpp -o any_length
//   ./any_length 4               add -DK=9 when compiling to look 9 rows deep instead of 6 (3 to 11)
//   ./any_length 3               3 is not enough: this lists endings that rule it out
//   ./any_length 4 4 4           with nothing live in column 4 or beyond (first 4) below row 4 (second 4) either
//
// Reads a seed leftwards from its last column, which isn't blank.  For each ending it keeps two sets of slices (two neighbouring columns, K rows deep):
//   L: from which the seed can be continued to the right somehow, with no limit on the columns used
//   E: the same, with nothing live beyond column R
// Rows B to K-1 have to be stable, and anything may follow row K.
// If E becomes empty while L isn't, that ending rules R out.  If E and L become equal, the ending is settled: whatever is further left, the limit costs nothing.
// Endings with the same two sets behave alike, so only one is followed.  If none is left, the answer holds for every length.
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
#include <unordered_map>
#include <random>
#ifndef K
#define K 6
#endif
const int C=1<<K,W=(C+63)/64;typedef vector<u64> S;  // S[y*W..] = mask of x
// Which columns x leave column y stable between x and z?  The seed digits t only matter for rows B and 1, so that part is kept apart from the rest:
static vector<u64> deep;                             // [y][z] -> mask of x : rows 2 to K-1 of y are stable
static u64 top_rows[64][4][4];                       // [t][y&3][z&3] -> mask of x, the same in every word : rows B and 1 are stable
static void build(){deep.assign((size_t)C*C*W,0);vector<u64>side(1<<(K+2)),mid(1<<(K+2)),own(1<<(K+2));
 for(u32 c=0;c<side.size();c++)for(int r=1;r<=K;r++){int a=c>>(r-1)&1,b=c>>r&1,d=c>>(r+1)&1;side[c]|=(u64)(a+b+d)<<4*r;mid[c]|=(u64)(a+d)<<4*r;own[c]|=(u64)b<<4*r;}
 u64 upper=1ull<<4|1ull<<8,lower=0;for(int r=3;r<=K;r++)lower|=1ull<<4*r;
 auto wrong=[&](u32 a,u32 b,u32 e,u64 rows){u64 d=((side[a]+mid[b]+side[e])|own[b])^rows*3;return (~(d|d>>1|d>>2|d>>3)^own[b])&rows;};   // rows of column b that aren't stable
 for(int t=0;t<64;t++)for(int y=0;y<4;y++)for(int z=0;z<4;z++)for(int x=0;x<64;x++)if(!wrong((t&3)|(x&3)<<2,(t>>2&3)|y<<2,(t>>4)|z<<2,upper))top_rows[t][y][z]|=1ull<<x;
 #pragma omp parallel for schedule(dynamic)
 for(int y=0;y<C;y++)for(int z=0;z<C;z++){u64*o=&deep[((size_t)y*C+z)*W];for(int x=0;x<C;x++)if(!wrong((u32)x<<2,(u32)y<<2,(u32)z<<2,lower))o[x>>6]|=1ull<<(x&63);}}
static void back(int t,const S&n,S&o){fill(o.begin(),o.end(),0);for(int y=0;y<C;y++)for(int z=0;z<C;z++)if(n[(size_t)z*W+(y>>6)]>>(y&63)&1){const u64*m=&deep[((size_t)y*C+z)*W],p=top_rows[t][y&3][z&3];if(p)for(int w=0;w<W;w++)o[(size_t)y*W+w]|=m[w]&p;}}
struct Key{u64 a,b;bool operator==(const Key&o)const{return a==o.a&&b==o.b;}};struct KH{size_t operator()(const Key&k)const{return k.a;}};
struct St{S L,E;int c;string w;};
static Key key(const St&s){u64 a=0x9E3779B97F4A7C15ull*(s.c+1),b=~a;for(auto*v:{&s.L,&s.E})for(u64 x:*v){a^=x;a*=0xff51afd7ed558ccdull;a^=a>>32;b+=x;b*=0xc4ceb9fe1a85ec53ull;b^=b>>29;}return{a,b};}

int main(int c,char**v){if(c!=2&&c!=4){puts("./any_length COLUMNS [COLUMN ROW]");return 1;}build();const int R=atoi(v[1]),ML=R>3?200:12,col0=c>2?atoi(v[2]):99,row0=c>2?atoi(v[3]):K;const int Z=C*W;
 auto top=[&](int col){return col>R?1:col>=col0?1<<min(row0,K):C;};   // fillings allowed in a column past the end are the numbers below this
 auto cut=[&](S&A,int tx,int ty){for(int y=0;y<C;y++)for(int k=0;k<W;k++){int lo=k*64;if(y>=ty||lo>=tx)A[y*W+k]=0;else if(tx-lo<64)A[y*W+k]&=(1ull<<(tx-lo))-1;}};
 auto start=[&](int r){S E(Z,0),t(Z);E[0]=1;for(int j=r;j>0;j--){back(0,E,t);E.swap(t);cut(E,top(j),top(j+1));}return E;};S E=start(R),L(Z,~0ull),tt0(Z);if(C<64)for(auto&x:L)x&=(1ull<<(C&63))-1;int it=0;for(;;it++){back(0,L,tt0);if(tt0==L)break;L.swap(tt0);}   // L: slices from which blank columns can go on for ever, with no limit at all
 
 vector<St>cur;unordered_set<Key,KH>seen;for(int d=1;d<4;d++){St s;s.L=S(Z);s.E=S(Z);back(d,L,s.L);back(d,E,s.E);cut(s.E,C,top(1));s.c=d;s.w=string(1,48+d);cur.push_back(s);}
 long tot=0;auto t0=chrono::steady_clock::now();
 for(int len=2;len<=ML&&cur.size();len++){vector<vector<St>>nx(omp_get_max_threads());vector<vector<string>>f(nx.size());long same=0,dead=0;
  #pragma omp parallel for schedule(dynamic,8) reduction(+:same,dead)
  for(size_t i=0;i<cur.size();i++)for(int d=0;d<4;d++){St s;s.L=S(Z);s.E=S(Z);int tt=d|cur[i].c<<2;back(tt,cur[i].L,s.L);bool l=false;for(u64 x:s.L)l|=x!=0;if(!l){dead++;continue;}back(tt,cur[i].E,s.E);bool e=false;for(u64 x:s.E)e|=x!=0;string w=string(1,48+d)+cur[i].w;if(!e){f[omp_get_thread_num()].push_back(w);continue;}if(s.L==s.E){same++;continue;}s.c=tt&15;s.w=w;nx[omp_get_thread_num()].push_back(move(s));}
  cur.clear();long nf=0;string ex;for(auto&q:f)for(auto&w:q){nf++;if(ex.empty())ex=w;}tot+=nf;
  for(auto&q:nx){for(auto&s:q)if(seen.insert(key(s)).second)cur.push_back(move(s));vector<St>().swap(q);}
  if(c==4&&nf){printf("Not enough: %s\n",ex.c_str());return 0;}
  printf("limit %d, last %d columns: %ld endings rule it out %s| still open %zu, settled %ld, impossible %ld, %.0f s\n",R,len,nf,nf?("(such as "+ex+") ").c_str():"",cur.size(),same,dead,chrono::duration<double>(chrono::steady_clock::now()-t0).count());fflush(stdout);
  }
 if(cur.empty())printf(tot?"Every ending is settled except the ones above\n":(c==4?"PROVED, looking %d rows deep: no seed of any length needs more than %d columns past its end, or anything from column %d on below row %d\n":"PROVED, looking %d rows deep: no seed of any length needs more than %d columns past its end\n"),K,R,col0,row0);else puts(tot?"Not enough.":"Not settled.");}
