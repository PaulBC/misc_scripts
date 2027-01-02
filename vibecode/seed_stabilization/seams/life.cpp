// How long does every middle last between two endless skew crystals that lean together?
//   ./life W [row]     W free columns in the seed. Prints how many seeds fail at each row, and the seeds that last to this row or later.
// One more column on each side starts as crystal but is free below: the crystal isn't always forced there in the last row.
// A seed is (layout a,b,p; row number mod 3; row A; row B). Row n fails if rows 1..n can't be filled with rows B..n-1 stable.
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;typedef unsigned u;typedef unsigned char u8;typedef unsigned short u16;
static int md(int x,int m){return((x%m)+m)%m;}static int fl(int x,int m){return(x-md(x,m))/m;}
int W,A_,B_,P_;static bool ALL=getenv("ALL");
static int cellc(int r,int x){ // crystal cell in row r, column x (x<0 left, x>=W right)
 auto S=[](int j,int r,int c){int top=(1+j)%3;return (r==top&&(c==1||c==2))||(r==(top+1)%3&&(c==0||c==1));};
 if(x<0){int y=x-A_;return S(md(fl(y,3),3),md(r,3),md(y,3));}int y=x-W+B_;return S(md(-fl(y,3)+P_,3),md(r,3),2-md(y,3));}
int main(int c,char**v){W=atoi(v[1])+2;int top=c>2?1:0;const int CUT=top?atoi(v[2]):0;const u M=1u<<W;const int n=W+4;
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
  // The strip has one extra crystal column on each side. Keep the seeds where those are crystal; "proper" if the next column in isn't.
  auto S=[](int j,int r,int c){int top=(1+j)%3;return (r==top&&(c==1||c==2))||(r==(top+1)%3&&(c==0||c==1));};
  auto lc=[&](int r,int x){int y=x-A_;return (int)S(md(fl(y,3),3),md(r,3),md(y,3));};
  auto rc=[&](int r,int x){int y=x-W+B_;return (int)S(md(-fl(y,3)+P_,3),md(r,3),2-md(y,3));};
  for(int t=0;t<3;t++){u lx=0,ly=0,rx=0,ry=0;for(int x=0;x<W;x++){lx|=lc(t-1,x)<<x;ly|=lc(t,x)<<x;rx|=rc(t-1,x)<<x;ry|=rc(t,x)<<x;}
   const u e0=1|1u<<(W-1),wantx=(lx&1)|(rx&1u<<(W-1)),wanty=(ly&1)|(ry&1u<<(W-1));
   vector<long long>h1(256),h2(256);
   #pragma omp parallel
   {vector<long long>g1(256),g2(256);vector<array<int,7>>bb;
   #pragma omp for schedule(dynamic,16)
   for(u x=0;x<M;x++){if((x&e0)!=wantx)continue;for(u y=0;y<M;y++){if((y&e0)!=wanty)continue;int L=life[((size_t)t*M+x)*M+y];
     u dl=(x^lx)|(y^ly),dr=(x^rx)|(y^ry);bool pr=(dl>>1&1)&&(dr>>(W-2)&1);if(W==2)pr=true;g1[L]++;if(pr)g2[L]++;if(top&&pr&&L<255&&L+1>=CUT)bb.push_back({L+1,A_,B_,P_,t,(int)x,(int)y});}}
   #pragma omp critical
   {for(int i=0;i<256;i++)h1[i]+=g1[i],h2[i]+=g2[i];best.insert(best.end(),bb.begin(),bb.end());}}
   for(int i=0;i<255;i++)if(h1[i]){H[i+1].first+=mw*h1[i],H[i+1].second+=mw*h2[i];if(h2[i])worst=max(worst,i+1);}inf+=mw*h1[255];infp+=mw*h2[255];}
  }
 long long all=0,prop=infp;for(auto&e:H)all+=e.second.first,prop+=e.second.second;printf("width %d: %lld seeds, %lld of this width exactly, worst row that fails %d, never fail %lld (this width %lld), %.0f s\n",W-2,all+inf,prop,worst,inf,infp,omp_get_wtime()-t0);
 for(auto&e:H)printf("  row %d: %lld (this width %lld)\n",e.first,e.second.first,e.second.second);
 sort(best.rbegin(),best.rend());for(auto&e:best)printf("seed %d %d %d %d %d %d %d\n",e[0],e[1],e[2],e[3],e[4],e[5],e[6]);
}
