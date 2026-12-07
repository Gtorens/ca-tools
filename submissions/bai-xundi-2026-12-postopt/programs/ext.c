/* ext.c (helpers from ca_po.c) — post-optimization of a covering array CA(N;t,k,v) by row removal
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

/* ext.c — column extension at fixed N.
 * usage: ext IN t v kcols addcols seconds seed OUT_PREFIX [tenure] [init]
 * Reads the first kcols columns of IN (a CA(N;t,kcols,v)), appends addcols new columns
 * (greedy init), then Nurmela-style tabu search over ALL cells (old cells may change)
 * minimising uncovered t-tuples. Writes OUT_PREFIX_<N>.txt when fully covered.
 */
static int64_t *tabu_until;
int main(int argc,char**argv){
  if(argc<9){ fprintf(stderr,"usage: ext IN t v kcols addcols seconds seed OUT_PREFIX [tenure] [init:0 random,1 greedy]\n"); return 1; }
  T=atoi(argv[2]); V=atoi(argv[3]); int kcols=atoi(argv[4]); int add=atoi(argv[5]); double secs=atof(argv[6]);
  uint64_t seed=strtoull(argv[7],0,10); rs=seed*2654435761ULL+88172645463325252ULL;
  const char *pfx=argv[8]; int tenure= argc>9? atoi(argv[9]):0; int init= argc>10? atoi(argv[10]):1;
  FILE *f=fopen(argv[1],"r"); if(!f){perror("in");return 1;}
  int cap=1024; A=malloc(cap*sizeof(uint8_t*)); N=0; int K0=-1;
  char *line=NULL; size_t ln=0; ssize_t r;
  while((r=getline(&line,&ln,f))>0){ static int vals[4100]; int m=0; char *p=line; char *e;
    while(1){ long x=strtol(p,&e,10); if(e==p) break; vals[m++]=(int)x; p=e; }
    if(m==0) continue; if(K0<0) K0=m; if(m!=K0){fprintf(stderr,"ragged\n");return 1;}
    if(N==cap){cap*=2;A=realloc(A,cap*sizeof(uint8_t*));}
    A[N]=malloc(K0+add+1); for(int j=0;j<K0;j++){ A[N][j]=(uint8_t)vals[j]; if(vals[j]<0||vals[j]>=V){fprintf(stderr,"symbol out of range\n");return 1;} } N++; }
  fclose(f);
  if(kcols<=0||kcols>K0) kcols=K0;
  for(int i=0;i<N;i++){ uint8_t *nr=malloc(kcols+add); memcpy(nr,A[i],kcols); free(A[i]); A[i]=nr; }
  K=kcols+add;
  for(int n=0;n<4100;n++){ B[n][0]=1; for(int j=1;j<5;j++) B[n][j]= n==0?0: B[n-1][j-1]+B[n-1][j]; }
  VT=1; for(int j=0;j<T;j++) VT*=V;
  /* initialise new columns */
  for(int c=kcols;c<K;c++){
    /* balanced random */
    int *perm=malloc(N*sizeof(int)); for(int i=0;i<N;i++) perm[i]=i%V;
    for(int i=N-1;i>0;i--){ int j=rnd()%(i+1); int x=perm[i]; perm[i]=perm[j]; perm[j]=x; }
    for(int i=0;i<N;i++) A[i][c]=perm[i]; free(perm);
  }
  NI=B[K][T]*VT;
  cnt=calloc(NI,sizeof(uint16_t)); inl=calloc(NI,1); if(!cnt||!inl){fprintf(stderr,"oom\n");return 1;}
  uncovered=NI; for(int i=0;i<N;i++) row_counts(A[i],+1,NULL);
  for(int64_t id=0;id<NI;id++) if(cnt[id]==0) push_unc(id);
  printf("N=%d K=%d (k0=%d + %d) t=%d v=%d interactions=%lld uncovered(random init)=%lld\n",N,K,kcols,add,T,V,(long long)NI,(long long)uncovered); fflush(stdout);
  if(init==1){ /* greedy sweeps: set each new-column cell to the best symbol */
    for(int sweep=0;sweep<3;sweep++){
      for(int c=kcols;c<K;c++) for(int i=0;i<N;i++){
        long bd=0; int bs=A[i][c];
        for(int s=0;s<V;s++){ if(s==A[i][c]) continue; long d=delta_change(A[i],c,s); if(d<bd||(d==bd&&d<0&&(rnd()&1))){bd=d;bs=s;} }
        if(bs!=A[i][c]) apply_change(A[i],c,bs);
      }
      printf("greedy sweep %d: uncovered=%lld\n",sweep,(long long)uncovered); fflush(stdout);
    }
  }
  if(tenure<=0) tenure=(int)(getenv("TEN")?atoi(getenv("TEN")):3);
  tabu_until=calloc((size_t)N*K,sizeof(int64_t));
  double t0=now(); long it=0; long bestunc=uncovered; double lastimp=t0;
  int *cr=malloc(N*sizeof(int)), *cc=malloc(N*sizeof(int)), *cs=malloc(N*sizeof(int));
  while(uncovered>0 && now()-t0<secs){
    it++;
    int64_t id;
    while(1){ int64_t x=rnd()%uln; id=ul[x]; if(cnt[id]==0) break; inl[id]=0; ul[x]=ul[--uln]; }
    int c[4], s[4]; unrank(id,c,s);
    long bestd=1L<<40; int bi=-1,bc=-1,bs=-1,nb=0;
    for(int i=0;i<N;i++){ int dist=0, jj=-1; for(int j=0;j<T;j++) if(A[i][c[j]]!=s[j]){dist++; jj=j; if(dist>1) break;}
      if(dist!=1) continue;
      int col=c[jj], sym=s[jj];
      long d=delta_change(A[i],col,sym);
      int istabu = tabu_until[(size_t)i*K+col] > it;
      if(istabu && uncovered+d>=bestunc) continue;
      if(d<bestd){bestd=d;bi=i;bc=col;bs=sym;nb=1;} else if(d==bestd){ nb++; if(rnd()%nb==0){bi=i;bc=col;bs=sym;} }
    }
    if(bi<0){ /* no 1-distance row: make a random row match the tuple (multi-cell) */
      int i=rnd()%N; for(int j=0;j<T;j++) if(A[i][c[j]]!=s[j]){ apply_change(A[i],c[j],s[j]); tabu_until[(size_t)i*K+c[j]]=it+tenure; }
    } else {
      apply_change(A[bi],bc,bs);
      tabu_until[(size_t)bi*K+bc]=it+tenure;
    }
    if(uncovered<bestunc){ bestunc=uncovered; lastimp=now(); }
    if((it&0x3FFFF)==0){ printf("  it=%ld uncovered=%lld best=%ld t=%.0fs\n",it,(long long)uncovered,bestunc,now()-t0); fflush(stdout);}
  }
  if(uncovered==0) write_arr(pfx,N); else printf("STOP with %lld uncovered (best %ld) after %ld it, %.0fs\n",(long long)uncovered,bestunc,it,now()-t0);
  (void)lastimp; (void)cr; (void)cc; (void)cs;
  return uncovered==0?0:3;
}
