// Standard cut slices (greedy).  Window: 2 x m top, K rows below then empty, sides open.  A slice = two adjacent columns (2 seed cells + K cells each).
// Usage: ./cutslices M P [MARGIN [slices.txt]].  MARGIN (default 2) = window columns required on each side of the slice.  A slices file preloads those slices as already chosen (extended with dead rows if K > 4).
// Build with -DK=4 (4 rows below, then empty) or -DK=5.  Environment variable DUMP=1 prints every window as "W <letters> <cut 0/1>", letter = row A bit + 2 x row B bit.
// A window is cut if some completion of it contains a chosen slice at an allowed position (MARGIN columns or more from each edge).
// Greedy: repeatedly pick the state that cuts the most windows not yet cut.
#include "frieze.hpp"
static Graph g;
int main(int ac,char**av){initraw();int M=atoi(av[1]),P=atoi(av[2]),R=ac>3?atoi(av[3]):2;
 for(int t=0;t<64;t++)for(int x=0;x<C;x++)for(int y=0;y<C;y++){uint32_t r=rawm[t][x][y];for(int z=0;z<C;z++)if(r>>z&1){int p=(t&3)|x<<2,q=(t>>2&3)|y<<2,s=(t>>4)|z<<2,i=K+1;int live=q>>i&1,n=__builtin_popcount(p>>(i-1)&7)+__builtin_popcount(q>>(i-1)&7)+__builtin_popcount(s>>(i-1)&7)-live;bool ok=live?(n==2||n==3):n!=3;
   if((p>>i&1)&&live&&(s>>i&1))ok=false;if(!ok)r&=~(1u<<z);}rawm[t][x][y]=r;}
 full(g);const int NS=16*C*C;vector<int>chosen;vector<char>isch(NS,0);long total=0;
 if(ac>4){FILE*f=fopen(av[4],"r");char t[8][8];int np=0;while(fscanf(f,"%s %s %s %s %s %s",t[0],t[1],t[2],t[3],t[4],t[5])==6){for(int i=6;i<8;i++)strcpy(t[i],"..");int tt=0,x=0,y=0;for(int i=0;i<2;i++){tt|=(t[i][0]=='o')<<i;tt|=(t[i][1]=='o')<<(i+2);}for(int i=0;i<K;i++){x|=(t[2+i][0]=='o')<<i;y|=(t[2+i][1]=='o')<<i;}isch[(tt*C+x)*C+y]=1;np++;}printf("preloaded %d slices, margin %d\n",np,R);}
 for(int pass=0;pass<=P;pass++){vector<long>cnt(NS,0);long left=0,tot=0;
  #pragma omp parallel
  {vector<long>c(NS,0);long L=0,T=0;vector<Set>F(M);vector<int>w(M);vector<char>seen(NS);vector<int>lst;
   #pragma omp for schedule(dynamic)
   for(int J=0;J<64;J++){w[0]=J&3;w[1]=J>>2&3;w[2]=J>>4;F[0]=g.start(J&15);bool a=false;for(auto x:F[0])a|=x;if(!a)continue;
    auto rec=[&](auto&&self,int n)->void{ // F[0..n-2] valid (positions), n letters placed
      if(n==M){T++;vector<Set>B(M-1);B[M-2]=F[M-2];for(int j=M-3;j>=0;j--){int tt=w[j]|w[j+1]<<2,tr=tt|w[j+2]<<4;B[j].fill(0);for(int x=0;x<C;x++)for(uint32_t y=F[j][x];y;y&=y-1){int b=__builtin_ctz(y);if(g.m[tr][x][b]&B[j+1][b])B[j][x]|=1u<<b;}}
        lst.clear();bool hit=false;for(int j=R;j<=M-2-R&&!hit;j++){int tt=w[j]|w[j+1]<<2;for(int x=0;x<C&&!hit;x++)for(uint32_t y=B[j][x];y;y&=y-1){int s=(tt*C+x)*C+__builtin_ctz(y);if(isch[s]){hit=true;break;}if(!seen[s]){seen[s]=1;lst.push_back(s);}}}
        for(int s:lst)seen[s]=0;if(getenv("DUMP")){char o[64];for(int q=0;q<M;q++)o[q]='0'+w[q];o[M]=0;
          #pragma omp critical
          printf("W %s %d\n",o,hit);}
        if(hit)return;L++;for(int s:lst)c[s]++;return;}
      int tt=w[n-2]|w[n-1]<<2;for(int l=0;l<4;l++){if(n==2&&l!=J>>4)continue;if(!g.step(tt,F[n-2],l,F[n-1]))continue;w[n]=l;self(self,n+1);}};
    rec(rec,2);}
   #pragma omp critical
   {for(int s=0;s<NS;s++)cnt[s]+=c[s];left+=L;tot+=T;}}
  if(pass==0)total=tot;
  printf("%s windows not yet cut: %ld (%.4f%%)\n",pass?"":"",left,100.0*left/total);
  int b=max_element(cnt.begin(),cnt.end())-cnt.begin();if(pass==P||cnt[b]==0)break;chosen.push_back(b);isch[b]=1;
  int tt=b/C/C,x=b/C%C,y=b%C;string r[2+K];for(int i=0;i<2;i++)r[i]=string()+(tt>>i&1?'o':'.')+(tt>>(i+2)&1?'o':'.');for(int i=0;i<K;i++)r[2+i]=string()+(x>>i&1?'o':'.')+(y>>i&1?'o':'.');
  printf("  pick %2d: cuts %.3f%% of the remaining.  columns (seed, seed, rows below):",pass+1,100.0*cnt[b]/left);for(auto&s:r)printf(" %s",s.c_str());printf("\n");fflush(stdout);}
 printf("K=%d m=%d windows %ld\n",K,M,total);}
