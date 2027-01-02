// Put rows back on top of deep doomed seams. stdin: lines "W a b p t x y life" with spare crystal columns already in the strip.
// For every row that fits above, finds how long the new seed lasts. Prints those that are still doomed and last longer.
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;typedef unsigned long long U;typedef unsigned u;
static int md(int x,int m){return((x%m)+m)%m;}static int fl(int x,int m){return(x-md(x,m))/m;}
struct Strip{int W;U s[3];Strip(int w,int A,int B,int P){W=w;auto S=[](int j,int r,int c){int top=(1+j)%3;return (r==top&&(c==1||c==2))||(r==(top+1)%3&&(c==0||c==1));};
  auto cell=[&](int r,int x){if(x<0){int y=x-A;return S(md(fl(y,3),3),r,md(y,3));}int y=x-W+B;return S(md(-fl(y,3)+P,3),r,2-md(y,3));};
  for(int t=0;t<3;t++)s[t]=(U)cell(t,-2)|(U)cell(t,-1)<<1|(U)cell(t,W)<<(W+2)|(U)cell(t,W+1)<<(W+3);}
 // rows z that fit on the far side of centre y, seen from x. sides: number mod 3 of each row
 template<class F>void each(U x,int tx,U y,int ty,int tz,F f)const{U K=s[tx]|x<<2,C=s[ty]|y<<2,sd=s[tz];unsigned char m[70],ok[70][4];
  for(int i=1;i<=W+2;i++){int k=__builtin_popcountll(K>>(i-1)&7)+__builtin_popcountll(C>>(i-1)&5);int r=0;for(int q=0;q<4;q++){int n=k+q;if((C>>i&1)?(n==2||n==3):n!=3)r|=1<<q;}m[i]=r;}
  for(int j=0;j<4;j++)ok[W+3][j]=1;
  for(int i=W+2;i>=1;i--)for(int j=0;j<4;j++){bool g=false;for(int b=0;b<2;b++){int q=i+1;if((q<2||q>=W+2)&&b!=int(sd>>q&1))continue;if(m[i]>>((j&1)+(j>>1)+b)&1)g|=ok[i+1][(j>>1)|b<<1];}ok[i][j]=g;}
  int j0=(sd&1)|(sd>>1&1)<<1;if(!ok[1][j0])return;struct{int i,j;U x;}st[140];int sp=0;st[sp++]={1,j0,0};
  while(sp){auto e=st[--sp];if(e.i==W+3){if(!f(e.x))return;continue;}for(int b=0;b<2;b++){int q=e.i+1;if((q<2||q>=W+2)&&b!=int(sd>>q&1))continue;if(!(m[e.i]>>((e.j&1)+(e.j>>1)+b)&1))continue;int j=(e.j>>1)|b<<1;if(!ok[e.i+1][j])continue;st[sp++]={e.i+1,j,(q>=2&&q<W+2&&b)?e.x|1ull<<(q-2):e.x};}}}
};
struct H{size_t operator()(const array<U,3>&a)const{return a[0]*0x9E3779B97F4A7C15ull^(a[1]*0xC2B2AE3D27D4EB4Full>>7)^a[2]*77777;}};
struct Long{const Strip&S;unordered_map<array<U,3>,int,H>memo;long nodes=0,lim;
 // life, or 1000 if at least `left` more rows are possible
 int go(U x,U y,int t,int left){if(left<=0)return 1000;if(++nodes>lim||memo.size()>40000000)return -1;array<U,3>k{x,y,(U)t};auto it=memo.find(k);if(it!=memo.end()){if(it->second<1000)return it->second;}
  int best=0;bool un=false;vector<U>z;S.each(x,md(t-1,3),y,t,(t+1)%3,[&](U q){z.push_back(q);return true;});
  // try plain-looking rows first: closest to this one shifted in time is a guess, so just few live cells
  sort(z.begin(),z.end(),[](U a,U b){return __builtin_popcountll(a)<__builtin_popcountll(b);});
  for(U q:z){int v=go(y,q,(t+1)%3,left-1);if(v>=1000)return 1000;if(v<0){un=true;break;}best=max(best,v+1);}
  if(un)return -1;memo[k]=best;return best;}};
int main(int c,char**v){int cap=atoi(v[1]);long lim=atol(v[2]);vector<array<long long,8>>J;array<long long,8>a;while(scanf("%lld %lld %lld %lld %lld %lld %lld %lld",&a[0],&a[1],&a[2],&a[3],&a[4],&a[5],&a[6],&a[7])==8)J.push_back(a);
 long np=0,nev=0,uns=0,sh=0,up=0;
 #pragma omp parallel for schedule(dynamic,1) reduction(+:np,nev,uns,sh,up)
 for(size_t i=0;i<J.size();i++){auto&a=J[i];Strip S(a[0],a[1],a[2],a[3]);int t=a[4];U x=a[5],y=a[6];int life=a[7]-1; // rows that fit below (x,y)
  Long L{S,{},0,lim};vector<U>P;S.each(y,t,x,md(t-1,3),md(t-2,3),[&](U q){P.push_back(q);return P.size()<2000000;});
  for(U q:P){np++;L.nodes=0;if(L.memo.size()>400000)L.memo.clear();int r=L.go(q,x,md(t-1,3),cap);if(r<0)uns++;else if(r>=1000)nev++;else if(r<=life)sh++;else{up++;
   #pragma omp critical
   printf("up %lld %lld %lld %lld %d %llu %llu %d\n",a[0],a[1],a[2],a[3],md(t-1,3),q,x,r+1);}}}
 printf("total rows above %ld never %ld unsettled %ld longer %ld shorter %ld\n",np,nev,uns,up,sh);}
