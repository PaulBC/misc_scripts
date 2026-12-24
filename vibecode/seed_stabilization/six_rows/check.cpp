// Checks that every finite seed in a simple language can be stabilized below in a fixed number of rows.
//
//   ./check windows_336.txt 6                      seeds that avoid every listed window
//   ./check windows_186.txt 6 machine_186.txt      seeds that avoid every listed window and are not contradicted within 6 rows
//
// A seed is two rows, A above B.  One column of the seed is a digit: (A live) + 2 x (B live).  Nothing is assumed above row A, so
// row A is not checked.  Row B and every row below it must obey the still-life rule, and everything below the last row is dead.
//
// Method: read the seed left to right, keeping every pair of adjacent columns (seed cells and rows below) that some filling can have
// reached.  If the set never becomes empty, and always allows an ending when the seed may end, no seed of any length can fail.
// A set is skipped when a subset of it was already followed from the same language state: whatever works for the subset works for it.
//
// Written separately from the search that found the windows, and shares no code with it.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <fstream>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
typedef pair<int,int> Pair;            // two adjacent columns
typedef vector<int> Set;               // sorted; a pair is stored as left<<12 | right
static int R;                          // rows below the seed

// A column is an int: bit 0 = row A, bit 1 = row B, bit 1+i = row i.  Is the middle column stable, from row B down to `last`?
static bool stable(int l,int m,int r,int last){
  for(int y=1;y<=last;y++){
    int n=0;
    for(int k=-1;k<=1;k++){ n+=(l>>(y+k))&1; n+=(r>>(y+k))&1; if(k) n+=(m>>(y+k))&1; }
    if((m>>y)&1 ? (n<2||n>3) : n==3) return false;
  }
  return true;
}

// ---- the language: numbered states, next[state][digit] = state or -1
struct Language{ vector<array<int,4>> next; int blank; };

static set<string> readWindows(const char*name){ ifstream f(name); set<string> w; string s; while(f>>s) w.insert(s); if(w.empty()){fprintf(stderr,"cannot read %s\n",name);exit(1);} return w; }

static Language fromWindows(const set<string>&W){   // a state is the longest ending of the seed that begins some window
  set<string> starts; for(auto&s:W) for(size_t i=1;i<s.size();i++) starts.insert(s.substr(0,i));
  map<string,int> id; vector<string> names; Language L;
  auto get=[&](const string&s){ auto r=id.emplace(s,(int)names.size()); if(r.second) names.push_back(s); return r.first->second; };
  get("");
  for(size_t i=0;i<names.size();i++){
    array<int,4> e;
    for(int d=0;d<4;d++){
      string h=names[i]+char('0'+d); bool bad=false;
      for(size_t k=0;k<h.size();k++) if(W.count(h.substr(k))) bad=true;
      while(!h.empty()&&!starts.count(h)) h=h.substr(1);
      e[d]=bad?-1:get(h);
    }
    L.next.push_back(e);
  }
  int s=0; for(size_t i=0;i<=names.size();i++){ s=L.next[s][0]; if(s<0){puts("the empty seed is banned");exit(1);} }
  L.blank=s; return L;
}

static Language fromFile(const char*name){          // number of states, 16 starting states, then 4 transitions per state
  FILE*f=fopen(name,"r"); int n,d0[16]; Language L; if(!f||fscanf(f,"%d",&n)!=1){fprintf(stderr,"cannot read %s\n",name);exit(1);}
  for(int&x:d0) if(fscanf(f,"%d",&x)!=1) exit(1);
  L.next.resize(n); for(auto&e:L.next) for(int&x:e) if(fscanf(f,"%d",&x)!=1) exit(1);
  fclose(f); int s=d0[0]; for(int i=0;i<=n&&s>=0;i++) s=L.next[s][0]; if(s<0) exit(1); L.blank=s; return L;
}

// ---- part 1: every finite seed that the machine rejects contains a listed window or is contradicted within R rows
// The machine may drop a seed before that shows, once every way to continue it is doomed.  So a dropped seed is followed further (machine state -1),
// and counts as wrongly rejected only if it can still run into an endless empty stretch.
static bool machineIsHonest(const Language&M,const Language&W){
  const int C=1<<R; long bad=0;
  // allowed next columns when row R itself is not checked (nothing is known below it)
  unordered_map<long long,vector<int>> memo;
  auto succ=[&](int l,int m,int d)->const vector<int>&{ long long k=((long long)l<<24)|(m<<4)|d; auto it=memo.find(k); if(it!=memo.end()) return it->second;
    vector<int> v; for(int x=0;x<C;x++) if(stable(l,m,d|x<<2,R)) v.push_back(d|x<<2); return memo.emplace(k,v).first->second; };
  map<pair<int,int>,vector<bool>> seen; struct T{int m,w,l,r;}; vector<T> todo;   // machine state, window state, two columns
  long wrong=0; set<Pair> endless; { // pairs that can go on forever under an empty seed
    map<Pair,vector<Pair>> back; map<Pair,int> out; vector<Pair> q; for(int x=0;x<C;x++) for(int y=0;y<C;y++){ Pair p(x<<2,y<<2); auto&v=succ(p.first,p.second,0); out[p]=v.size(); endless.insert(p); for(int r:v) back[{p.second,r}].push_back(p); if(v.empty()) q.push_back(p); }
    while(!q.empty()){ Pair p=q.back(); q.pop_back(); endless.erase(p); for(auto&b:back[p]) if(--out[b]==0) q.push_back(b); } }
  auto push=[&](int m,int w,int l,int r){ if(m<0&&w==W.blank&&endless.count({l,r})) wrong++; auto&v=seen[{m,w}]; if(v.empty()) v.resize(1<<(2*R+4)); int k=l<<(R+2)|r; if(!v[k]){v[k]=true; todo.push_back({m,w,l,r});} };
  // begin under a long empty stretch, with anything at all in the rows below it
  set<Pair> now; for(int x=0;x<C;x++) for(int y=0;y<C;y++) now.insert({x<<2,y<<2});
  for(;;){ set<Pair> nx; for(auto&p:now) for(int r:succ(p.first,p.second,0)) nx.insert({p.second,r}); if(nx.size()==now.size()) break; now.swap(nx); }
  for(auto&p:now) push(M.blank,W.blank,p.first,p.second);
  long n=0;
  while(!todo.empty()&&!wrong){ T t=todo.back(); todo.pop_back(); n++;
    for(int d=0;d<4;d++){ int w=W.next[t.w][d]; if(w<0) continue; auto&s=succ(t.l,t.r,d); if(s.empty()) continue; int m=t.m<0?-1:M.next[t.m][d]; bad+=m<0; for(int r:s) push(m,w,t.r,r); } }
  printf("machine against window list: %ld cases, %ld of them after a rejection, wrongly rejected %ld\n",n,bad,wrong); fflush(stdout); return !wrong;
}

// ---- part 2: every seed in the language can be finished
int main(int ac,char**av){
  if(ac<3){ puts("usage: check WINDOWS ROWS [MACHINE]"); return 1; }
  auto W=readWindows(av[1]); R=atoi(av[2]); Language L=fromWindows(W); bool ok=true;
  if(ac>3){ Language M=fromFile(av[3]); ok=machineIsHonest(M,L); L=M; }
  const int C=1<<R;
  unordered_map<long long,Set> memo;
  auto succ=[&](int l,int m,int d)->const Set&{ long long k=((long long)l<<24)|((long long)m<<4)|d; auto it=memo.find(k); if(it!=memo.end()) return it->second;
    Set v; for(int x=0;x<C;x++) if(stable(l,m,d|x<<2,R+2)) v.push_back(d|x<<2); return memo.emplace(k,v).first->second; };
  auto closeUnderBlank=[&](Set s){ set<int> seen(s.begin(),s.end()); deque<int> q(s.begin(),s.end()); while(!q.empty()){ int p=q.front(); q.pop_front(); for(int r:succ(p>>12,p&4095,0)){ int t=(p&4095)<<12|r; if(seen.insert(t).second) q.push_back(t); } } return Set(seen.begin(),seen.end()); };
  unordered_map<int,bool> fin; auto canFinish=[&](int p){ auto it=fin.find(p); if(it!=fin.end()) return it->second; Set s=closeUnderBlank({p}); return fin[p]=(s[0]==0); };
  vector<char> mayEnd(L.next.size()); for(size_t i=0;i<L.next.size();i++){ int s=i; for(size_t k=0;k<=L.next.size()&&s>=0;k++) s=L.next[s][0]; mayEnd[i]=s>=0; }
  vector<vector<Set>> done(L.next.size()); deque<pair<int,Set>> todo; Set st=closeUnderBlank({0}); todo.push_back({L.blank,st}); done[L.blank].push_back(st);
  long n=0,bad=0,ends=0;
  while(!todo.empty()){
    auto [q,s]=move(todo.front()); todo.pop_front(); n++;
    if(mayEnd[q]){ ends++; bool g=false; for(int p:s) if(canFinish(p)){g=true;break;} bad+=!g; }
    for(int d=0;d<4;d++){ int q2=L.next[q][d]; if(q2<0) continue;
      Set o; for(int p:s) for(int r:succ(p>>12,p&4095,d)) o.push_back((p&4095)<<12|r);
      sort(o.begin(),o.end()); o.erase(unique(o.begin(),o.end()),o.end()); if(o.empty()){bad++; continue;}
      bool c=false; for(auto&x:done[q2]) if(x.size()<=o.size()&&includes(o.begin(),o.end(),x.begin(),x.end())){c=true;break;}
      if(!c){ done[q2].push_back(o); todo.push_back({q2,move(o)}); } }
    if(n%20000==0) fprintf(stderr,"%ld sets followed, %zu waiting, problems %ld\n",n,todo.size(),bad);
  }
  ok&=!bad; printf("%zu windows, %zu language states, %d rows: %ld sets followed, %ld possible endings, problems %ld\n%s\n",W.size(),L.next.size(),R,n,ends,bad,ok?"VERIFIED":"FAILED"); return !ok;
}
