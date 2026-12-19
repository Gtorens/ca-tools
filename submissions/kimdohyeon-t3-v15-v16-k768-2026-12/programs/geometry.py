"""Construct secant-avoiding palettes with a polynomial-basis finite field."""
from dataclasses import dataclass
from itertools import combinations, product

MODULI = {4:(2,(1,1,1)), 8:(2,(1,1,0,1)), 9:(3,(1,0,1)),
          16:(2,(1,1,0,0,1)), 25:(5,(2,0,1)), 27:(3,(1,2,0,1)),
          32:(2,(1,0,1,0,0,1)), 64:(2,(1,1,0,0,0,0,1)),
          81:(3,(2,1,0,0,1)), 128:(2,(1,1,0,0,0,0,0,1)), 256:(2,(1,1,0,1,1,0,0,0,1))}


@dataclass
class Field:
    q: int

    def __post_init__(self):
        self.p, self.f = MODULI.get(self.q, (self.q, (0,1)))
        if self.p < 2 or any(self.p % i == 0 for i in range(2, int(self.p**.5)+1)):
            raise ValueError(f"unsupported field {self.q}")
        self.degree = len(self.f)-1
        self.plus = [[self.add(x,y) for y in range(self.q)] for x in range(self.q)]
        self.times = [[self.mul(x,y) for y in range(self.q)] for x in range(self.q)]
        self.neg = [row.index(0) for row in self.plus]
        self.inv = [None] + [row.index(1) for row in self.times[1:]]

    def digits(self, x):
        return [(x // self.p**i) % self.p for i in range(self.degree)]

    def encode(self, digits):
        return sum((c % self.p)*self.p**i for i,c in enumerate(digits))

    def add(self, x, y):
        if self.p == 2:
            return x ^ y
        return self.encode(a+b for a,b in zip(self.digits(x),self.digits(y)))

    def mul(self,x,y):
        if self.degree == 1:
            return x*y % self.p
        if self.p == 2:
            f=self.encode(self.f)
            z=0
            while y:
                if y & 1:
                    z ^= x
                y >>= 1
                x <<= 1
                if x & self.q:
                    x ^= f
            return z
        left=self.digits(x)
        coeff=[0]*self.degree
        for b in self.digits(y):
            for i,a in enumerate(left):
                coeff[i]=(coeff[i]+a*b)%self.p
            top=left[-1]
            left=[((-top*self.f[i])+(left[i-1] if i else 0))%self.p for i in range(self.degree)]
        return self.encode(coeff)

    def sub(self,x,y):
        return self.plus[x][self.neg[y]]

    def power(self,x,n):
        result=1
        while n:
            if n & 1:
                result=self.times[result][x]
            x=self.times[x][x]
            n >>= 1
        return result

    def sum(self,values):
        result=0
        for value in values:
            result=self.plus[result][value]
        return result

    def subfield(self,s):
        k=[x for x in range(self.q) if self.power(x,s)==x]
        if len(k)!=s:
            raise ValueError("not a subfield")
        return k

    def embed(self, small):
        if self.p!=small.p:
            raise ValueError("different characteristics")
        sub=self.subfield(small.q)
        if small.degree==1:
            return list(range(small.q))
        for x in sub:
            powers=[self.power(x,i) for i in range(small.degree+1)]
            def evaluate(coefs):
                return self.sum(self.times[a][b] for a,b in zip(coefs,powers))
            if evaluate(small.f)==0:
                image=[evaluate(small.digits(a)) for a in range(small.q)]
                if len(set(image))==small.q:
                    return image
        raise ValueError("no embedding")

    def basis_over(self,k):
        span={0}
        basis=[]
        for theta in range(2,self.q):
            powers=[self.power(theta,i) for i in range(self.degree+1)]
            d=0
            size=1
            while size<self.q:
                d+=1
                size*=len(k)
            if size!=self.q:
                raise ValueError("invalid extension degree")
            basis=powers[:d]
            span={0}
            for x in basis:
                span={self.plus[y][self.times[c][x]] for y,c in product(span,k)}
            if len(span)==self.q:
                return basis
        raise ValueError("proper extension required")


def parabola(field,h):
    return [[(x,field.times[x][x]) for x in range(h)]]


def horizontal(field):
    return [[(0,w),(1,w)] for w in range(field.q)]


def triangles(field,r=2):
    if field.q<3 or r in (0,1) or not 0<=r<field.q:
        return []
    one_r=field.sub(1,r)
    if field.p==2:
        indexes=range(1,field.q)
    else:
        remaining=set(range(1,field.q))
        indexes=[]
        while remaining:
            z=min(remaining)
            cycle=[]
            while z in remaining:
                remaining.remove(z)
                cycle.append(z)
                z=field.times[2][z]
            indexes.extend(cycle[0:len(cycle)-1:2])
    return [[(0,field.times[r][z]),(1,field.times[one_r][z]),
             (r,field.times[field.times[r][one_r]][z])] for z in indexes]


def unital(field,s):
    """All affine points of a classical unital, with their nonvertical tangents."""
    if s*s!=field.q or len(field.subfield(s))!=s:
        raise ValueError("square field required")
    return [(x,y,field.power(x,s)) for x,y in product(range(field.q),repeat=2)
            if field.plus[field.power(y,s)][y]==field.power(x,s+1)]


def embed_matching(field, small, matching):
    embedding=field.embed(small)
    return [tuple(embedding[x] for x in pair) for pair in matching]


def lift_pairs(field,small,matching):
    """Lift each matched point to q/s two-point groups."""
    k=field.subfield(small.q)
    _,theta,*rest=field.basis_over(k)
    basis=[theta,*rest]
    for a,b,m in embed_matching(field,small,matching):
        for coefficients in product(k,repeat=len(basis)):
            v=field.sum(field.times[t][c] for t,c in zip(basis,coefficients))
            y=field.plus[b][v]
            yield [(a,y),(field.plus[a][theta],field.plus[y][field.times[m][theta]])]


def lift_palette(field,small,matching,palette):
    """Lift a whole subfield palette per matched point and per vertical offset."""
    k=field.subfield(small.q)
    basis=field.basis_over(k)
    if len(basis)<3:
        raise ValueError("extension degree at least three required")
    theta,theta2=basis[1:3]
    offset_basis=basis[1:2]+basis[3:]
    embed=field.embed(small)
    for a,b,m in embed_matching(field,small,matching):
        for coefficients in product(k,repeat=len(offset_basis)):
            base_y=field.plus[b][field.sum(field.times[t][c] for t,c in zip(offset_basis,coefficients))]
            for group in palette:
                points=[]
                for u,w in group:
                    du=field.times[theta][embed[u]]
                    points.append((field.plus[a][du],
                                   field.sum([base_y,field.times[m][du],field.times[theta2][embed[w]]])))
                yield points


def vertical_copies(field,small,palette):
    k=field.subfield(small.q)
    basis=field.basis_over(k)[1:]
    embed=field.embed(small)
    for coefficients in product(k,repeat=len(basis)):
        v=field.sum(field.times[t][c] for t,c in zip(basis,coefficients))
        for group in palette:
            yield [(embed[u],field.plus[embed[w]][v]) for u,w in group]


def polynomial_pair_lift(field,small,matching):
    """Lift an incidence matching in a residue field, with no subfield assumption."""
    p=field.p
    k=small.degree
    if p!=small.p or field.degree<2*k:
        raise ValueError("need matching characteristic and ambient degree at least 2k")
    # In the ambient theta basis, each degree <k representative has the same label.
    modulus=sum(c*p**i for i,c in enumerate(small.f))
    for a,b,m in matching:
        for c in range(p**(field.degree-k)):
            y=field.plus[b][field.times[modulus][c]]
            yield [(a,y),(field.plus[a][modulus],field.plus[y][field.times[m][modulus]])]


def prime_digit_pairs(p):
    """Parabolic chords separated by a base-5 restricted-digit set."""
    if p<2 or any(p%d==0 for d in range(2,int(p**.5)+1)):
        raise ValueError("prime order required")
    r=0
    while 3*25**(r+1)<=p:
        r+=1
    d=5**r
    levels=[0]
    for i in range(r):
        levels=[a+25**i*(b+5*c) for a,b,c in product(levels,(0,2),range(5))]
    for a,c in product(levels,range(d)):
        yield [(c,(c*c+a)%p),(c+d,((c+d)**2+a)%p)]


def polynomial_arc_lift(field,small,matching,h):
    """Residue-field matching lift with a parabolic arc per group."""
    p=field.p
    k=small.degree
    n=field.degree
    e=0
    while p**e<h:
        e+=1
    if h<2 or p!=small.p or n<2*k+2*e-1:
        raise ValueError("invalid h, characteristic or ambient degree")
    a,m=field.plus,field.times
    g=sum(c*p**i for i,c in enumerate(small.f))
    g2=m[g][g]
    offsets=[c for c in range(p**(n-k)) if (c//p**k)%p**(2*e-1)==0]
    for x,y,slope in matching:
        for c in offsets:
            base=a[y][m[g][c]]
            pts=[]
            for t in range(h):
                dx=m[g][t]
                pts.append((a[x][dx],a[a[base][m[slope][dx]]][m[g2][m[t][t]]]))
            yield pts


def prime_digit_arcs(p,h):
    """Prime-order version for any fixed h, using h sibling x coordinates."""
    if h<2 or h>p or p<2 or any(p%d==0 for d in range(2,int(p**.5)+1)):
        raise ValueError("unsupported prime or arc size")
    r=0
    while (h*h+1)*25**(r+1)<=p:
        r+=1
    d=5**r
    levels=[0]
    for i in range(r):
        levels=[a+25**i*(b+5*c) for a,b,c in product(levels,(0,2),range(5))]
    for a,c in product(levels,range(d)):
        yield [(x,(x*x+a)%p) for x in (c+j*d for j in range(h))]
