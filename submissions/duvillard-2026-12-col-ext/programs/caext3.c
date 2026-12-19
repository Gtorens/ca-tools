/* caext.c - column extension + missing-tuple-guided simulated annealing for covering arrays.
 *
 * Starts from a base array (Nb x kb) over v symbols, appends `cnew` new columns and pads/trims to N rows.
 * Cells of base rows in base columns are FIXED (unless `unlock` is given); everything else is free.
 * Minimises the number of uncovered t-tuples by moves that pick an uncovered tuple and rewrite the
 * free cells of one compatible row to show it (best of a sample of rows, Metropolis acceptance).
 * When coverage is complete the array is written to OUT_N.txt, the row with the fewest uniquely-covered
 * tuples is deleted, and the search continues at N-1 (descending-N). Best partial states are kept.
 *
 * usage: caext BASE t v kbase cnew N seed seconds OUTPREFIX [unlock] [R=12] [T0=1.0]
 *        BASE may be "-" for no base rows (pure search from random).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>

static int t, v, K, kb, N, Nb, NMAX;
static unsigned char *A;      /* NMAX x K */
static unsigned char *fixedc; /* NMAX x K */
static int nsub, vt;
static int *subcols;          /* nsub x t */
static int **subs_of;         /* per column: list of subset ids */
static int *nsubs_of;
static int **posin;           /* per column: position of column in each listed subset */
static int vpow[16];
static uint16_t *cnt;
static int *upos, *ulist, nunc;
static int *rc; /* NMAX x nsub cached codes */
static int kfixg=1<<30;

static uint64_t rs;
static inline uint64_t rnd(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double urand(void){ return (rnd() >> 11) * (1.0/9007199254740992.0); }
static double now(void){ struct timespec ts; clock_gettime(CLOCK_MONOTONIC,&ts); return ts.tv_sec+1e-9*ts.tv_nsec; }

static inline void uadd(int u){ upos[u]=nunc; ulist[nunc++]=u; }
static inline void udel(int u){ int p=upos[u]; int l=ulist[--nunc]; ulist[p]=l; upos[l]=p; upos[u]=-1; }
static inline void inc(int u){ if(cnt[u]++==0) udel(u); }
static inline void dec(int u){ if(--cnt[u]==0) uadd(u); }

static inline int code_of(const unsigned char *row, int s){
    const int *c=subcols+s*t; int x=0; for(int j=0;j<t;j++) x=x*v+row[c[j]]; return x; }

static void setcell(int r,int c,int y){
    unsigned char *row=A+(size_t)r*K; int x=row[c]; if(x==y) return;
    int n=nsubs_of[c]; int *L=subs_of[c]; int *P=posin[c]; int *R_=rc+(size_t)r*nsub;
    for(int i=0;i<n;i++){ int s=L[i]; int base=s*vt; int co=R_[s];
        int cn=co+(y-x)*vpow[t-1-P[i]]; dec(base+co); inc(base+cn); R_[s]=cn; }
    row[c]=y;
}
static inline int delta1(int r,int c,int y){
    unsigned char *row=A+(size_t)r*K; int x=row[c]; if(x==y) return 0;
    int n=nsubs_of[c]; int *L=subs_of[c]; int *P=posin[c]; int *R_=rc+(size_t)r*nsub; int d=0;
    for(int i=0;i<n;i++){ int s=L[i]; int base=s*vt; int co=R_[s];
        int cn=co+(y-x)*vpow[t-1-P[i]]; d+=(cnt[base+co]==1); d-=(cnt[base+cn]==0); }
    return d;
}
static void addrow(int r,int sign){
    unsigned char *row=A+(size_t)r*K; int *R_=rc+(size_t)r*nsub;
    for(int s=0;s<nsub;s++){ int co=code_of(row,s); R_[s]=co; int u=s*vt+co; if(sign>0) inc(u); else dec(u); }
}

/* greedy row augmentation: append rows, each built from a random missing tuple then coordinate ascent */
static void greedy_fill(int nseeds){
    unsigned char *bestrow=malloc(K), lock[256];
    int *ord=malloc(sizeof(int)*K);
    while(nunc>0 && N<NMAX){
        int r=N++; unsigned char *row=A+(size_t)r*K; memset(fixedc+(size_t)r*K,0,K);
        int base=nunc, bestgain=-1;
        for(int sd=0; sd<nseeds; sd++){
            int u=ulist[rnd()%nunc]; int s=u/vt, x=u%vt; const int *sc=subcols+s*t;
            memset(lock,0,K);
            for(int c=0;c<K;c++) row[c]=rnd()%v;
            for(int j=t-1;j>=0;j--){ row[sc[j]]=x%v; x/=v; lock[sc[j]]=1; }
            addrow(r,+1);
            for(int c=0;c<K;c++) ord[c]=c;
            for(int pass=0;pass<3;pass++){ int changed=0;
                for(int i=K-1;i>0;i--){ int j=rnd()%(i+1); int tmp=ord[i]; ord[i]=ord[j]; ord[j]=tmp; }
                for(int i=0;i<K;i++){ int c=ord[i]; if(lock[c]) continue; int y0=row[c], by=y0, bn=nunc;
                    for(int y=0;y<v;y++){ if(y==y0) continue; setcell(r,c,y); if(nunc<bn){bn=nunc;by=y;} }
                    setcell(r,c,by); if(by!=y0) changed=1; }
                if(!changed) break; }
            int gain=base-nunc;
            if(gain>bestgain){ bestgain=gain; memcpy(bestrow,row,K); }
            addrow(r,-1);
        }
        memcpy(row,bestrow,K); addrow(r,+1);
    }
    free(bestrow); free(ord);
}

static void write_array(const char *path,const unsigned char *M,int n){
    FILE *f=fopen(path,"w"); if(!f){perror(path);return;}
    for(int r=0;r<n;r++){ for(int c=0;c<K;c++) fprintf(f,c?" %d":"%d",M[(size_t)r*K+c]); fputc('\n',f);} fclose(f);
}

int main(int argc,char**argv){
    if(argc<10){ fprintf(stderr,"usage: caext BASE t v kbase cnew N seed seconds OUTPREFIX [unlock] [R] [T0]\n"); return 2; }
    const char *bpath=argv[1]; t=atoi(argv[2]); v=atoi(argv[3]); kb=atoi(argv[4]); int cnew=atoi(argv[5]);
    N=atoi(argv[6]); rs=0x9E3779B97F4A7C15ULL ^ (uint64_t)atoll(argv[7])*0x2545F4914F6CDD1DULL; if(!rs) rs=1;
    double secs=atof(argv[8]); const char *out=argv[9];
    int unlock = argc>10 ? atoi(argv[10]) : 0; int R = argc>11 ? atoi(argv[11]) : 12; double T0 = argc>12 ? atof(argv[12]) : 1.0; double pa = argc>13 ? atof(argv[13]) : 0; int phase = pa>0 ? 0 : 1;
    K=kb+cnew; NMAX=N;
    vpow[0]=1; for(int i=1;i<16;i++) vpow[i]=vpow[i-1]*v; vt=vpow[t];
    A=calloc((size_t)NMAX*K,1); fixedc=calloc((size_t)NMAX*K,1);
    for(size_t i=0;i<(size_t)NMAX*K;i++) A[i]=rnd()%v;
    Nb=0;
    if(strcmp(bpath,"-")){
        FILE *f=fopen(bpath,"r"); if(!f){perror(bpath);return 2;}
        int x; size_t i=0; int total=0;
        unsigned char *tmp=malloc(1<<26);
        while(fscanf(f,"%d",&x)==1){ tmp[total++]=x; }
        fclose(f);
        if(total%kb){ fprintf(stderr,"base size %d not multiple of kb\n",total); return 2; }
        Nb=total/kb;
        { int nfix=getenv("NFIX")?atoi(getenv("NFIX")):Nb, kfix=getenv("KFIX")?atoi(getenv("KFIX")):kb;
          for(int r=0;r<Nb && r<NMAX;r++) for(int c=0;c<kb;c++){ A[(size_t)r*K+c]=tmp[r*kb+c]; fixedc[(size_t)r*K+c]=(!unlock && r<nfix && c<kfix); }
          if(getenv("NFIX")) Nb=nfix; kfixg=kfix; }
        free(tmp); (void)i;
    }
    /* enumerate t-subsets of K */
    { long long n=1; for(int i=0;i<t;i++) n=n*(K-i)/(i+1); nsub=(int)n; }
    subcols=malloc(sizeof(int)*nsub*t);
    { int c[16]; for(int i=0;i<t;i++) c[i]=i; int s=0;
      while(1){ if(unlock || Nb==0 || c[t-1]>=kfixg){ memcpy(subcols+s*t,c,sizeof(int)*t); s++; }
        int i=t-1; while(i>=0 && c[i]==K-t+i) i--; if(i<0) break; c[i]++; for(int j=i+1;j<t;j++) c[j]=c[j-1]+1; }
      nsub=s; }
    subs_of=malloc(sizeof(int*)*K); posin=malloc(sizeof(int*)*K); nsubs_of=calloc(K,sizeof(int));
    for(int c=0;c<K;c++){ subs_of[c]=malloc(sizeof(int)*nsub); posin[c]=malloc(sizeof(int)*nsub); }
    for(int s=0;s<nsub;s++) for(int j=0;j<t;j++){ int c=subcols[s*t+j]; subs_of[c][nsubs_of[c]]=s; posin[c][nsubs_of[c]]=j; nsubs_of[c]++; }
    size_t M=(size_t)nsub*vt;
    rc=malloc(sizeof(int)*(size_t)NMAX*nsub);
    cnt=calloc(M,sizeof(uint16_t)); upos=malloc(sizeof(int)*M); ulist=malloc(sizeof(int)*M); nunc=0;
    for(size_t u=0;u<M;u++){ upos[u]=nunc; ulist[nunc++]=(int)u; }
    if(phase==0) N=Nb;
    for(int r=0;r<N;r++) addrow(r,+1);
    fprintf(stderr,"t=%d v=%d K=%d tracked-subsets-only (base %dx%d, +%d cols) N=%d tuples=%zu uncovered=%d unlock=%d R=%d\n",t,v,K,Nb,kb,cnew,N,M,nunc,unlock,R);

    unsigned char *best=malloc((size_t)NMAX*K); int bestunc=nunc; memcpy(best,A,(size_t)N*K);
    char path[1024]; double t0=now(), tlast=t0; long long it=0; double T=T0; int bestN=-1;
    int *cand=malloc(sizeof(int)*NMAX); unsigned char save[16]; int lastimp_it=0;
    while(1){
        if(nunc==0){
            snprintf(path,sizeof path,"%s_%d.txt",out,N); write_array(path,A,N); bestN=N;
            fprintf(stderr,"[%.1fs] SOLVED N=%d -> %s\n",now()-t0,N,path); fflush(stderr);
            /* delete row with fewest uniquely covered tuples (prefer non-base rows on ties) */
            int br=-1; long bu=1L<<60;
            for(int r=0;r<N;r++){ unsigned char *row=A+(size_t)r*K; long uq=0;
                int *R_=rc+(size_t)r*nsub; (void)row; for(int s=0;s<nsub;s++) if(cnt[s*vt+R_[s]]==1) uq++;
                if(r<Nb && !unlock) continue; long key=uq; if(key<bu){bu=key;br=r;} }
            if(br<0){ fprintf(stderr,"no deletable row\n"); break; }
            addrow(br,-1);
            int last=N-1;
            if(br!=last){ memcpy(A+(size_t)br*K,A+(size_t)last*K,K); memcpy(fixedc+(size_t)br*K,fixedc+(size_t)last*K,K); memcpy(rc+(size_t)br*nsub,rc+(size_t)last*nsub,sizeof(int)*nsub); }
            N--; bestunc=nunc; memcpy(best,A,(size_t)N*K); T=T0; lastimp_it=it;
            continue;
        }
        if((it&1023)==0){
            double tn=now(); if(tn-t0>secs) break;
            if(phase==0 && tn-t0>pa){ int u0=nunc; greedy_fill(16); phase=1; bestunc=nunc; memcpy(best,A,(size_t)N*K);
                fprintf(stderr,"[%.0fs] phase A left %d uncovered at N=%d; greedy rows -> N=%d unc=%d\n",tn-t0,u0,Nb,N,nunc); fflush(stderr); continue; }
            if(tn-tlast>10){ fprintf(stderr,"[%.0fs] N=%d unc=%d best=%d T=%.3f it=%lld\n",tn-t0,N,nunc,bestunc,T,it); fflush(stderr); tlast=tn; }
            T*=0.998; if(T<0.05) T=T0*0.5;
        }
        it++;
        int u=ulist[rnd()%nunc]; int s=u/vt; int code=u%vt; const int *sc=subcols+s*t; int val[16];
        { int x=code; for(int j=t-1;j>=0;j--){ val[j]=x%v; x/=v; } }
        { /* Nurmela-type single-cell move: rows at Hamming distance 1 from the tuple on S */
            int br=-1,bc=-1,by=0,bd=1<<30,nt=0;
            for(int r=0;r<N;r++){ const unsigned char *row=A+(size_t)r*K; int mis=0,mj=-1;
                for(int j=0;j<t;j++) if(row[sc[j]]!=val[j]){ if(++mis>1) break; mj=j; }
                if(mis!=1) continue; int c=sc[mj]; if(fixedc[(size_t)r*K+c]) continue;
                int d=delta1(r,c,val[mj]);
                if(d<bd){bd=d;br=r;bc=c;by=val[mj];nt=1;} else if(d==bd && rnd()%(++nt)==0){br=r;bc=c;by=val[mj];} }
            if(br>=0 && (bd<=0 || urand()<exp(-bd/T))){
                setcell(br,bc,by);
                if(nunc<bestunc){ bestunc=nunc; memcpy(best,A,(size_t)N*K); lastimp_it=it; }
                continue; }
            if(br>=0 && (rnd()%FALL)) continue; /* occasionally fall through to the multi-cell move */
        }
        /* candidate rows: all compatible fixed-touching rows (few) plus R random fully-free-on-S rows */
        int nc=0;
        for(int tries=0; tries<R*4 && nc<R; tries++){
            int r=rnd()%N; const unsigned char *fr=fixedc+(size_t)r*K, *row=A+(size_t)r*K; int ok=1;
            for(int j=0;j<t;j++) if(fr[sc[j]] && row[sc[j]]!=val[j]){ok=0;break;}
            if(ok) cand[nc++]=r;
        }
        if(Nb>0 && !unlock){ /* scan base rows for compatibility (they need fewer changes) */
            int nb0=nc, lim=(Nb<N?Nb:N), off=rnd()%lim;
            for(int q=0;q<lim && nc-nb0<R;q++){ int r=(q+off)%lim; const unsigned char *fr=fixedc+(size_t)r*K, *row=A+(size_t)r*K; int ok=1, anyfix=0;
                for(int j=0;j<t;j++){ if(fr[sc[j]]){ anyfix=1; if(row[sc[j]]!=val[j]){ok=0;break;} } }
                if(ok && anyfix) cand[nc++]=r; }
        }
        if(nc==0) continue;
        int bestr=-1, bestd=1<<30, nties=0;
        for(int i=0;i<nc;i++){ int r=cand[i]; unsigned char *row=A+(size_t)r*K; int before=nunc;
            for(int j=0;j<t;j++) save[j]=row[sc[j]];
            for(int j=0;j<t;j++) setcell(r,sc[j],val[j]);
            int d=nunc-before;
            for(int j=t-1;j>=0;j--) setcell(r,sc[j],save[j]);
            if(d<bestd){bestd=d;bestr=r;nties=1;} else if(d==bestd && rnd()%(++nties)==0) bestr=r;
        }
        if(bestd<=0 || urand()<exp(-bestd/T)){
            for(int j=0;j<t;j++) setcell(bestr,sc[j],val[j]);
            if(nunc<bestunc){ bestunc=nunc; memcpy(best,A,(size_t)N*K); lastimp_it=it; }
        }
    }
    snprintf(path,sizeof path,"%s_partial_N%d_unc%d.txt",out,N,bestunc); write_array(path,best,N);
    fprintf(stderr,"done: smallest solved N=%d; best partial at N=%d has %d uncovered -> %s\n",bestN,N,bestunc,path);
    printf("%d %d %d\n",bestN,N,bestunc);
    return 0;
}
