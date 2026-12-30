// How soon can a filling be shut off, once the seed above is blank?  A complete check for one depth.  See README.md.
//
//   g++ -std=c++17 -O3 -march=native -fopenmp shut_off.cpp -o shut_off
//   ./shut_off ROWS          1 to 10; 10 takes a few minutes at most
//
// Takes every pair of neighbouring columns, with rows 1 to ROWS free and dead below, that could be the last two columns under the seed.
// Prints how many of them need 1, 2, 3 ... more columns until two neighbouring columns are dead, and how many can go on for ever but never be shut off.
// Needing c columns means that the last live one is at most column c - 2, counting the seed's last column as 0.  The first line is for pairs that are under blank columns themselves.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
using namespace std;typedef uint32_t u32;typedef uint64_t u64;static int K;static u32 C;
// columns as bits: 0 = A, 1 = B, r+1 = row r
static inline int three(u32 c,int r){return (c>>(r-1)&1)+(c>>r&1)+(c>>(r+1)&1);}
template<class F>static bool gen(u32 x,u32 y,u32 zseed,F f){ // next columns z with seed bits zseed: y stable in rows B..K+1
 auto rec=[&](auto&&me,u32 z,int r)->bool{ // z known up to row r ; check y at row r needs z at r+1
  int s0=three(x,r)+(y>>(r-1)&1)+(y>>(r+1)&1)+(z>>(r-1)&1)+(z>>r&1);bool own=y>>r&1;
  for(int b=0;b<2;b++){if(b&&r+1>K+1)break;int s=s0+b;if(own?(s!=2&&s!=3):s==3)continue;u32 z2=z|(u32)b<<(r+1);if(r==K+2){if(f(z2))return true;}else if(me(me,z2,r+1))return true;}return false;};
 return rec(rec,zseed,1);}
int main(int c,char**v){if(c<2||(K=atoi(v[1]))<1||K>12){puts("usage: ./shut_off ROWS");return 1;}C=1u<<K;u64 S=(u64)C*C;vector<uint8_t>d(S,255);d[0]=0;int last=0;printf("%d rows, blank above both columns:",K);
 for(int k=1;k<200;k++){u64 n=0;
  #pragma omp parallel for schedule(dynamic,64) reduction(+:n)
  for(u32 x=0;x<C;x++)for(u32 y=0;y<C;y++){u64 u=(u64)x*C+y;if(d[u]!=255)continue;if(gen(x<<2,y<<2,0,[&](u32 z){return d[(u64)y*C+(z>>2)]==k-1;})){d[u]=k;n++;}}
  if(!n)break;last=k;printf(" %d:%llu",k,(unsigned long long)n);fflush(stdout);}
 // slices that can go on for ever but never shut off
 vector<uint8_t>a(S,0);u64 left=0;for(u64 u=0;u<S;u++)if(d[u]==255){a[u]=1;left++;}
 for(;;){u64 rem=0;
  #pragma omp parallel for schedule(dynamic,64) reduction(+:rem)
  for(u32 x=0;x<C;x++)for(u32 y=0;y<C;y++){u64 u=(u64)x*C+y;if(a[u]&&!gen(x<<2,y<<2,0,[&](u32 z){return a[(u64)y*C+(z>>2)]!=0;})){a[u]=0;rem++;}}
  if(!rem)break;left-=rem;}
 printf("\n   can go on for ever but never shut off: %llu\n",(unsigned long long)left);
 // any seed digits above the two columns
 vector<u64>h(64,0);u64 never=0,ends=0;
 #pragma omp parallel for schedule(dynamic,1) collapse(2) reduction(+:never,ends)
 for(int p=0;p<4;p++)for(int q=0;q<4;q++){vector<u64>g(64,0);vector<uint8_t>e(S,255);// e: first column seed q, second blank
  for(u32 y=0;y<C;y++)for(u32 z=0;z<C;z++){int b=255;gen(y<<2|q,z<<2,0,[&](u32 w){int t=d[(u64)z*C+(w>>2)];if(t<255&&t+1<b)b=t+1;return false;});e[(u64)y*C+z]=b;}
  for(u32 x=0;x<C;x++)for(u32 y=0;y<C;y++){int b=255;bool any=false;gen(x<<2|p,y<<2|q,0,[&](u32 z){int t=e[(u64)y*C+(z>>2)];if(t<255){if(t+1<b)b=t+1;}return false;});if(b<255)g[b]++;}
  #pragma omp critical
  for(int i=0;i<64;i++)h[i]+=g[i];}
 printf("   with any seed above: ");for(int i=0;i<64;i++)if(h[i])printf(" %d:%llu",i,(unsigned long long)h[i]);puts("");}
