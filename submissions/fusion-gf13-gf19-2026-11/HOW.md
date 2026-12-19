# GF(19) and GF(13) row deletion with SAT symbol fusion

The two sections below give the construction, ingredients, search settings and exact reconstruction recipe for each array. Both final witnesses use the identity scalar subgroup.

## CA(6845;3,20,18)

Construction: scalar-orbit deletion and SAT symbol fusion of a Bush orthogonal
array over GF(19). Delete the zero polynomial and 13 complete orbits
of the subgroup [1] (order 1). Keep nonzero evaluations and choose
all remaining zero entries in GF(19)* equivariantly. Apply field multiplication
before subtracting one. The completed array has 19^3-1-1*13=6845 rows.
The order-1 subgroup removes the scalar-equivariance restriction.

This is an explicit witness; the size formula alone is not an existence theorem.

Built from: the degree-less-than-3 polynomial evaluation OA, generated from
scratch, on 0,...,18 and infinity (the coefficient of degree 2). No prior
array or packed completion is fixed during search. The preceding public witness
in PR #109 has 6855 rows; this witness saves 10.

The construction follows Bush (doi:10.1214/aoms/1177729387), CKRS fusion
(doi:10.1016/j.dam.2010.03.008), and the free-entry postoptimization precedent
of Nayeri, Colbourn and Konjevod (doi:10.1016/j.ejc.2012.07.017). SAT constraint
modeling is credited to Hnich, Prestwich, Selensky and Smith
(doi:10.1007/s10601-006-7094-9). Orbit selection and the supplied completion
specify this witness; general fusion and postoptimization are prior work.

Program: the standalone Python 3 recipe below reproduces the exact file bytes.
The packed values are a final completion certificate, not a search algorithm.
They supply one nonzero field value per retained representative's zero entry,
in lexicographic coefficient order and then column order. The parameterized
search freely reselected entire deletion sets and re-solved every repair cell,
using python-sat 1.9.dev25, solver g4, seed 7147480,
phase heuristic vote, and at most 20 seconds
for this SAT call. Research sources and full experiment logs are maintained
separately from this arrays-only submission.

```python
import base64, hashlib, itertools, zlib
from pathlib import Path
q, t, k, h = 19, 3, 20, 1
removed = [(0, 3, 0), (0, 14, 16), (0, 15, 1), (0, 18, 0), (2, 7, 15), (3, 9, 11), (4, 9, 7), (8, 12, 18), (10, 2, 11), (14, 2, 0), (15, 3, 7), (18, 6, 0), (18, 15, 13)]
encoded = (
    'c-keH334Pk2t@<5Z-~_W59>#{XJV$>&PqwZ-;}e>`ILWNeqC?xe4g*BW$lvg-S_qJ>b0w?v-UIXmDlG='
    '({_Hjz20lyH{WWlmnW)k*yWkh$9;U>mh;l_X6m^<=})AOncm6rdb)GHJf9WaQ}Sb-_J*E0tnn?qC6y^A'
    'Jk@NlElGua^=EUWnqPWPZhzi;?r+}K+4s|~bLh02YRbv^bhP}|mnmv#O|y3EU9aSl)xMl>$&20aWEZPi'
    'U%Aapi(0R|;m()0$Q#cydu7d~&62LPC>T4^+$r7V`Dd?A<ENiZr9zam@h(nl@={_KFXwISD)~FJQ{Bhg'
    'FFR?o&zxgla`Uv5r@Z}K8xOe6blKa-clOn1>DghwqU&C2WSsJ)%X*Ui8ujukdFv4|fAtw}dAGism4DaV'
    '79C~PYdq07Z_3uayAIAkcd6u_yFb0DPo|^G+&SuUICbsXJG+}!vZcuz*x9XJF0W1HF%i_Q4^4wE=5FkY'
    '&hw_MEz@)5l=)ICp|3rjO~Oq0Wsh{odr4K}NX7;vd0w2%`g=9e<1=XgVaa4FvggQ!!%O|X#0XbgskGk{'
    '{i^h)t$b3NuIj65_pKkbI9F57X`E`caB60W+3D7)$-2ewvO&|kxhVbas)^s}EIzERGW&XW&=%)R-U@Tx'
    'y0?0^NoT5-_$lM{){aS0(d~0EHuZd7Z(UxFi)#|)^v}I?zV&R>AxTT^eaWl4R^@P0_>cHw=;$D0aI^cA'
    '*-Q64%Q;^H4A<$yX+=s}{8#3eoOkr!P=cm6i!{F7Y=4>czk1Jjg_^X$tV!dLyWB@nTo@10x7nh8CFjy-'
    'AM1$D#b_SD&8L>rmw3OcP?5Kn+VFNkJY8Y2q-|s`<y=;frpmv-tHgLeFTyM=3eTsPs~vVj{h%Cm+0?Y_'
    'SDl$%k5l#C(kNAU_gE`$_B{(ft;UdNn!yhli3haVX<atqBD<w7+0E|q3wwB-RD1KQIvT98hr>2G`zqt`'
    '>#~Q!W13B9>MQn1lar3#R$xNraDwh_U1~XWks+HIuKV_<SKFoB@5T`1b~V3q@>(3D?=|`{n{2IZA5C;H'
    'esz3Xs>NalF6i{S%vQf#)_dz1>$<M9nk(g*fWDQYGoLG)-T>Y5&SH3J(rwF1WeJ)I?Ev@BV{EBG)jRfq'
    'OmeE1*=OA`VEXA)YxKOzkuyf29*K99d%c65nM?HJx|Uwq4<uTRipp@eXd!<q-*h$!n(pq@0>qf#3Af%('
    'RR>LK{+MTkKzn|kIHIs5*v|m0#N<^d7*;oUs%13dwmbI{)74fJ+LRAa1Z4`F-RiZqWW2cc&%ji9iS}!2'
    '`#YWeUfad;lQo(G-o;4oPW9GpJJof0U&+Xn2&Is>*mC2yvp%n-Z2Np<EhnT1nL$gmQxKY5q5NplUOBV#'
    'EkIs!6`^WOgUPCU)C$pEYe5wos;dr(svlT%^a_>K8`HII&>f{IyGm^=wDK|<-xYX#Q_jqYqvjphnyALf'
    'qnaaO9e`18paq#hmr!*+8=Xjb*JcZ@R0Bo1`j3{HI0AtDG=<deJf}%vTPsVE!4~sa&X^B7`~yMtmU0`j'
    '3B<hR2kYSE25kxC4s%mier6yO7HsEjidk&Q^mI>Kv1nx`Db4N<1aE7#vPHf<3UlrI(QJ1LQ4mH3X4l6!'
    'HTI9z0_m~ns-nLLUp*8?@98j>mQvQBb>6MQHDxBce594dd3pI%n5iScR1*JyNUx7B?eW2da4su)s@`Z6'
    'ScRERrEghIL7c2PPbuWVsl`@NhA1N>0jrL%R`dy(r~>6=4ta+z<G@J`O~|t$Hkculn(5`8zBiCh>~!oH'
    'F2w1&VU~cl?8^dA1_*o3<n!rk!;ifUCXujpD97qa<z#sA(q;GlWdw2i*Cz~eydIQhc6Sgr+hzxl<k!+F'
    'rM3lSGYhw7pP(7d{b)Uo1g@G4alSC6+uDdn#@e~iTOUkhVapC9CbYVMtMcmwgA82)WQMZti5KX(0SMEY'
    'O1f3}Xop(C;g!m<eXIhdU^@uscaJ9+M+SfIUe*UWqXe|PjfR<d0zwkJzO|PHR(o4%e;Bh3r)Ghk6T=#P'
    'cyA+7n2}oq>R8{9<-Jn1%E}N8A5zQU?0x>7pF09!4H0gWhUowU+0WNugb$U*@s)LSKwvw$<*+sQim*Ai'
    'fH}zHI%tJPU`;&dp?pedZP#xz`546ZO-2pFnj00HA)uCr6;uNnMgE!yE!*Q_-pYqnVd5Gi5ibkHW5keM'
    'v=~y(z6&HvodiBF@McT>CZ;;f0P=kM%5=kJT4m(gIHQ8viND=z)943-$vby_8r}&>#8d<eprwk&zsuOQ'
    'I1t-h3mMjPdtpE!*NI^q9U;z!2@VBxj4xw_KSj@dAMyY;6y}9HVR8ZTh|0b2cJD|xUECSM3r(@h?li#z'
    'NVpWd&V6k|Mm}rhNHs{AmO}&f`dZ8tT#5Q=%mozg{y9IwpdtyHFpR@1#LL_x1X#)Dd<|)2GVKGv@XL$S'
    'vc=s$Ig1BR1$}FKuAGnFTJSDhlIYk&WMA6YPFieXT0u<3F)?O-@U9yoOaOQu>VS`>&_tgYv5LASK->Ia'
    '|Fi_&1lZR^KW-osr6eOzse(^iB(6{e<~z^RG$ukR7hrN@EnfaUly4|@I&AEKF#5afxJe!l;8vUg=gXkO'
    'z6fYJffc52osV4tFvbQ~k+C%#0{mj?F>zo$l2U^$uM}L%Gl-d?Uyg&?(evKIJpl0Az=h({a5~!$M_rJX'
    'v|V!?uiPPBTVM>@;3pNb$JMYe&k<1sWsf<*`eR5t7L@U={D0<89iRdq#2Jh=rUu3-Tkd{kH1yCB4-6rs'
    '6U!3C^4!?SFOgHAZ~@cPp<Dp3_>T64;cA1RHU+<gi$1g9Y>^3Q3zoaE#KQMK^)FV=_8}XehjrRGIkN6o'
    'B4m;bX#mLP1chN}orym4rZ(puW%PIWGHZzs(u6_E2RpQ!QtKCxoUohI3}%fWj8G<v14FkHZfyw{gX3o='
    'gdSMh@3on}&;+uvuk{Hq1#{)$S`luhc`8-J;2UZJyy+n$85_;%eyhUw*gKezCOka;jU=!sSy?1|oFc4-'
    '#5VjXzHw7)3~6ad<;J&RW9Y`7gjOOkvSALJqQ-&BL;D#97!OitZc$cG0Y$j1_v4%TZAZ{;A=N#7w9V6Q'
    '&6(1UjNDHISzuT;ej|(ta)oXm%q)4~pk)jCCw^l0uoRFE3{JZ~!Q71(^GEcCpX#u75|L~eriNW*D3CDM'
    'NV{6*g}+G!B)ahYNF6;mvX;@IhQgvjwMSlpKBi;CQ5QTg!^yD!XIOj;s@v<D%dRuq3en<M82L6p4}7D>'
    'Oy-6WXmF%j#MTw*@jO_~)*<BjBxELKMVxamS(smxW;;4dbvyGh_OK6V6t;$T-ggXH7<lQ9vTlAep&=4E'
    '5ivO;J7CdpNSJcJ-$$Y#2f!lnhfxKZWkPw#Hq6W#imMES1@Xy;Xv##AsaInvQw&y)O8{&?4k|7a;5LI{'
    'v7Q(IaQi6;306<~SueaAntC?Y5V|32xC{sfk0D7mDG2)xjym1D2!{>=5uQfQTNg~~=mTTUP$FKqn65HO'
    'URY513Il*ee39u10(idgUrh6Y92tokd5vM>r!%3lq-##e{ILuIF#;L$_DRr(7?CH+PLLYp2SNmKtwZeC'
    'e4GzXirML$A0;EBQmzA@^C-!K45Wm%8h=oKqD>wj=mES;F3IXOvM{ikgAqIXjeAmDj*!fd@u3Zf+6+-W'
    'o5`)Hhcbq1Y^WWhW(!xYVOF7ZW`5)UK?9ytfu(=B4q~edorbJO@~4>VeUPgvuYZwsnZr$RMaYP>lx+2O'
    'HmF2Xbl=}a6JNmY`_JkSjxsC{8PC_DsBn{<n*h<!o(v=iO3~x5iz4c`l#jp+GHXMZc;bc*eY5nuk8A+X'
    'Z1nG0LdT$fm{)MEhz7idwtX$G(@H=Ta8t2ED33Gd(-@==*Bp0t*bIZfzI_ln%okC9(mYzUKYUs0E7cOW'
    '5?f0WOefBN!)*Y>KUlp2v+k?T`)xu$QU7aot+;Pu&j8FD%12cfgW>bV-NB1sEd(!5J#M{7q8QhQt-*Id'
    'j?f0eM&fr&Yu*omfRYs`lQ4RZT#Djc)D^nF!E-lm4-dtjTRi92gGKqaj>Z~i7y&I4Z^!^PB~?N}Oriu_'
    ';LIrwZ!y_j;>vUod6;(Sm4;|e*dBADE|QINA+ps734JGyXOa$#gd1ra(t}D0GlrLdywUFZB8p@1shN|D'
    'KORSdTOvH5Objs=*{=ZRbu(yMXx}_<)`5osst@C~d)%ks+93vP6<p9G{wk&q>3|Rx&ifGs2>J}(IUIe#'
    '2>{X{*IIC^Si*3_2WEj(<Bp3q8mkkoAsk;4a5fnu?z{$x_wXeJ>qr7BLgeTHo49k`<N)S@yrz<vBJA}?'
    'LRyNoUvWL#8EfeMI*};S1*2K_$z+D)Bz=C5Edx-4a$nL>L7BjnT1(i$w_q1-=%iI8CRau>?$zR&0`AOs'
    'r5BNV)&;vwI2sTpCTijd7=b#!6SvZ6DYhvyX!H@G#rA|SZgQYh-S}4&y)p+Z%xv;RFnW%w0aS6$5O7R1'
    'SYs^u{GweKzu+8JgJlk(l#V56l{h*_>9z9v#Yu=Rs47+%D6h&|q#Aq+HUUPuJO*7dTX%o47eTfga#TFF'
    '4NQh*DA(eO<q%ncKb*)bsao9NqRo+!ah7G38+n?oZmc#&0Q93&E5bP7>2?KH+a&_SL|)@|USMV|BqCr#'
    'KhpW)^)2v-LKE~4u`B#&#$J-ykudxO3A;1Av1@!mnD6<OxB_26*c!g(#wA$Wr8lVVC|HHP)@v!Q@!Bug'
    ';*X$Q3PgUv!v<2rxxw*meLR2n`5Ic~9tJ5HT}Fz^y4G))>56T{ouJ8(Iu9ZASPxi<Fzl&vT$%)bX>0(<'
    ';TKm-{sf|-l@CoWSWH}>MLL6~<<zu#T;0irGWp8=V6wPWiOVCyo5qz#`^L=J9?r)8FlhVT2*}tmfc1D$'
    'gk4m8;l-F+%o|)(e$~!)7-=xP5Kt%ST4!Rw0~yc)fVhBzsUi3SGNRj87HWofg9<B?g@GRct_Sm3T<)du'
    'k$CA@B@e-NjZ&8uM*Rw*W#%!KzlE<w;N^Y0To@D#F(h%VPdVd)uaFgBU+gehBka-I9siGPP|(J(;BSz#'
    '1_fd-!hv8D`3g4Rq#&Ojj(*ateZn}ROT@&(7-`($W5gcquuP}}=WkIUb3WLj#Wt(*5_XOr83CIF1q5jG'
    '*fFM*D(oM@;p2R3=!w%|r^qN3vrDFKLERPy3G3>(0CXLZSS*<rwkU>#1dowfJME3v#Y424KAJL|y!O#&'
    '_NsAz$>3%@NnFG_FyhOksYGFEqeYIvw`mxFNuVCIi6oL+$QMK=(Kw8Fh35+r8$5?{$31N$i5QB>l(9tI'
    '$YJ8jDL<FCz;vx&(m%&u{^k'
)
fills = iter(zlib.decompress(base64.b85decode(encoded)))
scalars = [s for s in range(1,q) if pow(s,h,q)==1]
rows=[]
for f in itertools.product(range(q),repeat=t):
    if not any(f) or f in removed: continue
    first=next(x for x in f if x)
    if first!=min(s*first%q for s in scalars): continue
    row=[f[-1] if j==q else sum(a*pow(j,d,q) for d,a in enumerate(f))%q for j in range(k)]
    filled=[x or next(fills) for x in row]
    for s in scalars: rows.append(' '.join(str((s*x%q)-1) for x in filled))
assert next(fills,None) is None
assert len(rows)==6845
data=('\r\n'.join(rows)+'\r\n').encode('ascii')
assert hashlib.sha256(data).hexdigest()=='6dba27aea8b504437c2289631fa5ad2060a7b213808036f1dbab42028e035ae3'
Path('CA_6845_3_20_18.txt').write_bytes(data)
```

The final matrix passed two complete checks: unmodified ca-tools ca_verify.py
at ed85c95de881f8c8766b776c35cea578df5d0eb6 and a separate row-bitset checker,
on all 1140 column sets and 6648480 required interactions.

AI tools used: yes

## CA(28423;4,14,12)

Construction: scalar-orbit deletion and SAT symbol fusion of a Bush orthogonal
array over GF(13). Delete the zero polynomial and 137 complete orbits
of the subgroup [1] (order 1). Keep nonzero evaluations and choose
all remaining zero entries in GF(13)* equivariantly. Apply field multiplication
before subtracting one. The completed array has 13^4-1-1*137=28423 rows.
The order-1 subgroup removes the scalar-equivariance restriction.

This is an explicit witness; the size formula alone is not an existence theorem.

Built from: the degree-less-than-4 polynomial evaluation OA, generated from
scratch, on 0,...,12 and infinity (the coefficient of degree 3). No prior
array or packed completion is fixed during search. The preceding public witness
in PR #110 has 28476 rows; this witness saves 53.
The deletion-set proposal was seeded from this research's fully checked intermediate CA(28424;4,14,12) by restricting its scalar subgroup and swapping deleted rows. Every retained zero entry was re-solved. The explicit final recipe is standalone.

The construction follows Bush (doi:10.1214/aoms/1177729387), CKRS fusion
(doi:10.1016/j.dam.2010.03.008), and the free-entry postoptimization precedent
of Nayeri, Colbourn and Konjevod (doi:10.1016/j.ejc.2012.07.017). SAT constraint
modeling is credited to Hnich, Prestwich, Selensky and Smith
(doi:10.1007/s10601-006-7094-9). Orbit selection and the supplied completion
specify this witness; general fusion and postoptimization are prior work.

Program: the standalone Python 3 recipe below reproduces the exact file bytes.
The packed values are a final completion certificate, not a search algorithm.
They supply one nonzero field value per retained representative's zero entry,
in lexicographic coefficient order and then column order. The parameterized
search freely reselected entire deletion sets and re-solved every repair cell,
using python-sat 1.9.dev25, solver g4, seed 13349558,
phase heuristic vote, and at most 45 seconds
for this SAT call. Research sources and full experiment logs are maintained
separately from this arrays-only submission.

```python
import base64, hashlib, itertools, zlib
from pathlib import Path
q, t, k, h = 13, 4, 14, 1
removed = [(0, 1, 3, 0), (0, 1, 10, 11), (0, 2, 1, 3), (0, 2, 5, 1), (0, 2, 12, 12), (0, 3, 1, 8), (0, 3, 5, 5), (0, 3, 8, 11), (0, 4, 9, 10), (0, 5, 2, 0), (0, 5, 11, 3), (0, 6, 7, 2), (0, 7, 6, 11), (0, 8, 2, 10), (0, 8, 11, 0), (0, 9, 4, 3), (0, 10, 5, 2), (0, 10, 8, 8), (0, 10, 12, 5), (0, 11, 1, 1), (0, 11, 8, 12), (0, 11, 12, 10), (0, 12, 3, 2), (0, 12, 10, 0), (1, 2, 1, 2), (1, 3, 3, 9), (1, 3, 8, 12), (1, 4, 7, 1), (1, 5, 4, 9), (1, 8, 6, 0), (1, 8, 6, 12), (1, 10, 3, 4), (1, 10, 10, 1), (1, 11, 10, 10), (1, 11, 12, 2), (1, 12, 0, 2), (1, 12, 3, 10), (1, 12, 11, 0), (2, 0, 0, 11), (2, 3, 2, 7), (2, 3, 8, 0), (2, 7, 11, 6), (2, 9, 7, 8), (2, 12, 7, 0), (3, 0, 0, 10), (3, 4, 10, 9), (3, 5, 4, 0), (3, 7, 4, 12), (3, 11, 3, 4), (3, 11, 12, 0), (4, 5, 6, 5), (4, 5, 10, 1), (4, 9, 0, 8), (4, 9, 7, 10), (4, 10, 0, 5), (4, 12, 9, 1), (4, 12, 10, 0), (5, 1, 4, 0), (5, 1, 4, 8), (5, 2, 1, 8), (5, 2, 2, 6), (5, 3, 8, 10), (5, 3, 11, 11), (5, 7, 9, 5), (5, 8, 0, 10), (5, 8, 2, 11), (5, 8, 3, 0), (5, 10, 5, 10), (5, 11, 2, 7), (5, 11, 11, 5), (5, 12, 7, 6), (6, 1, 2, 8), (6, 1, 9, 1), (6, 2, 0, 1), (6, 5, 2, 0), (6, 5, 6, 9), (6, 5, 7, 8), (6, 7, 0, 12), (6, 7, 4, 2), (7, 6, 0, 1), (7, 6, 9, 11), (7, 8, 6, 5), (7, 8, 7, 4), (7, 8, 11, 0), (7, 11, 0, 12), (7, 12, 4, 12), (7, 12, 11, 5), (8, 1, 6, 7), (8, 2, 2, 8), (8, 2, 11, 6), (8, 3, 8, 3), (8, 5, 0, 3), (8, 5, 10, 0), (8, 5, 11, 2), (8, 6, 4, 8), (8, 10, 2, 2), (8, 10, 5, 3), (8, 11, 11, 7), (8, 11, 12, 5), (8, 12, 9, 0), (8, 12, 9, 5), (9, 1, 3, 0), (9, 1, 4, 12), (9, 1, 9, 7), (9, 3, 0, 8), (9, 4, 0, 5), (9, 4, 6, 3), (9, 8, 3, 12), (9, 8, 7, 8), (10, 0, 0, 3), (10, 2, 1, 0), (10, 2, 10, 9), (10, 6, 9, 1), (10, 8, 9, 0), (10, 9, 3, 4), (11, 0, 0, 2), (11, 1, 6, 0), (11, 4, 6, 5), (11, 6, 2, 7), (11, 10, 5, 0), (11, 10, 11, 6), (12, 0, 5, 9), (12, 1, 0, 11), (12, 1, 2, 0), (12, 1, 10, 3), (12, 2, 1, 11), (12, 2, 3, 3), (12, 3, 3, 12), (12, 3, 10, 9), (12, 5, 7, 0), (12, 5, 7, 1), (12, 7, 11, 12), (12, 8, 9, 4), (12, 9, 6, 12), (12, 10, 5, 1), (12, 10, 10, 4), (12, 11, 12, 11)]
encoded = (
    'c-k%936|tW4n)Dneariwx4)rUnvqJ?nPe~mivw_g>;3!I<Noc(y)3``w;kvEzWet*%X8e@wXf&zcm4MB'
    'xZd^m{O)VtkN4ir`#jJ6IL~|E&*yjizJ56F^Y?7azTfNb-uCm?pDn-r>ifU_J$~2m9`Ez}?aRJ=-*tV*'
    'y`SHDKgapIkLUWG>#y5B%lRJ1v7YDgUCVEM?t5v8TZ>z||L^|p@7R9FeXaX>Z^!y9-@ClOby?SM{T<7C'
    'w(x6vmu2tq`tfSD?{B}~ubb@Gcm00%dF}mf*$>Nme&5!AEceo?ujjpf&+%LC?|H61v7KKl+?MBl`sH%J'
    '>(OIwZOqoLUGM&U%krJ;cDQ*@-VN`w)wKAQ`rL2--9OJZbvgP}%ld8i;S>AOHMhS1TfTi=kLBoB`*y#-'
    'r)}}up7Qv<<=xM|_MAss+*bDQ*73f-ciEor+>WQ!-Ct+X-S&R$q3+*(-+k`-&i!kL+wNuG7ArcBcWWP?'
    '<v#k8^XO#ut*u>t&)(K9-`1!0<@ws?`@O$kOJA>^-YHyNF?rY>(AkR5?QU)RdR)IQwyw{+CJyWQB>+9Z'
    '`?Qqx*}BiVTxVN#>|YCNJ>S=%^o`{`*Q-Z9pL^?++n_eQ{n-2Pm2_S2dn9t#bFSa-Y-hUX^81$UI`8&i'
    'U*_37>T@pJvUYf#(Dz%v^Ox8j_qzX*oc%jm`1UNnmemd>Cdt~q{`_vglEQ84neN47fBV~J_3z(t9ZB9k'
    'r+ZyJ%bpb2tM^#0mb*Bx=jow4mwQbUI=6P;f?7vkPrAPr)PA3dKo9XAtGisS`s}CkINPHqDLB%eKKQ%V'
    '=S#BtqkirfpY&;Ms}kSM4S(mBWON`sNy<R)I(`4WADzRsw$a_3Ms&dr>FPQ!iRciz(R*zB;=(CRCvhbS'
    'Ys&2Tp7m^l`)6C00vxFVt=kj9{-eikVZU>}wtcIM_E!eudei-sqF-kj-WEyn+wo4_Vc#Bof7ZvTY~3Q!'
    '?;G#YVmtipe9qMUI@aS`+mOsp&y$IHI-X_p`m%z3%+1rb_xbK~Kgq)5(4Oa8TXjeKJnxn{IWkE}?x?8;'
    '&2nWymh1Vp`%00LoCM3c5;Eq2{?gS<N1Jx`AXmG6FKKkQefmSDu}!)%4%^rDGKN&T4?WwJ;mCYtt_Xj+'
    'ceW>6vVWxd2}^SR?QHGaK|iV7nmNb{b%C9|yONXr{krjzdFZ!ipJ4Xho}>F@P7?Zdds|x#vvF<N=G!x+'
    'ubtAF`1B|lzGN!Xo^td|o!Y&>ExuFSoL08+N}rGQecH68J!28OPnYRb5}h%x$MWo5?bpsF&v}N7bEiVC'
    'GfzwA_e-8L8Ce|WqK_pQiLO0ZG7i6Xrw8sgeU8a!zkb~$k+;R!`^<Kyo@`_R5~OZuG3?@-qd1w#?B#N0'
    '+==_bE|Zszb<36Ha<*=t*;>D&r_Tn_bh?>jIn36ViTkc^U$*Vr(u-s5@$a6jZR@F1jc#}mmLxmdvcIfH'
    'qP|l3yu&eyoBlk{X`k5dggRwUkxn)-tKG6&LeBJEau++Fb}<v*$8m1S68rCeIn!)Tx|Y+-ux?j>-87(!'
    '?fYZz+v!B-IQC3#N`LUR&NXYD9w#$N<@xn^IkDf@hUT$5)Ldg5cWzzWMKbQsn;%MSNn49)&3UIMDP#j!'
    'x#Yj~@fJr5>;x{B=1!0Atn1Y`8N7}sB|cKxZ{OB2AludhB#mG4vnFgk3YT%atqsXge;J!ZHRH+<v~Y6N'
    'g`Y&_PL&^k;^xplj(&Mr$DN5v@AfA_+s7dE413R-tYk$`d!2A*^49I#eis#ZJGa)C*GY;q#>X~R=$D6L'
    '+S;r$SJF2#M)$pa-_d%qG5Oq|TkmVf6gFsu7ioAo$+ykxYi<2=XYsmpE+{YF6+J{YW6cKVI1Z-u;gZ?J'
    '_T>1zA1}OdBB7cdJH_a)iyo&$tv$v2o&B6WKDHz~Op!{b4p*yd-_~(e&e}s}9nz&7PbMl^$&t03&Nv5_'
    '*1<)bFSvDDS<dIMjL=7#(t)NWEwGITwmO+5%fJS?T}uu|y;-Ys<f5H^dfM%m?LYT6zt2Be{42wnt?431'
    '_IT~AHpV3#YQM6CWcBy8LjjVGE!FKmc)=|{oWbhR6Nyf9v#{-8raF?fMRkegVW_f<eg5sPnau4?gW9GZ'
    'fnT}vW;ypSvFh-T?fwNdX4Cp&;{CR!Ec}|ShXX<u+aAX0P;-rhKPd=JeBq6g+O%u=(cotXcxB)MA6F{8'
    'IKqC{Z|^KhT0jSrsq<q$^OD)PE(es{`QXPvwAX2V-{nqoUtAgQ3v@oLR>(35%l%P<J$sl%YN2g$i265P'
    'BUS6S2g{f#&W2@pmXo&jXWM3(J#n@+`<>>t%zS2h+9sR{`!naAK3}O%<~jY$*koDWj0QOU0MUtNzx&zT'
    'c0P2Q4O&>0umDvHz;F>;cq{unFsF@ARFVmXGM^q!q7bQKKBaxR`N%od-&mQxpZGJ`ExrSy!u{1BT%1b+'
    'kob3pjF#tTJ;LM}$UIt7(0(zU-`lzW`Y{mMqOyv?rbH=^2=;~8FPH>OOv^WlyLbD?Z6BB@!S0zMDhTa-'
    'I;~t_7QFLF<w6J`L+X`|bT)yj-0uzGwna~{qy0`1+nw_jBL%U~9Aws~v+Xm29a4~V<YhB`xw+)2o!fZQ'
    'L@G?&QGAK{EaKe;$M&6XVxW2C*S1~T^<;*hZEGL1wae>7!$oJN@r39ee*7J~*G{IkdAa8pr<-U1?%Dj-'
    'nZQ6>KRBc>GP4=Y09TsR{@pf^6G=-04-2^cP=y2o;!p6;yyE$1nlj;eXKo@_7*hP`5lH0uSY!cR*s0yf'
    'BDNGpE$fnbNE1W^zrXk_aqE;9COM~kh;lB#v=d8o`1voll-=izd)N$bA(I%aXrXfrXcS0vJ}>XxljiZd'
    'VpgV`hYZAGEKag@vokIF_*!9C&Sj=%TPS?(-YaOcCc_zh5}8eG3D+7(>*$j1&_a&C&w&7a6KFgboE&rE'
    'K-jZqyuv`qicm06oKec!Qk4Y1$8C@ELqWeBSz_JgTYLuwgJv<U622$I?M_;oJ-QOC>rbcmKo<13h=YEt'
    'Ku>fQ0B%pF-~_-|x+)gm_?+agi(l<)ySDJ^M3@!t+((B`8kcH+!p9^c9~e+=uTz}95tJ_&+F|L3g<%kj'
    'n0ufj-_(Uy3;t2*M*!5lM1hGSNxP}Z*FWfG!g6mDTm{HO&~AH!=V{aXtnBO!iw4Blpj3VT<_NmZmr)72'
    'wUoqS$vnAG9-Ec~N&+FD@G#HwgBN};;2|(AE**cLZ_Aj0=&VraARF37g+F@aR@f<rSF^O@_^uf;T4=Y}'
    'HVb(Mb~yAk|5f~Z6_Fk`A~?{ZL>H;$p58BTXB#wX6o!2UQ}2B%U(hlNYQw6j`?_zOetNopf}Z!|V0O4L'
    'u}?}S5Wm~feFW+mU{~;VOTXmlM9cCJZNrtW(U!zC2bO(;iPy8BLD;yr&>#1g@i<=ldi^DJ((G1vN<$Rw'
    '3b8UfH<$V)Bbl%q^F`V7l-m+kd(zs)KSDNrQ}h$o2ngk%c7|w6_=Mdbcg25Z))Tazns@JjR>4Y}8q9r?'
    '#XM*5EbS}43I}pHZ?;6pl6}ZxcfGgBE?AlL-_VOd)Yl&2Su4p-?4999)4ne~NLe`8evz)`WwOBS$vcLo'
    ')xg!A(x2e-i{a_eSocoi(-F8Lh!NPC3{H+B;MAgC!Fa;A@77+FnDfdEZsL(bmu<qvTV5&yxOntmTDor='
    '-DpkO*X_1|v^CQy3DIKSehiEN-6?SJE7c!U-vfra)9)O1O14nW%%g424+wvDXe*DMT}vrWo^B9!DCx32'
    'YxeXJquA6lXZFaCrB`da_JD0{-v-}hFOslVUf}s0WX|fGJl=%M1#R44f|$@tu@n<@4w<M`7`G<9EmP{@'
    '<iPj#u6yhNcUzG!*<X3UH&{0i>f!%|ayRUg`bZ;Y9uv?^eUVeBI>o+cr9I@!3Ag1%H5tqfhVNaSWrwi~'
    'TswhKSt@s2@K6?&k_WTlw!VD}q&s#`m6r=sETWYkkeZ2UTi+BrMF>LuLWViMZGdaC-2TyX7BbVD_9wT{'
    ';w3f+C}hR6SDy@17I^Qjp^KimXr+C~Bec|47Az}w*}k=3_9KVd5y4dpCz%6beN*DqvE86Au*B9Uov-L3'
    '3zEc0TL|B5<u~fXhqb9eCxEx}SwZ}h#pxLWUF$;yAI9+~2805;{rO`gWJeR`9{-h1Eh3;7nbB9SBd`Cp'
    '$-7idXB&c80L!)?=(~weHmyz0Arwhu278XoVs5;ph!p$dN5-plX76@~m<=d$>EX95NP$)=EN^hgq@=x)'
    'nm@r-ktAFcB+uMQTtbC8i%iKY?Uzvpk#or>n6a)|nA}(A_GNdn3H>`X^$K$f0VO2TzOK~;bCF4|G-W6+'
    'NjN8G*3|@EVbA+z%Ab~aKqdvbdjS9K^mB4M<CwS4rJOd$(VP+weM_Kq(A46CJ2MmRe?Wpyifk9{KQafq'
    'geCKv_X88tkOvOwa;vPsPfP<Yq?nz%{9`ARTy3y1Xr7pZbeZaG%SKl+KJ9B(w|x$QK=_k4l}u$ucKPU)'
    ')0V5>4|$0!ISeKH!hd`c3-ViUNT(-GTGP0#C47ut0sAj+*&1b`-*0mBSxN~!(3qpT$Xd@(_??P`xPmI5'
    'J>juBW|oS_^n_O*OfIt}4m2;7y)FFDAE(QoEc?woSmrf3>ns469h4lnE#Ao@B|z`O6$i^C$hH<S5aGK1'
    'BJ?%Tn5?}Md^(+1@IzbD__R9r&^@yh!p}>LC*bN-2hpvH6jE+Nk~`1BBIkv()|_)L;p9~WfIUD`;^_Bl'
    '(0K;=W8X6@N+fK4D|z_%vxs0U`$#13nPeQ3w-2dY9pjam`MCB>#v+qj?3Tguv-EoC=@kqJ3KQR+d?M+P'
    '?ndWR(_G*q37P$bbK1LHTAI?+$Rs4jJ=!jYxDN5kxO+aQ3#3O0O~TWD=A6>;MTT!z*0?^YD(Esyp%|1f'
    '<pab{S5o#)-Y{9+q^;Ubc;%2pc?D11W@9&dycOE)SF#1En_#98d;q!J6PbCHUb0K?L?PFN<gF$f)*%Jk'
    'R$<MjYLl?+3CKO!-JtCG-jd28?%<~Mo%%?h{4Se&PA*IOt~(ay?P<KkiHjs8R{4`fP3d!3Js^x5s*}I}'
    '3Eg&)mvYZG3E`AOULy<m6(P?pr58iA9sVcBvZcPs%TM;KjR;z{<wX&vY<c%hCBh7(F8~=*Od7gm&zYJ2'
    'LP32ifAD3Xf16mAvb}<p?r=&IUXzjSZrpHAML;d}nRQbqdQ|2zp#nEapFcbqh>+wJ$Zf207m)8z)B*O|'
    '|Fr0r9q+Wl4&3~2lgCqqvKLaC5?q($TE7YJr}xTTuQF1$Clj!J)ZvgB-xtacJ+_(^e748kE3emyK_z*u'
    '>w-w6JFZvI)^)RIxfv1irV_Zz<YsL@VZ6Lu4lymrEMF>zg}H&yU`t{}Cj=zRL~B`exo9HZk~@|F)PRe^'
    '&>V=mQwHmzrt)TB)Hxr8`HC5G>byYFTFM{~o%Cc%69=e?j^>&`_8u><pcMC$7|Cj+`>;~5Fa&ieBe55g'
    'Xu8!eGS=5*Vjjp-2oRoYKbZ%aXE9c{&aXZ!<@s0K%6<1?$oLnE$S4MkgoL)~<jVPgT-PP#B;HAR<ybrB'
    'i~CdIkzL@QCU=@-$Zc+{8}02(9eMg(`2F^YPCi_)D=jd^PP0?lukkvM#D#)~5T_#xVaaNo33Gs0DrPcz'
    'Iou+POL60z8kAaYFrv_!Y~L9vQEk>%CgB&*T|gwTMYNO)E`IEB#D@@VKe0j3;vp-rw8l?WWrw-8OomF-'
    '@(4hA-}$8d1k*i12>U(%(u*My`=9#-M=vE_5wmJgvLMBx$e<GS$^_&Nx1G=kwL`uIV9c5QN~qiQbJ9Z{'
    'C3S7tFGKuw=z*X6Pg6mhUC=<_fTne-Z>N&bJE<N=3z<EG8VgB!fb&yl&bDqGD`TcGmo0fjL5y53QQc}p'
    'nps_yep*|mlNk(g@ZOWZSrrP{%R=L4|FbwMOPgA0(RBK)?6Ha0-7i2Zm@ANP7c#s%3%UG-@uNyC?vtx}'
    ')ru41lhw=vDygpwOm{7i4D4?TXZNK@+)e*9;Z)fJ(l?dITbjjYf4MNJ)%D<DWkN(zfm#`y&U0amvR3Mh'
    'uo0V+fy`)9oFKwy(Lo*Y(sv3cGg8N!7!=QDW7%In0i^Wlm3>1>pblyh0XA`FanhwmvVj7D<DlFZR@=uC'
    'w<HzLBGi#f>8SQ}g#hKg3#fx}2dA`)ghafa_yP7{gA*E8>=N;Y0#BL9T>80B2w0FF>ix-%tcvj&;s8`?'
    'A-*}4!9G}xiO%bsO5Ng)u%6UQ9_bx8s+I-TNzfmerIb##zm3d#SPX}m2wamQ9!*z`TcnVb`+_7gH2rVG'
    '*|_Om1|la1pPs6|E!ZztL4X)+q;1N(+1x-|a1=Po748IhgI~Etd)v2sNl-iG^GRMv)C@dIYPz0s_O`&N'
    'U2Q;lUKVH{KbiLaCaaOb>%6B9bzqTPB3RUko--W^F2J0b7kQ1ev!GEd`Y<`!wetdY0`*CN^(ROIx<bHB'
    'd0yDOi^Y06Op>H{((jl2-O3koM@8Z*JthjP>a+M~|5INWJOm3E+@s~0f}6^WKhG5u7;YeNXGM=C5pW3@'
    '$8jc)D#xNU`^~lCIy?>`U<-rpj|sZ-iK}S+f}a%e`%X|^P`ltW$h;{4y>e;N&?+RtJ89R^mUZgtyW*bW'
    '{USQKRnX4Dd_|v}$S2L&Y2>{^$%mrMBeAsnxnf47>wJQn+YaUMTU)z`6SS%vUjXRBc4hwxb*BRG<BoO}'
    'Y8dcY71R5~jwFz89hC7*?oSptpWNpPq+a56k?loQJrgG#oZ0$Kf%ul&3qmnS&q&Ft!1_E&9Vv<M9;NA$'
    'dBmxBfYjuOHp{Ja?{xt50~4I&Ikz5;k==7y%gTWleRtkc;lWVki(}lFc<9DgIn++jjeaBWk34IjBGu~|'
    'rQ8TZ@pa(}5Gcq`*S>F~cv;%SE@&?I-wmhuzXJ-%$11pJ-!deb>M25j^nRHpUQ<i{6c1%p3gxyRFQ0i7'
    ')coa>o<FQ53)7>g4wCTCc-ppxNqbzcExS|;-MNQK0k_U?`%yaPK5T(CBA!d@KD;E(X&Z444t194{jg^^'
    '^(9}760{Q+WeZvGFdZ~kP<%|ni47Qb5x?7`WVVy~l&6pxeF5npsGj_EAF!LeWlcY>bPD#1`XWFhpxcJ<'
    'F)7y*RUl{jA{?zGt<6Z?Bs$j#W{brWU?75%+(Nn*x!qHjTK*DO!e}}F3q|C|SuCAgtA`=e#=vievdc|$'
    'p7^~J>kt#r`P<Q|PTLcHooc)~Ed=-iya|Bn$|afGvF?*72#jUXK!DSEVn8gQZ({NaIfN;%OpzprIvKF~'
    '%(6Fib_cNt@N%Z7kfO5|xB!j8pL<0x!ZzUC<UgMU!rY~DCn4P9d<<5evu#NCpN!ak{ZYe$h^mX3A&-$7'
    'jhSV{QX5;?aRM8Xp?xl;dqJvXiw`K|1eeBoPa0&E7Aq>2aOXU?sX({?S>i#u3C)Ydn5|OR;hpW!BYik5'
    'vCLx1cEi1S@9Z-_S&W@?Ngi9mPf=8<>hLUGN1k(o{X|VW{$j2m8I`*qenPt&*2wZnRY;I5SRA`pIJ9!1'
    'KVei3m0`!KOqhs;aF=4SZCI76|0nW{nwIQ-5AtmM@CTx2CNnY#{}b{M@1m%ke_8DX1P`nAbQ!rVAHo0?'
    ')Fe`>=|SClFxptZfXV^FZ&T_DkL5()VN%_+c##9`@AgTN@10`I4xy^PXDkz!&TK7KYNKu;==xpcOngz?'
    'SL~E%uYKsnT}+dZBl-_n7W9WlHTgc~|3Gvb@Nx+!*H;jV+vR)_8dhahm2AaVe4ZEiEuY*9Lw{=3#iY1Y'
    'GLoP4W1@r7w+e)layiaxGSHA!Ykp5@2Q?sjFmX+bCqo~i2$)N}j$=jp%tbmKHR`l4+^53)PMEt)%+b%='
    'U=~#kRkI1vT$zzsHg%9pQ~#Eod7l@aZULFG3%!G3T@mJTfAh;s!Hb!h5Uxrz-7EXh$zMoqg|0gkH-&Yy'
    'CU?yhOD;|tZo$UHfy7{0#P>U{YuB?2ykduXsM)A(!rG^RKB?QJr89sJ3!DBT>4nvTNvp8*=FJ3PPG;B^'
    '_Yj3vDW$9!`y`s>ZPJ}L*LW)4s)=PDQ>LC?{z{2G)Y4goB*sREDIQUu#1(Lw5@)}}DG7O2dL6Tq$p9c!'
    '2d+QtC_NTVkPzCl6zd-!A?TD*Dx_2mQ%nBTo@iI0RCu;kN>hQD>MH$BO1cs&y1wJNaY#|ULMdH=hh8Xg'
    '2KFBAVa^BG0b1@ZfIG0NN~i4Iu08xv68pS5*^eV=JF$U~h#`^-A>|#QnA2=qWm!<Gy6%qUAZc_TQ<Zsy'
    'n{Cybk%n!dI*H;xo$N8TZ5t9wAwc_cQF=L8)!AKKQzQ^D{B`E4ERg?i@;q1zNm)ROOUEHQrS2CyrfNKS'
    '=Pvh2c&l@)LtuE+)?fV8OxhBfN_~+!hDEpuuAe{JQwaJ5HPVn(jq*{9a5xCS+ctGYRlj5yXCbSp*3|7='
    'XiBpZE9F*)g%k~4%ah|<epCBGqfXCWS<JU%4yT>ioh)3&3J-$G4q5I~`$@LHDYxeR3nO>9IGrPn$Qr6n'
    'nXgV7tG3?(cnmo53x>>wGjoYzg8m;+3?Jt`!sZzy1t3f7X#GhDJ@lJ1?|O=bDwYUL*tJ$SDWFZDx1!-)'
    'XusJ8#Yus3`f1l`-m_v(<Vq!lb}m#P^^$vBqCboNlLXEAOQp%xW#<;WYUTE%gvK6#bl%T#K}fGqk_G$P'
    '*BzEY{T=*x`N(h<L|mS@hYy8_@t!AHzo(*CeDV9xCvMLoq5f01`F8Lnef$t29r8)xI`Vg0C+8_H&+G=4'
    'D0wQ?ZY^B+hE0S*(G4G!^aJxU$JS~tj&%bh`tCjiqm68)J{ab5JF<TneLx&TQOtrmvO&iL=pHzTKA{Cb'
    '>jU~=1~1du-5xZa-`G2)58Pdplv^q#WcP{_Z>-~>!jQ5uJQE6b@%5x)$SiV=o4mks50?S$3S;w;@>z%R'
    '>bT`Q^G_f7&!V=(L_+1aUCIJWa^%#PNumQ@1y>JxcBXAg*HXZ!81ynXlEPe&=<_8mXn5^4B?(sj@huW<'
    'G|arTA_=bH1-c`W4)NlL0f8e<x==5rVncyh%r=fmRrwM;<*DD5|ABP@fi&zIP?4hydMPs`>sbsXg`R4a'
    '2V4~VvHAMbtkgA(Q<TB}ABxiW0q_e36xq1CbI9o`XIQuL3k&f|GuA0h-v28;HjZn#(;l@pZ34JShni^-'
    '4n8f^4UDHaS&M=h<UnM^k0f<@5dNo@`$)MU>trm00Vl2sa0V%3AE4)53`AnU0xMLGvFfN_h2i{S%K4o`'
    '!jgGI<;n8#f4AL|_mT;HdnO$uQof%I6v}1T1z18$VFuCWf>KDG!2_v!)qX{VFvD0GkZBpDA5sj;wh0V;'
    '8hI^$g|AT4fdbSD&MBK;l%53kS9epueIGVa7OsD}F^SL2r=7X#u+TS2)5(C}7|9z#kKPjL&ikBz>_%<F'
    'k%Cc0Ht%0PB5%{mdR}7m$jRfG2JRD#V{!~A8SOxFg*TGOv($<&Ii5qwGz%vN80`rl6bWIT6!+rrE_yYF'
    'PVi{gNrs_8RKUdeR@`2u%CJw<%BOn1vx%F`nZi)=D=mk`opio5D}%BRdUMF{1l!ywqm97&riSVOn2lj5'
    'M6O~&4>4rC3q)d1&SKaFY`Ae7`S8J4_^FbMN^j^lkBo^_^`OlH4Lh!Ee~<aV7Z@`Nk3Zw654`|iLNxTn'
    'L(C{u5`0C88b;EB3)%-Sf#@Y8s4R+jkg@nApt2nKlXF52r8I<(K^@EFvpR!Mw)a#f>}se9J(0@NIT;T`'
    '3Hc`}QFywbW1XVLC5433D1UIl2#~>tzj!@i_qJGaYf)0><##PL+wS)-eZGON>~#W>U&ef1_)-CH2ab|V'
    'QqbO=3?6A}qn3}ksl+verVT@Qx^aF(SX_Ai7iufA!xER#2P}2H<b8EmJc@XF#135?7S{@e*mCtq?9vGG'
    'Y@wVMtC*%Y0KmT(o^>SS1wilNv%(vzOi&_)ul-1COxo{Lr*N);%zc?MQek^=^oG;!VOe6KFHSVMmD@Tc'
    'N9@kN3hCY*Ri`yc#!Jwv1RR5VhTS3HJy2=c;(IbM%I*h3=#3k@KrQDGIOWEQ|M9T#nZ<pIGD_4BgNFRo'
    ')!ymhNnNzBNZRa^<jIa7n2qW9gId}_6!LaBvLPqs7Ym&4UlR33qEc?l-r=XEbwAeQnLO}s{K}-I*P$uD'
    'YAxRoaK!_!Y{Bx)IVf3tLn>1l;4mm8`+Gy1$M6)f4V28(2yg5pm4{PwpU3<0-eT~?Mq2#FJy}&xQqPf&'
    'Yb7a43GJ5hF%qP9fKK5K3~vNAcTl{j7%X_@Hhl`U<CCVI{4ErZPw0H`BC_0Iem*;dBh!#W|K?*tz~R3x'
    'Q?LE=c8NGTq|!aCg=d<*JzkWrQ(={r)#N0E)?ttY%4PjV-xM~4P{%r%{AY53LE;1T6&3Ucnhh&#@-SfS'
    'Evu(ZX`Rpzd*j4jc_rn<yjp)w`FFvNhLpw9zR5}bgw&tNpSOG`Uqz9Ax&?A)CsjQswLZRg7_I@>J8vip'
    ')5Quq^Lkr&Mhv^_|IGb-h}@a1pO(AfhwRyz?Jr;dPEX=Q)foJb4Bsap3StGg#dk~`LLowy5G);&;K_{)'
    'FF+m+pZSuymoT0tCiZS+lsgNAGX0~UO0O2qdkWXeZyRjC1ZiF}pkg93g6wx~BDO?ky2m7q=C%kK$MB!-'
    '$;jbhp2$<k1R|GZx`s~7zX?^+NReC%(9eJzk%xToj5Jqm>V|>Q&8BM({Hd5@zG}mwFAFB5xHL;5fyRwK'
    'lm6P2;BKuonro&RQ$Nn4?`#<x(~iR{EA<9{1#%i}CBaWoCbrpuX7ciy6juxGtJ=HiMFYn0nYAm0A+!<p'
    '!H+#swo}pz4X%<~J=LLB%O|ZohjQ>l&%bcKrYo&`8=m54SFmmPlt-Tpu8fA%T}MW%Q4-biu}GC)sx6@6'
    'I9QAh@}SR9&QEvPFP|r%OQ=1#P_q5q6vcI`P3B;g*~3bl3fsiEuSoUPEVe_2-}%?lpb)bnC|t6jxWV6*'
    'MaJyOYCM1416-Vh80U?thKw<F>SEkK_bWy6n;h<B&WdTlOMV8~{HG&GUiZQE(1bblp6#2MCTp(M@(_Zr'
    '6yVlewTdJPMozsW_r$=<5b~vM@eYM+Is%3>rHGN%{D!oz<bBC&YNQ(M{3MI)Fuu;pdouk87L}qCeoqpi'
    '|3kW9Q$74-a^YY#doEoZ+b@f7uzQpf^|wg9{H6*sMcUWHqu@(PNw0tSMAMpcDPc{zdA^bZ-{nqzBImRg'
    '<=`4iE`NSbbHPtT=!S5*ZIi#&bck{=gpNJXamvvD{%F;_RrW%D{ZzElt9{TBEo^A>`Zm^MQgZhnK7!jW'
    'P=Ltqsz%ZkxwBhZP#YPOqjy5BRZbI}+NQm1n*=1MfWO6;9Kc!Y3qhiPD^X>cb;F#0utfOr^dEn{%PN4$'
    'Y<3UZI7^DMG6}n%lv}#+Qvua2%DoD1{dhfpq^Lu65cGVR544ft>jzWT_Zu=-ws_0fjn$XA*&(eqc}EN?'
    'n1J*NfilFcbb6daozS?pC2bhiVBB!ABqdd@rhQzG)HBpZMRLSD85^|NXDSn?rf=yXCCXi`dp$NiS3{h~'
    'qZ47Gxr*eJIrJQzx&_pG^K-iv<ZRi`?%WcDv&vH)<H2>wgdgKqf3p9tGL$6fqhb#u?L+b*9YZ@@@YQL!'
    'qS3*_D$+mO<QTD~9u@;49p*ANs^*JB&VM5QcM<`cTr76}B3|&hDUWbKs&s{Anyc?m)kdq{4kQ~MplsP6'
    'sAYcbtE91JDUmJeth8P(EsqZ-9kOi~U)D{EJQgkA59mHoFf!majE{{6hqINraumBFgcP`pQw9U&9Vh*s'
    ')cHQ#_)Pw{Pb7vg)y@i_)F2(eOQ6&pQ|_cl07<%~TpuNSLk1R5D|vgr;eaP8Qa{tH@nkxt34IO9r)kHy'
    'n~Nth<zZ1aUeLNVE(jKs9I$d1J;Rc#qio923&NdVGu6}1N^V0he*%$xJ5d4H+#9*KE5R<hjyGscb?wIP'
    'zmSL%jPTK+%8+iEM{uN5YB|$+iIKG^tL^0Boc`bJi;U?v?J>{J)8V0^zsUiLMREok=J%%seA5bG@&@o|'
    'q51<qbR9;9U;h0SU3w-A!_gr0wggtTFoSw38?00IPqZhuFH0hbc~Cs>v79R2w-qd!sLn|`e}IA30wzZ}'
    '3!(fQ?uGy!GcJR>GGYdN?D&stC<r3>nMn_FBbtPb_GlBa+LVgr_oqp}z#C)no<Kj7lCDo9s`Tg&?O{l~'
    ')N2B&iNMwGQQyOi$55n-AV@(nylRkg{@C27DkPHbP-15k0LU>>Fwx3NNg`=>lq)y~h@H~<VQZ(NPOpJo'
    '+%YXspjYNs;`!j&<#H0dF9^ZE@C5HVIFF$_<+`PtncGXyJXPmw*ekr|j(n7QGF6`K%{Wcza>sf3sr`Kn'
    '>bJt^nRFgaGx;_HHVEH2$x41w=?=91hFi-fUdk;z{;Cqy`5(jSLA|>q_+HLw#a}p~$?2Y%Mv^2zY>Cq-'
    'Fx?Fz2{~@7HY*&jR2IKQ25Oxqh(P`_WQI!>OU3A%{-z&Kc21FIrM&FTu>N+}SdO8ZZ?fE=jK#|aNC1v$'
    'vQ%4+L9jx8ZHNI3MbT4`%(W@vzDP;wz8$8G$Xr91l^M9F^W(#T!F#??ku<)X#yZ^W{381(PnqL0jNsyA'
    'dzxW?j^{_3<(Xt^0LB7Uh)H+Hv?*O8#~TR+Ra4j7aJo!sNapBwXKUaMnlifIgTnd<wZz%#gF=<*y3vZJ'
    'LYl%V1^>>8)7yO$UqIe0yRct(mU0$G8M62f100L_H3h?Y50^pW2HodIKh8{KU02c4)<KyQQCRbTT7g!^'
    'OwD_mfAJZ3fOGibuJ`Q|{hSi6_cR1xTeS}9Q3Q5zW*%oX5Mq<K7jdK$2yJZb58XfoOUX;cgiBD?l?!?#'
    'O|_?Y5RP-WdOAh(*ocpvn}`eGeFR0zG6|>z8|C`O<XACXryffavyWQ9-~F$@^=5a;4_`3M2M8FqCPM;b'
    '=k|t*dj3t($m1X#Dm4(iYajSu*c5^~?0&c!kk_+6gC7_Z9x0W7q`9Z3=^eiEifPJb7M=m0N#F{ptwTng'
    '?wkD1L*g+bbp~8^|J7%EPe-;YJ;1-s7=Wqw8uh?z95RbU=Nu}K?3;t38v)$bFY|U!X%Kc)!6RSX%VJxQ'
    '%iCpLFk&qE@&Oj_-^_vO8JcMsouQ_oQ%(wPb)Vryxb}*>0_n~RopBK%h-9a+{?mxH{7v|Ia20pW3i{s`'
    ';n+H}Lufd%E|Ei)l*8xkwZ&;9Z<{oQ2NYp=tYt|Dr736(RNA5LL}*ou+Re~GN5dQX>%o?<=^lc{C27jQ'
    'YzjU&!U1d4C#(rvf{kUrH7F!~Qe4tAPNhg5DP&uRhGKXV-j0gMs#L8+@tdhh8#t44P3c?5-zsyB1uTP!'
    'Es$AJ1LixYTi`d*>rUi;+JliQX2MNI8sGDqNkG>OZvdWU8WP8!)@9^s1tbHfluL_?ro|S)MVnQI>8BEj'
    'pb(&SWZ*CdV1}0HDQQRJH3CG`>5SifdTkVDzUhxyXABf7%apGvVP~lhZG4HEfBLBGtJ_&=@WLy@rO;Nl'
    'z*e8!)wnsceSZ0aO?$~Pg!#alMoU4;hlQ&<&tsgrjg0m(nIs`o7@72^8l2oOQrB?Twdw}Tz_T62?U+Fe'
    '-(WkXo7ZeDoL}|!3A$9*LXV%>Fmg)!Anf8C<fNeU6c8>2isi4_<OZ%!F#-m$F*)tdG>2W7UKc@7oRCRT'
    'CN~=B9bN&nWY`WktBDFnTie|s=J@T?rv%_?R5LPanL_r1&wRr<igJ=F16{?2Dpuwm&^BX8W+aR7C{MRb'
    '2qHP+Rj3klbMf(S#vUEO&2+FJm~S6S8rJB7NVO}6OL`9lm)z^L+h&SHuAsd#olOf0OcmBwIaXd-#X2ZN'
    'mvq}RiE9AoG`eg$ybqLfxhM5%_2vn8;g;V}ooJiXhmAE(ZPQVwwz4RQUQ-Cv`z3bWhTHQPxbgheuV*ij'
    '>_1>}Q|9`NPEf7cHkA=o&JCYx(f%rJ&<O`<r892kMil)F0i&nM)&`578J41LrF|9tAA=hvq_QNtJ`-Nr'
    'z`uwY^EZ*s(oL|g!FRy}KeaCH&vd*9A&_E)dx{o^Nm_DehV7`T{l@Hlx*%_blT&(03+v9h41W<};o_8e'
    'v1LfR9nYkH`@5eqrR!i4&n?!Nxhb$Wvw&If2~^N`vWGqGqfzPr_omNA>Z=WFFBE5I^jHxsaIdItXrCcG'
    'Km4d6_>$|7pGOn3$GBWtl|&_SC9>IwGtBhN;vmB(2{mvdJDEM2xiF$x_-tri>r5bQnc3Y0=tIB>cWe_%'
    'iKP`)j`=)l{4v%#P1&Z|{1u$fFrXVwAA%E<%ey`-q5e=^*}^;C;hI)>wW(b@r^3f7UdX45VP4Y!zP}L-'
    's?nmAiKdyC9zcEGguZFa)%cF+#C^ylnpu-Y|Kz5otaM7BAu?`y0w|=~9{Y(}50GzT34epOjDMQ`#&<Z~'
    '>x`994EU5<ObnQ~MZd>}VaI;THwS)s^wx41do%>DUH^n?tU-`?f@7)i*g7Kc7s54r!}JOh>{RzP1ph_^'
    '^C!kCd{Zkg_EW~bHiNo!t7O$vnSiVUl3M<%5Ip1{ms8CNGEiSMk5m4t$1zpyoI!dvOJM$*|9FURllkrb'
    '>$KGaf(aN(l?zhVm9_Zc==O#G=~1Qe>E_czDC|EGTMQV)jw>*nnCbo-6s0~Qp)h3)p>N;CA1Tl?7GWdp'
    'Q;k%VI~D!D1v7P<W+<cg&;bG<6Yl+R7{LGgoCd?sjD#TMG-qA!O!P7|NOJ2yTr`~{kd$=EyPB`}*}VYz'
    'cZoS?0*|RlGw5Y%^s79zZlOooS=Z|_WLQJl!Uia(qF}w(>(r1`ovrgm)wl#aIdl%^H;rfq*5z;d$I`HG'
    'm2MHxXTh-^HaRvFCXH(Y=Ov0~d=p07d{uv$p&viVb9@s$%Gz(_J%qbvZh<&P#F=ZOoEWIpOqqe7Nj7Q+'
    '8Eti<W70th&c4ovq#yOwn6h*Yu@bL`+rOu-CN|JBrDJENT<w@InqgKQhZrWnIu?dtX&Xv~HdqPzjEg=Y'
    'BTP)R&<d<c8NzS<CL*O!E926R423MzsyFwL#t4DPAqR|*{*5h|kwCy`zt<moW3#{J@7WtecXrTcL9|p;'
    '`JO`hXPCE|##NoBDmarLGIkmD%aEB%zqZg!K0gcpEq^HnPqBP6Plc6mtQdH>)g}&n{q~b9Ku19$H5&kX'
    'RP;IhSu=yDO&&5V!Xk18qBBP8F>C*>Z$@Z5(*q;ce?Bb+JASsvW><gy&CCYzqq@=}nua-hVr2GiGF>kk'
    'j<G=!w^!HCd%*R>58icIZ0DQzyo~9C9kQHegszgb1_aKq8cZ)i;xj${+uumA1XSJ!=epCLQrQu1+Gnhw'
    'E}Kx1F7Y0qn`rTpIGC}Qq-sNtMN{nnpWy(aqa<rO{PtacmVWrm-Kha%fkU40-tCfh8NK}=HY+<lz&Lwy'
    'eb3);GTeCB2kGxs?~uQo$(^Ys7mTC40yuLXGu}$^ethPG0|&ZFjA7WS8!l7+Uxo!Ub5IQ!LXk4@QL!2b'
    'Lk*a5x5qmC=GzT^KO6c}zc?n5|C7KD-(5oh9;)LIKK0*e(vd^mR0x!FpCL(vY`AhYQoHX#tOfr-AF_ca'
    'i>xKCC~@0O99cDw?Z!C{aGmLv#Z%WZRGP)48lBMx$`Q`%4pD1F(@g(~DyNB$h?-G6g9(L?GhG9TOJ^;o'
    'DeOXPmnIm$cMK8D><#c!WcS@O0Qr?O`I)z5pwb}6zgE|02ILq5f{u0k1&!Dz7jlf+0{^?tEC7>a4a?oO'
    'nYjARv`=Ae`g2RHq4Zol)?_VbxXN#mb1x;795~6B5i84lZ{{$VGBS|tn0Z(VScb*oh>Ckv_J=jmGwCkC'
    'J4PCRjX2W}pz`?`4%f~OKZ#9Mw9VLP>2v{ob4og^t|{<g3P&VDCsMavVWs<zfi$<qNmJ>?5!8u1^{Q7^'
    'd%>9@5FE3v4>|BnA?_Rs2Y;$FdJQf>aK=eICO2UZVJckCczUYZ&Q=eE{@%Z)>b)T4L59C)M1gS@$KPDA'
    'grldWXr`m!Xii=SLQagokyq)|33u;lta)ZmuLNxP9}_~ma2I)p=OF}8XWdLoIS?Y=>8?Q>-~}}#nZlbc'
    'eTw?6?PG*yAne5iU>)w$Pc(T1ap*du$Owvp**z3PzIVB&l~P#|@km=!j$I?w6il^Yef-D_#oA}Qkx0e_'
    'w9B1F<d$LWoaQ^9Dx-RsdTy+pZ6-9VngeJi-ui~g37eZgWYDe<-SDXGuP5!8B)9C-r6D{pt=7(`t3F+r'
    '<*p}yk>b{fvC8la=|c<ThJ`q-Jol(&&OkgTaM`C%k`g0i5zI|x%gkY89_9vfwnoxUT}t-BV{1~%+#{6^'
    'yqpk?YECsr+lr_{9{*=*#WPWn(#$^H{>RL_+!Xbv!wAJ=4mEG}ebcrmq*%s}?ZRe?a%eWbrZHDrlqrGF'
    'Y$#g_QbU;g=yjkLQ+HbM)TWa<jeJs;idvXpiWVkm9U??rJ{@$6!qPbtq-0xmg*8-fo$P2H(hDe`&&*|n'
    'i?x+%Q8OKqWfC9pWd<&7kiOBypG?IneP-Y)03gC$bXlAAgrt*6-=|KZw|*#)Id(SNBzMVBmRSjQH#URt'
    '6yclbs|^%8Q8yICa*mfZciX_Bb8;m~!m5n4=~BbHFku3Yk~m$3L4SqYUDb7+!C1d(t<1u#I@<nNnBSC!'
    '^^y!--N2dPiz&pI8B?fxr3f~GorDl>_6!S|@U>W8K2~bHz~MJ-yt&_f=%Tj_=d0em4@+J58rvljnFjI>'
    'NX`11F^$Si$~##Y^DaEvD?wny`MOPG+GBKxj`-;^P=;iW0=KG8kA9NdqvSn4`}xW1nGC4Pp<hXlg(d_9'
    't7&EVG)<`c;M%D2>Is>A4BW3aY&!U)woipI?VRqk3d)XA6Tea_B1Y!Bfo0Q-c>Z<VJ~Kqs4DxSAxal@4'
    'j9t}J_{|xVCgT6zziGtEADXf@>Ghr!$?qEqy}<d!jQMNJ`eY0rt$bMME1taaK&K}+-{v2G$^3JMWFC_k'
    'S5gk&4jbap5!mAytM%bD?;D=<Z^jUcPZ$opGzHiB?sI~NndHQc>Z!Q3rfPN&n)1>*5Kbhs1;0^$i2fLX'
    'tPa*~dR%g0Icg&g&+&&-F`d*A$^fc@OqXu-Yp~{rLuld&S1m6mj)Wd>;mk?Y#Q6XQD(87mTa#&ia+)m%'
    'Z;2&)QE8tU4VEB3E5X;;j+?nD{mP9<zAi}GFCsj~p4rtpXAZH4->!e0>9pLqj1wUM4JwJeq=kl;E3TLt'
    '_+Xs(83xX5-#P;`y-wjC@3juiat1lv63>5w6wRIq!MsMc$(4TVG+<7JSRawjnXNef9VWx|4e3D~<V^?T'
    'kkN`H_86B>bolC3V|*wtr;>qJqk{cr*#9%+rBj}4>Nkjr*O+Q%LT}@a;vfV0e;V;r(ns{^qPZUk0%9=D'
    '(lqXG)&X2@Ncphlym#S~0t)fTt9S*&6hUSf-79$PhMCiI3bL7U!#EcXVVkLEM&A!HRat1AQ8DU)uYMhn'
    'TLfgPL~1JU)-@9EnVzcR=zRe*ig80RL?AE(WS!H(MKRjwdWXW4)5Q7u{Y`%x7Rzvo0FQ6RG8-!L{S}Dy'
    '37h?^f{b!t!`X%5+|F>CV!7{cuDGB|UU8<3QIm1mO2&^EK$9Hm*S^doT`7lA9hY5(4=WeQU5S#Xv0N*q'
    'CiZK?I-f~j!h5Wwzm}3DT4jeVd|V^E+C#r4{7g6QQiN1olYSbJGL@*y8!%?D#$-EHM2rQWS9zcvn)3Sn'
    'X14cFCT|A#^a~-><a!WHjd9nx&vV0!Idyg(9yF2^%@Utt5~PyUQsg3sc}al|zjbCUn9F72j<|Oy#`&V@'
    'KHkQH>=RDklPZ$;F?VR0D(u|!QmOM63Qg?Of$-ypWl!(v#}L@GamzW8n;{7^-(&Gk22%)MIo(&RPg8P='
    '(;qyvyIsqq$>6(@_~yw9ryq3)ZvU89fJ~Fwf}5laJ|k%5V6P$m9xyxyf1u&b8(MS@XRK#xs30XzY3gw3'
    'X2Vb2W*+$>`K(55@PfhgW>$dqY65znZ-cw9d54BEtv}5i_o{>LR-u;%!ugU7xYPy>yt(wg&&xGZ9PIdW'
    'dKgSO-1lul!%G-4R1Br&o7_*IOJ~u7Q_b#cfT`BE$?1qF6*xE%Pqfd(vv2vUYT!YlRNBPXkOm;qjF6x1'
    '*z2DBhfbW!?u-FZhde%!&!bfy)e8P5$QS@<dT38GvVKy%QVj4UeDYz`7}Ted^P*FDcMENTC&c5o=iaAY'
    'J9DgOT7dB%ND22eFrjxX7>F7au;?@R$MsI;L_>(^K=0EbNjQbzzq!C7LZekOUNgZ2spgw(;d$v4GDpT#'
    'z|GK;)4OyC7M{NMyc8tUxbv?S`3Dmt`aE6-fkKS<V!jNP^gfjSqJwoaN!(Ps-&7bU@95<_@{<_jsID`>'
    '0B@dpwQj;{Xxat;{X`hk6nhQX%*cO;&`F(UZv0J!x+kOK1s7OzJ~hQ+G?;LnD{P?ui)U&ol(8hg>DL{W'
    '%ewuQD#euBOeWN+IppG^jR(tRaP*K1Oxec;SpNoB&xy(G4C8*CA(sXv$`L(7x-{e&t7FEG$~Oz<<nu9l'
    'Ksf!s_uyYro>t{SU&Uv2kA2v`coH&nMhHyb22P}RHH-^4g(JHpVPwR1f4Hjoq$%DAWPBBxHJq-Acpcu6'
    'd=ieO$;=ST_nQcG_*bVXE*iA1zjtQn=fGH3LG}$@@$Ymv9pCiJ??b{uzCd&}XBYv1HlF9$a_I{VOsglg'
    '0r=m_2ht-rpcvP${52+w1sYJUvlK!#dGP%sWE!TFZ`uFMx@62YAm1#qXMoW;p+BE}8*hRs_fz9N=4B^8'
    '8K}fdcq8n`P@5RmXb^|x6#!-c0~0VULf{P5G&WCFg~lu0&+7>G37{`S1*UHvrx;(*p~*U;S2FuXcWZ$('
    'Nw&zr9ECyeLe>|J>`|ILvFDe4#;l)8cbIFpo0<C0>QFZ`eN7(F=X6X-qOXM_da9j7Uo+f6&~Ly$0*--A'
    'o4V_%P7+G!4ql+LnMsta8rn8w@JU<$o|$!EboBc&m9%w3D3s?nz7V?-KOUkrlND8aLSmCB5MsqflkwLN'
    ';ry<9;$`qw9v*S~uQjA|^7<Z(z;&HzHYia}d4}g6lZ`lMY7GueG21tx?v!cndEdkDkI6J;NV%|Ap7X=c'
    'N22Rl<O45R7EH(tugDIWzX)eR{`z|@(9tf=W+`RiPT>?@IToxpd#c0lMUp#|X%tKi^A~PUTxf#BH=~V|'
    'isl_Bv}DG5?eo41`Kh1L?#3dTxTLtLt8Q>wIy_yrZa>Lw9eUIFwg0_QMr377bqDaumf^e{8b*c!zfLRn'
    '48|^`kXU%lBV1MY4@G3TPG)%C3xqkePD7PG{A=E>f%V5`ERcqPY9n*sG!L6~kE(P}T1A>Jy?STzwecq%'
    'qWX7BnaK!VRUlb9r2JQ&*PJJ?K<j?;RPeA3d*hvEAD#{?`~4dtGhwt5-e#>$#lU2A-ED2tv(9K1qxa|4'
    'YlawMtD2c?*3-N@0{0(dSAkkVbOr|IF7Iit)%7-gB0*CPmBTXnOe6R14sVWIr<|g8svebHPH`tT(IGx9'
    'guKtN(N+^FS8pa*RZLRk$z*>L3c79o@cB>3{DTLw4}<I+-w;EDTr=x_CQ)NOm`}KxR)s`tL<Y}v&Q>qR'
    'ziT?*;Y`7rSLW>AMzVG)Vzwznd#l(tG%6<3YfQY~z$=VCGokbu-NSQ19a3jAp;8r`U!Hn)uqULWT8WbR'
    'o6*Yhwsv2sUDVPBN<w@Re%^$F&MyYqeTcBHGaSF5i>-XJCrreLHDZL)M0C%*`R6jx5SQS41)y!f=51>*'
    'fa%`HjPBIv`FZ~t3YAo{_72o7d!*fEo7Wl2f{NGIYhK9Yl?aEqnEfp`&XE5NiZM-D<0@e5tsPjhra2y%'
    'wcdKTn(c|rgY&t~thJrF(i(*zq0llzR6Y}|WG0{jJaR~Q;{lSA6Mt@3AAg7WCkm1C2dI}}F8^lGCuZov'
    'q?<M_Yi`1*U_oPsaUl94Pi4yG8x6q1c>daSAbu5tDT8}kpS(+!-oz~M)D+=$W=TBHyy-wwt=4BbD93Y8'
    'LjYeR>1vi2;V0f)KAO^}TD_TEw>Wn!;eDD{_91Xi9)H^NL1_9k6Z~Zyw1^%mi=EmG>hz9_UDwg88xYlM'
    'nO3T6-om%zQsA74&|fbjTL#6c@XX+oWs2=nwqCq&gu48_iOax;lP29ty53pi&!wA;q?2@2T=xzhnMngQ'
    '4<oKI$#lINJ))~8GxB)-&1Wu3TV?!-NgT%SA)>)nxUk6k+_E<&iM!_yzhOSo0}Y*ulG6=^9QhyiXJYii'
    'J*(v&zrS$SxXMlDO7Vn=X3eLA{+{v_%G84kjwU`#B(P9Gipp^flh)fYO`Q`Xf9KycSMNF06^k`EOnAN0'
    '>J=s?3`HO1Y<ds^BgU(#_i8IfNf+HDnr3Xx`{9hcLB=;0;P|6wyfemqrlzfk?eDxSXr?R6S%-MF4Lr)D'
    '%HWyDea25*6ZK9;eD&5go&MgifHEX`HSB(lYsRv%f5*HT@SNfqrmT{$nW-~LOKUHl&)@4_5I(PY!_8q7'
    '$9?_v^8ADdtGOqCiN3#Zb_xUD8}S<Pcd2l|1X-PJ%JGJqzsQfK)o2aE>Y}7(p8U-CFr93Ac;{uDo)&Ql'
    'F&VtXTQr6}Rnfhu;glcanuZ0by#-71{TtckEmc47DBF#?*B7f{fGfBrPxA1-UYH}x4glX1dCo{_xZ(2R'
    '!kJGX{FGDCgf3DzdH;Q0Hh||U`JsVdyN&)3k|&*DuD=(pc~5})nb+nByF{w<4gp$D?=k}a03EjjWd'
)
fills = iter(zlib.decompress(base64.b85decode(encoded)))
scalars = [s for s in range(1,q) if pow(s,h,q)==1]
rows=[]
for f in itertools.product(range(q),repeat=t):
    if not any(f) or f in removed: continue
    first=next(x for x in f if x)
    if first!=min(s*first%q for s in scalars): continue
    row=[f[-1] if j==q else sum(a*pow(j,d,q) for d,a in enumerate(f))%q for j in range(k)]
    filled=[x or next(fills) for x in row]
    for s in scalars: rows.append(' '.join(str((s*x%q)-1) for x in filled))
assert next(fills,None) is None
assert len(rows)==28423
data=('\r\n'.join(rows)+'\r\n').encode('ascii')
assert hashlib.sha256(data).hexdigest()=='dc47fc9efc86ce75c54a79d9a9b1077af6d16fc4b787afdb580d12e259ca035f'
Path('CA_28423_4_14_12.txt').write_bytes(data)
```

The final matrix passed two complete checks: unmodified ca-tools ca_verify.py
at ed85c95de881f8c8766b776c35cea578df5d0eb6 and a separate row-bitset checker,
on all 1001 column sets and 20756736 required interactions.

AI tools used: yes
