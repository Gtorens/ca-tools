// greedy: remove as many rows as possible from a covering array, keeping every t-tuple covered.
// usage: greedy t v infile outfile   (no don't-care entries; symbols 0..v-1)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int N,k,t,v; static unsigned char *A;
static int combs(int n,int r){ long long c=1; for(int i=1;i<=r;i++) c=c*(n-r+i)/i; return (int)c; }
int main(int c,char**a){ t=atoi(a[1]); v=atoi(a[2]); FILE*f=fopen(a[3],"r");
 size_t cap=1<<24,n=0; A=malloc(cap); int col=0,rows=0,kk=-1,ch,val=-1;
 while((ch=fgetc(f))!=EOF){ if(ch>='0'&&ch<='9'){val=(val<0?0:val*10)+(ch-'0');continue;}
   if(val>=0){ if(n==cap){cap*=2;A=realloc(A,cap);} A[n++]=val; col++; val=-1;}
   if(ch=='\n'&&col>0){ if(kk<0)kk=col; else if(col!=kk) return 3; rows++; col=0;} }
 if(val>=0){A[n++]=val;col++;} if(col>0){rows++;} N=rows;k=kk; fclose(f);
 for(size_t i=0;i<n;i++) if(A[i]>=v) return 4;
 int tv=1; for(int i=0;i<t;i++) tv*=v;
 int S=combs(k,t); int (*sets)[8]=malloc(sizeof(int[8])*S); int idx[8]; for(int i=0;i<t;i++) idx[i]=i;
 for(int s=0;s<S;s++){ memcpy(sets[s],idx,sizeof(int)*t); int i=t-1; while(i>=0&&idx[i]==k-t+i)i--; if(i<0)break; idx[i]++; for(int j=i+1;j<t;j++) idx[j]=idx[j-1]+1; }
 // code of row r in set s
 #define CODE(r,s,out) { int cc=0; unsigned char*rw=A+(size_t)(r)*k; for(int q=0;q<t;q++) cc=cc*v+rw[sets[s][q]]; out=cc; }
 unsigned char *removed=calloc(N,1); int *cnt=malloc(sizeof(int)*tv);
 // iterate: each round, compute removable rows given current removal, then remove a conflict-free batch greedily
 int total=0;
 for(int round=0; round<200; round++){
   unsigned char *need=calloc(N,1);
   for(int s=0;s<S;s++){ memset(cnt,0,sizeof(int)*tv); static int *who=0; if(!who) who=malloc(sizeof(int)*tv);
     for(int r=0;r<N;r++){ if(removed[r]) continue; int cd; CODE(r,s,cd); if(cnt[cd]++==0) who[cd]=r; }
     for(int x=0;x<tv;x++){ if(cnt[x]==0){ fprintf(stderr,"uncovered! round %d\n",round); return 5;} if(cnt[x]==1) need[who[x]]=1; } }
   // candidates: not removed, not needed. take them one at a time in order, but a batch must not uncover:
   // within a round, accept candidate r only if no tuple of r is covered by exactly {r and rows accepted this round}.
   // check lazily with per-set counts: simpler: accept greedily, then verify counts with the batch; if a set breaks,
   // put back rows from the batch until fine. Here: accept every other candidate rows sharing no count-2 tuple.
   int *cand=malloc(sizeof(int)*N), nc=0; for(int r=0;r<N;r++) if(!removed[r]&&!need[r]) cand[nc++]=r;
   free(need);
   if(nc==0){ break; }
   // batch = greedy maximal set: try adding candidates; recheck coverage per set incrementally (counts kept for all sets is too big)
   // so: accept a batch of up to B candidates, verify all sets, and on failure halve.
   int B = nc;
   while(B>0){
     for(int i=0;i<B;i++) removed[cand[i]]=1;
     int ok=1;
     for(int s=0;s<S&&ok;s++){ memset(cnt,0,sizeof(int)*tv);
       for(int r=0;r<N;r++){ if(removed[r]) continue; int cd; CODE(r,s,cd); cnt[cd]=1; }
       for(int x=0;x<tv;x++) if(!cnt[x]){ok=0;break;} }
     if(ok){ total+=B; fprintf(stderr,"round %d: removed %d (total %d)\n",round,B,total); break; }
     for(int i=0;i<B;i++) removed[cand[i]]=0;
     B = (B==1)?0:B/2;
   }
   free(cand);
   if(B==0){ fprintf(stderr,"round %d: no batch fits; stop\n",round); break; }
 }
 FILE*o=fopen(a[4],"w"); int kept=0;
 for(int r=0;r<N;r++){ if(removed[r]) continue; kept++; unsigned char*rw=A+(size_t)r*k; for(int j=0;j<k;j++) fprintf(o,j?" %d":"%d",rw[j]); fputc('\n',o);} fclose(o);
 printf("N=%d kept=%d removed=%d\n",N,kept,total); return 0; }
