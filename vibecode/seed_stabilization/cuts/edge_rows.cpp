// Can every straight edge of every exactly-4 pattern be finished in K rows, at any length?
//   g++ -O3 -march=native -fopenmp -std=c++17 -DK=6 edge_rows.cpp -o edge_rows
//   ./edge_rows 220 [seconds]            ./edge_rows 112 [seconds] N    (leaves out edges with an S-Y chain of N skews)
// Reads the edge column by column and keeps the set of borders still possible. Only the smallest sets are kept,
// since a larger set can never fail before a smaller one.
#include <bits/stdc++.h>
using namespace std;
#ifndef K
#define K 4
#endif
const int C=1<<K,N=C*C; typedef bitset<N> B; // index l*C+m : free cells of last two columns
struct Nd{B s;int a,b,g,h,par,ab;bool dead=false;};
int cells(int ab,int x){return ab|x<<2;} // bit0 = A, bit1 = B, bits 2.. free rows
bool okc(int l,int m,int r){for(int i=1;i<K+3;i++){auto t=[&](int c){return (c>>(i-1)&1)+(c>>i&1)+(c>>(i+1)&1);};
 int n=t(l)+t(r)+(m>>(i-1)&1)+(m>>(i+1)&1);if(m>>i&1){if(n<2||n>3)return 0;}else if(n==3)return 0;}return 1;}

int NS=4;
const char*SS[3][3]={{"...",".oo","oo."},{"oo.","...",".oo"},{".oo","oo.","..."}};
const char*YY[3][3]={{"..o",".o.","oo."},{"oo.","..o",".o."},{".o.","oo.","..o"}};
int colOf(int m,int t,int i,int j){const char*(*P)[3]=t?YY:SS;int c=m?2-j:j;return (P[i][0][c]=='o')|(P[i][1][c]=='o')<<1;}
// hypothesis: m mirror, t type, i index, j columns already read of this part (0..2 -> next j) ; value = S count so far
typedef array<signed char,36> H; // m*18+t*9+i*3+j : j = columns already read; -1 = off
map<H,int> hid; vector<H> hv; int H_id(const H&h){auto it=hid.find(h);if(it!=hid.end())return it->second;int k=hv.size();hid[h]=k;hv.push_back(h);return k;}
H startH(){H h;h.fill(-1);for(int m=0;m<2;m++)for(int t=0;t<2;t++)for(int i=0;i<3;i++)h[m*18+t*9+i*3]=0;return h;}
// returns -1 when a chain of NS skews is completed
int nextH(int id,int ab){H h=hv[id],n;n.fill(-1);auto up=[&](int k,int v){if(v>n[k])n[k]=v;};bool bad=false;
 for(int m=0;m<2;m++)for(int t=0;t<2;t++)for(int i=0;i<3;i++)for(int j=0;j<3;j++){int v=h[m*18+t*9+i*3+j];if(v<0||colOf(m,t,i,j)!=ab)continue;
  if(j<2){up(m*18+t*9+i*3+j+1,v);continue;}
  int c=v+(t==0);if(c>=NS){bad=true;continue;}
  if(!m){int e=t?i:(i+1)%3;up(e*3,c);up(9+e*3,c);}          // Yi* Si then i+1
  else {if(t==0){up(18+9+i*3,c);up(18+(i+2)%3*3,c);}else{up(18+9+i*3,c);up(18+(i+2)%3*3,c);}}} // mirrored, read backwards
 H s=startH();for(int k=0;k<36;k++)if(s[k]==0&&n[k]<0)n[k]=0;
 return bad?-1:H_id(n);}
int main(int c,char**v){string kind=v[1];double lim=c>2?atof(v[2]):500;
 vector<vector<int>> cls; vector<int>P1={0,1,2},P2={1,2,3},Z={0};
 if(kind=="112")cls={P1,P1,P2};else cls={P2,P2,Z};
 // trans[a][b][r][l*C+m] -> mask of next columns
 static vector<bitset<C>> tr[4][4][4];
 #pragma omp parallel for collapse(3)
 for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int r=0;r<4;r++){tr[a][b][r].resize(N);for(int l=0;l<C;l++)for(int m=0;m<C;m++)for(int x=0;x<C;x++)if(okc(cells(a,l),cells(b,m),cells(r,x)))tr[a][b][r][l*C+m][x]=1;}
 vector<Nd> q; NS=c>3?atoi(v[3]):99;H_id(startH());map<array<int,4>,vector<int>> live; long sub=0;
 auto add=[&](B s,int a,int b,int g,int h,int par,int ab){auto&L=live[{a,b,g,h}];for(int i:L)if((q[i].s&~s).none()){sub++;return;}
  vector<int>k;for(int i:L){if((s&~q[i].s).none())q[i].dead=true;else k.push_back(i);}k.push_back(q.size());L=k;q.push_back({s,a,b,g,h,par,ab});};
 for(int g=0;g<3;g++)for(int a:cls[g])for(int b:cls[(g+1)%3]){B s;s.set();int h=nextH(nextH(0,a),b);add(s,a,b,(g+2)%3,h,-1,-1);}
 auto t0=chrono::steady_clock::now();
 for(size_t i=0;i<q.size();i++){if(q[i].dead)continue;
  if(i%2000==0&&chrono::duration<double>(chrono::steady_clock::now()-t0).count()>lim){long al=0;for(auto&[x,L]:live)al+=L.size();printf("[no chain of %d skews] kind %s, %d rows: out of time after %zu states, %ld live, %zu waiting\n",NS,v[1],K,i,al,q.size()-i);return 0;}
  B s=q[i].s;int a=q[i].a,b=q[i].b,g=q[i].g;
  for(int r:cls[g]){int h=nextH(q[i].h,r);if(h<0)continue;B t;auto&T=tr[a][b][r];for(int j=s._Find_first();j<N;j=s._Find_next(j)){int m=j%C;auto&M=T[j];for(int x=M._Find_first();x<C;x=M._Find_next(x))t[m*C+x]=1;}
   if(t.none()){vector<int>w={r};int p=i;while(q[p].par>=0){w.push_back(q[p].ab);p=q[p].par;}w.push_back(q[p].b);w.push_back(q[p].a);reverse(w.begin(),w.end());
    printf("[no chain of %d skews] kind %s, %d rows: FAILS, %zu columns: ",NS,v[1],K,w.size());for(int x:w)putchar(".o"[x&1]);printf(" / ");for(int x:w)putchar(".o"[x>>1]);puts("");return 0;}
   add(t,b,r,(g+1)%3,h,i,r);}
 }
 long al=0;for(auto&[x,L]:live)al+=L.size();printf("[no chain of %d skews] kind %s, %d rows: ALWAYS POSSIBLE for every length (PROVED); %ld worst sets kept, %zu made\n",NS,v[1],K,al,q.size());}
