/* Collides pairs of queen bee shuttles and keeps the oscillators. See README.md. The board has a dead edge. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define S 112
typedef unsigned char u8;
static u8 s[S*S];
static void step(u8*a){
 for(int y=0;y<S;y++)for(int x=1;x<S-1;x++)s[y*S+x]=a[y*S+x-1]+a[y*S+x]+a[y*S+x+1];
 for(int y=1;y<S-1;y++){u8*p=s+(y-1)*S,*q=p+S,*r=q+S,*A=a+y*S;for(int x=1;x<S-1;x++){u8 k=p[x]+q[x]+r[x];A[x]=(k==3)|((k==4)&A[x]);}}
 // absorb anything reaching the edge
 memset(a,0,3*S);memset(a+(S-3)*S,0,3*S);for(int y=0;y<S;y++){a[y*S]=a[y*S+1]=a[y*S+2]=a[y*S+S-1]=a[y*S+S-2]=a[y*S+S-3]=0;}
}
static int pop(u8*a){int n=0;for(int i=0;i<S*S;i++)n+=a[i];return n;}
typedef struct{int n;short x[120],y[120];}P;
int main(int c,char**v){int part=atoi(v[1]);const char*fn=v[2];
 const char*R[7]={".........O............",".......O.O............","......O.O.............","OO...O..O...........OO","OO....O.O...........OO",".......O.O............",".........O............"};
 // half shuttle: left block only; let it run and record one 30-cycle beginning when the right side is clean
 static u8 a[S*S],b[S*S];memset(a,0,sizeof a);
 for(int y=0;y<7;y++)for(int x=0;x<20;x++)if(R[y][x]=='O')a[(y+50)*S+x+40]=1;
 P st[60];int ns=0;
 // find first phase: full shuttle run to know clean time
 u8 f[S*S];memset(f,0,sizeof f);for(int y=0;y<7;y++)for(int x=0;x<22;x++)if(R[y][x]=='O')f[(y+50)*S+x+40]=1;
 int best=-1,bx=999;for(int t=0;t<30;t++){int m=0;for(int y=0;y<S;y++)for(int x=0;x<60;x++)if(f[y*S+x]&&x>m)m=x;if(m<bx){bx=m;best=t;}step(f);}
 memset(f,0,sizeof f);for(int y=0;y<7;y++)for(int x=0;x<22;x++)if(R[y][x]=='O')f[(y+50)*S+x+40]=1;
 for(int t=0;t<best;t++)step(f);for(int y=0;y<S;y++)f[y*S+60]=f[y*S+61]=0; // remove right block
 memcpy(a,f,sizeof a);
 for(int t=0;t<30;t++){P*p=&st[ns++];p->n=0;for(int y=0;y<S;y++)for(int x=0;x<S;x++)if(a[y*S+x]){p->x[p->n]=x-50;p->y[p->n++]=y-53;}
  // variant without a finished egg on the right: beehive cells
  P e=*p;int k=0;for(int i=0;i<e.n;i++)if(!(e.x[i]>=5&&e.y[i]>=-2&&e.y[i]<=3&&t>=14)){e.x[k]=e.x[i];e.y[k++]=e.y[i];}
  if(k!=e.n&&k>=10&&t>=20){e.n=k;st[ns++]=e;}
  step(a);}
 if(part==0)fprintf(stderr,"clean phase %d width to %d, start states %d\n",best,bx-50,ns);
 FILE*o=fopen(fn,"w");long tried=0,kept=0;static u8 T[S*S],Q[S*S];
 for(int rot=0;rot<4;rot++)for(int dx=-12;dx<=44;dx++){ if((dx+12)%2!=part)continue;for(int dy=-34;dy<=34;dy++)for(int k=0;k<ns;k++){
  memset(a,0,sizeof a);int ox=45,oy=56,bad=0;P*p=&st[0],*q=&st[k];
  for(int i=0;i<p->n;i++)a[(p->y[i]+oy)*S+p->x[i]+ox]=1;
  for(int i=0;i<q->n&&!bad;i++){int x=q->x[i],y=q->y[i],X=rot==0?x:rot==1?-y:rot==2?-x:y,Y=rot==0?y:rot==1?x:rot==2?-y:-x;X+=ox+dx;Y+=oy+dy;
   if(X<5||Y<5||X>=S-5||Y>=S-5){bad=1;break;}
   for(int j=-1;j<2;j++)for(int l=-1;l<2;l++)if(a[(Y+j)*S+X+l]==1)bad=1;b[i]=0;T[i]=0;a[Y*S+X]=2;}
  if(bad)continue;for(int i=0;i<S*S;i++)a[i]=a[i]!=0;tried++;
  memcpy(Q,a,sizeof a);int dead=0;
  for(int t=0;t<480;t++){step(a);if(t%30==29){int n=pop(a);if(n>170||n<16){dead=1;break;}if(t>=209&&t%30==29&&t<240){}}}
  if(dead)continue;memcpy(T,a,sizeof a);int per=0;
  for(int t=1;t<=360;t++){step(a);if(t<=2&&!memcmp(a,T,sizeof a)){per=-1;break;}if(t%30==0||t<30){if(!memcmp(a,T,sizeof a)){per=t;break;}}if(t%30==0&&pop(a)>170)break;}
  if(per>=12){kept++;fprintf(o,"%d %d %d %d %d",per,rot,dx,dy,k);for(int i=0;i<S*S;i++)if(T[i])fprintf(o," %d,%d",i%S,i/S);fputc('\n',o);}
 }}
 fclose(o);fprintf(stderr,"part %d tried %ld kept %ld\n",part,tried,kept);}
