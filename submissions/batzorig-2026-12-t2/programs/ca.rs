// usage: ca v k N secs threads seed sym(1/0) outdir
use std::{env,fs,sync::{Arc,Mutex,atomic::{AtomicBool,Ordering}},time::{Instant,Duration},thread,collections::HashSet};
struct R(u64);
impl R{fn n(&mut self)->u64{self.0^=self.0<<13;self.0^=self.0>>7;self.0^=self.0<<17;self.0.wrapping_mul(0x2545F4914F6CDD1D)} fn b(&mut self,n:usize)->usize{(((self.n()>>32)*(n as u64))>>32) as usize} fn f(&mut self)->f64{(self.n()>>11) as f64/(1u64<<53) as f64}}
#[derive(Clone)] struct RowT{h:Vec<usize>,size:usize,vars:Vec<Vec<Vec<(u16,u16)>>>} // vars[j][choice]=list (col,sym)
#[derive(Clone)] struct Cfg{desc:String,v:usize,k:usize,n:usize,g:Vec<Vec<u16>>,rows:Vec<RowT>,orb:Vec<u32>,no:usize,wt:Vec<u32>,start:Vec<u32>,el:Vec<(u16,u16)>}
#[derive(Clone)] struct St{cfg:Arc<Cfg>,ch:Vec<Vec<usize>>,best:u32,t:f64}
fn zperm(v:usize,d:usize,w:usize)->Vec<usize>{let mut p:Vec<usize>=(0..v).collect();for c in 0..w{for i in 0..d{p[c*d+i]=c*d+(i+1)%d}}p}
fn pw(p:&Vec<usize>,e:usize)->Vec<usize>{(0..p.len()).map(|x|{let mut y=x;for _ in 0..e{y=p[y]}y}).collect()}
fn gen(v:usize,k:usize,n:usize,r:&mut R,sym:bool)->Option<Cfg>{
 let np=v*k; let (m,g)=if sym{let mut m=1+r.b(k.min(40)); if r.b(6)==0{m=1} (m,if r.b(4)==0{1}else{2+r.b(v-1)})}else{(1,1)}; let l=m*g; if sym&&(l<2||l>n){return None}
 // columns: cycles of length dividing m
 let mut ls=vec![]; let mut left=k; if k%m>3&&r.b(4)>0{return None} let dv:Vec<usize>=(1..=m).filter(|d|m%d==0).collect();
 while left>0{let c:Vec<usize>=dv.iter().cloned().filter(|d|*d<=left).collect(); let d=if left>=m&&r.b(12)>0{m}else{c[c.len()-1-r.b(c.len().min(2))]}; ls.push(d);left-=d}
 ls.sort();ls.reverse(); let e=if r.b(2)==0{0}else{r.b(g)};
 let mut sig:Vec<usize>=vec![0;np];let mut tau=sig.clone(); let mut c0=0; let mut ds=format!("m{} g{} e{} |",m,g,e);
 let mainw={let w=v/g.max(1); if r.b(5)==0&&w>1{w-1}else{w}};
 for (ci,&len) in ls.iter().enumerate(){ let mut ok=false;
  for tr in 0..60{ let (d,w)=if len==m&&(tr<30||ci==0){(g,mainw)}else{let d=1+r.b(v);(d,1+r.b(v/d))}; let z=zperm(v,d,w); let (i,j)=if len==m&&d==g{(e%d,1%d)}else{(r.b(d),r.b(d))};
   // tau=z^j , sigma^len=z^i ; need z^(j g)=1, z^(i m/len)=z^(j e)
   if (j*g)%d!=0||(i*(m/len))%d!=(j*e)%d{continue}
   let zi=pw(&z,i);let zj=pw(&z,j); for c in 0..len{for x in 0..v{let p=(c0+c)*v+x; tau[p]=(c0+c)*v+zj[x]; sig[p]=if c+1<len{(c0+c+1)*v+x}else{c0*v+zi[x]}}}
   ds+=&format!(" {}:{}x{}^{},{}",len,d,w,i,j); ok=true;break}
  if !ok{return None} c0+=len}
 let mut els=vec![];let mut a:Vec<usize>=(0..np).collect(); for _ in 0..m{let mut b=a.clone();for _ in 0..g{els.push(b.iter().map(|&x|x as u16).collect::<Vec<u16>>());b=b.iter().map(|&x|tau[x]).collect()} a=a.iter().map(|&x|sig[x]).collect()}
 {let s:HashSet<&Vec<u16>>=els.iter().collect(); if s.len()!=l{return None}}
 // subgroups as element index lists: cyclic ones + whole
 let idx=|a:usize,b:usize|a*g+b; let mul=|x:usize,y:usize|{let a=x/g+y/g;let mut b=x%g+y%g;let aa=if a>=m{b+=e;a-m}else{a};idx(aa,b%g)};
 let mut subs:Vec<Vec<usize>>=vec![(0..l).collect()]; for x in 0..l{let mut s=vec![0];let mut y=x;while y!=0{s.push(y);y=mul(y,x)} s.sort(); if !subs.contains(&s){subs.push(s)}}
 let mut types=vec![]; for h in &subs{ let mut seen=vec![false;k];let mut vars=vec![];let mut ok=true;
  for c in 0..k{if seen[c]{continue} let mut chs=vec![]; let mut cols=vec![];
   for x in 0..v{let mut im:Vec<(u16,u16)>=h.iter().map(|&q|{let p=els[q][c*v+x] as usize;((p/v) as u16,(p%v) as u16)}).collect();im.sort();im.dedup();let mut cc:Vec<u16>=im.iter().map(|p|p.0).collect();cols=cc.clone();cols.dedup();let z=cc.len();cc.dedup();if cc.len()==z{chs.push(im)}}
   for q in cols{seen[q as usize]=true} if chs.is_empty(){ok=false;break} vars.push(chs)}
  if ok{types.push(RowT{h:h.clone(),size:l/h.len(),vars})}}
 let full=types.iter().position(|t|t.h.len()==1)?; let short:Vec<usize>=(0..types.len()).filter(|&i|i!=full).collect();
 // composition
 let mut q=n/l; if !short.is_empty()&&q>0&&r.b(3)==0{q-=1} let mut rem=n-q*l; let mut rows=vec![types[full].clone();q]; let mut cnt=0;
 while rem>0&&cnt<14{let c:Vec<usize>=short.iter().cloned().filter(|&i|types[i].size<=rem).collect(); if c.is_empty(){break} let i=c[r.b(c.len())]; rem-=types[i].size; rows.push(types[i].clone());cnt+=1}
 if rows.is_empty()||rem>0&&l>1&&r.b(3)>0{return None}
 let nn=n-rem; if nn<v*v{return None}
 ds+=&format!(" | full {} short {:?} N{}",q,rows[q..].iter().map(|t|t.size).collect::<Vec<_>>(),nn);
 let mut orb=vec![u32::MAX;np*np];let mut no=0;let mut wt=vec![];let mut start=vec![0u32];let mut el=vec![];
 for p in 0..np{for p2 in (p/v+1)*v..np{ if orb[p*np+p2]!=u32::MAX{continue} for x in &els{let (a,b)=(x[p] as usize,x[p2] as usize); let (a,b)=if a<b{(a,b)}else{(b,a)}; if orb[a*np+b]==u32::MAX{orb[a*np+b]=no;orb[b*np+a]=no;el.push((a as u16,b as u16))}} no+=1; wt.push(el.len() as u32-start[start.len()-1]);start.push(el.len() as u32)}}
 Some(Cfg{desc:ds,v,k,n:nn,g:els,rows,orb,no:no as usize,wt,start,el})}
fn anneal(s:&mut St,moves:u64,t0:f64,t1:f64,r:&mut R,stop:&AtomicBool)->u32{
 let c=s.cfg.clone();let (v,np)=(c.v,c.v*c.k); let mut cnt=vec![0u16;c.no]; let mut sy:Vec<Vec<u16>>=vec![];
 let mut varof:Vec<Vec<usize>>=vec![];
 for (i,t) in c.rows.iter().enumerate(){let mut y=vec![0u16;c.k];let mut vo=vec![0;c.k];for (j,va) in t.vars.iter().enumerate(){for &(a,x) in &va[s.ch[i][j]]{y[a as usize]=x;vo[a as usize]=j}} for a in 0..c.k{for b in a+1..c.k{cnt[c.orb[(a*v+y[a] as usize)*np+b*v+y[b] as usize] as usize]+=1}} sy.push(y);varof.push(vo)}
 let mut un:Vec<u32>=vec![];let mut pos=vec![u32::MAX;c.no];let mut cost=0i64; for o in 0..c.no{if cnt[o]==0{pos[o]=un.len() as u32;un.push(o as u32);cost+=c.wt[o] as i64}}
 let wbar=c.el.len() as f64/c.no as f64; let mut best=cost; let mut bestch=s.ch.clone(); let mut touched:Vec<u32>=Vec::with_capacity(4096); let nr=c.rows.len(); let mut t=t0;let al=(t1/t0).powf(1000.0/moves as f64);
 let mut mv=0u64; while mv<moves&&cost>0{ mv+=1; if mv%1000==0{t*=al; if stop.load(Ordering::Relaxed){break}}
  let i; let j; let nc; if r.b(100)<55{ let o=un[r.b(un.len())] as usize; let (a,b)=c.el[(c.start[o]+r.b((c.start[o+1]-c.start[o]) as usize) as u32) as usize]; i=r.b(nr); let (a,b)=(a as usize,b as usize); let ha=sy[i][a/v] as usize==a%v; let hb=sy[i][b/v] as usize==b%v; let p=if ha&&!hb{b}else if hb&&!ha{a}else if r.b(2)==0{a}else{b}; j=varof[i][p/v]; match c.rows[i].vars[j].iter().position(|z|z.iter().any(|q|q.0 as usize==p/v&&q.1 as usize==p%v)){Some(x)=>nc=x,None=>continue}
  }else{i=r.b(nr);j=r.b(c.rows[i].vars.len());nc=r.b(c.rows[i].vars[j].len())}
  let oc=s.ch[i][j]; if nc==oc{continue}
  let ov=&c.rows[i].vars[j][oc];let nv=&c.rows[i].vars[j][nc]; let y=&mut sy[i]; touched.clear(); let mut d=0i64;
  for &(a,x) in ov{let row=&c.orb[(a as usize*v+x as usize)*np..]; for b in 0..c.k{ if b==a as usize||(varof[i][b]==j&&b<a as usize){continue} let o=row[b*v+y[b] as usize] as usize; cnt[o]-=1; if cnt[o]==0{d+=c.wt[o] as i64} touched.push(o as u32)}}
  let sp=touched.len(); for &(a,x) in nv{y[a as usize]=x}
  for &(a,x) in nv{let row=&c.orb[(a as usize*v+x as usize)*np..]; for b in 0..c.k{ if b==a as usize||(varof[i][b]==j&&b<a as usize){continue} let o=row[b*v+y[b] as usize] as usize; if cnt[o]==0{d-=c.wt[o] as i64} cnt[o]+=1; touched.push(o as u32)}}
  if d<=0||r.f()<(-(d as f64)/(wbar*t)).exp(){ cost+=d;s.ch[i][j]=nc; for &o in &touched{let o=o as usize; if cnt[o]==0{if pos[o]==u32::MAX{pos[o]=un.len() as u32;un.push(o as u32)}}else if pos[o]!=u32::MAX{let p=pos[o] as usize;let l=un.pop().unwrap();if l as usize!=o{un[p]=l;pos[l as usize]=p as u32}pos[o]=u32::MAX}}
   if cost<best{best=cost;bestch=s.ch.clone()}
  }else{for (q,&o) in touched.iter().enumerate(){if q<sp{cnt[o as usize]+=1}else{cnt[o as usize]-=1}} for &(a,x) in ov{y[a as usize]=x}}
 }
 if best==0||stop.load(Ordering::Relaxed){s.ch=bestch} s.best=s.best.min(best as u32); best as u32}
fn expand(s:&St)->Vec<Vec<u16>>{let c=&s.cfg;let mut out=vec![];for (i,t) in c.rows.iter().enumerate(){let mut y=vec![0u16;c.k];for (j,va) in t.vars.iter().enumerate(){for &(a,x) in &va[s.ch[i][j]]{y[a as usize]=x}} let mut seen:HashSet<Vec<u16>>=HashSet::new(); for g in &c.g{let mut z=vec![0u16;c.k];for a in 0..c.k{let p=g[a*c.v+y[a] as usize] as usize;z[p/c.v]=(p%c.v) as u16} if seen.insert(z.clone()){out.push(z)}}}out}
fn covers(a:&Vec<Vec<u16>>,k:usize,v:usize)->bool{for i in 0..k{for j in i+1..k{let mut s=vec![false;v*v];let mut q=0;for r in a{let p=r[i] as usize*v+r[j] as usize;if !s[p]{s[p]=true;q+=1}}if q<v*v{return false}}}true}
fn main(){let a:Vec<String>=env::args().collect();let p=|i:usize|a[i].parse::<usize>().unwrap();let (v,k,n,secs,th,seed,sym)=(p(1),p(2),p(3),p(4),p(5),p(6),p(7)==1);let dir=a[8].clone();
 let t0=Instant::now();let end=Duration::from_secs(secs as u64);let stop=Arc::new(AtomicBool::new(false)); let pool:Arc<Mutex<Vec<St>>>=Arc::new(Mutex::new(vec![]));let res:Arc<Mutex<Option<(String,usize)>>>=Arc::new(Mutex::new(None)); let tried=Arc::new(Mutex::new(0usize));
 let mut hs=vec![]; for q in 0..th{let (stop,pool,res,tried,dir)=(stop.clone(),pool.clone(),res.clone(),tried.clone(),dir.clone()); hs.push(thread::spawn(move||{let mut r=R((seed as u64*1000003+q as u64*7919+(v*k*n) as u64).wrapping_mul(0x9E3779B97F4A7C15)|1);for _ in 0..20{r.n();}
  while t0.elapsed()<end&&!stop.load(Ordering::Relaxed){ let frac=t0.elapsed().as_secs_f64()/end.as_secs_f64(); let explore=r.f()<(if frac<0.4{0.85}else{0.35});
   let mut s; let budget; if explore||pool.lock().unwrap().is_empty(){ let c=loop{if let Some(c)=gen(v,k,n,&mut r,sym){break c} if t0.elapsed()>=end||stop.load(Ordering::Relaxed){return}}; let ch=c.rows.iter().map(|t|t.vars.iter().map(|x|r.b(x.len())).collect()).collect(); s=St{cfg:Arc::new(c),ch,best:u32::MAX,t:1.0}; *tried.lock().unwrap()+=1; budget=150_000.0
   }else{ let mut pl=pool.lock().unwrap(); pl.sort_by(|a,b|a.best.cmp(&b.best)); pl.truncate(40); let i=(r.f().powi(2)*pl.len() as f64) as usize; s=pl[i].clone(); pl[i].t=(pl[i].t*1.6).min(400.0); budget=300_000.0*s.t; drop(pl)}
   let hot=if s.best==u32::MAX||r.b(2)==0{0.9}else{0.45}; let b=anneal(&mut s,budget as u64,hot,0.12,&mut r,&stop);
   if b==0{let arr=expand(&s); if covers(&arr,k,v)&&!stop.swap(true,Ordering::SeqCst){let f=format!("{}/CA_{}_2_{}_{}.txt",dir,arr.len(),k,v);fs::write(&f,arr.iter().map(|r|r.iter().map(|x|x.to_string()).collect::<Vec<_>>().join(" ")).collect::<Vec<_>>().join("\n")+"\n").unwrap();*res.lock().unwrap()=Some((s.cfg.desc.clone(),arr.len()))}}
   else if explore{let mut pl=pool.lock().unwrap();pl.push(s)} else {let mut pl=pool.lock().unwrap(); for z in pl.iter_mut(){if Arc::ptr_eq(&z.cfg,&s.cfg){z.ch=s.ch.clone();z.best=z.best.min(s.best)}}}
  }}))} for h in hs{h.join().unwrap()}
 let r=res.lock().unwrap().clone();let mut pl=pool.lock().unwrap();pl.sort_by(|a,b|a.best.cmp(&b.best)); let b:Vec<String>=pl.iter().take(3).map(|s|format!("{} [{}]",s.best,s.cfg.desc)).collect();
 println!("v{} k{} N{} {} {:.0}s tried{} {}",v,k,n,if r.is_some(){"FOUND"}else{"no"},t0.elapsed().as_secs_f64(),tried.lock().unwrap(),match r{Some((d,n))=>format!("N={} {}",n,d),None=>b.join(" ; ")});}
