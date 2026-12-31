#include <stdint.h>
#include <string.h>
typedef unsigned __int128 u;
/* Rows are 128 bits wide. Only cells in ch may change, and cells in sl are always alive. This lets squeeze.py
   run the moving parts of a clock before their still lifes have been worked out. */
static void st(u*g,const u*ch,const u*sl,int h){static __thread u n[256];for(int y=0;y<h;y++){u a=y?g[y-1]:0,b=g[y],c=y<h-1?g[y+1]:0;u v[8]={a<<1,a,a>>1,b<<1,b>>1,c<<1,c,c>>1},s0=0,s1=0,s2=0;
 for(int i=0;i<8;i++){u k=s0&v[i];s0^=v[i];u m=s1&k;s1^=k;s2|=m;}n[y]=((s1&~s2&(s0|b))&ch[y])|sl[y];}memcpy(g,n,h*sizeof(u));}
void go(u*g,const u*ch,const u*sl,int h,long P){for(long t=0;t<P;t++)st(g,ch,sl,h);}
/* The same, and record which cells were ever on and ever off, the box of the cells in mc at each step, and for every
   cell which numbers of live neighbors in mc it ever had (nine bit planes per row in cn). */
void mv(u*g,const u*ch,const u*sl,int h,long P,u*on,u*off,u*cn,int32_t*bx,const u*mc){for(long t=0;t<P;t++){int x0=999,y0=999,x1=-1,y1=-1;
 for(int y=0;y<h;y++){on[y]|=g[y];off[y]|=~g[y];u q=g[y]&mc[y];if(q){if(y<y0)y0=y;y1=y;uint64_t lo=q,hi=q>>64;int l=lo?__builtin_ctzll(lo):64+__builtin_ctzll(hi),r=hi?127-__builtin_clzll(hi):63-__builtin_clzll(lo);if(l<x0)x0=l;if(r>x1)x1=r;}
  u a=y?g[y-1]&mc[y-1]:0,b=q,c=y<h-1?g[y+1]&mc[y+1]:0;u v[8]={a<<1,a,a>>1,b<<1,b>>1,c<<1,c,c>>1},s0=0,s1=0,s2=0,s3=0;
  for(int i=0;i<8;i++){u k=s0&v[i];s0^=v[i];u m=s1&k;s1^=k;u z=s2&m;s2^=m;s3|=z;}
  for(int k=0;k<9;k++)cn[9*y+k]|=(k&1?s0:~s0)&(k&2?s1:~s1)&(k&4?s2:~s2)&(k&8?s3:~s3);}
 bx[4*t]=x0;bx[4*t+1]=y0;bx[4*t+2]=x1;bx[4*t+3]=y1;st(g,ch,sl,h);}}
