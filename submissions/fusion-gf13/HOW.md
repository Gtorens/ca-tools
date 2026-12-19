# CA(28476;4,14,12)

Construction: delete the zero polynomial and 7 scalar orbits of size 12 from the order-13 Bush orthogonal array. Keep the nonzero evaluations. Assign a value from 1 through 12 at each remaining zero evaluation, with the assignments equivariant under the multiplicative subgroup of size 12. A SAT instance chose these assignments so that every interaction lost from the deleted rows has a witness. Subtract one from each final entry.

Built from: polynomials of degree less than 4 over GF(13), evaluated on the field and at infinity (the leading coefficient of degree 3). It is an index-one orthogonal array because any 4 columns determine the polynomial. The finite field arrays and the fusion construction follow Bush and Colbourn, Kéri, Rivas Soriano and Schlage-Puchta. Nayeri, Colbourn and Konjevod previously optimized fused arrays by reassigning flexible entries. The orbit choice and the explicit SAT completion specify this witness. [Bush](https://doi.org/10.1214/aoms/1177729387) · [CKRS](https://doi.org/10.1016/j.dam.2010.03.008) · [NCK](https://doi.org/10.1016/j.ejc.2012.07.017)

Program: the following Python 3 recipe reproduces the exact submitted bytes. For each retained representative, in lexicographic coefficient order, the packed certificate supplies one unsigned byte per zero evaluation in column order. The search used PySAT 1.9.dev25, Glucose 4, random seed 2902 and a subgroup of order 12.

```python
import base64
import hashlib
import itertools
import zlib
from pathlib import Path

encoded = (
    'c-l3V3zj7z2tyBwg5v(y+c(tfo|&HaQ4Ar8_4W#1Z@#_FhM#kv^UCan&pGBAb<a8W{LW$KbDfj!HMZrB'
    'I&+L+#k#ruvEN?iE^V*j_I7$vd%PIu?d1{I)}u_>%sRZ!xPITTY4?l>vy-8Pd*8Bq2Y=o^XR%5!&aJu4'
    '-Gg1ZA~}Kbd-`JQUA3xg+pKuC`G~rf^>)OZo_CB_uK?yYYym55A0M~;g)L`&3=q_zrq#?10sGQwmMzNE'
    '$XdDH^<iQ2vV;FJ=iKl3ft)?kgJaH&7|Rc2Oc!&ua@0N?;7}g^u4vYF$ejJ!c4!QK{MoXA(!)O6d03lv'
    'oYkPJ?LvC#ljXsScVp7*njWBMm*u1#e@~ylilys_GluixUg5ELXW5wNF|?T)o-sLJH*_8ZUD&I2XpniC'
    '1VZ68qM&k{Flo~LapM8j8WZO9!^}kH>w{5(_Cq|~CGV@N-_xD5tzz1Ye1k#mj|_AIblMh4yrs|{9Ew=7'
    '1craxn>L8{>P@*eW2YnNm`?yGi*As$)uGz6WQJ7i2EdYN*ydvX6<c+&flgt@AyuNror28wQ9J0wqUZw6'
    'S*b?3$WJD^kPybWVvCc*X>Fna`NS6EdB>pTy+yYzPmzbHIp)2Bc)PSkryvz0AbaDd4fexA+*tAL)7PAY'
    'HBQqHlqp+XPk@io8kM;V3wgJ2=wxJ1U_$+sX!<V|usd?UyLE}w^6tn~yXK!()i{!0GF1<W@6`nQ#!r`X'
    'Xge9(%2pdXn)>nz<dmj4TO(v(XKCkHylfW~((G=SK~yRsG;`(9qd>QOkXJ0p>Uq5c)(pH(F5r`SfWVF+'
    'W*{?3HYA44805vSQV1hZD^nQi=EG_ltXkruk#=iz46FjW$=`NfDVT;dJpQ4ei6DezL0r4`y7P0h%I!<>'
    'xAOE#X7-w}&&~Z)uP5l=3T4kC6iABKJM?QD_eH8Lr2#D;nz%HXN-nKI5J-on*$?SgMr#zDt2CT(H_j$8'
    'bB1hs_W=lDFcItBUZP+b<prC31Vei_s|qo=N_}ZT$fLgdIh`=&2mZmY^%%ez_!}*Zdzw+^0!V^KSmeh2'
    '6D`rM(TDU0w+XN0FwE>PIJBwh$$RN~L@EXVw9fG2I{A1elpCs4Wj9ZCW^IXYFz;wTOs0<c>3JC1PW8zp'
    '5nvRYSdA13-ZS%@&sj6u4x;J6iT7a~5sRA<(ps=X-bpzCWx@9*5a-_XG&r#4{7hEK)d+2&;~rP108&}!'
    'kfGpX^rw@Pc#-U$1a+5)8edF1l1*1%fr$$)6A^C3;%)k+QihKhA!l(1O~S5E@BFMaAzT-pbA&YLJ;%;c'
    'EOPP)&fQN9vfv5ceqRjq%2&z@4v3+|`?Rhg-w2YNDpE~+gF+D}qlM^TV${>+9^51GX<HSqBKaF6{OYQ2'
    '6{5<g4B}<Vp}pe3t+*-4i|D?^=7kw~wrFX-iQ80-UvHG^Kdw4DQ09<HZ5I~C$o*yIsMC?!-Va@gV$AKk'
    '7ezMy<Fx6U8jNI-RA)2?To%Ox1K|tYcCXxhW-0Z{w;q(Hx)g<64aG27$306F@nFK!j<*7qa3a+g-xJrk'
    'o35*GG6GWKP6CZ2=~Q5O$HP%1lkf@yunvjUye-#N#68)|W7pBc4^J@MDNW@cAZaiC'
)
fills = iter(zlib.decompress(base64.b85decode(encoded)))
rows = []
q = 13
removed = [(1, 1, 2, 10), (1, 1, 9, 9), (1, 2, 10, 3), (1, 9, 6, 10), (1, 9, 11, 5), (1, 10, 8, 0), (1, 11, 3, 8)]
scalars = [s for s in range(1, q) if pow(s, 12, q) == 1]
for f in itertools.product(range(q), repeat=4):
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
assert hashlib.sha256(data).hexdigest() == "3d798f920adaedeb62b7d67b22bd8af5797bbdbe149de59d905cad083a0a1256"
Path("CA_28476_4_14_12.txt").write_bytes(data)
```

AI tools used: yes
