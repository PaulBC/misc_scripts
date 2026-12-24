// Builds the table of trips between homes with m seed columns between them.
//   ./trip_tables M HOMES OUT      (M = 0..8; needs homes^2 x 4^M bytes of disk)
// One byte per (left home, right home, seed columns): rows needed, counted up to two empty rows, or 255 if there is no finite filling.
// Rows A and B and rows 1-5 of each home are fixed; everything outside is dead from row 6 down.  Row A is never checked.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define INF 255
#define NT 7
static int m,NS;static uint32_t N,MASK;
typedef struct{uint8_t L[NT+2],R[NT+2];}Ctx;   // L: bit0 col -2, bit1 col -1 ; R: bit0 col m, bit1 col m+1 ; rows >= NT dead
static int nsl;static uint8_t sl[256][NT];        // per row: bit0 left column, bit1 right column
static inline uint32_t ext(uint32_t w,uint8_t L,uint8_t R){return (uint32_t)L|w<<2|(uint32_t)R<<(m+2);}   // cols -2..m+1 -> bits 0..m+3
static inline int okc(uint32_t A,uint32_t B,uint32_t C,int i){int s=__builtin_popcount(A>>(i-1)&7)+__builtin_popcount(B>>(i-1)&5)+__builtin_popcount(C>>(i-1)&7);return B>>i&1?(s==2||s==3):s!=3;}
// enumerate next window rows C given extended A,B and context bits of C; call back with best value
static uint8_t *fn;static int best;
static void gen(uint32_t A,uint32_t B,uint32_t C,int j,uint32_t w,uint32_t base){ // j = next window column to set (0..m)
  if(best==1)return;
  if(j==m){ if(!okc(A,B,C,m+1)||!okc(A,B,C,m+2))return; int v=fn[(base<<m)|w]; if(v<INF&&v+1<best)best=v+1; return;}
  for(int b=0;b<2;b++){uint32_t C2=C|(uint32_t)b<<(j+2);if(!okc(A,B,C2,j+1))continue;gen(A,B,C2,j+1,w|(uint32_t)b<<j,base);}
}
// value for state (a,b) at time t (rows t,t+1) given next-level table fnext
static uint8_t val(uint32_t a,uint32_t b,int t,const Ctx*c,uint8_t*fnext,int emptyok){
  uint32_t A=ext(a,c->L[t],c->R[t]),B=ext(b,c->L[t+1],c->R[t+1]),C=ext(0,c->L[t+2],c->R[t+2]);
  best=INF;if(a==0&&b==0&&emptyok)return 0;fn=fnext;gen(A,B,C,0,0,b);return best;}
int main(int ac,char**av){m=atoi(av[1]);N=1u<<m;NS=N*N;
 FILE*f=fopen(av[2],"r");char s[7][4];while(fscanf(f,"%s %s %s %s %s %s %s",s[0],s[1],s[2],s[3],s[4],s[5],s[6])==7){for(int r=0;r<NT;r++)sl[nsl][r]=(s[r][0]=='o')|(s[r][1]=='o')<<1;nsl++;}
 // walled distances (dead context for all rows)
 Ctx dead;memset(&dead,0,sizeof dead);uint8_t*d=malloc(NS);memset(d,INF,NS);d[0]=0;
 for(int L=1;L<60;L++){int ch=0;uint8_t*nd=malloc(NS);memcpy(nd,d,NS);
  #pragma omp parallel for schedule(dynamic,1024) reduction(+:ch)
  for(uint32_t s=0;s<(uint32_t)NS;s++)if(d[s]==INF){uint32_t a=s>>m,b=s&(N-1);
    uint32_t A=ext(a,0,0),B=ext(b,0,0);  // need a thread-local gen: inline small search
    // DFS without globals
    uint32_t stk[40];int jj[40];uint32_t ww[40];int sp=0;stk[0]=0;jj[0]=0;ww[0]=0;int found=0;
    while(sp>=0&&!found){uint32_t C=stk[sp];int j=jj[sp];uint32_t w=ww[sp];sp--;
      if(j==m){if(okc(A,B,C,m+1)&&okc(A,B,C,m+2)&&d[(b<<m)|w]==L-1)found=1;continue;}
      for(int bb=0;bb<2;bb++){uint32_t C2=C|(uint32_t)bb<<(j+2);if(!okc(A,B,C2,j+1))continue;sp++;stk[sp]=C2;jj[sp]=j+1;ww[sp]=w|(uint32_t)bb<<j;}}
    if(found){nd[s]=L;ch++;}}
  free(d);d=nd;if(!ch)break;}
 long viab=0;int deep=0;long atdeep=0;for(uint32_t s=0;s<(uint32_t)NS;s++)if(d[s]<INF){viab++;if(d[s]>deep){deep=d[s];atdeep=0;}if(d[s]==deep)atdeep++;}
 printf("m=%d dead walls: viable %ld, deepest census depth %d (%ld)\n",m,viab,deep-2,atdeep);fflush(stdout);
 // contexts
 int nc=nsl*nsl;int mir[256];for(int i=0;i<nsl;i++){mir[i]=-1;for(int j=0;j<nsl;j++){int ok=1;for(int r=0;r<NT;r++)if(sl[i][r]!=((sl[j][r]>>1)|(sl[j][r]&1)<<1))ok=0;if(ok)mir[i]=j;}if(mir[i]<0){printf("not mirror closed\n");return 1;}}
 uint32_t*rv=malloc(NS*4);for(uint32_t q=0;q<(uint32_t)NS;q++){uint32_t a=q>>m,b=q&(N-1),x=0,y=0;for(int i=0;i<m;i++){x|=(a>>i&1)<<(m-1-i);y|=(b>>i&1)<<(m-1-i);}rv[q]=x<<m|y;}
 uint8_t*worst=malloc(NS);memset(worst,0,NS);long*hist=calloc(64,sizeof(long));
 int OLD=ac>5?atoi(av[5]):0;FILE*OUT=fopen(av[3],"wb");if(OLD){FILE*I=fopen(av[4],"rb");uint8_t*z=malloc((size_t)NS*OLD);for(int s=0;s<OLD;s++){if(fread(z,1,(size_t)NS*OLD,I)!=(size_t)NS*OLD){puts("short");return 1;}fseek(OUT,(long)s*nsl*NS,SEEK_SET);fwrite(z,1,(size_t)NS*OLD,OUT);}free(z);fclose(I);}
 #pragma omp parallel for schedule(dynamic)
 for(int ci=0;ci<nc;ci++){int cm=mir[ci%nsl]*nsl+mir[ci/nsl];if(cm<ci)continue;if(ci/nsl<OLD&&ci%nsl<OLD)continue;Ctx c;memset(&c,0,sizeof c);for(int r=0;r<NT;r++){c.L[r]=sl[ci/nsl][r];c.R[r]=sl[ci%nsl][r];}
  uint8_t*F=malloc(NS),*G=malloc(NS);memcpy(F,d,NS);
  for(int t=NT-1;t>=0;t--){ // empty-ok at t: window empty from row t on is valid
    int eok=1;for(int u=t;u<NT;u++){uint32_t A=ext(0,c.L[u],c.R[u]),B=ext(0,c.L[u+1],c.R[u+1]),C=ext(0,c.L[u+2],c.R[u+2]);for(int i=1;i<=m+2;i++)if(!okc(A,B,C,i)){eok=0;break;}if(!eok)break;}
    for(uint32_t s=0;s<(uint32_t)NS;s++){ // thread-local search
      uint32_t a=s>>m,b=s&(N-1);if(a==0&&b==0&&eok){G[s]=0;continue;}
      uint32_t A=ext(a,c.L[t],c.R[t]),B=ext(b,c.L[t+1],c.R[t+1]),C0=ext(0,c.L[t+2],c.R[t+2]);int bst=INF;
      uint32_t stk[40];int jj[40];uint32_t ww[40];int sp=0;stk[0]=C0;jj[0]=0;ww[0]=0;
      while(sp>=0&&bst>1){uint32_t C=stk[sp];int j=jj[sp];uint32_t w=ww[sp];sp--;
        if(j==m){if(okc(A,B,C,m+1)&&okc(A,B,C,m+2)){int v=F[(b<<m)|w];if(v<INF&&v+1<bst)bst=v+1;}continue;}
        for(int bb=0;bb<2;bb++){uint32_t C2=C|(uint32_t)bb<<(j+2);if(!okc(A,B,C2,j+1))continue;sp++;stk[sp]=C2;jj[sp]=j+1;ww[sp]=w|(uint32_t)bb<<j;}}
      G[s]=bst;}
    uint8_t*x=F;F=G;G=x;}
  #pragma omp critical
  {fseek(OUT,(long)ci*NS,SEEK_SET);fwrite(F,1,NS,OUT);if(cm!=ci){for(uint32_t q=0;q<(uint32_t)NS;q++)G[rv[q]]=F[q];fseek(OUT,(long)cm*NS,SEEK_SET);fwrite(G,1,NS,OUT);}}
  free(F);free(G);}
 fclose(OUT);}
