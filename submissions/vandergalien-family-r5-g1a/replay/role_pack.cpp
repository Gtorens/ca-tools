// Complete partially labelled templates and pack whole regular group orbits.
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
extern "C" int pack(uint8_t* a,const uint8_t* blank,int n,int k,int t,int v,int g,int seed,int attempts,uint8_t* keep,int* stats,const uint8_t* role){
 if(n<=0||k<t||v%g)return -1;
 mt19937 rng(seed);int bins=v/g;for(int j=1;j<t;++j)bins*=v;
 vector<int> c(t);iota(c.begin(),c.end(),0);vector<vector<int>> sets;
 int index=0;do{if(role[index++])sets.push_back(c);int j=t-1;while(j>=0&&c[j]==k-t+j)--j;if(j<0)break;++c[j];for(++j;j<t;++j)c[j]=c[j-1]+1;}while(true);
 int L=sets.size();if(size_t(n)*L>230000000||size_t(bins)*L>230000000)return -3;
 auto key=[&](int i,int s){const auto& cs=sets[s];auto row=a+size_t(i)*k;int lead=row[cs[0]],shift=lead%g,j=lead/g;
  for(int h=1;h<t;++h){int z=row[cs[h]];int d=z%g-shift;if(d<0)d+=g;j=j*v+(z/g)*g+d;}return j;};
 vector<int> codes(size_t(n)*L);vector<uint16_t> counts(size_t(bins)*L);
 for(int i=0;i<n;++i)for(int s=0;s<L;++s){int z=key(i,s);codes[size_t(i)*L+s]=z;auto& w=counts[size_t(s)*bins+z];if(w==65535)return -4;++w;}
 if(find(counts.begin(),counts.end(),0)!=counts.end())return -2;
 vector<int> order(n),priv(n);iota(order.begin(),order.end(),0);shuffle(order.begin(),order.end(),rng);
 fill(keep,keep+n,1);int left=n;
 for(int i:order){bool free=true;for(int s=0;s<L;++s)if(counts[size_t(s)*bins+codes[size_t(i)*L+s]]==1){free=false;break;}
  if(free){keep[i]=0;--left;for(int s=0;s<L;++s)--counts[size_t(s)*bins+codes[size_t(i)*L+s]];}}
 stats[0]=left;stats[1]=0;
 if(!attempts){return left;}
 for(int i:order)if(keep[i])for(int s=0;s<L;++s)priv[i]+=(counts[size_t(s)*bins+codes[size_t(i)*L+s]]==1);
 stable_sort(order.begin(),order.end(),[&](int x,int y){return priv[x]<priv[y];});
 vector<int> dorder(n);iota(dorder.begin(),dorder.end(),0);shuffle(dorder.begin(),dorder.end(),rng);
 auto change=[&](int d,int sign){for(int s=0;s<L;++s)counts[size_t(s)*bins+codes[size_t(d)*L+s]]+=sign;};
 for(int r:order){if(!keep[r])continue;if(priv[r]>14||attempts--<=0)break;
  vector<int> holes;change(r,-1);for(int s=0;s<L;++s)if(!counts[size_t(s)*bins+codes[size_t(r)*L+s]])holes.push_back(s);
  vector<pair<int,vector<uint8_t>>> undo;bool good=true;
  for(int h:holes){
   if(counts[size_t(h)*bins+codes[size_t(r)*L+h]])continue;bool fixed=false;auto& cs=sets[h];
   int start=rng()%n;
   for(int j=0;j<min(n,2500)&&!fixed;++j){int d=dorder[(start+j)%n];if(!keep[d]||d==r)continue;
    int shift=-1;bool can=true;for(int col:cs)if(!blank[size_t(d)*k+col]){int u=a[size_t(r)*k+col],z=a[size_t(d)*k+col];int sh=(z%g-u%g+g)%g;
     if(u/g!=z/g||(shift>=0&&sh!=shift)){can=false;break;}shift=sh;}
    if(!can)continue;if(shift<0)shift=rng()%g;
    auto row=a+size_t(d)*k;vector<uint8_t> before(row,row+k);bool different=false;
    for(int col:cs){int u=a[size_t(r)*k+col];int y=(u/g)*g+(u+shift)%g;different|=(y!=row[col]);row[col]=y;}
    if(!different)continue;
    for(int s=0;s<L;++s){int prev=codes[size_t(d)*L+s];if(counts[size_t(s)*bins+prev]==1&&key(d,s)!=prev){can=false;break;}}
    if(!can){copy(before.begin(),before.end(),row);continue;}
    change(d,-1);for(int s=0;s<L;++s)codes[size_t(d)*L+s]=key(d,s);change(d,1);undo.push_back({d,move(before)});fixed=true;
   }if(!fixed){good=false;break;}
  }
  if(good){keep[r]=0;--left;stats[1]+=undo.size();}
  else{for(auto it=undo.rbegin();it!=undo.rend();++it){int d=it->first;change(d,-1);copy(it->second.begin(),it->second.end(),a+size_t(d)*k);
    for(int s=0;s<L;++s)codes[size_t(d)*L+s]=key(d,s);change(d,1);}change(r,1);}
 }
 return left;
}
