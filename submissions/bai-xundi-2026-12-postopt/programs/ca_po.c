/* ca_po.c — post-optimization of a covering array CA(N;t,k,v) by row removal
 * followed by Nurmela-style tabu search on the remaining N-1 rows.
 * t in {2,3,4}.  Writes each array that covers everything to OUT_PREFIX_<N>.txt
 * and keeps going down until the time budget runs out.
 *
 * usage: ca_po IN t v seconds seed OUT_PREFIX [kcols]
 *   kcols (optional): use only the first kcols columns of IN.
 * build: gcc -O3 -march=native -o ca_po ca_po.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static int N, K, T, V, VT;
static uint8_t **A;            /* A[row][col] */
static uint16_t *cnt;          /* coverage counts */
static uint8_t *inl;           /* in-list bitset (byte per interaction for simplicity) */
static int64_t NI;             /* number of interactions */
static int64_t B[4100][5];     /* binomials C(n,j) j<=4 */
static int64_t *ul; static int64_t uln, ulcap; /* lazy uncovered list */
static int64_t uncovered;
static uint64_t rs;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static double now(void){ struct timespec ts; clock_gettime(CLOCK_MONOTONIC,&ts); return ts.tv_sec+1e-9*ts.tv_nsec; }

static inline int64_t iid(const int *c, const uint8_t *row){
  /* c sorted ascending, length T */
  int64_t r=0, code=0, p=1;
  for(int j=0;j<T;j++){ r+=B[c[j]][j+1]; code+=row[c[j]]*p; p*=V; }
  return r*VT+code;
}
static inline int64_t iid_sym(const int *c, const int *s){
  int64_t r=0, code=0, p=1;
  for(int j=0;j<T;j++){ r+=B[c[j]][j+1]; code+=s[j]*p; p*=V; }
  return r*VT+code;
}
static void unrank(int64_t id, int *c, int *s){
  int64_t code=id%VT, r=id/VT;
  for(int j=T;j>=1;j--){ int lo=j-1, hi=K-1; while(lo<hi){ int m=(lo+hi+1)/2; if(B[m][j]<=r) lo=m; else hi=m-1; } c[j-1]=lo; r-=B[lo][j]; }
  for(int j=0;j<T;j++){ s[j]=code%V; code/=V; }
}
static inline void push_unc(int64_t id){
  if(inl[id]) return; inl[id]=1;
  if(uln==ulcap){ ulcap=ulcap*2+1024; ul=realloc(ul,ulcap*sizeof(int64_t)); }
  ul[uln++]=id;
}
/* iterate over all T-sets containing column col, given row symbols; mode:
 * 0: delta of changing row[col] from cur to b (returns delta in uncovered)
 * 1: apply: decrement old (row as is), 2: apply increment (row as is) */
static int other[4100];
static long delta_change(uint8_t *row, int col, int b){
  int a=row[col]; long d=0; int c[4]; int m=0;
  for(int x=0;x<K;x++) if(x!=col) other[m++]=x;
  if(T==2){
    for(int i=0;i<m;i++){ int p=other[i];
      if(p<col){c[0]=p;c[1]=col;} else {c[0]=col;c[1]=p;}
      int64_t o=iid(c,row); row[col]=b; int64_t n=iid(c,row); row[col]=a;
      if(cnt[o]==1) d++; if(cnt[n]==0) d--; }
  } else if(T==3){
    for(int i=0;i<m;i++) for(int j=i+1;j<m;j++){ int p=other[i],q=other[j];
      if(col<p){c[0]=col;c[1]=p;c[2]=q;} else if(col<q){c[0]=p;c[1]=col;c[2]=q;} else {c[0]=p;c[1]=q;c[2]=col;}
      int64_t o=iid(c,row); row[col]=b; int64_t n=iid(c,row); row[col]=a;
      if(cnt[o]==1) d++; if(cnt[n]==0) d--; }
  } else {
    for(int i=0;i<m;i++) for(int j=i+1;j<m;j++) for(int l=j+1;l<m;l++){ int p=other[i],q=other[j],r=other[l];
      if(col<p){c[0]=col;c[1]=p;c[2]=q;c[3]=r;} else if(col<q){c[0]=p;c[1]=col;c[2]=q;c[3]=r;}
      else if(col<r){c[0]=p;c[1]=q;c[2]=col;c[3]=r;} else {c[0]=p;c[1]=q;c[2]=r;c[3]=col;}
      int64_t o=iid(c,row); row[col]=b; int64_t n=iid(c,row); row[col]=a;
      if(cnt[o]==1) d++; if(cnt[n]==0) d--; }
  }
  return d;
}
static void apply_change(uint8_t *row, int col, int b){
  int a=row[col]; int c[4]; int m=0;
  for(int x=0;x<K;x++) if(x!=col) other[m++]=x;
#define UPD { int64_t o=iid(c,row); row[col]=b; int64_t n=iid(c,row); row[col]=a; \
   if(--cnt[o]==0){ uncovered++; push_unc(o);} if(cnt[n]++==0) uncovered--; }
  if(T==2){ for(int i=0;i<m;i++){ int p=other[i]; if(p<col){c[0]=p;c[1]=col;} else {c[0]=col;c[1]=p;} UPD } }
  else if(T==3){ for(int i=0;i<m;i++) for(int j=i+1;j<m;j++){ int p=other[i],q=other[j];
      if(col<p){c[0]=col;c[1]=p;c[2]=q;} else if(col<q){c[0]=p;c[1]=col;c[2]=q;} else {c[0]=p;c[1]=q;c[2]=col;} UPD } }
  else { for(int i=0;i<m;i++) for(int j=i+1;j<m;j++) for(int l=j+1;l<m;l++){ int p=other[i],q=other[j],r=other[l];
      if(col<p){c[0]=col;c[1]=p;c[2]=q;c[3]=r;} else if(col<q){c[0]=p;c[1]=col;c[2]=q;c[3]=r;}
      else if(col<r){c[0]=p;c[1]=q;c[2]=col;c[3]=r;} else {c[0]=p;c[1]=q;c[2]=r;c[3]=col;} UPD } }
  row[col]=b;
}
/* add (+1) or remove (-1) a whole row from counts */
static void row_counts(uint8_t *row, int sgn, long *uniq_out){
  int c[4]; long u=0;
  if(T==2){ for(c[0]=0;c[0]<K;c[0]++) for(c[1]=c[0]+1;c[1]<K;c[1]++){ int64_t id=iid(c,row);
      if(sgn>0){ if(cnt[id]++==0) uncovered--; } else if(sgn<0){ if(--cnt[id]==0){uncovered++; push_unc(id);} } else if(cnt[id]==1) u++; } }
  else if(T==3){ for(c[0]=0;c[0]<K;c[0]++) for(c[1]=c[0]+1;c[1]<K;c[1]++) for(c[2]=c[1]+1;c[2]<K;c[2]++){ int64_t id=iid(c,row);
      if(sgn>0){ if(cnt[id]++==0) uncovered--; } else if(sgn<0){ if(--cnt[id]==0){uncovered++; push_unc(id);} } else if(cnt[id]==1) u++; } }
  else { for(c[0]=0;c[0]<K;c[0]++) for(c[1]=c[0]+1;c[1]<K;c[1]++) for(c[2]=c[1]+1;c[2]<K;c[2]++) for(c[3]=c[2]+1;c[3]<K;c[3]++){ int64_t id=iid(c,row);
      if(sgn>0){ if(cnt[id]++==0) uncovered--; } else if(sgn<0){ if(--cnt[id]==0){uncovered++; push_unc(id);} } else if(cnt[id]==1) u++; } }
  if(uniq_out) *uniq_out=u;
}
static void write_arr(const char *pfx, int n){
  char fn[1024]; snprintf(fn,sizeof fn,"%s_%d.txt",pfx,n);
  FILE *f=fopen(fn,"w"); for(int i=0;i<n;i++){ for(int j=0;j<K;j++) fprintf(f,j?" %d":"%d",A[i][j]); fputc('\n',f);} fclose(f);
  printf("FOUND N=%d -> %s\n",n,fn); fflush(stdout);
}
int main(int argc,char**argv){
  if(argc<7){ fprintf(stderr,"usage: ca_po IN t v seconds seed OUT_PREFIX [kcols]\n"); return 1; }
  T=atoi(argv[2]); V=atoi(argv[3]); double secs=atof(argv[4]); rs=strtoull(argv[5],0,10)*2654435761ULL+88172645463325252ULL;
  const char *pfx=argv[6]; int kcols= argc>7? atoi(argv[7]):0;
  FILE *f=fopen(argv[1],"r"); if(!f){perror("in");return 1;}
  int cap=1024; A=malloc(cap*sizeof(uint8_t*)); N=0; K=-1;
  char *line=NULL; size_t ln=0; ssize_t r;
  while((r=getline(&line,&ln,f))>0){ int vals[4100]; int m=0; char *p=line; char *e;
    while(1){ long x=strtol(p,&e,10); if(e==p) break; vals[m++]=(int)x; p=e; }
    if(m==0) continue; if(K<0) K=m; if(m!=K){fprintf(stderr,"ragged\n");return 1;}
    if(N==cap){cap*=2;A=realloc(A,cap*sizeof(uint8_t*));}
    A[N]=malloc(K); for(int j=0;j<K;j++){ A[N][j]=(uint8_t)vals[j]; if(vals[j]<0||vals[j]>=V){fprintf(stderr,"symbol out of range\n");return 1;} } N++; }
  fclose(f);
  if(kcols>0 && kcols<K) K=kcols;
  for(int n=0;n<4100;n++){ B[n][0]=1; for(int j=1;j<5;j++) B[n][j]= n==0?0: B[n-1][j-1]+B[n-1][j]; }
  VT=1; for(int j=0;j<T;j++) VT*=V;
  NI=B[K][T]*VT;
  cnt=calloc(NI,sizeof(uint16_t)); inl=calloc(NI,1); if(!cnt||!inl){fprintf(stderr,"oom\n");return 1;}
  uncovered=NI; for(int i=0;i<N;i++) row_counts(A[i],+1,NULL);
  printf("N=%d K=%d t=%d v=%d interactions=%lld uncovered=%lld\n",N,K,T,V,(long long)NI,(long long)uncovered); fflush(stdout);
  if(uncovered){ fprintf(stderr,"input is not a covering array\n"); return 2; }
  double t0=now(); int n=N;
  int *tabu_r=malloc(sizeof(int)*64), tenure=10; int tl=0; /* simple tabu: list of (row,col) */
  int TT=64; int *tb_row=calloc(TT,sizeof(int)), *tb_col=calloc(TT,sizeof(int)); for(int i=0;i<TT;i++) tb_row[i]=-1;
  (void)tabu_r; (void)tl;
  while(now()-t0<secs){
    /* choose row with least unique coverage */
    long bu=-1; int br=-1;
    for(int i=0;i<n;i++){ long u; row_counts(A[i],0,&u); if(br<0||u<bu||(u==bu&&(rnd()&1))){bu=u;br=i;} }
    printf("removing row %d (unique=%ld), target N=%d, t=%.0fs\n",br,bu,n-1,now()-t0); fflush(stdout);
    row_counts(A[br],-1,NULL); uint8_t *tmp=A[br]; A[br]=A[n-1]; A[n-1]=tmp; n--;
    int sN=N; N=n; /* rows considered */
    long it=0, bestunc=uncovered; int tp=0;
    tenure = getenv("TEN")? atoi(getenv("TEN")) : 2; if(tenure>TT-1) tenure=TT-1;
    for(int i=0;i<TT;i++) tb_row[i]=-1;
    while(uncovered>0 && now()-t0<secs){
      it++;
      /* sample uncovered interaction */
      int64_t id;
      while(1){ int64_t x=rnd()%uln; id=ul[x]; if(cnt[id]==0) break; inl[id]=0; ul[x]=ul[--uln]; }
      int c[4], s[4]; unrank(id,c,s);
      long bestd=1L<<40; int bi=-1,bc=-1,bs=-1,nb=0;
      for(int i=0;i<n;i++){ int dist=0, jj=-1; for(int j=0;j<T;j++) if(A[i][c[j]]!=s[j]){dist++; jj=j;}
        if(dist!=1) continue;
        int col=c[jj], sym=s[jj];
        int istabu=0; for(int q=0;q<tenure;q++){ int qq=(tp-1-q+TT)%TT; if(tb_row[qq]==i&&tb_col[qq]==col){istabu=1;break;} }
        long d=delta_change(A[i],col,sym);
        if(istabu && uncovered+d>=bestunc) continue; /* aspiration */
        if(d<bestd){bestd=d;bi=i;bc=col;bs=sym;nb=1;} else if(d==bestd){ nb++; if(rnd()%nb==0){bi=i;bc=col;bs=sym;} }
      }
      if(bi<0){ /* random fallback: force-cover via a random row */
        bi=rnd()%n; int j=rnd()%T; bc=c[j]; bs=s[j]; if(A[bi][bc]==bs) continue; }
      apply_change(A[bi],bc,bs);
      tb_row[tp]=bi; tb_col[tp]=bc; tp=(tp+1)%TT;
      if(uncovered<bestunc) bestunc=uncovered;
      if((it&0xFFFF)==0){ printf("  it=%ld uncovered=%lld best=%ld t=%.0fs\n",it,(long long)uncovered,bestunc,now()-t0); fflush(stdout);}
    }
    N=sN;
    if(uncovered==0) write_arr(pfx,n); else { printf("STOP at N=%d with %lld uncovered\n",n,(long long)uncovered); break; }
  }
  return 0;
}
