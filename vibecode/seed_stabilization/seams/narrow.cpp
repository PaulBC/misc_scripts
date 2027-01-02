// Do failing seams get narrower, and how many rows can they stay at one width?
//   ./narrow W M     W columns in the strip, of which at least M on each side are crystal in the seed: middles of up to W - 2M.
// Counts every move from one failing position to the next that goes outward, and how many rows are left after it.
// A seam's width leaves out the columns that only continue the crystal. ./narrow 13 1 takes 10 minutes and 1 GB.
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;typedef unsigned u;typedef unsigned char u8;typedef unsigned short u16;
static int md(int x,int m){return((x%m)+m)%m;}static int fl(int x,int m){return(x-md(x,m))/m;}
int W,A_,B_,P_;static bool ALL=getenv("ALL");
static int cellc(int r,int x){ // crystal cell in row r, column x (x<0 left, x>=W right)
 auto S=[](int j,int r,int c){int top=(1+j)%3;return (r==top&&(c==1||c==2))||(r==(top+1)%3&&(c==0||c==1));};
 if(x<0){int y=x-A_;return S(md(fl(y,3),3),md(r,3),md(y,3));}int y=x-W+B_;return S(md(-fl(y,3)+P_,3),md(r,3),2-md(y,3));}
int main(int c,char**v){W=atoi(v[1]);const int MG=atoi(v[2]);map<array<int,4>,long long>MV;vector<int>ST(40),DP(40);const u M=1u<<W;const int n=W+4;
 map<int,pair<long long,long long>>H;long long inf=0,infp=0;vector<array<int,7>>best;int worst=0;double t0=omp_get_wtime();
 for(A_=0;A_<3;A_++)for(B_=0;B_<3;B_++)for(P_=0;P_<3;P_++){
  int mp=md(1-P_,3);int mw=ALL?1:(A_>B_||(A_==B_&&P_>mp))?0:(A_==B_&&P_==mp)?1:2; if(!mw)continue; // mirror images: done once, counted twice
  u side[3];for(int t=0;t<3;t++)side[t]=cellc(t,-2)|cellc(t,-1)<<1|cellc(t,W)<<(W+2)|cellc(t,W+1)<<(W+3);
  auto row=[&](int t,u q){return side[t]|q<<2;};
  // allowed sums of three neighbours in the unknown row, for columns 1..W+2
  auto masks=[&](u K,u C,u8*m){for(int i=1;i<=W+2;i++){int k=__builtin_popcount(K>>(i-1)&7)+__builtin_popcount(C>>(i-1)&5);int r=0;for(int s=0;s<4;s++){int q=k+s;if((C>>i&1)?(q==2||q==3):q!=3)r|=1<<s;}m[i]=r;}};
  // f[i][last two bits]: number of ways to finish columns i+1.. when bits i-1,i are known
  auto ways=[&](const u8*m,u sd,u f[][4]){for(int j=0;j<4;j++)f[W+3][j]=1;for(int i=W+2;i>=1;i--)for(int j=0;j<4;j++){u s=0;for(int b=0;b<2;b++){int q=i+1;if((q<2||q>=W+2)&&b!=int(sd>>q&1))continue;if(m[i]>>((j&1)+(j>>1)+b)&1)s+=f[i+1][(j>>1)|b<<1];}f[i][j]=s;}return f[1][(sd&1)|(sd>>1&1)<<1];};
  size_t N=3ull*M*M;vector<u16>deg(N);vector<u8>life(N,255);
  #pragma omp parallel for schedule(dynamic,1)
  for(size_t h=0;h<3ull*M;h++){int t=h/M;u x=h%M;u8 m[40];u f[40][4];u K=row(md(t-1,3),x);for(u y=0;y<M;y++){masks(K,row(t,y),m);u d=ways(m,side[(t+1)%3],f);deg[h*M+y]=min(d,65535u);if(!d)life[h*M+y]=0;}}
  for(int L=0;;L++){size_t cnt=0;
   #pragma omp parallel for schedule(dynamic,1) reduction(+:cnt)
   for(size_t h=0;h<3ull*M;h++){int t=h/M;u y=h%M;u8 m[40];u f[40][4];int tp=md(t-1,3);for(u z=0;z<M;z++)if(life[h*M+z]==L){cnt++;
     // rows before y: same rule, with z as the known row
     masks(row(t,z),row(tp,y),m);u sd=side[md(t-2,3)];if(!ways(m,sd,f))continue;
     struct{int i,j;u x;}st[64];int sp=0;st[sp++]={1,int((sd&1)|(sd>>1&1)<<1),0};
     while(sp){auto e=st[--sp];if(e.i==W+3){size_t q=((size_t)tp*M+e.x)*M+y;u16 d;
        #pragma omp atomic capture
        d=--deg[q];
        if(!d)life[q]=L+1;continue;}
       for(int b=0;b<2;b++){int q=e.i+1;if((q<2||q>=W+2)&&b!=int(sd>>q&1))continue;if(!(m[e.i]>>((e.j&1)+(e.j>>1)+b)&1))continue;int j=(e.j>>1)|b<<1;if(!f[e.i+1][j])continue;st[sp++]={e.i+1,j,(q>=2&&q<W+2&&b)?e.x|1u<<(q-2):e.x};}}}}
   if(!cnt)break;}
  auto S=[](int j,int r,int c){int top=(1+j)%3;return (r==top&&(c==1||c==2))||(r==(top+1)%3&&(c==0||c==1));};
  auto lc=[&](int r,int x){int y=x-A_;return (u)S(md(fl(y,3),3),md(r,3),md(y,3));};
  auto rc=[&](int r,int x){int y=x-W+B_;return (u)S(md(-fl(y,3)+P_,3),md(r,3),2-md(y,3));};
  u LX[3]={},RX[3]={};for(int t=0;t<3;t++)for(int x=0;x<W;x++)LX[t]|=lc(t,x)<<x,RX[t]|=rc(t,x)<<x;
  // left edge: columns that are still crystal from the left; right edge: the same from the right
  auto lo=[&](int t,u x,u y){u q=(x^LX[md(t-1,3)])|(y^LX[t]);return q?__builtin_ctz(q):W;};
  auto hi=[&](int t,u x,u y){u q=(x^RX[md(t-1,3)])|(y^RX[t]);return q?32-__builtin_clz(q):0;};
  vector<u8>run(N,0);
  for(int L=0;L<=250;L++){size_t cnt=0;
   #pragma omp parallel
   {map<array<int,4>,long long>mv;vector<int>st(40),dp(40);long long wl=0,wlong=0;
   #pragma omp for schedule(dynamic,16) reduction(+:cnt)
   for(size_t h=0;h<3ull*M;h++){int t=h/M;u x=h%M;u8 m[40];u f[40][4];for(u y=0;y<M;y++){size_t s=h*M+y;if(life[s]!=L)continue;cnt++;int a=lo(t,x,y),b=hi(t,x,y);if(!L)run[s]=1; /* also just outside the margin, where a last row can end up */ if(a<MG||b>W-MG||b<=a)continue;int w=b-a;int best=1;
     dp[w]=max(dp[w],L+1);
     if(L){masks(row(md(t-1,3),x),row(t,y),m);int tn=(t+1)%3;u sd=side[tn];ways(m,sd,f);struct{int i,j;u x;}sk[64];int sp=0;sk[sp++]={1,int((sd&1)|(sd>>1&1)<<1),0};
      while(sp){auto e=sk[--sp];if(e.i==W+3){u z=e.x;size_t q=((size_t)tn*M+y)*M+z;int Ln=life[q];int a2=lo(tn,y,z),b2=hi(tn,y,z);bool onlong=Ln==L-1;
         int out=max(0,a-a2)+max(0,b2-b),w2=max(0,b2-a2);int kind=w2>w?2:out?1:0; // 2 wider, 1 an edge moves out though not wider, 0 never outward
         mv[{kind,onlong,min(Ln,9),out}]++;
         if(w2==w)best=max(best,1+(int)run[q]);continue;}
        for(int bb=0;bb<2;bb++){int q=e.i+1;if((q<2||q>=W+2)&&bb!=int(sd>>q&1))continue;if(!(m[e.i]>>((e.j&1)+(e.j>>1)+bb)&1))continue;int j=(e.j>>1)|bb<<1;if(!f[e.i+1][j])continue;sk[sp++]={e.i+1,j,(q>=2&&q<W+2&&bb)?e.x|1u<<(q-2):e.x};}}}
     run[s]=best;st[w]=max(st[w],best);}}
   #pragma omp critical
   {for(auto&e:mv)MV[e.first]+=mw*e.second;for(int i=0;i<40;i++)ST[i]=max(ST[i],st[i]),DP[i]=max(DP[i],dp[i]);}}
   if(!cnt&&L>90)break;}
  }
printf("strip %d, margin %d, %.0f s\n",W,MG,omp_get_wtime()-t0);
 long long tot=0;for(auto&e:MV)tot+=e.second;printf("moves between failing positions: %lld\n",tot);
 for(auto&e:MV)if(e.first[0])printf("  %s%s, next one has %d%s rows left, outward by %d: %lld\n",e.first[0]==2?"WIDER":"edge out, not wider",e.first[1]?" (on a longest way)":"",e.first[2],e.first[2]==9?"+":"",e.first[3],e.second);
 for(int w=1;w<=W-2*MG;w++)printf("width %d: stays at most %d rows, fails by row %d\n",w,ST[w],DP[w]);
}
