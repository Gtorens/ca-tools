"""Two projective evaluation blocks bound CAN(3,q²+q+1,q) by 2q³−1."""
from itertools import product
from geometry import Field

def projective_two_blocks(q):
    field=Field(q)
    add,mul=field.plus,field.times

    def cubic_has_root(a,b,c):
        return any(add[mul[x][add[mul[x][add[x][c]]][b]]][a]==0 for x in range(q))

    a,b,c=next((a,b,c) for a,b,c in product(range(1,q),range(q),range(q))
               if not cubic_has_root(a,b,c))
    coeff=[field.neg[a],field.neg[b],field.neg[c]]

    def multiply(x,y):
        z=[0]*5
        for i,u in enumerate(x):
            for j,v in enumerate(y):
                z[i+j]=add[z[i+j]][mul[u][v]]
        for d in (4,3):
            for i,w in enumerate(coeff):
                z[d-3+i]=add[z[d-3+i]][mul[z[d]][w]]
        return tuple(z[:3])

    def power(x,n):
        r=(1,0,0)
        while n:
            if n&1:r=multiply(r,x)
            x=multiply(x,x)
            n>>=1
        return r

    positions=[(1,y,z) for y,z in product(range(q),repeat=2)]
    positions.extend((0,1,z) for z in range(q))
    positions.append((0,0,1))
    for j,columns in enumerate((positions, [power(x,q**3-2) for x in positions])):
        for x,y,z in product(range(q),repeat=3):
            if j and x==y==z==0:continue
            yield tuple(add[add[mul[x][a]][mul[y][b]]][mul[z][c]] for a,b,c in columns)
