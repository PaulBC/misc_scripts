// Lists the shortest seeds that no route through the homes can cover ("stuck" seeds), one width at a time.  Exhaustive.
//   ./check_seeds HOMES TABLES EXCLUDED|- MAXWIDTH OUT [MAXSTATES]
// HOMES: list of homes.  TABLES: directory written by trip_tables.  EXCLUDED: 10-column windows to leave out, or - for none.
// Reads windows10.txt and dfa6.txt (written by inputs) from the current directory.  OUT gets one line per stuck case: row A, row B, width, number of seeds.
//
// State = last W columns, contradiction state downward and upward, f = homes a route can have reached, and g = the same when the seed's first
// column is dropped.  If f = g the first column no longer matters, so no shortest stuck seed starts that way.  Equal states are merged and counted.
// Homes whose possible continuations are covered by another reachable home are treated as reachable too ("closure"), which merges more states.
#include "common.hpp"
#include <set>
#include <map>
static int W,MS;static vector<u128>dom[16];static vector<array<int,4>>D3;static int d3st[16];
static u64 mix(u64 x){x^=x>>31;x*=0x9E3779B97F4A7C15ull;x^=x>>29;x*=0xBF58476D1CE4E5B9ull;return x^x>>32;}
int main(int ac,char**av){auto T0=chrono::steady_clock::now();auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-T0).count();};
 if(ac<6)die("usage: check_seeds HOMES TABLES EXCLUDED|- MAXWIDTH OUT [MAXSTATES]");G=8;loadslices(av[1]);loadtables(av[2],20);long nf=loadlang("windows10.txt",av[3]);fprintf(stderr,"%d homes, %ld allowed 10-column windows\n",NS,nf);int MAXLEN=atoi(av[4]);size_t CAP=ac>6?atol(av[6]):14000000;W=G+3;if(W<10)die("G must be 7 or more");
 {FILE*f=fopen("dfa6.txt","r");int n;if(!f||fscanf(f,"%d",&n)!=1)die("dfa3");for(int i=0;i<16;i++)if(fscanf(f,"%d",&d3st[i])!=1)die("dfa3");D3.resize(n);for(auto&e:D3)if(fscanf(f,"%d %d %d %d",&e[0],&e[1],&e[2],&e[3])!=4)die("dfa3");fclose(f);}
 MS=0;for(auto&c:cls)MS=max(MS,(int)c.size());if((G+2)*MS>250)die("too many slices per class");
 const u128 ONE=1;const int GD=NS>130?min(G,8):min(G+1,9);
 for(int gc=0;gc<=GD;gc++){u64 N=1ull<<(2*gc);dom[gc].assign(N*NS,u128(0));
  #pragma omp parallel for schedule(dynamic,256)
  for(u64 k=0;k<N;k++){u32 b=k>>gc,a=k&((1u<<gc)-1);
   for(int s=0;s<NS;s++){u128 m=u128(0);bool any=false;
    if(gc>=1){u32 mk=(1u<<(gc-1))-1;any=bool(J[gc-1][idx(gc-1,a&mk,b&mk)*NS+s]&leftl[(a>>(gc-1)&1)|(b>>(gc-1)&1)<<1]);}else any=bool(OV[s]);
    for(int e=0;gc+e<=G&&!any;e++)for(u32 va=0;va<(1u<<e)&&!any;va++)for(u32 vb=0;vb<(1u<<e);vb++)if(J[gc+e][idx(gc+e,a|va<<gc,b|vb<<gc)*NS+s]){any=true;break;}
    if(!any){dom[gc][k*NS+s]=ONE<<255;continue;}
    for(int o=0;o<=gc;o++){int c;if(o==0)c=scls[s];else{u32 l0=o==1?(u32)(SL[s][0]>>1&1):(a>>(o-2)&1),l1=o==1?(u32)(SL[s][1]>>1&1):(b>>(o-2)&1);c=l0|(a>>(o-1)&1)<<1|l1<<2|(b>>(o-1)&1)<<3;}
     for(size_t q=0;q<cls[c].size();q++){int s2=cls[c][q];if(o==0&&s2==s){m|=ONE<<q;continue;}int g2=gc-o;u32 a2=a>>o,b2=b>>o;bool ok=true;if(gc==0&&(OV[s]&~OV[s2]))ok=false;
      if(gc>=1){u32 mk=(1u<<(gc-1))-1;u128 L=leftl[(a>>(gc-1)&1)|(b>>(gc-1)&1)<<1];u128 r=J[gc-1][idx(gc-1,a&mk,b&mk)*NS+s]&L;u128 r2=u128(0);if(g2>=1){u32 mk2=(1u<<(g2-1))-1;r2=J[g2-1][idx(g2-1,a2&mk2,b2&mk2)*NS+s2];}if(r&~r2)ok=false;}
      for(int e=0;gc+e<=G&&ok;e++){for(u32 va=0;va<(1u<<e)&&ok;va++)for(u32 vb=0;vb<(1u<<e);vb++){u128 r=J[gc+e][idx(gc+e,a|va<<gc,b|vb<<gc)*NS+s];if(r&~J[g2+e][idx(g2+e,a2|va<<g2,b2|vb<<g2)*NS+s2]){ok=false;break;}}}
      if(ok)m|=ONE<<(MS*o+q);}}
    dom[gc][k*NS+s]=m;}}}
 fprintf(stderr,"tables ready %.0fs\n",el());
 const u64 M=(1ull<<W)-1;const int FS=MS*(G+2);u128 FM=u128(0);for(int i=0;i<FS;i++)FM.set(i);const u32 SM=(1u<<MS)-1;
 // closure: all cuts whose abilities are covered by a member of f (members that can never join anything are dropped)
 auto closure=[&](u32 a,u32 b,u128 f){u128 r=u128(0);for(int i=0;i<=G+1;i++){int gc=G+1-i;u32 mk=(1u<<gc)-1;int c=(a>>i&3)|(b>>i&3)<<2;int n=cls[c].size();if(!n)continue;
   if(gc>GD){u32 fi=(u32)(f>>(MS*i))&SM;if(!fi)continue;if(gc==G+1){u32 mk1=(1u<<G)-1;u32 aa=a>>(i+2)&mk1,bb=b>>(i+2)&mk1;u128 L=leftl[(a>>(W-1)&1)|(b>>(W-1)&1)<<1];for(int q=0;q<n;q++)if(fi>>q&1)if(!(J[G][idx(G,aa,bb)*NS+cls[c][q]]&L))fi&=~(1u<<q);}r|=(u128)fi<<(MS*i);continue;}
   u128 fs=(f&FM)>>(MS*i);if(!fs)break;const u128*row=&dom[gc][idx(gc,a>>(i+2)&mk,b>>(i+2)&mk)*NS];for(int q=0;q<n;q++){u128 m=row[cls[c][q]];if(!(m>>255)&&(m&fs))r|=ONE<<(MS*i+q);}}return r;};

 // Minimal stuck words, shortest first. State: last W letters, viability state, f = closure of the cuts reachable for the word w,
 // g = the same for w without its first column. f==g means the first column no longer matters, so no minimal word starts this way.
 // Words with the same state are merged and counted.
 const int sw[4]={0,2,1,3};const int QS=2*W+19;const u64 QM=(1u<<19)-1;
 struct St{u128 f,g;u64 kq,cnt;u32 par;};vector<St>cur,nxt;
 auto stepf=[&](u32 a,u32 b,u128 f){u128 tm=u128(0);for(int i=0;i<=G;i++){u32 fi=(u32)(f>>(MS*i))&SM;if(!fi)continue;int h=G-i;u32 mk=(1u<<h)-1;const u128*row=&J[h][idx(h,a>>(i+2)&mk,b>>(i+2)&mk)*NS];int c=(a>>i&3)|(b>>i&3)<<2;while(fi){int s=__builtin_ctz(fi);fi&=fi-1;tm|=row[cls[c][s]];}}{u32 fi=(u32)(f>>(MS*(G+1)))&SM;int c=(a>>(G+1)&3)|(b>>(G+1)&3)<<2;while(fi){int s=__builtin_ctz(fi);fi&=fi-1;tm|=OV[cls[c][s]];}}return tm;};
 auto adv=[&](u32 a2,u32 b2,u128 f,u128 tm){int c=(a2>>(W-2)&3)|(b2>>(W-2)&3)<<2;u128 f2=(f>>MS)&FM;for(size_t s=0;s<cls[c].size();s++)if(tm.get(cls[c][s]))f2|=ONE<<(MS*(G+1)+s);return closure(a2,b2,f2);};
 auto fullset=[&](u32 a,u32 b){u128 f=u128(0);for(int i=0;i<=G+1;i++){int c=(a>>i&3)|(b>>i&3)<<2;for(size_t s=0;s<cls[c].size();s++)f|=ONE<<(MS*i+s);}return closure(a,b,f);};
 for(u64 k=0;k<1ull<<(2*W);k++){u32 a=k&M,b=k>>W;bool ok=true;for(int i=0;i+10<=W&&ok;i++)ok=okw[(a>>i&1023)|(b>>i&1023)<<10];if(!ok)continue;auto l=[&](int i){return (a>>i&1)|(b>>i&1)<<1;};int q=d3st[l(0)|l(1)<<2];for(int i=2;i<W&&q>=0;i++)q=D3[q][l(i)];if(q<0)continue;int u=d3st[sw[l(0)]|sw[l(1)]<<2];for(int i=2;i<W&&u>=0;i++)u=D3[u][sw[l(i)]];if(u<0)continue;
  u128 f=fullset(a,b);if(!f){printf("stuck at start\n");continue;}cur.push_back({f,u128(0),k|(u64)q<<(2*W)|(u64)u<<QS,1,~0u});}
 fprintf(stderr,"length %d: %zu words, %.0fs\n",W,cur.size(),el());
 FILE*o=fopen(av[5],"w");vector<vector<u32>>PP;vector<vector<uint8_t>>PL;vector<u64>first;for(auto&s:cur)first.push_back(s.kq&((1ull<<(2*W))-1));
 vector<u32>ht;u64 tot=0;printf("%6s %14s %14s %12s\n","width","shortest stuck","still open","states");
 for(int n=W+1;n<=MAXLEN&&!cur.empty();n++){nxt.clear();u64 hs=1<<20;ht.assign(hs,~0u);u64 stuck=0,open=0;size_t reps=0;bool cap=false;
  const size_t BL=1<<18;struct R{u128 f,g;u64 kq;u32 id;uint8_t x,k;};
  for(size_t base=0;base<cur.size()&&!cap;base+=BL){size_t e=min(cur.size(),base+BL);vector<R>out((e-base)*4);
   #pragma omp parallel for schedule(dynamic,512)
   for(size_t id=base;id<e;id++){auto&s=cur[id];u32 a=s.kq&M,b=s.kq>>W&M;int q=s.kq>>(2*W)&QM,uq=s.kq>>QS;u128 tf=stepf(a,b,s.f),tg=n==W+1?u128(0):stepf(a,b,s.g);
    for(int x=0;x<4;x++){R&r=out[(id-base)*4+x];r.k=0;int q2=D3[q][x],u2=D3[uq][sw[x]];if(q2<0||u2<0)continue;u32 a2=a>>1|(u32)(x&1)<<(W-1),b2=b>>1|(u32)(x>>1)<<(W-1);if(!okw[(a2>>(W-10))|(b2>>(W-10))<<10])continue;
     r.f=adv(a2,b2,s.f,tf);r.g=n==W+1?fullset(a2,b2):adv(a2,b2,s.g,tg);if(r.f==r.g)continue;r.kq=(u64)a2|(u64)b2<<W|(u64)q2<<(2*W)|(u64)u2<<QS;r.id=id;r.x=x;r.k=r.f?1:2;}}
   for(auto&r:out)if(r.k){u64 c=cur[r.id].cnt;if(r.k==2){stuck+=c;reps++;
      string A,B;auto p=[&](int l){A+=l&1?'o':'.';B+=l>>1?'o':'.';};p(r.x);u32 i=r.id;for(int t=(int)PP.size()-1;t>=0;t--){p(PL[t][i]);i=PP[t][i];}u64 k=first[i];for(int c2=W-1;c2>=0;c2--)p((k>>c2&1)|(k>>(W+c2)&1)<<1);reverse(A.begin(),A.end());reverse(B.begin(),B.end());fprintf(o,"%s %s %d %llu\n",A.c_str(),B.c_str(),n,(unsigned long long)c);continue;}
     open+=c;u64 h=mix(r.kq^mix(r.f.h()+3*r.g.h()))&(hs-1);while(ht[h]!=~0u){auto&t=nxt[ht[h]];if(t.kq==r.kq&&t.f==r.f&&t.g==r.g)break;h=(h+1)&(hs-1);}
     if(ht[h]!=~0u){nxt[ht[h]].cnt+=c;continue;}ht[h]=nxt.size();nxt.push_back({r.f,r.g,r.kq,c,r.id<<0});
     if(nxt.size()*10>hs*6){hs*=2;ht.assign(hs,~0u);for(size_t i=0;i<nxt.size();i++){auto&t=nxt[i];u64 h=mix(t.kq^mix(t.f.h()+3*t.g.h()))&(hs-1);while(ht[h]!=~0u)h=(h+1)&(hs-1);ht[h]=i;}}
     if(nxt.size()>CAP){cap=true;break;}}}
  tot+=stuck;printf("%6d %14llu %14llu %12zu  %.0fs%s\n",n,(unsigned long long)stuck,(unsigned long long)open,nxt.size(),el(),cap?"  STOPPED: too many states":"");fflush(stdout);fflush(o);if(cap)break;
  PP.emplace_back(nxt.size());PL.emplace_back(nxt.size());for(size_t i=0;i<nxt.size();i++){PP.back()[i]=nxt[i].par;PL.back()[i]=(nxt[i].kq>>(W-1)&1)|(nxt[i].kq>>(2*W-1)&1)<<1;}
  cur.swap(nxt);}
 printf("total minimal stuck words %llu; %s\n",(unsigned long long)tot,cur.empty()?"LIST IS COMPLETE (finite)":"not finished");fclose(o);}
