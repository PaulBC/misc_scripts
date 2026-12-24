// Shared by check_seeds.cpp: homes (up to 256), trip tables, and the list of allowed 10-column windows.
#pragma once
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <array>
#include <random>
#include <unordered_map>
#include <chrono>
using namespace std;typedef uint64_t u64;typedef uint32_t u32;
struct B256{u64 w[4];
 B256(){} B256(u64 x){w[0]=x;w[1]=w[2]=w[3]=0;} B256(int x){w[0]=(u64)(long long)x;w[1]=w[2]=w[3]=x<0?~0ull:0;} B256(u32 x){w[0]=x;w[1]=w[2]=w[3]=0;}
 explicit operator bool()const{return w[0]|w[1]|w[2]|w[3];} bool operator!()const{return !(w[0]|w[1]|w[2]|w[3]);}
 explicit operator u64()const{return w[0];} explicit operator u32()const{return (u32)w[0];}
 B256 operator&(const B256&o)const{B256 r;for(int i=0;i<4;i++)r.w[i]=w[i]&o.w[i];return r;}
 B256 operator|(const B256&o)const{B256 r;for(int i=0;i<4;i++)r.w[i]=w[i]|o.w[i];return r;}
 B256 operator~()const{B256 r;for(int i=0;i<4;i++)r.w[i]=~w[i];return r;}
 B256&operator&=(const B256&o){for(int i=0;i<4;i++)w[i]&=o.w[i];return*this;} B256&operator|=(const B256&o){for(int i=0;i<4;i++)w[i]|=o.w[i];return*this;}
 bool operator==(const B256&o)const{return w[0]==o.w[0]&&w[1]==o.w[1]&&w[2]==o.w[2]&&w[3]==o.w[3];}
 B256 operator<<(int s)const{B256 r;int a=s>>6,b=s&63;for(int i=3;i>=0;i--){u64 v=i-a>=0?w[i-a]<<b:0;if(b&&i-a-1>=0)v|=w[i-a-1]>>(64-b);r.w[i]=v;}return r;}
 B256 operator>>(int s)const{B256 r;int a=s>>6,b=s&63;for(int i=0;i<4;i++){u64 v=i+a<4?w[i+a]>>b:0;if(b&&i+a+1<4)v|=w[i+a+1]<<(64-b);r.w[i]=v;}return r;}
 void set(int i){w[i>>6]|=1ull<<(i&63);} bool get(int i)const{return w[i>>6]>>(i&63)&1;}
 int pop(){for(int i=0;i<4;i++)if(w[i]){int b=__builtin_ctzll(w[i]);w[i]&=w[i]-1;return i*64+b;}return -1;}
 u64 h()const{u64 x=w[0]*0x9E3779B97F4A7C15ull;x^=x>>29;x=(x^w[1])*0xBF58476D1CE4E5B9ull;x^=x>>31;x=(x^w[2])*0x9E3779B97F4A7C15ull;x^=x>>30;x=(x^w[3])*0x94D049BB133111EBull;return x^x>>32;}};
typedef B256 u128;
static int G,NS;static vector<array<int,7>>SL;static vector<u128>OV;            // per slice, per row: bit0 left, bit1 right
static vector<int>scls;static vector<int>cls[16];static u128 match_[16],leftl[4];static vector<u128>J[16];
static vector<uint8_t>okw;static vector<array<int,4>>DV;static int dst[16];
static inline u64 idx(int g,u32 a,u32 b){return (u64)b<<g|a;}
static void die(const char*m){fprintf(stderr,"%s\n",m);exit(1);}
static void loadslices(const char*fn){FILE*f=fopen(fn,"r");if(!f)die("no slices");char s[7][8];while(fscanf(f,"%s %s %s %s %s %s %s",s[0],s[1],s[2],s[3],s[4],s[5],s[6])==7){array<int,7>x;for(int r=0;r<7;r++)x[r]=(s[r][0]=='o')|(s[r][1]=='o')<<1;SL.push_back(x);}fclose(f);NS=SL.size();if(NS>256)die("too many homes");
 for(int i=0;i<16;i++)match_[i]=0;for(int i=0;i<4;i++)leftl[i]=0;
 for(int s=0;s<NS;s++){int c=SL[s][0]|SL[s][1]<<2;scls.push_back(c);cls[c].push_back(s);match_[c].set(s);leftl[(SL[s][0]&1)|(SL[s][1]&1)<<1].set(s);}
 // overlap by one column: right column of s = left column of t, and that column obeys the rule (top row unchecked)
 OV.assign(NS,u128(0));for(int s=0;s<NS;s++)for(int t=0;t<NS;t++){bool ok=true;for(int r=0;r<7;r++)if((SL[s][r]>>1)!=(SL[t][r]&1))ok=false;auto at=[&](int col,int r){if(r<0||r>6)return 0;return col==0?SL[s][r]&1:col==1?SL[s][r]>>1:SL[t][r]>>1;};
  for(int r=1;r<8&&ok;r++){int n=0;for(int d=-1;d<=1;d++)for(int k=0;k<3;k++)if(d||k!=1)n+=at(k,r+d);int v=at(1,r);if(v?(n!=2&&n!=3):n==3)ok=false;}if(ok)OV[s].set(t);}}
// tables: dir/t<g>.bin, NS*NS*4^g bytes, rows to the empty pair, 255 = not joinable
static void loadtables(const char*dir,int MD){for(int g=0;g<=G;g++){char nm[256];sprintf(nm,"%s/t%d.bin",dir,g);FILE*f=fopen(nm,"rb");if(!f)die(nm);u64 N=1ull<<(2*g);vector<uint8_t>x(N);J[g].assign(N*NS,u128(0));
  for(int s=0;s<NS;s++)for(int t=0;t<NS;t++){if(fread(x.data(),1,N,f)!=N)die("short table");for(u64 k=0;k<N;k++)if(x[k]<255&&(int)x[k]-2<=MD){u64 a=k>>g,b=k&((1ull<<g)-1);J[g][idx(g,a,b)*NS+s].set(t);}}fclose(f);}}
static long loadlang(const char*win,const char*forb){okw.assign(1<<20,0);long n=0;{FILE*f=fopen(win,"r");if(!f)die("no window list; run inputs first");char w[32];while(fscanf(f,"%31s",w)==1){u32 a=0,b=0;for(int i=0;i<10;i++){a|=(u32)((w[i]-'0')&1)<<i;b|=(u32)((w[i]-'0')>>1)<<i;}okw[a|b<<10]=1;n++;}fclose(f);}
 if(strcmp(forb,"-")){FILE*f=fopen(forb,"r");if(!f)die("no list of excluded windows");char a[64],b[64];while(fscanf(f,"%s %s%*[^\n]",a,b)==2){u32 x=0,y=0;for(int i=0;i<10;i++){x|=(u32)(a[i]=='o')<<i;y|=(u32)(b[i]=='o')<<i;}if(okw[x|y<<10]){okw[x|y<<10]=0;n--;}}fclose(f);}return n;}
