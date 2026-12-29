/* Looks for glider dividers made of a queen bee shuttle and one or two small objects. See README.md. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "tile.h"
typedef uint64_t U; typedef unsigned __int128 R;           /* one bitmap row, 128 cells */
typedef struct{R r[128];}BM; typedef struct{int n;Tile t[70];}St; typedef struct{int n;signed char x[24],y[24];}Ob;
#define BASE 2048
#define ONE ((R)1)
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
static uint32_t rs=12345;static uint32_t rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return rs;}
static void addc(St*s,int x,int y){uint32_t p=((uint32_t)(BASE+(y>>3))<<16)|(BASE+(x>>3));int i=s->n;while(i>0&&s->t[i-1].pos>p)i--;
 U b=1ULL<<(((y&7)<<3)|(x&7));if(i>0&&s->t[i-1].pos==p){s->t[i-1].v|=b;return;}memmove(s->t+i+1,s->t+i,(s->n-i)*sizeof(Tile));s->t[i].pos=p;s->t[i].v=b;s->n++;}
static void addo(St*s,const Ob*o,int X,int Y){for(int i=0;i<o->n;i++)addc(s,o->x[i]+X,o->y[i]+Y);}
static int eq(const St*a,const St*b){if(a->n!=b->n)return 0;for(int i=0;i<a->n;i++)if(a->t[i].pos!=b->t[i].pos||a->t[i].v!=b->t[i].v)return 0;return 1;}
static int popn(const St*a){int n=0;for(int i=0;i<a->n;i++)n+=__builtin_popcountll(a->t[i].v);return n;}
static void tobm(const Tile*t,int n,int off,BM*b){memset(b,0,sizeof*b);for(int i=0;i<n;i++){int tx=((int)(t[i].pos&65535)-BASE)*8+off,ty=((int)(t[i].pos>>16)-BASE)*8+off;if(tx<0||tx>120||ty<0||ty>120)continue;for(int r=0;r<8;r++)b->r[ty+r]|=(R)((t[i].v>>(8*r))&255)<<tx;}}
static void dil(const BM*a,BM*o){R p=0;BM h;for(int y=0;y<128;y++)h.r[y]=a->r[y]|(a->r[y]<<1)|(a->r[y]>>1);for(int y=0;y<128;y++)o->r[y]=h.r[y]|(y?h.r[y-1]:0)|(y<127?h.r[y+1]:0);}
static int hit(const Ob*o,int X,int Y,const BM*b){for(int i=0;i<o->n;i++)if(b->r[o->y[i]+Y]>>(o->x[i]+X)&1)return 1;return 0;}
static BM ph[30],env,env1,env2;static R lo;
#define X0 24
#define X1 104
/* drop whole clusters that have left the neighbourhood; returns number dropped, or -1 on overflow */
static int sweep(St*s){int out=0;unsigned char lab[70]={0};
 for(int i=0;i<s->n;i++)if(!lab[i]){int q[70],h=0,e=0,in=0;lab[i]=1;q[e++]=i;while(h<e){int a=q[h++];int ax=s->t[a].pos&65535,ay=s->t[a].pos>>16;int cx=(ax-BASE)*8,cy=(ay-BASE)*8;if(cx+7>=X0&&cx<=X1&&cy+7>=X0&&cy<=X1)in=1;
   for(int b=0;b<s->n;b++)if(!lab[b]){int bx=s->t[b].pos&65535,by=s->t[b].pos>>16;if(abs(ax-bx)<=1&&abs(ay-by)<=1){lab[b]=1;q[e++]=b;}}}
  if(!in){out++;for(int j=0;j<e;j++)lab[q[j]]=2;}}
 if(out){int m=0;for(int i=0;i<s->n;i++)if(lab[i]!=2)s->t[m++]=s->t[i];s->n=m;}return out;}
/* fire g at s, run 120 generations. act (optional) collects every cell that differs from the idle shuttle */
static int shot(St*s,const Ob*g,int k,BM*act){static __thread Tile a[600],b[600];addo(s,g,0,0);int n=s->n;memcpy(a,s->t,n*sizeof(Tile));
 if(!act){for(int i=0;i<15;i++){n=pass(a,n,b,4,0);if(n>140)return-1;n=pass(b,n,a,4,TY+1);if(n>140||!n)return-1;if(i==7&&n>55)return-1;}}
 else{BM c;for(int i=0;i<120;i++){if(i&1)n=pass(b,n,a,1,TY+1);else n=pass(a,n,b,1,0);if(n>140||!n)return-1;tobm(i&1?a:b,n,i&1?0:4,&c);const BM*I=&ph[(k+i+1)%30];for(int y=0;y<128;y++)act->r[y]|=c.r[y]^I->r[y];}}
 if(n>69)return-1;s->n=n;memcpy(s->t,a,n*sizeof(Tile));return sweep(s);}
static int alive(const St*s,int k){BM b;tobm(s->t,s->n,0,&b);for(int y=50;y<78;y++)if((b.r[y]&env1.r[y])!=ph[k].r[y])return 0;return 1;}
static Ob OB[64];static int nob,obt[64];
static void mk(const char*p,int type){int s0=nob;for(int m=0;m<8;m++){Ob o;o.n=0;int x=0,y=0;for(const char*q=p;*q;q++){if(*q=='/'){y++;x=0;continue;}if(*q=='o'){int X=x,Y=y;if(m&1)X=-X;if(m&2)Y=-Y;if(m&4){int t=X;X=Y;Y=t;}o.x[o.n]=X;o.y[o.n++]=Y;}x++;}
  int mx=99,my=99;for(int i=0;i<o.n;i++){if(o.x[i]<mx)mx=o.x[i];if(o.y[i]<my)my=o.y[i];}U key=0;for(int i=0;i<o.n;i++){o.x[i]-=mx;o.y[i]-=my;key|=1ULL<<(o.y[i]*8+o.x[i]);}
  int d=0;for(int j=s0;j<nob;j++){U k2=0;for(int i=0;i<OB[j].n;i++)k2|=1ULL<<(OB[j].y[i]*8+OB[j].x[i]);if(k2==key)d=1;}if(!d){obt[nob]=type;OB[nob++]=o;}}}
/* glider D on a lane through (cx,cy)+l, backed off until clear of m2 */
static int aim(Ob*g,int D,int cx,int cy,int l,const BM*m2){static const int gx[5]={1,2,0,1,2},gy[5]={0,1,2,2,2};int sx=D&1?-1:1,sy=D&2?-1:1;g->n=5;int last=0;
 for(int b=45;b>-45;b--){Ob h;h.n=5;int o=0;for(int i=0;i<5;i++){int x=cx+l-sx*b+sx*(gx[i]-1),y=cy-sy*b+sy*(gy[i]-1);if(x<1||y<1||x>126||y>126){o=1;break;}h.x[i]=x;h.y[i]=y;}if(o){if(last)return 0;continue;}
  if(hit(&h,0,0,m2))return last;*g=h;last=1;}return 0;}
typedef struct{St s;Ob g;short k;}Base;static Base*bs;static long nb,capb;
static long runs,found;static FILE*out;
static void dump(const char*tag,const St*s,const Ob*g,int k,int st,int L,int outs,int extra){fprintf(out,"%s %d %d %d %d |",tag,st,L,outs,extra);for(int i=0;i<s->n;i++)for(int b=0;b<64;b++)if(s->t[i].v>>b&1)fprintf(out," %d,%d",((int)(s->t[i].pos&65535)-BASE)*8+(b&7),((int)(s->t[i].pos>>16)-BASE)*8+(b>>3));fprintf(out," |");for(int i=0;i<5;i++)fprintf(out," %d,%d",g->x[i],g->y[i]);fputc('\n',out);}
/* fire repeatedly; returns shots survived, logs dividers */
static int chain(const St*s0,const Ob*g,int k,const char*tag,int keep){static St S[14];int E[14];S[0]=*s0;runs++;BM gb;memset(&gb,0,sizeof gb);for(int i=0;i<5;i++)gb.r[g->y[i]]|=ONE<<g->x[i];BM g2;dil(&gb,&g2);dil(&g2,&gb);
 int m;for(m=1;m<=12;m++){S[m]=S[m-1];BM c;tobm(S[m].t,S[m].n,0,&c);for(int i=0;i<5;i++)for(int y=g->y[i]-1;y<=g->y[i]+1;y++)if(c.r[y]&((R)7<<(g->x[i]-1)))return m-1;
  int e=shot(&S[m],g,k,0);if(e<0||!alive(&S[m],k))return m-1;E[m]=e;if(popn(&S[m])>110)return m-1;
  for(int j=0;j<m;j++)if(eq(&S[j],&S[m])){int L=m-j,o=0;for(int q=j+1;q<=m;q++)o+=E[q]>0;if(L>=2&&o>0&&o<L){found++;dump(tag,&S[j],g,k,j,L,o,k);}else if(L>=3){dump("silent",&S[j],g,k,j,L,o,k);}return L==1&&j==0?-1:100+m;}
 }return 50;}
int main(int c,char**v){int part=atoi(v[1]);double lim=atof(v[2]);out=fopen(v[3],"w");rs+=part*7777;
 const char*Rw[7]={".........O............",".......O.O............","......O.O.............","OO...O..O...........OO","OO....O.O...........OO",".......O.O............",".........O............"};
 St sh[30];sh[0].n=0;for(int y=0;y<7;y++)for(int x=0;x<22;x++)if(Rw[y][x]=='O')addc(&sh[0],x+53,y+60);
 {Tile a[99],b[99];int n=sh[0].n;memcpy(a,sh[0].t,n*sizeof(Tile));for(int k=0;k<60;k++){if(!(k&1)){tobm(a,n,0,&ph[k%30]);if(k<30){sh[k].n=n;memcpy(sh[k].t,a,n*sizeof(Tile));}n=pass(a,n,b,1,0);}else{tobm(b,n,4,&ph[k%30]);n=pass(b,n,a,1,TY+1);}}
  for(int k=1;k<30;k+=2){sh[k].n=0;for(int y=0;y<128;y++)for(int x=0;x<128;x++)if(ph[k].r[y]>>x&1)addc(&sh[k],x,y);}}
 for(int k=0;k<30;k++)for(int y=0;y<128;y++)env.r[y]|=ph[k].r[y];dil(&env,&env1);dil(&env1,&env2);
 mk("oo/oo",0);mk("ooo",1);mk("oo/o.o/.o",2);mk(".o/o.o/.o",3);mk(".oo/o..o/.oo",4);mk("oo/o.o/.oo",5);int n1b;mk(".oo/o..o/.o.o/..o",6);mk(".oo/o..o/o..o/.oo",7);n1b=nob;mk("oo/o./.ooo/...o",8);
 capb=4000000;bs=malloc(capb*sizeof(Base));double t0=now();long cand=0,sil=0;
 /* ---- lone shuttle ---- */
 for(int D=0;D<4;D++)for(int l=-34;l<=34;l++){Ob g;if(!aim(&g,D,64,63,l,&env2))continue;for(int k=0;k<30;k++){int r=chain(&sh[k],&g,k,"zero",1);}}
 fprintf(stderr,"lone shuttle: %ld shots, %ld dividers\n",runs,found);
 /* ---- one object ---- */
 for(int o=0;o<n1b;o++){int w=0,h=0;for(int i=0;i<OB[o].n;i++){if(OB[o].x[i]>w)w=OB[o].x[i];if(OB[o].y[i]>h)h=OB[o].y[i];}
  for(int D=0;D<4;D++)for(int l=-6;l<=6;l++){ /* what glider + object does by itself, centred at 64,64 */
   St a;a.n=0;addo(&a,&OB[o],64,64);BM ob,o1,o2,act;tobm(a.t,a.n,0,&ob);if(obt[o]==1){R q=ob.r[64];if(w){ob.r[63]|=ONE<<65;ob.r[65]|=ONE<<65;}else{ob.r[65]|=(R)7<<63;}}dil(&ob,&o1);dil(&o1,&o2);Ob g;if(!aim(&g,D,64+w/2,64+h/2,l,&o2))continue;
   memset(&act,0,sizeof act);{Tile p[600],q[600];St s=a;addo(&s,&g,0,0);int n=s.n;memcpy(p,s.t,n*sizeof(Tile));BM cb;for(int i=0;i<120&&n&&n<140;i++){n=i&1?pass(q,n,p,1,TY+1):pass(p,n,q,1,0);tobm(i&1?p:q,n,i&1?0:4,&cb);for(int y=0;y<128;y++)act.r[y]|=cb.r[y];}}
   BM a2;dil(&act,&a2);dil(&a2,&a2);
   for(int Y=44;Y<=82;Y++)for(int X=62;X<=84;X++){ if((X+Y*3+o)%2!=part)continue; /* right half; left half is the same 15 generations later */
     if(hit(&OB[o],X,Y,&env2))continue;int dx=X-64,dy=Y-64,t=0;for(int y=0;y<128&&!t;y++){int yy=y+dy;if(yy<0||yy>127)continue;R q=dx>=0?a2.r[y]<<dx:a2.r[y]>>-dx;if(q&env.r[yy])t=1;}if(!t)continue;
     Ob G;BM m=env2;for(int y=0;y<128;y++){int yy=y+dy;if(yy<0||yy>127)continue;m.r[yy]|=dx>=0?o2.r[y]<<dx:o2.r[y]>>-dx;}
     if(!aim(&G,D,X+w/2,Y+h/2,l,&m))continue;
     for(int k=0;k<30;k++){St s=sh[k];addo(&s,&OB[o],X,Y);cand++;int r=chain(&s,&G,k,"one",1);if(r>=1&&nb<capb){bs[nb].s=s;bs[nb].g=G;bs[nb++].k=k;}}}}}
 fprintf(stderr,"part %d one object: %ld shots, %ld dividers, %ld bases survive the first glider, %.0f s\n",part,cand,found,nb,now()-t0);fflush(out);
 /* ---- second object on the fringe of any shot in the chain ---- */
 long done=0,r2=0;while(now()-t0<lim&&nb){long i=((long)rnd()<<16^rnd())%nb;Base*b=&bs[i];done++;BM act;memset(&act,0,sizeof act);St s=b->s;BM oc;tobm(s.t,s.n,0,&oc);
  for(int q=0;q<4;q++){BM a;memset(&a,0,sizeof a);St z=s;int e=shot(&z,&b->g,b->k,&a);for(int y=0;y<128;y++)act.r[y]|=a.r[y];if(e<0||!alive(&z,b->k))break;s=z;}
  BM a2,keep;dil(&act,&a2);dil(&a2,&a2);dil(&oc,&keep);dil(&keep,&keep);for(int y=0;y<128;y++)keep.r[y]|=env2.r[y];
  BM gb;memset(&gb,0,sizeof gb);for(int j=0;j<5;j++)gb.r[b->g.y[j]]|=ONE<<b->g.x[j];dil(&gb,&gb);dil(&gb,&gb);for(int y=0;y<128;y++)keep.r[y]|=gb.r[y];
  for(int o=0;o<nob;o++){if(obt[o]==6||obt[o]==7)continue;for(int Y=34;Y<=92;Y++)for(int X=34;X<=94;X++){if((rnd()&15)||hit(&OB[o],X,Y,&keep)||!hit(&OB[o],X,Y,&a2))continue;St z=b->s;addo(&z,&OB[o],X,Y);r2++;chain(&z,&b->g,b->k,"two",0);}}}
 fprintf(stderr,"part %d two objects: %ld bases sampled, %ld placements, %ld dividers total, %.0f s\n",part,done,r2,found,now()-t0);fclose(out);}
