// Delete secondary rows only when another retained row or the primary block covers every obligation.
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <vector>
extern "C" int trim(const uint8_t* primary,int n,const uint8_t* second,int m,int k,int t,int v,
                    const int* sets,int L,uint8_t* kept){
    int bins=1;for(int j=0;j<t;++j)bins*=v;
    std::vector<uint8_t> main(size_t(n)*k),other(size_t(m)*k),essential(m);
    for(int j=0;j<k;++j){for(int i=0;i<n;++i)main[size_t(j)*n+i]=primary[size_t(i)*k+j];for(int i=0;i<m;++i)other[size_t(j)*m+i]=second[size_t(i)*k+j];}
    std::vector<int> hit(bins),owner(bins),code(std::max(n,m)),needs;
    std::vector<std::vector<int>> links(m);size_t cnt=0;
    for(int phase=0;phase<2;++phase)for(int h=0;h<L;++h){
        const int *c=sets+h*t;std::fill(hit.begin(),hit.end(),0);
        auto index=[&](auto& a,int r){std::copy_n(a.data()+size_t(c[0])*r,r,code.data());for(int z=1;z<t;++z){auto p=a.data()+size_t(c[z])*r;for(int i=0;i<r;++i)code[i]=code[i]*v+p[i];}};
        index(main,n);for(int i=0;i<n;++i)hit[code[i]]=-m-1;
        index(other,m);for(int i=0;i<m;++i){int z=code[i];if(phase&&essential[i])hit[z]=-m-1;else ++hit[z];if(!phase)owner[z]=i;}
        for(int i=0;i<bins;++i){
            if(!hit[i])return -1;
            if(!phase&&hit[i]==1)essential[owner[i]]=1;
            if(phase&&hit[i]>0){owner[i]=needs.size();needs.push_back(hit[i]);}
        }
        if(phase)for(int i=0;i<m;++i)if(hit[code[i]]>0){
            if(++cnt>75000000)return -2;links[i].push_back(owner[code[i]]);
        }
    }
    std::vector<int> order(m);std::iota(order.begin(),order.end(),0);
    std::stable_sort(order.begin(),order.end(),[&](int a,int b){return links[a].size()<links[b].size();});
    std::fill(kept,kept+m,1);int left=m;
    for(int i:order)if(!essential[i]&&std::none_of(links[i].begin(),links[i].end(),[&](int j){return needs[j]<=1;})){
        --left;kept[i]=0;for(int j:links[i])--needs[j];}
    return left;
}
