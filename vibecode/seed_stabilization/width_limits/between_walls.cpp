// Smallest automaton for seeds that can be continued J rows down between walls: nothing may ever be alive outside the seed's columns.
//   g++ -std=c++17 -O3 -march=native -DJ=5 between_walls.cpp -o between_walls
//   ./between_walls OUT        about 8 minutes and 1 GB for J = 5
// OUT: number of states, start state; then for each state 4 transitions (-1 = impossible) and 1 = accept.
// The start state is reached after two blank columns.  Feed the seed's digits (A live + 2 x B live), then 0 0, and look at accept.
// Also prints how many seeds of each width there are, to compare with ../../wall_census/.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;typedef unsigned long long U;
#ifndef J
#define J 5
#endif
const int C=1<<J;
int main(int ac,char**av){if(ac<2){puts("usage: between_walls OUT");return 1;}
 auto stab=[&](int a,int b,int c){for(int i=1;i<=J;i++){int m=__builtin_popcount(a>>(i-1)&7)+__builtin_popcount(c>>(i-1)&7)+(b>>(i-1)&1)+(b>>(i+1)&1);bool l=b>>i&1;if(l!=(m==3||(m==2&&l)))return false;}return true;};// rows B,1..J-1
 vector<vector<vector<int>>>nx(64,vector<vector<int>>(C*C));for(int t=0;t<64;t++)for(int x=0;x<C;x++)for(int y=0;y<C;y++)for(int z=0;z<C;z++)if(stab((t&3)|x<<2,(t>>2&3)|y<<2,(t>>4)|z<<2))nx[t][x*C+y].push_back(y*C+z);
 // slices that can still reach the right wall
 vector<vector<char>>co(16,vector<char>(C*C,0));co[0][0]=1;for(bool ch=true;ch;){ch=false;for(int t=0;t<64;t++)for(int u=0;u<C*C;u++)if(!co[t&15][u])for(int v:nx[t][u])if(co[t>>2][v]){co[t&15][u]=1;ch=true;break;}}
 for(int t=0;t<64;t++)for(auto&v:nx[t])v.erase(remove_if(v.begin(),v.end(),[&](int z){return !co[t>>2][z];}),v.end());
 const int W=C*C/64;unordered_map<string,int>H;vector<const string*>S;vector<char>cl;vector<int>T;auto add=[&](const string&s,int c){string k=s;k+=(char)c;auto r=H.emplace(k,(int)S.size());if(r.second){S.push_back(&r.first->first);cl.push_back(c);}return r.first->second;};
 string s0(W*8,0);((U*)s0.data())[0]=1;add(s0,0);
 for(size_t i=0;i<S.size();i++){for(int a=0;a<4;a++){int t=cl[i]|a<<4;string o(W*8,0);U*q=(U*)o.data();const U*p=(const U*)S[i]->data();bool any=false;for(int w=0;w<W;w++){U v=p[w];while(v){int j=w*64+__builtin_ctzll(v);v&=v-1;for(int z:nx[t][j])q[z>>6]|=1ull<<(z&63),any=true;}}T.push_back(any?add(o,t>>2):-1);}}
 int n=S.size();vector<char>acc(n);for(int i=0;i<n;i++)acc[i]=cl[i]==0&&(((const U*)S[i]->data())[0]&1);
 vector<int>g(n);for(int i=0;i<n;i++)g[i]=cl[i]*2+acc[i];int k=0;for(;;){unordered_map<string,int>m;vector<int>h(n);for(int i=0;i<n;i++){int e[5]={g[i],0,0,0,0};for(int a=0;a<4;a++)e[a+1]=T[4*i+a]<0?-1:g[T[4*i+a]];h[i]=m.emplace(string((char*)e,20),(int)m.size()).first->second;}int nk=m.size();g.swap(h);if(nk==k)break;k=nk;}
 vector<int>r(k,-1);for(int i=n-1;i>=0;i--)r[g[i]]=i;FILE*f=fopen(av[1],"w");fprintf(f,"%d %d\n",k,g[0]);for(int j=0;j<k;j++){for(int a=0;a<4;a++){int z=T[4*r[j]+a];fprintf(f,"%d ",z<0?-1:g[z]);}fprintf(f,"%d\n",acc[r[j]]);}fclose(f);
 printf("J=%d: %d sets, %d after merging; seeds that last %d rows:",J,n,k,J);vector<double>x(n,0),y;x[0]=1;for(int w=0;w<=18;w++){double c=0;for(int i=0;i<n;i++)if(x[i]){int q=T[4*i];q=q<0?-1:T[4*q];if(q>=0&&acc[q])c+=x[i];}if(w>=2)printf(" %d:%.0f",w,c);y.assign(n,0);for(int i=0;i<n;i++)if(x[i])for(int a=0;a<4;a++)if(T[4*i+a]>=0)y[T[4*i+a]]+=x[i];x.swap(y);}puts("");}
