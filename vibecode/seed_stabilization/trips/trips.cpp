// How far does each home have to go to reach another live one?  See README.md.
//
//   ./trips LANGUAGE SEEDS STARTS SECONDS OUT      random seeds, STARTS places in each; LANGUAGE is ../finish_dfa/build/contra6.txt
//   ./trips - 0 0 SECONDS OUT FILE                 the seeds in FILE, with blank columns on both sides
//
// Compile with -DK=8 for trips of up to 8 rows (6 to 9).  Homes are all 4-walls: 2 columns, with rows 1 to 4 free and everything below dead.
// A home is live if some filling goes on from it to the end of the seed, at least 45 more columns, seen K rows deep with anything allowed below.
// Homes that reach no other within 31 columns go to OUT as "x y place seed", for escape.py.  x and y are the two columns, with row 1 as bit 0.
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
#include <array>
#include <random>
#include <unistd.h>
struct Contradiction{int first[16];vector<array<int,4>>next;explicit Contradiction(const char*name){FILE*f=fopen(name,"r");int n;bool ok=f&&fscanf(f,"%d",&n)==1;if(ok){for(int&x:first)ok&=fscanf(f,"%d",&x)==1;next.resize(n);for(auto&a:next)for(int&x:a)ok&=fscanf(f,"%d",&x)==1;}if(!ok){fprintf(stderr,"cannot read %s\n",name);exit(1);}}};
#ifndef K
#define K 8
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
int main(int c,char**v){if(c<6){puts("see the top of trips.cpp");return 1;}build();const int H=1<<k0,MAXB=30,TAIL=45;int N=atoi(v[2]),P=atoi(v[3]);double lim=atof(v[4]);vector<string>sd;
 if(c>6){ifstream f(v[6]);string s;while(f>>s)sd.push_back("000000"+s+string(TAIL,'0'));N=sd.size();}else{Contradiction L(v[1]);unsigned se=time(0)^getpid();printf("random seed %u\n",se);mt19937_64 g(se);const int M=60,LEN=P+MAXB+TAIL;size_t n=L.next.size();vector<vector<double>>Q(M+1,vector<double>(n,1));for(int k=1;k<=M;k++)for(size_t q=0;q<n;q++){double s=0;for(int x:L.next[q])if(x>=0)s+=Q[k-1][x];Q[k][q]=s;}
 auto unit=[&]{return uniform_real_distribution<double>(0,1)(g);};sd.resize(N);for(auto&s:sd){double t=0;for(int q:L.first)if(q>=0)t+=Q[M][q];double r=unit()*t;int e=-1;for(int i=0;i<16&&r>=0;i++)if(L.first[i]>=0){e=i;r-=Q[M][L.first[i]];}int q=L.first[e];s={char('0'+(e&3)),char('0'+(e>>2))};while((int)s.size()<LEN){r=unit()*Q[M][q];int x=-1;for(int i=0;i<4&&r>=0;i++)if(L.next[q][i]>=0){x=i;r-=Q[M-1][L.next[q][i]];}s+=char('0'+x);q=L.next[q][x];}}}
 auto t0=chrono::steady_clock::now();auto sec=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};vector<long>cnt(MAXB+1,0),pos(MAXB+1,0);long fail=0,alive=0,dead=0,posfail=0,nohome=0,npos=0;FILE*f=fopen(v[5],"w");
 #pragma omp parallel for schedule(dynamic,1)
 for(int i=0;i<N;i++){if(sec()>lim)continue;const string&s=sd[i];int n=s.size();auto tt=[&](int j){return (s[j]-48)|(s[j+1]-48)<<2|(s[j+2]-48)<<4;};int hi=min(n-3,(c>6?n-TAIL+5:P)+MAXB+1);
  vector<S>A(n);A[n-2]=S(C*W,~0ull);if(C<64)abort();for(int j=n-3;j>=0;j--){A[j]=S(C*W);back(TO,tt(j),A[j+1],A[j]);if(j+2<n&&j>hi)A[j+1]=S(),A[j+1].shrink_to_fit();}
  int top=c>6?n-TAIL+3:P;for(int p=0;p<top;p++){int worst=0;bool bad=false;int al=0;
   for(int x=0;x<H;x++)for(int y=0;y<H;y++){if(!(A[p][y*W+(x>>6)]>>(x&63)&1)){
     #pragma omp atomic
     dead++;
     continue;}al++;
    S F(C*W,0),G(C*W);F[y*W+(x>>6)]=1ull<<(x&63);int got=-1;for(int b=1;b<=MAXB+1&&p+b<hi;b++){fwd(TF,tt(p+b-1),F,G);F.swap(G);for(int yy=0;yy<H&&got<0;yy++)for(int xx=0;xx<H;xx++)if((F[yy*W]>>xx&1)&&(A[p+b].size()&&A[p+b][yy*W]>>xx&1)){got=b;break;}if(got>=0)break;}
    #pragma omp critical
    {alive++;if(got<0){fail++;fprintf(f,"%d %d %d %s\n",x,y,p,s.substr(p,45).c_str());}else cnt[got-1]++;}
    if(got<0)bad=true;else worst=max(worst,got-1);}
   #pragma omp critical
   {npos++;if(!al)nohome++;else if(bad)posfail++;else pos[worst]++;}}}
 printf("%ld places, %ld live homes, %d rows, %.0f s\ncolumns moved to reach another live home:",npos,alive,K,sec());for(int b=0;b<=MAXB;b++)if(cnt[b])printf("  %d: %.4f%%",b+1,100.*cnt[b]/alive);printf("\nnot within %d: %ld\nthe worst home at each place moved:",MAXB+1,fail);for(int b=0;b<=MAXB;b++)if(pos[b])printf("  %d: %.2f%%",b+1,100.*pos[b]/npos);printf("  not within %d: %.2f%%\nplaces with no live home: %ld\n",MAXB+1,100.*posfail/npos,nohome);}
