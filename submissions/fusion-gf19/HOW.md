# CA(6855;3,20,18)

Construction: delete the zero polynomial and 1 scalar orbits of size 3 from the order-19 Bush orthogonal array. Keep the nonzero evaluations. Assign a value from 1 through 18 at each remaining zero evaluation, with the assignments equivariant under the multiplicative subgroup of size 3. A SAT instance chose these assignments so that every interaction lost from the deleted rows has a witness. Subtract one from each final entry.

Built from: polynomials of degree less than 3 over GF(19), evaluated on the field and at infinity (the leading coefficient of degree 2). It is an index-one orthogonal array because any 3 columns determine the polynomial. The finite field arrays and the fusion construction follow Bush and Colbourn, Kéri, Rivas Soriano and Schlage-Puchta. Nayeri, Colbourn and Konjevod previously optimized fused arrays by reassigning flexible entries. The orbit choice and the explicit SAT completion specify this witness. [Bush](https://doi.org/10.1214/aoms/1177729387) · [CKRS](https://doi.org/10.1016/j.dam.2010.03.008) · [NCK](https://doi.org/10.1016/j.ejc.2012.07.017)

Program: the following Python 3 recipe reproduces the exact submitted bytes. For each retained representative, in lexicographic coefficient order, the packed certificate supplies one unsigned byte per zero evaluation in column order. The search used PySAT 1.9.dev25, Glucose 4, random seed 2902 and a subgroup of order 3.

```python
import base64
import hashlib
import itertools
import zlib
from pathlib import Path

encoded = (
    'c-n<liISus46P_vfXMOxAG-;Mg55n!RoAGw-%G*(AcDbD6$5C&8UjFXJZ2MAG!7GhDgY(|z{S4|5rc88'
    '?OCGGqh^b$lBz5PQ_KOxQjJC4<*WE$NibfKJYiO-4vyu!jaY$)sscaSu8U-<0zA=~gyO@3_{$2qS0lfo'
    'EF$M|DQm<pu@)$!T=%Myc*fW~j!1GGEGNTu!U=}@W0~KMrbiAwkCuD_wGc%N>LxbPNBDho1^0*8Z*Qu6'
    'YNY3pL7ECW2m<+zJnEUb1vtVQ!ZQT=T(a6@WY!6Ff#W_U?OD_XV5%clm!5`$xcVwDY~JYY-wy1V;SEI<'
    'Tb6Fo%QU%+7L5M@+D>}^gR)LukkI9`MdHgQ{z)0<(_6K;i7D2dxB&VtSq8(^ncd5^Bop+}1fl!wDTOG+'
    'P}Rd_<}xY9o&?&vHAHUP*Sxm7wH(M(R7JBmJ#c1fS?65wCO#%`NAMw|Yo8nmsPz;zOFGRqumN1iQi@8t'
    '##SNmN+^8{ozxhzbBAfga1$jCrXlf578g}VqF@3n5V2L}xzrTNw`sJzq6XNLs^ncRY%!)#YOZB)Vj$V('
    '-j0!l*m~&7l0%KRn}7_eNNM)9<l(5k`*PCzK6(37K*t|_m;E+y%OsOe*PNzq$6#m~X!msr-)l|ZhPg%Q'
    '9JByxpSe718FlrNq*I(DICp7J_%T;cWK#a4sGbtR_fcf>?~P+k{@Bg^$|yfp(&8;|z?X-WYvaqdnZg%*'
    'jho=!s}x*(E|4!r49-bwSzE(%qN$GEiwmVudeDb*uVVw{*%ujo{aK{;>fL%Tg@Kuu3;Eh^6uaI4WnPPL'
    '?rRoTmJn9mS@Hd9!0jCOc^sLr8QtJ4t+T*RlGT?krg2T>r@xkal!dcdb!R~D+|0h@ec@8yr{jCN*J-*I'
    '=3^VNeAO@i6D&*m1$ekskN#5DwlKl&4gU`;J0Za'
)
fills = iter(zlib.decompress(base64.b85decode(encoded)))
rows = []
q = 19
removed = [(4, 1, 14)]
scalars = [s for s in range(1, q) if pow(s, 3, q) == 1]
for f in itertools.product(range(q), repeat=3):
    if not any(f) or f in removed:
        continue
    first = next(x for x in f if x)
    if first != min(s * first % q for s in scalars):
        continue
    values = [sum(a * pow(j, d, q) for d, a in enumerate(f)) % q for j in range(q)] + [f[-1]]
    filled = [x or next(fills) for x in values]
    for s in scalars:
        rows.append(" ".join(str((s*x % q)-1) for x in filled))
assert next(fills, None) is None
data = ("\r\n".join(rows) + "\r\n").encode("ascii")
assert hashlib.sha256(data).hexdigest() == "fcd0a23f7d93fbda405ee887ff4a66208910d2f3149f8ff8c2951220bb995d01"
Path("CA_6855_3_20_18.txt").write_bytes(data)
```

AI tools used: yes
