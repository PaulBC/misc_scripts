// Cheapest closed cut around a patch, by shortest path. Used by loops.py.
//   g++ -O3 -march=native -std=c++17 loop.cpp -o loop
// Input: H W, patch row, column, height, width, cost of a birth, cost of a weak cell, then H rows of 0/1.
// The path runs on cell corners and keeps cells on its left. A node is a corner, a direction and the last 6 turns.
#include <bits/stdc++.h>
using namespace std;
typedef unsigned char u8;int H,W,pr,pc,ph,pw;double WB,WW,TL=40;
const int DX[4]={1,0,-1,0},DY[4]={0,-1,0,1}; // E N W S (y down)
const int CT=729;
int maskT[CT][4][3][16]; // ctx,dir,newturn,box offset (ox,oy: position of u inside the box, 0..3 each) -> kept mask | -1 bad | 0 none
float costT[512][512];
int pop(int x){return __builtin_popcount(x);}
int main(int ac,char**av){if(ac>1)TL=atof(av[1]); /* seconds */ if(scanf("%d %d %d %d %d %d %lf %lf",&H,&W,&pr,&pc,&ph,&pw,&WB,&WW)!=8)return 1;
 vector<string>G(H);for(auto&s:G){static char b[4096];if(scanf("%4000s",b)!=1)return 1;s=b;}
 for(int l=0;l<512;l++)for(int k=0;k<512;k++){int o=l&k&~16;int n=pop(o);bool keptlive=(l&k&16)!=0;costT[l][k]=keptlive?(n<2?WW:n>3?WB:0):(n==3?WB:0);}
 // turns: 0 straight,1 left,2 right. ctx digits: most recent turn = lowest digit
 for(int ctx=0;ctx<CT;ctx++)for(int d=0;d<4;d++)for(int nt=0;nt<3;nt++)for(int o=0;o<16;o++){
  int nd=nt==0?d:nt==1?(d+1)%4:(d+3)%4;int ux=o%4,uy=o/4,vx=ux+DX[nd],vy=uy+DY[nd];
  if(vx>=0&&vx<4&&vy>=0&&vy<4){maskT[ctx][d][nt][o]=-2;continue;}
  // walk back
  vector<array<int,3>>st;int x=ux,y=uy,dd=d,c=ctx;bool lng=true;
  for(int i=0;i<7;i++){int px=x-DX[dd],py=y-DY[dd];if(px<0||px>3||py<0||py>3){lng=false;break;}st.push_back({px,py,dd});x=px;y=py;if(i<6){int t=c%3;c/=3;dd=t==0?dd:t==1?(dd+3)%4:(dd+1)%4;}}
  if(lng){maskT[ctx][d][nt][o]=-1;continue;}
  bool wallR[4][4]={},wallD[4][4]={};int side[3][3]={};auto setc=[&](int cx,int cy,int v){if(cx>=0&&cx<3&&cy>=0&&cy<3)side[cy][cx]=v;};
  for(auto&e:st){int px=e[0],py=e[1];if(e[2]==0){setc(px,py-1,1);setc(px,py,2);if(py>0&&py<3)wallD[py-1][px]=1;}
   else if(e[2]==2){setc(px-1,py,1);setc(px-1,py-1,2);if(py>0&&py<3)wallD[py-1][px-1]=1;}
   else if(e[2]==1){setc(px-1,py-1,1);setc(px,py-1,2);if(px>0&&px<3)wallR[py-1][px-1]=1;}
   else {setc(px,py,1);setc(px-1,py,2);if(px>0&&px<3)wallR[py][px-1]=1;}}
  for(int it=0;it<9;it++)for(int a=0;a<3;a++)for(int b=0;b<3;b++){if(side[a][b])continue;
    if(b>0&&!wallR[a][b-1]&&side[a][b-1])side[a][b]=side[a][b-1];else if(b<2&&!wallR[a][b]&&side[a][b+1])side[a][b]=side[a][b+1];
    else if(a>0&&!wallD[a-1][b]&&side[a-1][b])side[a][b]=side[a-1][b];else if(a<2&&!wallD[a][b]&&side[a+1][b])side[a][b]=side[a+1][b];}
  int m=0;for(int a=0;a<3;a++)for(int b=0;b<3;b++)if(side[a][b]==1)m|=1<<(a*3+b);maskT[ctx][d][nt][o]=m;}
 vector<int>win(H*W);for(int r=1;r<H-1;r++)for(int c=1;c<W-1;c++){int m=0;for(int a=0;a<3;a++)for(int b=0;b<3;b++)if(G[r-1+a][c-1+b]=='1')m|=1<<(a*3+b);win[r*W+c]=m;}
 int VX=W+1,VY=H+1;size_t NS=(size_t)VX*VY*4*CT;vector<float>D(NS);vector<int>P(NS);
 int ry=pr+ph/2; // ray: vertical edges between vertex rows ry+1 -> ry, x>=pc+pw
 auto id=[&](int x,int y,int d,int c){return (((size_t)y*VX+x)*4+d)*CT+c;};
 auto onray=[&](int x,int y,int nd){return (nd==1&&y==ry+1&&x>=pc+pw)||(nd==3&&y==ry&&x>=pc+pw);};
 long relax=0;unordered_set<int> ban;double GAP=1.0;vector<pair<int,int>>*rec=nullptr;
 auto step=[&](size_t s,int nt,size_t&t,float&w,bool&ray){int c=s%CT,d=s/CT%4;size_t v=s/CT/4;int x=v%VX,y=v/VX;int nd=nt==0?d:nt==1?(d+1)%4:(d+3)%4;int nx=x+DX[nd],ny=y+DY[nd];
  if(nx<4||ny<4||nx>W-4||ny>H-4)return false;
  // not through the patch
  if(nd%2==0){int cx=min(x,nx);if(cx>=pc&&cx<pc+pw&&y>pr&&y<pr+ph)return false;}else{int cy=min(y,ny);if(cy>=pr&&cy<pr+ph&&x>pc&&x<pc+pw)return false;}
  if(nt&&c%3==nt&&c/3%3==nt)return false;
  w=0.01f;
  for(int o=0;o<16;o++){int m=maskT[c][d][nt][o];if(m==-2)continue;if(m==-1)return false;if(!m||m==511)continue;int cr=y-o/4+1,cc=x-o%4+1;if(!ban.empty()&&ban.count((cr*W+cc)*512+m))return false;if(rec)rec->push_back({cr*W+cc,m});w+=costT[win[cr*W+cc]][m];}
  ray=onray(x,y,nd);if(ray&&nd==3)return false;t=id(nx,ny,nd,(c*3+nt)%CT);return true;};
 typedef pair<float,size_t> Q;
 // group of start states = set of (x, ctx range); branch and bound
 struct Gp{float lb;int x0,x1,c0,c1;bool operator<(const Gp&o)const{return lb>o.lb;}};
 float best=1e9;vector<size_t>bestPath;int runs=0;
 auto run=[&](Gp g,size_t&s0,size_t&s1,vector<size_t>*path){runs++;fill(D.begin(),D.end(),1e9f);priority_queue<Q,vector<Q>,greater<Q>>q;
  for(int x=g.x0;x<g.x1;x++)for(int c=g.c0;c<g.c1;c++){ // current vertex (x,ry), dir N; earlier steps must not cross the ray
    int xx=x,yy=ry+1,dd=1,cc=c;bool ok=true;for(int i=0;i<6;i++){int t=cc%3;cc/=3;dd=t==0?dd:t==1?(dd+3)%4:(dd+1)%4;int ax=xx-DX[dd],ay=yy-DY[dd];if(onray(ax,ay,dd)){ok=false;break;}xx=ax;yy=ay;}
    if(!ok)continue;size_t s=id(x,ry,1,c);D[s]=0;P[s]=-1;q.push({0,s});}
  while(!q.empty()){auto[dv,s]=q.top();q.pop();if(dv>D[s])continue;if(dv>=best)break;relax++;
   for(int nt=0;nt<3;nt++){size_t t;float w;bool ray;if(!step(s,nt,t,w,ray))continue;float nv=dv+w;
    if(ray){int x=t/CT/4%VX,c=t%CT;if(x>=g.x0&&x<g.x1&&c>=g.c0&&c<g.c1){ // candidate end, keep the best
       static float bv;static size_t be,bp;static int br=-1;if(br!=runs){br=runs;bv=1e9;}if(nv<bv){bv=nv;be=t;bp=s;s1=be;s0=bp;}q.push({nv,NS+bp*0});D.push_back(0);D.pop_back();
       // settle when popped value reaches bv: handled below
       g.lb=min(g.lb<0?1e9f:g.lb,bv);} continue;}
    if(nv<D[t]){D[t]=nv;P[t]=(int)(s-(size_t)0>INT_MAX?0:s);q.push({nv,t});}}
   while(!q.empty()&&q.top().second>=NS){float v=q.top().first;q.pop();vector<size_t>p={s1};size_t z=s0;while(true){p.push_back(z);if(P[z]==-1)break;z=(size_t)P[z];}reverse(p.begin(),p.end());*path=p;return v;}
  }return 1e9f;};
 if(NS>=INT_MAX){puts("too big");return 1;}
 int rounds=0;bool late=false;for(;rounds<60;rounds++){best=1e9;bestPath.clear();
 int xr0=pc+pw,xr1=W-4;priority_queue<Gp>q;auto eval=[&](Gp g){size_t a,b;vector<size_t>p;g.lb=-1;float v=run(g,a,b,&p);if(v>=best)return;if(p[0]==p.back()){best=v;bestPath=p;return;}g.lb=v;q.push(g);};
 eval({-1,xr0,xr1,0,CT});auto T0=chrono::steady_clock::now();
 while(!q.empty()){Gp g=q.top();q.pop();if(g.lb>=best-GAP)break;if(chrono::duration<double>(chrono::steady_clock::now()-T0).count()>TL){late=true;break;}
  if(g.x1-g.x0>1){int m=(g.x0+g.x1)/2;eval({0,g.x0,m,g.c0,g.c1});eval({0,m,g.x1,g.c0,g.c1});}else{int n=g.c1-g.c0;if(n%3==0){for(int i=0;i<3;i++)eval({0,g.x0,g.x1,g.c0+i*n/3,g.c0+(i+1)*n/3});}else if(n>1){for(int i=g.c0;i<g.c1;i++)eval({0,g.x0,g.x1,i,i+1});}}}
 if(best>=1e9)break;
 // replay, and compare each window with the truth
 vector<pair<int,int>>got;rec=&got;for(size_t i=0;i+1<bestPath.size();i++){for(int nt=0;nt<3;nt++){size_t t;float w;bool ray;size_t n0=got.size();if(step(bestPath[i],nt,t,w,ray)&&t==bestPath[i+1])break;got.resize(n0);}}rec=nullptr;
 vector<char>in(H*W);set<pair<int,int>>ve;for(size_t i=0;i+1<bestPath.size();i++){int v=bestPath[i]/CT/4,u=bestPath[i+1]/CT/4;if(v%VX==u%VX){pair<int,int>e={v%VX,min(v/VX,u/VX)};if(ve.count(e))ve.erase(e);else ve.insert(e);}}
 for(int r=0;r<H;r++){bool z=false;for(int c=0;c<W;c++){if(ve.count({c,r}))z=!z;in[r*W+c]=z;}}
 map<int,float>sum;map<int,vector<int>>ms;for(auto&g:got){sum[g.first]+=costT[win[g.first]][g.second];ms[g.first].push_back(g.second);}
 int nb=0;for(int r=1;r<H-1;r++)for(int c=1;c<W-1;c++){int m=0;for(int a=0;a<3;a++)for(int b=0;b<3;b++)if(in[(r-1+a)*W+c-1+b])m|=1<<(a*3+b);float t=costT[win[r*W+c]][m];int w=r*W+c;if(t>sum[w]+.5&&ms.count(w)){nb++;for(int x:ms[w])ban.insert(w*512+x);}}
 if(!nb)break;}
 if(late)puts("timeout");
 fprintf(stderr,"redone %d times\n",rounds);
 if(best>=1e9){puts("none");return 0;}
 printf("cost %.2f\n",best);for(auto s:bestPath){size_t v=s/CT/4;printf("%d %d ",(int)(v%VX),(int)(v/VX));}puts("");}
