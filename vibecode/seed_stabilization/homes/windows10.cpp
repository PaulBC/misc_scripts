// Writes windows10.txt: every 10-column seed window that can be finished within 5 rows, with its sides open.
// One digit per column: (A live) + 2 x (B live).  Row A is not checked.
#include <cstdio>
#include <string>
#include <vector>
using namespace std;
// Is the middle column stable, from row B down?  A column is an int: bit 0 = row A, bit 1 = row B, bit 1+i = row i.
static bool fits(int l,int m,int r){for(int y=1;y<=7;y++){int n=0;for(int k=-1;k<=1;k++){n+=(l>>(y+k))&1;n+=(r>>(y+k))&1;if(k)n+=(m>>(y+k))&1;}if((m>>y)&1?(n<2||n>3):n==3)return false;}return true;}
int main(){
{FILE*f=fopen("windows10.txt","w");static vector<int>nx[1<<14];for(int l=0;l<128;l++)for(int m=0;m<128;m++)for(int r=0;r<128;r++)if(fits(l,m,r))nx[l<<7|m].push_back(r);long n=0;string w;vector<char>mark(1<<14,0);
  auto go=[&](auto&&self,const vector<int>&s)->void{if(w.size()==10){fprintf(f,"%s\n",w.c_str());n++;return;}for(int d=0;d<4;d++){vector<int>o;for(int p:s)for(int r:nx[p])if((r&3)==d){int t=(p&127)<<7|r;if(!mark[t]){mark[t]=1;o.push_back(t);}}for(int t:o)mark[t]=0;if(o.empty())continue;w+=char(48+d);self(self,o);w.pop_back();}};
  for(int c=0;c<16;c++){vector<int>s;for(int x=0;x<32;x++)for(int y=0;y<32;y++)s.push_back(((c&3)|x<<2)<<7|((c>>2)|y<<2));w={char(48+(c&3)),char(48+(c>>2))};go(go,s);}
  fclose(f);printf("windows10.txt: %ld windows\n",n);fflush(stdout);}
}
