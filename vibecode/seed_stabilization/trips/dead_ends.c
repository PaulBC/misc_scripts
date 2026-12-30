// How long can a piece between two walls last if it can't last for ever?  A complete count.
//
//   gcc -O3 -march=native -fopenmp dead_ends.c -o dead_ends
//   ./dead_ends WIDTH            needs 4^WIDTH bytes of memory: 1 GB for 15, 4 GB for 16, 16 GB for 17
//
// Goes through every pair of rows WIDTH wide, with dead cells on both sides that must stay dead.  Prints how many can take exactly 0, 1, 2 ... more rows, how many can go on for ever,
// and one of the longest dead ends.  life[s] = k: at most k-1 more rows; 255: for ever.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
typedef uint64_t u64;static int n;static u64 N;static uint8_t*life;
static inline int B(u64 x,int j){return j<0||j>=n?0:(x>>j)&1;}
static inline int ok(u64 a,u64 b,u64 c,int j){int s=B(a,j-1)+B(a,j)+B(a,j+1)+B(b,j-1)+B(b,j+1)+B(c,j-1)+B(c,j)+B(c,j+1);return B(b,j)?(s==2||s==3):s!=3;}
static int next(u64 a,u64 b,u64 c,int j,int k){if(j==n)return ok(a,b,c,n-1)&&ok(a,b,c,n)&&life[b*N+c]>=k;for(int v=0;v<2;v++){u64 d=c|(u64)v<<j;if(ok(a,b,d,j-1)&&next(a,b,d,j+1,k))return 1;}return 0;}
static void row(u64 x){for(int j=0;j<n;j++)putchar(B(x,j)?'o':'.');}
int main(int c,char**v){if(c<2||(n=atoi(v[1]))<2||n>18){puts("usage: ./dead_ends WIDTH (2 to 18)");return 1;}N=1ull<<n;u64 S=N*N;life=malloc(S);if(!life){puts("not enough memory");return 1;}memset(life,255,S);uint8_t*chg=malloc(N),*nx=malloc(N);memset(chg,1,N);time_t t=time(0);printf("width %d:",n);u64 ex=0;int D=0;
 for(int k=1;;k++){u64 rem=0;memset(nx,0,N);
  #pragma omp parallel for schedule(dynamic,16) reduction(+:rem)
  for(u64 a=0;a<N;a++)for(u64 b=0;b<N;b++){if(!chg[b]||life[a*N+b]!=255)continue;if(!next(a,b,0,0,k)){life[a*N+b]=k;nx[a]=1;rem++;}}
  if(!rem)break;D=k;printf(" %d:%llu",k-1,(unsigned long long)rem);fflush(stdout);memcpy(chg,nx,N);}
 u64 via=0;
 #pragma omp parallel for reduction(+:via)
 for(u64 s=0;s<S;s++)via+=life[s]==255;
 for(u64 s=0;s<S;s++)if(life[s]==D){ex=s;break;}
 printf(" | for ever %llu | lasts %d rows => lasts for ever | longest dead end ",(unsigned long long)via,D);row(ex/N);putchar('/');row(ex%N);printf(" (%lds)\n",(long)(time(0)-t));}
