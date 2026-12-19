"""Algebraic row generators for constructions introduced in Phase 3."""
from itertools import product

from construct import base_field, witness


def packed_profile(m, d, packed, q):
    """One parabola per full color and q disjoint horizontal pairs per packed color."""
    if not 0 <= packed <= d or d + (q - 1) * packed > m:
        raise ValueError("too many source groups")
    groups = [(j, tuple((u, u) for u in range(q))) for j in range(d - packed)]
    for j in range(d - packed, d):
        groups.extend((j, ((0, z), (1, z))) for z in range(q))
    return groups + [(None, ())] * (m - len(groups))


def palette_replication(base, pair, q, groups):
    """Use plane points (u,w), with distinct u in each group.
    Every triple with a repeated group in a single color must be noncollinear.
    That condition is checked before construction.
    """
    from itertools import combinations

    add, mul = base_field(q)
    m = witness(base, 3, q)
    b = witness(pair, 1, q)
    if len(groups) != m:
        raise ValueError("one palette is required for each base column")
    neg = [next(y for y in range(q) if add(x, y) == 0) for x in range(q)]
    def sub(x, y):
        return add(x, neg[y])
    by_color = {}
    for j, (color, points) in enumerate(groups):
        if color is None:
            if points:
                raise ValueError("singleton must have an empty palette")
            continue
        if not 0 <= color < b or len(points) < 2:
            raise ValueError("invalid active group")
        if any(not (0 <= x < q and 0 <= y < q) for x, y in points):
            raise ValueError("invalid field point")
        if len({x for x, _ in points}) != len(points):
            raise ValueError("repeated first coordinate")
        by_color.setdefault(color, []).extend((j, p) for p in points)
    for columns in by_color.values():
        for (i, (u,v)), (j, (x,y)), (k, (s,t)) in combinations(columns,3):
            if len({i,j,k}) == 3:
                continue
            if mul(sub(x,u),sub(t,v)) == mul(sub(s,u),sub(y,v)):
                raise ValueError("collinear triple with repeated group in one color")
    coords = [(i,color,u,w) for i,(color, points) in enumerate(groups)
              for u,w in (points if points else ((0,0),))]
    rows = [tuple(row[i] for i,_,_,_ in coords) for row in base]
    for b0 in range(1,q):
        slopes = [mul(b0,u) for u in range(q)]
        rows.extend(tuple(add(row[j],slopes[u]) if j is not None else 0
                          for _,j,u,_ in coords) for row in pair)
    for a0,b0,c0 in product(range(q),range(q),range(1,q)):
        linear = [add(a0,mul(b0,u)) for u in range(q)]
        quadratic = [mul(c0,w) for w in range(q)]
        rows.append(tuple(add(linear[u],quadratic[w]) if j is not None else c0
                          for _,j,u,w in coords))
    return rows


def packed_replication(base, pair, q, d, packed):
    """Canonical palettes. An ordinary color uses the parabola w=u²."""
    _, mul = base_field(q)
    groups = packed_profile(len(base[0]), d, packed, q)
    groups = [(color, tuple((u,mul(u,u)) for u,_ in points))
              if color is not None and color < d - packed else (color,points)
              for color,points in groups]
    return palette_replication(base,pair,q,groups)


def quadratic_extension(q):
    """Tables for F_(q²)=F_q[X]/(X²+bX+c), using the first rootless monic quadratic."""
    add, mul = base_field(q)
    for b,c in product(range(q),range(1,q)):
        if all(add(add(mul(x,x),mul(b,x)),c) for x in range(q)):
            break
    else:
        raise ValueError("quadratic extension unavailable")
    minus_b = next(x for x in range(q) if add(x,b) == 0)
    minus_c = next(x for x in range(q) if add(x,c) == 0)
    def plus(x,y):
        return add(x%q,y%q) + q*add(x//q,y//q)
    def times(x,y):
        a,d = x%q,x//q
        e,f = y%q,y//q
        df = mul(d,f)
        return add(mul(a,e),mul(df,minus_c)) + q*add(add(mul(a,f),mul(d,e)),mul(df,minus_b))
    return add, plus, times


def spread_cost(q,d):
    if not 1 <= d <= q*q:
        raise ValueError("spread needs 1 to q² doubled groups")
    if d == 1:
        return 0
    return q**4 - (q**3 if d <= q else q**2)


def spread_replication(base,triple,q,d):
    """Strength-four partial doubling using a quadratic extension for the 2+2 leave."""
    m = witness(base,4,q)
    if witness(triple,3,q) < m or not 1 <= d <= min(m,q*q):
        raise ValueError("invalid ingredient width")
    add,plus,times = quadratic_extension(q)
    rows = [row + row[:d] for row in base]
    rows.extend(row[:m] + tuple(add(value,s) for value in row[:d])
                for s in range(1,q) for row in triple)
    if d == 1:
        return rows
    for a,b in product(range(q*q),repeat=2):
        values = [plus(a,times(b,i)) for i in range(d)]
        diffs = [value//q for value in values]
        if len(set(diffs)) == 1:
            continue
        first = tuple(value%q for value in values)
        second = tuple(add(x,y) for x,y in zip(first,diffs))
        rows.append(first + (0,)*(m-d) + second)
    return rows


def triangle_layout(m,d,q):
    """Number of full triangle palettes, final partial palette, and output width."""
    if q<4 or q & (q-1) or not 1<=d<=m:
        raise ValueError("triangle packing requires an even field and d<=m")
    full=min(d,(m-d)//(q-2))
    slack=m-d-full*(q-2)
    tail=min(q-1,slack+1) if full<d else 0
    if 2*tail<=q-1:
        tail=0
    width=m+(q-1)*d+(q-1)*full+max(0,2*tail-(q-1))
    return full,tail,width


def triangle_replication(base,pair,q,d):
    """In characteristic two, every nonzero z indexes a separate triangle."""
    add,mul=base_field(q)
    m=len(base[0])
    full,tail,_=triangle_layout(m,d,q)
    r=2
    scales=(r,add(1,r),mul(r,add(1,r)))
    xs=(0,1,r)
    groups=[]
    for j in range(d):
        count=q-1 if j<full else tail if j==full else 0
        if count:
            groups.extend((j,tuple((x,mul(z,y)) for x,y in zip(xs,scales)))
                          for z in range(1,count+1))
        else:
            groups.append((j,tuple((u,mul(u,u)) for u in range(q))))
    groups.extend([(None,())]*(m-len(groups)))
    return palette_replication(base,pair,q,groups)


def two_planes(base,pair,q,active):
    """Separate horizontal fibers and within-group interpolation in two blocks."""
    m=witness(base,3,q)
    b=witness(pair,1,q)
    if not 1<=active<=min(m,q*b):
        raise ValueError("not enough pair columns for the active groups")
    add,mul=base_field(q)
    coords=[(i,i//q,i%q,u) for i in range(active) for u in range(q)]
    coords.extend((i,None,0,0) for i in range(active,m))
    rows=[tuple(row[i] for i,_,_,_ in coords) for row in base]
    for slope in range(1,q):
        linear=[mul(slope,u) for u in range(q)]
        rows.extend(tuple(add(row[j],linear[u]) if j is not None else 0
                          for _,j,_,u in coords) for row in pair)
    squared=[mul(u,u) for u in range(q)]
    for a,b,c in product(range(q),range(q),range(1,q)):
        linear=[add(a,mul(b,u)) for u in range(q)]
        shift=[mul(c,z) for z in range(q)]
        curved=[add(linear[u],shift[squared[u]]) for u in range(q)]
        rows.append(tuple(add(curved[u],shift[z]) if j is not None else c
                          for _,j,z,u in coords))
        if b:
            rows.append(tuple(add(linear[u],shift[z]) if j is not None else 0
                              for _,j,z,u in coords))
    return rows
