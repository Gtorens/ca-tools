#!/usr/bin/env python3
import argparse
import collections
import csv
import datetime
import html
import json
import math
import os
import re
import subprocess
import sys
import unicodedata

E = html.escape
BASE = "https://coveringarraytools.org/"
DOI = "10.5281/zenodo.24168008"
REPO_URL = "https://github.com/chrispbsmolen/ca-tools"
MAINTAINER = "Christopher Smolen"
RAW = "https://raw.githubusercontent.com/chrispbsmolen/ca-tools/main/"
_KEPT = {}   # families kept in a deposit instead of in table/certificates (tools/external_family.py), set by main()


def kept_families():
    return _KEPT


def fam_url(name):
    """where a family file can be downloaded: the repository, or its deposit"""
    k = _KEPT.get(name)
    return k["location"].partition("::")[0] if k else RAW + "table/certificates/" + name
CONTACT = "contact@coveringarraytools.org"
SUBMIT_FORM = "https://docs.google.com/forms/d/e/1FAIpQLScR9VKT-RVhKo6Am0VK1ZH_rmKO85-2WV6lZHH9uuwq1sUQeg/viewform"
SNAPSHOT_DATE = "2026-08-23"
SERIF = "Charter,'Bitstream Charter','Iowan Old Style',Georgia,serif"
NAV = [("Table", ""), ("Lower bounds", "bounds/"), ("Methods", "methods/"), ("Library", "library/"),
       ("Contributors", "contributors/"), ("Updates", "changelog/"), ("Learn", "learn/")]

METHOD_TITLES = {'KSK': 'Kleitman-Spencer and Katona', 'PALEY': 'Paley matrices', 'CAEX': 'CA Extender', 'CYCLOTOMY': 'Cyclotomy', 'CKRS': 'Colbourn, Kéri, Rivas Soriano and Schlage-Puchta', 'RMScopiesCA': 'Raaphorst, Moura and Stevens, strength 3 from finite fields', 'miscCA': 'Single stored arrays', 'recBoseCA_PCA': 'Recursive Bose, partitioned', 'recBoseCA_CA': 'Recursive Bose', 'SCA_Busht': 'Orthogonal arrays of index one (Bush, Bose)', 'fuseBoseCA': 'Fused Bose orthogonal arrays', 'fuseBushtCA': 'Fused Bush orthogonal arrays', 'projBoseCA': 'Projected Bose orthogonal arrays', 'compositCA': 'Composition of alphabets', 'WKS': 'Wagner, Kampel and Simos, strength 6', 'CS_MS': 'Cover starters of Meagher and Stevens', 'CS_LCDST': 'Cover starters of Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez', 'CS_CK': 'Cyclic binary arrays of Colbourn and Kéri', 'powerCT': 'Power construction (Colbourn and Torres-Jimenez)', 'DWYER': "Dwyer's CA_Database", 'NIST': 'NIST covering array library (IPOG-F)', 'TJ': 'Torres-Jimenez binary arrays', 'CK_doublingCA': 'Chateauneuf-Kreher doubling', 'CK_NRB': 'Chateauneuf, Colbourn and Kreher group construction', 'FullFactorial': 'Full factorial', 'CS_CMMSSY': 'Cover starters of Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas', 'ODbasedCA': 'Ordered designs', 'pcaCA': 'Product of partitioned covering arrays', 'dpCA': 'Direct product', 'scphfCA': 'Sherwood covering perfect hash families', 'cphfCA': 'Covering perfect hash families', 'dpGeneralized': 'Generalized direct product', 'profileProduct': 'Product from profiles', 'powerNCT': 'Power N-CT', 'powerCZ': 'Power construction with quilted arrays (Colbourn and Zhou)', 'PHF': 'Perfect hash families', 'CMTW': 'Roux-type, Colbourn, Martirosyan, Trung and Walker', 'MTVT': 'Roux-type, Martirosyan and Tran Van Trung', 'MC': 'Martirosyan and Colbourn', 'CCL': 'Strength 3 from two strength 2 arrays (Cohen, Colbourn and Ling)', 'add1': 'Add factors', 'addFactor': 'Add a factor, other forms', 'addSymbol': 'Add a symbol', 'derive': 'Derive from higher strength', 'augmentOA': 'Augmented orthogonal arrays', 'projection': 'Projection', 'transversalDesign': 'Transversal designs and difference matrices', 'density': 'Density algorithms', 'groupOrbit': 'Arrays invariant under a group', 'ShokriMoura': 'Constructions of Shokri and Moura', 'polynomial': 'Polynomial constructions', 'weightClass': 'Weight classes', 'CIJSSS': 'Orthogoval affine planes', 'rouxDoubling': 'Roux doubling', 'annealing': 'Simulated annealing', 'tabu': 'Tabu search', 'SAT': 'SAT solver', 'IPO': 'IPO family algorithms', 'twoStage': 'Two-stage methods', 'columnExtension': 'Column extension', 'postop': 'Post-optimization', 'other': 'Other'}

CSS = """
:root{--side:56px;color-scheme:light;--fg:#1d1d1f;--bg:#fdfdfc;--mute:#5f6368;--line:#dcdcd8;--ver:#0b6e3a;--soft:#f2f2ee;--acc:#1f4e8c;--opt:#5b2a86}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:inherit}.mute{color:var(--mute)}.num{font-variant-numeric:tabular-nums}.mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.82rem}
.tag{display:inline-block;font-size:.72rem;font-weight:600;border-radius:4px;padding:0 .35rem;border:1px solid currentColor;line-height:1.45}
.ver{color:var(--ver)}.lit{color:var(--mute)}.opt{color:var(--opt)}.dis{color:#9a4400}a.tag.dis{text-decoration:none;margin-left:4px}
.top{border-bottom:1px solid var(--line);background:#fff}
.top .in{max-width:88rem;margin:0 auto;padding:0 var(--side);height:52px;display:flex;align-items:center;gap:26px;font-size:.9rem}
.top b a{text-decoration:none;font-size:1rem}.top nav{display:flex;gap:20px;color:var(--mute)}.top nav a{text-decoration:none}.top nav a.on{color:var(--fg);font-weight:600}
.top .sp{flex:1}.top .doi{font-size:.78rem;color:var(--mute);border:1px solid var(--line);border-radius:4px;padding:2px 8px;text-decoration:none}
.top .gh{color:var(--mute);text-decoration:none}
.crumb{font-size:.82rem;color:var(--mute);margin:0 0 6px}.crumb a{text-decoration:none}
.foot{border-top:1px solid var(--line);margin-top:48px}
.foot .in{max-width:88rem;margin:0 auto;padding:18px var(--side);font-size:.8rem;color:var(--mute);display:flex;gap:6px 18px;flex-wrap:wrap}
.f4{background:#1f6b45;color:#fff}.f3{background:#5fa77d;color:#1d1d1f}.f2{background:#b9dcc6}.f1{background:#e4efe7}.f0{background:#f1f1ec}
.wrapw{max-width:88rem;margin:0 auto;padding:26px var(--side)}
.key{display:flex;gap:18px;font-size:.78rem;color:var(--mute);margin-top:14px;align-items:center;flex-wrap:wrap}.key.top{margin:0 0 14px}.key i{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin-right:6px}
.hero{background:#fff;border-bottom:1px solid var(--line)}.hero .in{max-width:88rem;margin:0 auto;padding:44px var(--side) 36px;display:grid;grid-template-columns:1fr 470px;gap:48px;align-items:center}
.hero h1{font-size:2.5rem;line-height:1.05;margin:0 0 14px;letter-spacing:-.02em}.hero p{margin:0;color:#333;max-width:36rem}
.look{border:1px solid var(--fg);border-radius:10px;padding:20px;background:#fff}.look h2{margin:0 0 12px;font-size:1rem}
.lf{display:grid;grid-template-columns:repeat(3,1fr) 110px;gap:10px;align-items:end}.lf label{font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;color:var(--mute);display:block}
.lf input{width:100%;border:1px solid var(--line);border-radius:6px;padding:8px 10px;font:600 1.1rem system-ui;margin-top:4px}
.lf button{background:var(--fg);color:#fff;border:0;border-radius:6px;padding:12px;font:600 1rem system-ui;cursor:pointer}
.ans{margin-top:14px;background:var(--soft);border-radius:6px;padding:12px 14px;font-size:.9rem;min-height:48px}.ans b{font-size:1.4rem}
.stats{max-width:88rem;margin:0 auto;padding:22px var(--side) 0;display:flex}
.stats div{flex:1;border-left:1px solid var(--line);padding:0 16px}.stats div:first-child{border-left:0;padding-left:0}.stats b{display:block;font-size:1.6rem}.stats span{font-size:.75rem;color:var(--mute);text-transform:uppercase;letter-spacing:.05em}
.blk{display:grid;grid-template-columns:36px repeat(12,minmax(0,1fr));gap:6px;margin-bottom:30px}
.blk .h{font-size:.72rem;color:var(--mute);text-align:center;align-self:end}.blk .r{font-size:1rem;font-weight:700;align-self:center}
.bl{font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;color:var(--mute);margin:0 0 8px 42px}
.el{border-radius:5px;padding:7px 9px 8px;display:grid;grid-template-rows:auto 1fr auto;min-height:104px;cursor:pointer;text-decoration:none;color:inherit}
.el .tp{font-size:.66rem;opacity:.88}.el .n{font-size:1.7rem;font-weight:800;line-height:1;align-self:center;font-variant-numeric:tabular-nums}
.el .n small{font-size:.7rem;font-weight:600;opacity:.88;margin-left:4px}.el .ft{display:flex;flex-direction:column;align-items:flex-start;gap:1px}
.el .st{display:flex;flex-direction:column;font-size:.7rem;line-height:1.35;font-variant-numeric:tabular-nums}.el .st span{white-space:nowrap}
.el .dt{font-size:.64rem;opacity:.88;white-space:nowrap}.el.sel{outline:3px solid var(--fg);outline-offset:2px}.el.none{cursor:default;background:transparent}
.panel{position:fixed;top:120px;right:32px;width:340px;border:2px solid var(--fg);border-radius:10px;background:#fff;padding:18px 20px;box-shadow:0 18px 48px rgba(0,0,0,.18);transform:translateX(130%);transition:transform .25s ease;z-index:10}
.panel.open{transform:none}.panel .hd{display:flex;justify-content:space-between;font-size:.8rem;color:var(--mute)}.panel .x{font-size:1.2rem;color:var(--fg);cursor:pointer;background:none;border:0;line-height:1}
.panel .big{font-size:2.6rem;font-weight:800;line-height:1;letter-spacing:-.02em;margin:10px 0 4px}.panel .nm{font-size:.92rem;margin:0 0 14px;color:#444}
.panel dl{display:grid;grid-template-columns:1fr auto;margin:0;font-size:.88rem}.panel dt,.panel dd{border-top:1px solid var(--line);padding:7px 0;margin:0}.panel dd{text-align:right;font-weight:600;font-variant-numeric:tabular-nums}
.go{display:block;text-align:center;background:var(--fg);color:#fff;border-radius:6px;padding:9px;margin-top:14px;font-weight:600;text-decoration:none}
.pageh{background:#fff;border-bottom:1px solid var(--line)}.pageh .in{max-width:88rem;margin:0 auto;padding:30px var(--side) 24px;display:flex;justify-content:space-between;align-items:end;gap:30px}
.pageh h1{font-size:2.4rem;margin:0;line-height:1.05;letter-spacing:-.02em}.pageh p{margin:6px 0 0;color:#444;max-width:46rem}
.btns{display:flex;gap:8px}.btns a{border:1px solid var(--fg);border-radius:6px;padding:7px 14px;font-size:.85rem;font-weight:600;text-decoration:none;white-space:nowrap}.btns a.d{background:var(--fg);color:#fff}
table.lg{border-collapse:collapse;width:100%;font-size:.88rem}
table.lg th{font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;color:var(--mute);font-weight:600;text-align:left;border-bottom:1px solid var(--fg);padding:8px 10px;position:sticky;top:0;background:var(--bg)}
table.lg td{border-bottom:1px solid var(--line);padding:9px 10px;vertical-align:top}table.lg td.n,table.lg th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
table.lg td.big{font-weight:800;font-size:1rem}table.lg td.a{white-space:nowrap}table.lg td.rb{min-width:9em}table.lg tr[hidden]{display:none}table.lg a.ck{color:inherit;text-decoration:underline dotted;text-underline-offset:3px}table.lg a.ck{display:inline-block;padding:4px 0}table.lg td.rb .rbi{display:inline-block;padding:4px 0}table.lg td.a a{display:inline-block;padding:4px 0}table.lg tr.closed td{background:#eef6f0}table.lg tr:target td{background:#fff6d6}
.sub{display:block;color:var(--mute);font-size:.78rem}
table.lg td.a .sub{white-space:normal;min-width:10em;max-width:16em}@media (max-width:1499px){table.lg th,table.lg td{padding-left:6px;padding-right:6px}table.lg td.a{white-space:normal}table.lg td.a a{white-space:nowrap}table.lg td.rb{min-width:7em}table.lg td.n{white-space:normal}}@media (max-width:1100px){table.lg td,table.lg th{font-size:.82rem;padding-left:3px;padding-right:3px}}
.lbr{font-size:.7em;margin-left:2px}.lbr a{color:var(--mute);text-decoration:none}.lbr a:hover{text-decoration:underline}.lbn{display:inline-block;min-width:1.4em;font-size:.8em;color:var(--mute)}
.lib{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px 24px}
.pg{background:#fff;aspect-ratio:1/1.3;box-shadow:0 1px 2px rgba(0,0,0,.08),0 6px 16px rgba(0,0,0,.07);padding:26px 22px 18px;display:flex;flex-direction:column;font-family:@SERIF@;text-decoration:none;color:inherit}
.pg .j{font-family:system-ui,sans-serif;font-size:.62rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);border-bottom:1px solid var(--line);padding-bottom:8px;margin-bottom:18px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pg h2{font-weight:400;font-size:1.15rem;line-height:1.25;text-align:center;margin:0 0 12px}.pg .au{font-size:.85rem;text-align:center;margin:0}
.pg .ln{margin:16px 0 0;display:flex;flex-direction:column;gap:5px}.pg .ln i{display:block;height:4px;background:#d7eadf;border-radius:2px}.pg .ln i:nth-child(3n){width:82%}
.pg .y{margin-top:auto;font-family:system-ui,sans-serif;font-size:.72rem;color:var(--mute);display:flex;gap:12px;justify-content:space-between;border-top:1px solid var(--line);padding-top:8px;white-space:nowrap;overflow:hidden}
.cap{font-size:.8rem;color:var(--mute);margin:8px 2px 0}
.serifh h1{font-family:@SERIF@;font-weight:400;font-size:2.6rem;margin:0 0 8px}.serifh p{font-family:@SERIF@;font-size:1.05rem}
.paper{max-width:none;margin:0}.paper .hd{padding:40px 0 28px;text-align:center;border-bottom:1px solid var(--line)}
.paper .hd .j{font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;color:var(--mute)}
.paper .hd h1{font-family:@SERIF@;font-weight:400;font-size:2.4rem;line-height:1.15;margin:14px 0 12px}.paper .hd .au{font-family:@SERIF@;font-size:1.15rem;margin:0}
.paper .hd .btns{justify-content:center;margin-top:18px}
.paper h2{font-family:@SERIF@;font-weight:400;font-size:1.4rem;margin:30px 0 4px}.paper .lede{font-family:@SERIF@;color:#444;margin:0 0 10px}
.pr{display:grid;grid-template-columns:200px 1fr 170px;gap:16px;padding:9px 0;border-bottom:1px solid var(--line);font-size:.92rem;align-items:baseline}
.pr a{font-weight:700;font-variant-numeric:tabular-nums}.pr .c{color:var(--mute);font-size:.82rem;text-align:right}.pr .k{font-size:.8rem;color:var(--mute);display:block}
.fl{font-family:@SERIF@;font-size:1rem;padding:8px 0;border-bottom:1px solid var(--line)}
.arr{display:grid;grid-template-columns:1fr 360px;gap:40px}
.arr dl{display:grid;grid-template-columns:150px 1fr;margin:0;font-size:.9rem;border-top:1px solid var(--line)}.arr dt,.arr dd{border-bottom:1px solid var(--line);padding:9px 0;margin:0}.arr dt{color:var(--mute)}
.arr h2{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);margin:28px 0 8px}
.grid{background:#fff;border:1px solid var(--line);border-radius:8px;padding:14px 16px;font-family:ui-monospace,Menlo,monospace;font-size:.78rem;line-height:1.35;white-space:pre;overflow:auto;max-height:640px}
.dlb{display:block;text-align:center;background:var(--fg);color:#fff;border-radius:6px;padding:10px;text-decoration:none;font-weight:600;margin-bottom:8px}
.dls{display:flex;gap:8px}.dls a{flex:1;text-align:center;border:1px solid var(--line);border-radius:6px;padding:7px;font-size:.85rem;text-decoration:none}
.sha{font-family:ui-monospace,Menlo,monospace;font-size:.72rem;word-break:break-all;color:var(--mute);margin-top:12px}
.prose{max-width:88rem;margin:0 auto;padding:10px var(--side) 20px}.prose h2{font-family:@SERIF@;font-weight:400;font-size:1.8rem;margin:42px 0 12px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:40px}.two p{font-family:@SERIF@;font-size:1.05rem;line-height:1.6;color:#333;margin:0 0 12px}
.statc{display:grid;grid-template-columns:1fr 1fr;gap:10px}.statc div{background:#fff;border:1px solid var(--line);border-radius:8px;padding:16px}.statc b{display:block;font-size:2.2rem;line-height:1}.statc span{font-size:.85rem;color:var(--mute)}
.lv{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}.lv div{background:#fff;border:1px solid var(--line);border-radius:8px;padding:14px 16px}.lv b{display:block}.lv span{font-size:.82rem;color:var(--mute)}
.gl{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 36px;margin:0}.gl div{border-top:1px solid var(--line);padding:14px 0}.gl dt{font-weight:700;margin:0 0 4px}.gl dd{margin:0;font-family:@SERIF@;line-height:1.5;color:#333}
.gl .gk{grid-column:1/-1}.gkh{margin:12px 0 0;font-family:inherit;color:var(--mute);font-size:.9rem}.gls{margin:4px 0 0;padding-left:18px;border-left:2px solid var(--line)}.gls div{padding:10px 0}
.board{display:grid;grid-template-columns:auto 1fr;gap:22px;align-items:start}
.bg{display:grid;grid-template-columns:repeat(3,52px);gap:4px}.bg .h{font-size:.72rem;color:var(--mute);text-align:center}
.bg button{height:52px;border-radius:6px;border:0;font:700 1.2rem system-ui;cursor:pointer}.bg .z{background:#f1f1ec;color:#1d1d1f}.bg .o{background:#1f6b45;color:#fff}
.pairs{font-size:.88rem}.pairs div{display:flex;justify-content:space-between;gap:14px;border-bottom:1px solid var(--line);padding:7px 0}.ok{color:var(--ver);font-weight:700}.miss{color:#a8321e;font-weight:700}
.doc{max-width:88rem;margin:0 auto;padding:30px var(--side);display:grid;grid-template-columns:220px 1fr;gap:48px}
.doc nav.side{position:sticky;top:20px;align-self:start;font-size:.88rem}.doc nav.side a{display:block;padding:5px 0;color:var(--mute);text-decoration:none}
.doc h1{font-size:2rem;margin:0 0 8px}.doc .lede{color:#333;max-width:46rem;margin:0 0 18px}.doc h2{font-size:1.15rem;margin:30px 0 8px;padding-top:6px;border-top:1px solid var(--line)}
.doc p,.doc li{max-width:46rem}.doc pre{background:#1d1d1f;color:#e8e8e3;border-radius:8px;padding:14px 16px;font-size:.82rem;line-height:1.5;overflow:auto}
.doc table{border-collapse:collapse;width:100%;font-size:.86rem}.doc th{text-align:left;color:var(--mute);border-bottom:1px solid var(--fg);padding:7px 8px}.doc td{border-bottom:1px solid var(--line);padding:7px 8px;vertical-align:top}
.cl{border-collapse:collapse;width:100%;font-size:.88rem}.cl th{font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;color:var(--mute);text-align:left;border-bottom:1px solid var(--fg);padding:8px 10px}.cl td{border-bottom:1px solid var(--line);padding:10px;vertical-align:top}
.cl td.d{white-space:nowrap;font-variant-numeric:tabular-nums}.cl s{color:var(--mute)}
.rule{display:grid;grid-template-columns:1fr 120px 340px;gap:24px;padding:16px 0;border-top:1px solid var(--line);align-items:baseline}
.rule b{font-size:1rem}.rule h2{font-size:1rem;margin:0;font-weight:700}table.lg tr.hit td{box-shadow:inset 0 2px 0 #1f6b45,inset 0 -2px 0 #1f6b45}.rule p{margin:4px 0 0;color:#444;max-width:44rem}.rule .cnt{font-size:.88rem;color:var(--mute)}.rule .cnt b{color:var(--fg);font-size:1.3rem}.rule .refs{font-size:.85rem;text-align:right}
.sech{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);margin:34px 0 12px}
.two2{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:30px var(--side);display:flex;flex-direction:column}
.card .lab{font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute)}
.card h2{font-size:1.7rem;margin:6px 0 6px;letter-spacing:-.01em}.card .lead{color:#444;margin:0 0 22px;min-height:3em}
.step{display:grid;grid-template-columns:44px 1fr;gap:14px;padding:14px 0;border-top:1px solid var(--line)}
.step .no{width:34px;height:34px;border-radius:50%;background:#1f6b45;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center}
.step b{display:block}.step span{color:#555;font-size:.92rem}
.cta{margin-top:auto;padding-top:22px;display:flex;gap:10px;align-items:center}
.cta a{background:var(--fg);color:#fff;border-radius:8px;padding:12px 18px;font-weight:600;text-decoration:none}.cta .s{color:var(--mute);font-size:.85rem}
.strip{margin-top:24px;background:#e4efe7;border-radius:12px;padding:22px var(--side);display:flex;justify-content:space-between;align-items:center}
.strip b{font-size:1.1rem}.strip a{font-weight:600}
.flow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:0 0 30px}
.fl4{border-radius:10px;padding:20px 20px 18px;min-height:150px;display:flex;flex-direction:column;text-decoration:none}
.fl4 .no{font-size:2.4rem;font-weight:800;line-height:1}.fl4 b{font-size:1.1rem;margin-top:auto}.fl4 span{font-size:.85rem;opacity:.88;margin-top:4px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.ft{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.ftl{background:#fff;border:1px solid var(--line);border-radius:8px;padding:14px 16px;text-decoration:none;display:block}.ftl .fmt{font-size:.68rem;font-weight:700;color:#1f6b45;letter-spacing:.05em}
.ftl b{display:block;font-family:ui-monospace,Menlo,monospace;font-size:.85rem;margin:4px 0}.ftl span{font-size:.8rem;color:var(--mute)}
.code{background:#1d1d1f;color:#e8e8e3;border-radius:10px;padding:18px 20px;font-family:ui-monospace,Menlo,monospace;font-size:.82rem;line-height:1.7;margin:0 0 10px;white-space:pre;overflow:auto}
.code .c{color:#8fd0a8}
.rules{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.rules div{border-top:3px solid #1f6b45;background:#fff;border-radius:0 0 8px 8px;padding:14px 14px 16px;font-size:.88rem}.rules b{display:block;margin-bottom:4px}
a,button,.el,.pg,.ftl,.fl4,.card,.rules div,.lv div,.statc div,.btns a,.cta a,.go,.dlb,.dls a,.top nav a,table.lg tr,.cl tr,.pr,.rule{transition:transform .15s ease,box-shadow .15s ease,background-color .15s ease,color .15s ease,border-color .15s ease,filter .15s ease}
a:hover{color:#1f6b45}
.top nav a:hover{color:var(--fg)}.bsc{position:relative}.top nav a{position:relative}.top nav a:not(.po){display:inline-block}.top nav a:hover,.top nav a:focus-visible,.top .ai:hover,.top .ai:focus-visible{color:#1f6b45;transform:translateY(-2px)}.top .ai{position:relative;transition:transform .15s ease,color .15s ease}.top .in b a span,.top .in nav a,.top .in .ai,.top .in .sbm{text-transform:uppercase;letter-spacing:.06em}.top .in nav a,.top .in .ai,.top .in .sbm{font-size:14px}.top .in b a span{font-size:17px}@media (max-width:400px){.top .in b a span{font-size:15px;letter-spacing:.04em}}.top .in .srch{position:relative;flex:none;order:initial;margin-left:6px;width:38px;height:38px;box-sizing:border-box;border:1px solid var(--line);border-radius:6px;background:#fbfbf9;transition:width .22s ease,border-color .15s ease,background-color .15s ease}.top .in .srch:hover{border-color:#5fa77d}.top .in .srch.open{width:300px;border-color:#5fa77d;background:#fff}.top .in .srch.open:focus-within{box-shadow:0 0 0 2px #cfe5d7}.top .in .qb{position:absolute;left:0;top:0;width:36px;height:36px;border:0;background:none;padding:0;margin:0;display:flex;align-items:center;justify-content:center;color:var(--fg);cursor:pointer;z-index:2;border-radius:5px}.top .in .srch:hover .qb,.top .in .srch.open .qb{color:#1f6b45}.top .in .qb:focus-visible{outline:2px solid #1d1d1f;outline-offset:2px}.top .in .srch input{position:absolute;left:0;top:0;width:100%;height:100%;border:0;background:transparent;padding:0 12px 0 38px;opacity:0;visibility:hidden;transition:opacity .15s ease}.top .in .srch.open input{opacity:1;visibility:visible}.top .in .srch input{cursor:pointer}.top .in .srch.pin input{cursor:text}.top .in .srch .qr{top:44px}@media (max-width:560px){.top .in{position:relative}.top .in b{flex:0 0 calc(100% - 66px);min-width:0;min-height:38px;display:flex;align-items:center}.top .in .srch{order:2;margin-left:auto}.top .in .sbm{order:5}.top .in nav{order:6;width:auto;flex:1 1 0;min-width:0}.top .in .srch.open{position:absolute;left:var(--side);right:var(--side);top:10px;width:auto;z-index:6}.top .in .srch .qr{left:-1px;right:-1px}}@media (max-width:360px){.top .in .logo{width:50px;height:18px}.top .in b a span{font-size:13px;letter-spacing:.03em}.top .in .brand{gap:9px}}
.ftl:hover,.pg:hover{color:inherit}.el:hover,.fl4:hover{color:var(--fg)}
.f4,.f4:hover{color:#fff}.f3,.f3:hover{color:#1d1d1f}
.el[data-tv]:hover,.el[href]:hover{transform:translateY(-3px);box-shadow:0 8px 18px rgba(0,0,0,.14);filter:brightness(1.05)}
.pg:hover{transform:translateY(-4px) rotate(-.4deg);box-shadow:0 2px 4px rgba(0,0,0,.1),0 16px 30px rgba(0,0,0,.14)}
.ftl:hover,.lv div:hover,.statc div:hover{border-color:#5fa77d;transform:translateY(-2px);box-shadow:0 6px 14px rgba(0,0,0,.08)}
.fl4:hover{transform:translateY(-3px);box-shadow:0 10px 22px rgba(0,0,0,.14);filter:brightness(1.05)}
.card:hover{border-color:#5fa77d;box-shadow:0 10px 28px rgba(0,0,0,.08)}
.rules div:hover{background:#eef6f0}
.btns a:hover,.dls a:hover{background:var(--fg);color:#fff !important}.btns a.d:hover,.cta a:hover,.go:hover,.dlb:hover,.lf button:hover{background:#1f6b45;color:#fff !important}
.top .doi:hover,.top .gh:hover{color:var(--fg);border-color:var(--fg)}
table.lg tbody tr:hover td,.cl tbody tr:hover td{background:#f3f8f4}
.pr:hover,.rule:hover{background:#f3f8f4}
.bg button:hover{filter:brightness(1.12);transform:scale(1.05)}
.tumble i{transition:transform .3s ease}.tumble:hover i{transform:none}
.brand{display:flex;align-items:center;gap:10px}.logo{display:block}.logo{overflow:visible}.logo rect{transform-box:fill-box;transform-origin:center;animation-duration:50s;animation-delay:8s;animation-iteration-count:infinite}@keyframes lg0{0%,0.000%{transform:translateY(0.00px) rotate(0.0deg);animation-timing-function:cubic-bezier(.5,0,.2,1)}1.360%,6.200%{transform:translateY(4.00px) rotate(0.0deg);animation-timing-function:cubic-bezier(.2,.9,.3,1)}6.680%{transform:translateY(-1.80px) rotate(9.0deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.120%{transform:translateY(0.63px) rotate(-3.1deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.480%{transform:translateY(-0.22px) rotate(1.1deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.800%,100%{transform:translateY(0.00px) rotate(0.0deg)}}@keyframes lg1{0%,0.220%{transform:translateY(0.00px) rotate(14.0deg);animation-timing-function:cubic-bezier(.5,0,.2,1)}1.580%,6.040%{transform:translateY(1.00px) rotate(0.0deg);animation-timing-function:cubic-bezier(.2,.9,.3,1)}6.520%{transform:translateY(-0.45px) rotate(23.8deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}6.960%{transform:translateY(0.16px) rotate(10.6deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.320%{transform:translateY(-0.05px) rotate(15.2deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.640%,100%{transform:translateY(0.00px) rotate(14.0deg)}}@keyframes lg2{0%,0.440%{transform:translateY(0.00px) rotate(-22.0deg);animation-timing-function:cubic-bezier(.5,0,.2,1)}1.800%,5.880%{transform:translateY(-4.00px) rotate(0.0deg);animation-timing-function:cubic-bezier(.2,.9,.3,1)}6.360%{transform:translateY(1.80px) rotate(-37.4deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}6.800%{transform:translateY(-0.63px) rotate(-16.6deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.160%{transform:translateY(0.22px) rotate(-23.8deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.480%,100%{transform:translateY(0.00px) rotate(-22.0deg)}}@keyframes lg3{0%,0.660%{transform:translateY(0.00px) rotate(14.0deg);animation-timing-function:cubic-bezier(.5,0,.2,1)}2.020%,5.720%{transform:translateY(1.00px) rotate(0.0deg);animation-timing-function:cubic-bezier(.2,.9,.3,1)}6.200%{transform:translateY(-0.45px) rotate(23.8deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}6.640%{transform:translateY(0.16px) rotate(10.6deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.000%{transform:translateY(-0.05px) rotate(15.2deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.320%,100%{transform:translateY(0.00px) rotate(14.0deg)}}@keyframes lg4{0%,0.880%{transform:translateY(0.00px) rotate(0.0deg);animation-timing-function:cubic-bezier(.5,0,.2,1)}2.240%,5.560%{transform:translateY(4.00px) rotate(0.0deg);animation-timing-function:cubic-bezier(.2,.9,.3,1)}6.040%{transform:translateY(-1.80px) rotate(9.0deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}6.480%{transform:translateY(0.63px) rotate(-3.1deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}6.840%{transform:translateY(-0.22px) rotate(1.1deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.160%,100%{transform:translateY(0.00px) rotate(0.0deg)}}@keyframes lg5{0%,1.100%{transform:translateY(0.00px) rotate(-22.0deg);animation-timing-function:cubic-bezier(.5,0,.2,1)}2.460%,5.400%{transform:translateY(-4.00px) rotate(0.0deg);animation-timing-function:cubic-bezier(.2,.9,.3,1)}5.880%{transform:translateY(1.80px) rotate(-37.4deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}6.320%{transform:translateY(-0.63px) rotate(-16.6deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}6.680%{transform:translateY(0.22px) rotate(-23.8deg);animation-timing-function:cubic-bezier(.35,0,.35,1)}7.000%,100%{transform:translateY(0.00px) rotate(-22.0deg)}}.brand:hover{color:var(--fg)}.citebox{margin-top:30px;display:grid;grid-template-columns:1fr 1fr;gap:32px;background:#e4efe7;border-radius:12px;padding:24px 28px}.citebox h2{font-size:1.3rem;margin:0 0 8px}.citebox p{margin:0;color:#333}.citebox .code{margin:0 0 8px}.doil{font-weight:600}
.srch{position:relative;flex:none;margin-left:6px}.top .ai{color:var(--mute);text-decoration:none;white-space:nowrap}.top .ai.on{color:var(--fg)}.top .ai:hover,.top .ai:focus-visible{color:#1f6b45}.top .ai.on{font-weight:600}.top .sbm{background:var(--fg);color:#fff;border-radius:6px;padding:7px 16px;font-weight:600;text-decoration:none;white-space:nowrap}.top .sbm:hover,.top .sbm.on{background:#1f6b45;color:#fff}.top b,.top nav a,.top .doi,.top .gh{white-space:nowrap}.top .in{gap:22px}.srch input{width:280px;border:1px solid var(--line);border-radius:6px;padding:6px 10px;font:.85rem system-ui;background:#fbfbf9}
.srch input:focus{outline:none;border-color:#5fa77d;background:#fff}.srch input{transition:width .2s ease,border-color .15s ease}
.qr{display:none;position:absolute;right:0;top:40px;width:480px;max-height:70vh;overflow:auto;background:#fff;border:1px solid var(--line);border-radius:10px;box-shadow:0 18px 48px rgba(0,0,0,.16);z-index:20;padding:6px 0}
.qr.on{display:block}.qr .g{font-size:.68rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);padding:10px 16px 4px}
.qr a{display:block;padding:7px 16px;text-decoration:none;color:var(--fg)}.qr a b{display:block;font-size:.92rem}.qr a span{font-size:.78rem;color:var(--mute)}
.qr a.act,.qr a:hover{background:#eef6f0;color:var(--fg)}.qr .none{padding:12px 16px;color:var(--mute);font-size:.88rem}
.chk{margin-top:36px;display:grid;grid-template-columns:1fr 1fr;gap:32px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:24px 28px}.chk h2{font-size:1.3rem;margin:0 0 8px}.chk p{margin:0 0 8px;color:#444}.chk .code{margin:0 0 10px}
.skip{position:absolute;left:8px;top:-60px;background:var(--fg);color:#fff;padding:8px 14px;border-radius:6px;z-index:50;text-decoration:none}.skip:focus{top:8px;color:#fff}
#main:focus{outline:none}
:focus-visible{outline:3px solid #1f6b45;outline-offset:2px;border-radius:4px}
.f4:focus-visible,.f3:focus-visible,.sbm:focus-visible,.cta a:focus-visible,.go:focus-visible,.dlb:focus-visible{outline-color:#1d1d1f}
.panel{visibility:hidden}.panel.open{visibility:visible}.panel .big:focus{outline:none}
.chips{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:0 0 16px}.chips .l{color:var(--mute);margin-right:6px;font-size:.9rem}
.chips button{font:inherit;font-size:.9rem;padding:7px 15px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--fg);cursor:pointer}.chips button[aria-pressed=true]{background:var(--fg);color:#fff;border-color:var(--fg)}
.pf{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:0 0 10px}.pf input{font:inherit;font-size:.95rem;padding:8px 12px;border:1px solid #8a8a84;border-radius:8px;width:18rem;max-width:100%}
.pn{font-size:.88rem;color:var(--mute);margin:0 0 20px}
.az{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 8px}.az button,.az span{min-width:30px;height:30px;padding:0 6px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;font:inherit;font-size:.88rem}
.az button{border:1px solid var(--line);background:#fff;color:var(--fg);cursor:pointer}.az button:hover,.az button:focus-visible{border-color:#1f6b45;color:#1f6b45}.az button[aria-pressed=true]{background:#1f6b45;border-color:#1f6b45;color:#fff}.az span{color:#767670}
.pp{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.pp .pc[hidden]{display:none}
.pc{display:flex;gap:14px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px;text-decoration:none;color:var(--fg);scroll-margin-top:16px}
.pc:hover,.pc:focus-visible{border-color:#1f6b45;transform:translateY(-2px);box-shadow:0 6px 18px rgba(0,0,0,.06)}
.top nav a,.top .ai,.el,.pg,.ftl,.lv div,.statc div,.fl4,.pc{position:relative}.top nav a:after,.top .ai:after,.el:after,.pg:after,.ftl:after,.lv div:after,.statc div:after,.fl4:after,.pc:after{content:"";position:absolute;left:0;right:0;top:100%;height:5px}
.pc i,.ph i{flex:none;border-radius:50%;background:#b9dcc6;display:flex;align-items:center;justify-content:center;font-style:normal;font-weight:700}
.pc i{width:46px;height:46px;font-size:.95rem}.pc b{display:block;font-size:1.02rem}.pc span span{display:block;color:var(--mute);font-size:.86rem;margin-top:3px;line-height:1.35}
.ph{display:flex;gap:22px;align-items:center}.ph i{width:76px;height:76px;font-size:1.5rem}
.two3{display:grid;grid-template-columns:1fr 1fr;gap:20px 48px}.two3 h2{font-size:1.1rem;margin:0 0 10px}.two3 ul{list-style:none;margin:0 0 26px;padding:0}
.two3 li{display:flex;gap:12px;align-items:baseline;border-bottom:1px solid var(--line);padding:8px 0}.two3 ul.cnt{display:grid;grid-template-columns:1fr 1fr;column-gap:28px}.cnt li{justify-content:space-between}.cnt .num{color:var(--mute);font-size:.88rem}
.ent .d{color:var(--mute);font-size:.82rem;font-variant-numeric:tabular-nums;flex:none}.ent .tag{margin-left:auto}
.pap li{flex-direction:column;gap:2px}.pap span{color:var(--mute);font-size:.85rem}
.ab{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 40px}.ab section{background:#fff;border:1px solid var(--line);border-radius:12px;padding:22px 24px}.ab h2{font-size:1.15rem;margin:0 0 8px}.ab p{margin:0;line-height:1.55}
@media (max-width:1100px){.pp{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:760px){.two3,.ab{grid-template-columns:1fr}}
@media (max-width:560px){.pp{grid-template-columns:1fr}.ph{gap:14px}.ph i{width:56px;height:56px;font-size:1.1rem}}
.lfind{position:relative;flex:none;width:340px;align-self:end;display:flex;flex-direction:column;margin-bottom:2px}.lfind svg{position:absolute;left:13px;bottom:14px;color:var(--mute)}
.lfind input{width:100%;border:1px solid var(--line);border-radius:8px;padding:11px 14px 11px 38px;font:1rem system-ui,-apple-system,"Segoe UI",sans-serif;background:#fff;color:var(--fg)}
.lfind input:focus{outline:2px solid #1f6b45;outline-offset:1px;border-color:#1f6b45}.lfind span{order:-1;display:block;font-size:.8rem;margin:0 0 6px;text-align:right}
#lib>div[hidden]{display:none}.lnone{margin:10px 0 0;color:var(--mute)}
@media (max-width:900px){.lfind{width:100%}}
.mopts{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px;margin:6px 0 10px}.mopt{display:flex;flex-direction:column;gap:8px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px 20px 18px;text-decoration:none;color:var(--fg);min-height:190px;position:relative}.mopt:after{content:"";position:absolute;left:0;right:0;top:100%;height:5px}
.mopt:hover,.mopt:focus-visible{border-color:#1f6b45;box-shadow:0 6px 18px rgba(0,0,0,.08);transform:translateY(-2px)}.mopt b{font-size:1.08rem;line-height:1.3}.mopt p{margin:0;color:var(--mute);font-size:.88rem;line-height:1.45}.mopt .ft{margin-top:auto;display:flex;justify-content:space-between;align-items:baseline;border-top:1px solid var(--line);padding-top:12px;font-size:.84rem}.mopt .go{color:#1f6b45;font-weight:600;background:none;padding:0}.mopt .ct{color:var(--fg);font-weight:600}
@media (max-width:1100px){.mopts{grid-template-columns:repeat(3,minmax(0,1fr))}}@media (max-width:700px){.mopts{grid-template-columns:repeat(2,minmax(0,1fr))}.mopt{min-height:0}}@media (max-width:440px){.mopts{grid-template-columns:1fr}}
.gmw{overflow-x:auto}table.gm{width:100%;border-collapse:collapse;font-size:.92rem}table.gm th{text-align:left;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);font-weight:600;border-bottom:1px solid var(--fg);padding:10px}table.gm th.n,table.gm td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
table.gm td{border-bottom:1px solid var(--line);padding:14px 10px;vertical-align:top}table.gm td a{font-weight:600;font-size:1rem;display:inline-block;padding:2px 0}table.gm td span{display:block;color:var(--mute);font-size:.84rem;margin-top:3px;line-height:1.4}table.gm tr:hover td{background:#fff}@media (max-width:560px){table.gm thead{display:none}table.gm tr{display:flex;flex-wrap:wrap;gap:4px 16px;border-bottom:1px solid var(--line);padding:12px 0}table.gm td{display:block;border:0;padding:0}table.gm td:first-child{width:100%}table.gm td.n{text-align:left;font-size:.84rem}table.gm td.n:before{content:attr(data-l) " ";color:var(--mute)}}
table.mt{width:100%;border-collapse:collapse;margin:0 0 26px}table.mt th{text-align:left;font-size:.74rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);font-weight:600;border-bottom:1px solid var(--fg);padding:6px 8px}
table.mt td{border-bottom:1px solid var(--line);padding:7px 8px}table.mt .n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}table.mt td a{display:inline-block;padding:3px 0}
@media (min-width:561px){.top .in .srch{z-index:6;transition:width .22s ease,margin-left .22s ease,border-color .15s ease,background-color .15s ease}.top .in .srch.open{margin-left:-256px}.top .in .srch.open:before{content:"";position:absolute;right:100%;top:-2px;bottom:-2px;width:56px;background:linear-gradient(to right,rgba(255,255,255,0),#fff 70%);pointer-events:none}}
@media (min-width:561px) and (max-width:1310px){.top .in .srch.open{margin-left:auto}.top .in .srch.open:before{display:none}}
.ctw{overflow-x:auto;margin:18px 0}table.ctg{border-collapse:separate;border-spacing:6px}table.ctg th{font-size:.8rem;color:var(--mute);font-weight:600;padding:2px 6px;text-align:center;white-space:nowrap}
table.ctg td{padding:0;min-width:92px}a.ct{display:flex;flex-direction:column;align-items:flex-start;gap:2px;background:#b9dcc6;border-radius:6px;padding:8px 10px;text-decoration:none;color:var(--fg);position:relative}
a.ct:hover,a.ct:focus-visible{background:#8fc5a4}a.ct b{font-size:1.25rem}a.ct span{font-size:.75rem}
.sztop{display:grid;grid-template-columns:1fr 560px;gap:24px 48px;align-items:end;margin:0 0 8px}.szf{margin:0}.szh h1{font-size:2.4rem;margin:4px 0 8px}.szh p{max-width:46rem}.szg{display:grid;grid-template-columns:3fr 2fr;gap:20px 48px;margin-top:22px}
dl.szd{display:grid;grid-template-columns:11em 1fr;gap:0;margin:0}dl.szd dt{color:var(--mute);font-size:.8rem;letter-spacing:.06em;text-transform:uppercase;padding:10px 0;border-bottom:1px solid var(--line)}dl.szd dd{margin:0;padding:10px 0;border-bottom:1px solid var(--line);line-height:1.5}
.szg h2{font-size:1rem;margin:0 0 10px}.nb{display:grid;grid-template-columns:1fr 1fr;gap:10px}.nb a{display:flex;flex-direction:column;gap:2px;background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px;text-decoration:none;color:var(--fg)}
.nb a:hover,.nb a:focus-visible{border-color:#1f6b45}.nb span{font-size:.75rem;color:var(--mute);letter-spacing:.06em;text-transform:uppercase}.nb b{font-size:.98rem}.nb i{font-style:normal;color:#1f6b45;font-weight:700}
@media (max-width:1100px){.sztop{grid-template-columns:1fr}}
@media (max-width:760px){.szg{grid-template-columns:1fr}dl.szd{grid-template-columns:1fr}dl.szd dt{border:0;padding-bottom:0}}
@media (prefers-reduced-motion:reduce){*,*:before,*:after{transition:none !important;animation:none !important;scroll-behavior:auto !important}.el:hover,.pg:hover,.pc:hover,.mi:hover,.hub a:hover,.fl4:hover,.ftl:hover,.lv div:hover,.statc div:hover,.bg button:hover{transform:none !important}.tumble i{transform:none !important}}
.top .in{height:64px;gap:26px}.top b,.top b a,.top nav a,.top .ai,.top .sbm,.srch input{font-size:16px;line-height:1}
.top b a{font-size:18px;font-weight:700}.top nav{gap:22px}.brand{gap:12px}.logo{width:66px;height:24px}
.top .sbm{height:38px;box-sizing:border-box;display:inline-flex;align-items:center;padding:0 18px;border:1px solid var(--fg);border-radius:6px}
.srch input{height:38px;box-sizing:border-box;padding:0 12px;border:1px solid var(--line);border-radius:6px;font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
.hstats{max-width:88rem;margin:0 auto;padding:26px var(--side) 4px;display:grid;grid-template-columns:36px repeat(12,minmax(0,1fr));gap:6px}
.hstats div{grid-column:span 2;border-left:1px solid var(--line);padding:2px 9px 0}
.hstats b{display:block;font-size:1.6rem;line-height:1.15}.hstats span{display:block;font-size:.75rem;color:var(--mute);text-transform:uppercase;letter-spacing:.05em;margin-top:6px;white-space:nowrap}
#lookup .in{grid-template-columns:36px repeat(12,minmax(0,1fr));gap:0 6px}
#lookup .in>div{grid-column:2/span 8;padding-left:9px}#lookup .in>form{grid-column:10/span 4}
.hstats{grid-template-columns:repeat(12,minmax(0,1fr))}.hstats>span:first-child{display:none}
#lookup .in{grid-template-columns:repeat(12,minmax(0,1fr))}#lookup .in>div{grid-column:1/span 8;padding-left:0}#lookup .in>form{grid-column:9/span 4}
@media (min-width:901px){.wrapw .blk{margin-left:-42px}.wrapw .bl{margin-left:0}}
@media (max-width:900px){:root{--side:16px}}
.ans.hit{animation:hit 1.1s ease}:target{scroll-margin-top:90px;animation:tgt 4s ease-out}@keyframes tgt{0%,45%{background:#fff1a8;box-shadow:0 0 0 8px #fff1a8}100%{background:transparent;box-shadow:0 0 0 0 transparent}}.fbar{display:flex;gap:12px;align-items:center;flex-wrap:wrap;background:#fff8d6;border:1px solid #e8d27a;border-radius:10px;padding:10px 14px;margin:0 0 14px;font-size:.95rem}.fine{font-size:.8rem;color:var(--mute);margin:18px 0 0;max-width:52rem}.fbar[hidden]{display:none}.fbar button{font:inherit;font-size:.9rem;padding:5px 12px;border-radius:999px;border:1px solid var(--line);background:#fff;cursor:pointer}.fbar.hit{animation:hit 1.1s ease}.chips a.q{font-size:.85rem;color:var(--mute);text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:1px 7px;margin-left:-4px}@keyframes hit{0%{background:#9fcdb1;box-shadow:0 0 0 3px #5fa77d}100%{background:var(--soft);box-shadow:0 0 0 0 transparent}}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.nf{max-width:60rem;margin:0 auto;padding:60px var(--side);text-align:center}.nf h1{font-size:3rem;margin:0 0 10px}
.tumble{display:flex;justify-content:center;gap:4px;margin:0 0 30px}.tumble i{display:block;width:34px;height:34px;border-radius:5px;background:#b9dcc6}
.tumble i:nth-child(2n){background:#5fa77d;transform:translateY(14px) rotate(14deg)}.tumble i:nth-child(3n){background:#1f6b45;transform:translateY(34px) rotate(-22deg)}

.strip,.citebox,.chk,.doc section,.card,.pg h2,.pg .au,.paper .hd h1{overflow-wrap:anywhere}.po{display:none}
.lib>div,.grid2>div,.two2>div,.arr>section,.arr>aside,.doc>section,.hero .in>div{min-width:0}
@media (max-width:1280px){.el{min-height:96px;padding:6px 7px}.el .n{font-size:clamp(1.05rem,1.6vw,1.7rem)}.el .n small{font-size:.62rem;margin-left:2px}.el .tp{font-size:.6rem}.el .st{font-size:.62rem}.el .dt{font-size:.58rem}.el .ft{flex-direction:column;align-items:flex-start;gap:1px}}
@media (max-width:1520px){.top nav{gap:17px}.top .in{gap:22px}}
@media (max-width:1310px){.top .in{flex-wrap:wrap;height:auto;padding-top:10px;padding-bottom:10px;row-gap:10px}.top nav{order:6;width:100%;overflow-x:auto;gap:18px;padding-top:4px;margin-top:-4px;padding-bottom:2px}.top .sp{display:none}.top .in .srch{margin-left:auto}}
@media (max-width:900px){
body{overflow-x:hidden}
.hero .in,.arr,.two,.doc,.two2,.grid2,.chk,.citebox{grid-template-columns:1fr !important}
.hero .in{gap:24px;padding-top:28px;padding-bottom:24px}.hero h1{font-size:1.9rem}
#lookup .in>div,#lookup .in>form{grid-column:1/-1}
.lf{grid-template-columns:repeat(3,minmax(0,1fr))}.lf button{grid-column:1/-1}
.hstats{grid-template-columns:repeat(2,minmax(0,1fr));row-gap:16px}.hstats div{grid-column:span 1}
.stats{flex-wrap:wrap;row-gap:14px}.stats div{flex:1 1 45%}
.bsc{overflow-x:auto;margin:0 calc(-1*var(--side));padding:0 var(--side)}
.wrapw .blk{min-width:1100px;margin-left:0}.blk .r,.blk>span:first-child{position:sticky;left:0;background:var(--bg);z-index:2;align-self:stretch;display:flex;align-items:center;justify-content:center;box-shadow:calc(-1*var(--side)) 0 0 var(--bg),6px 0 0 var(--bg),7px 0 0 var(--line)}
.pageh .in{flex-wrap:wrap}.pageh h1{font-size:1.9rem}
.lib{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 14px}
.flow{grid-template-columns:repeat(2,minmax(0,1fr))}.ft{grid-template-columns:1fr}
.rules{grid-template-columns:1fr}.lv{grid-template-columns:repeat(2,minmax(0,1fr))}.gl{grid-template-columns:1fr}
.rule{grid-template-columns:1fr;gap:6px}.rule .refs{text-align:left}
.pr{grid-template-columns:1fr;gap:2px}.pr .c{text-align:left}
table.lg,.cl,.doc table{display:block;overflow-x:auto;white-space:normal}
.doc nav.side{position:static;display:flex;flex-wrap:wrap;gap:4px 14px}
.code{white-space:pre-wrap;word-break:break-all}
.srch{flex:1 1 100%;order:4;margin-left:0}.srch input{width:100%}.qr{width:auto;left:0;right:0}
.panel{right:12px;left:12px;width:auto;top:auto;bottom:12px}
.foot .in{flex-direction:column;gap:8px}
.board{grid-template-columns:1fr}
.paper .hd h1{font-size:1.8rem}
}
@media (max-width:560px){.lib{grid-template-columns:1fr}.flow{grid-template-columns:1fr}.lv{grid-template-columns:1fr}.top .ai{display:none}.po{display:inline}.top b{flex:1 1 100%}.srch{order:4;flex:1 1 0;min-width:0}.top .sbm{order:5}.strip{flex-direction:column;align-items:flex-start;gap:10px}.citebox,.chk,.card{padding:20px}}
@media (min-width:1311px){.top .in nav{gap:0;align-self:stretch;align-items:stretch}.top .in nav a{display:flex;align-items:center;padding:0 11px}.top .in nav a:first-child{padding-left:0}}
.mb,.qbt,.top .in nav a.ns{display:none}
@media (max-width:1310px){:root{--bh:40px;--bw:var(--bh);--sw:86px;--nf:26px;--lh:calc(var(--nf)*.955);--ic:calc(var(--nf)*.9);--ly:calc(var(--nf)*-.06)}
.top .in{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;column-gap:16px;row-gap:12px;height:auto;padding-top:12px;padding-bottom:12px;position:relative}
.top .sp,.top .ai{display:none}
.top .in>b{grid-column:2;grid-row:1;justify-self:center;min-width:0;order:0;flex:none;height:var(--bh);display:flex;align-items:center}.top .in>b .brand{height:var(--bh);align-items:center;line-height:1}.top .in>b .brand span{line-height:1;white-space:nowrap}
.top .in .mb{grid-column:1;grid-row:1;justify-self:start;margin-left:calc((var(--ic)*16/14 - var(--bw))/2) !important}
.top .in .srch{display:contents}
.top .in .qb{grid-column:3;grid-row:1;justify-self:end;margin:0 calc(var(--sw) + 8px) 0 0;position:static;z-index:auto}
.top .in .sbm{grid-column:3;grid-row:1;justify-self:end;margin:0;order:0}
.top .in .mb,.top .in .qb{width:var(--bw);padding:0 !important}.top .in .sbm{width:var(--sw);height:32px;padding:0;font-size:14px;letter-spacing:.06em;border-radius:6px}.top .in .mbt,.top .in .qbt{display:none !important}.top .in .mb svg{height:var(--ic);width:calc(var(--ic)*18/14);position:relative;top:var(--ly)}.top .in .qb svg{height:calc(var(--ic)*1.06);width:calc(var(--ic)*1.06);position:relative;top:var(--ly)}.top .in .mb,.top .in .qb{border-color:transparent !important;background:transparent !important}.top .in .mb:hover,.top .in .qb:hover,.top .in .mb[aria-expanded=true],.top .in .qb[aria-expanded=true]{color:#1f6b45;background:#eef6f0 !important}.top .in .mb:focus-visible,.top .in .qb:focus-visible{outline:2px solid #1d1d1f;outline-offset:2px}
.top .in>b .brand,.top .in>b .brand span{font-size:var(--nf);letter-spacing:.06em}.top .in>b .brand{gap:calc(var(--nf)*.6)}.top .in>b .logo{height:var(--lh);width:calc(var(--lh)*61/22);position:relative;top:var(--ly)}
.top .in .mb,.top .in .qb,.top .in .sbm{height:var(--bh);box-sizing:border-box;padding:0 10px;display:inline-flex;align-items:center;justify-content:center;gap:8px;font:inherit;font-size:14px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;line-height:1;border-radius:8px;cursor:pointer}
.top .in .mb,.top .in .qb{background:#fff;color:var(--fg);border:1px solid #c9c9c4}
.top .in .mb:hover,.top .in .qb:hover,.top .in .mb:focus-visible,.top .in .qb:focus-visible,.top .in .mb[aria-expanded=true],.top .in .qb[aria-expanded=true]{border-color:#1f6b45;color:#1f6b45;background:#f3f8f5}
.top .in .sbm{border:1px solid var(--fg)}.qbt{display:inline}
.top .in .srch input,.top .in .srch.open input{display:none;grid-column:1/-1;grid-row:2;position:static;width:100%;height:44px;margin:0;padding:0 14px;font-size:16px;border:1px solid #1f6b45;border-radius:8px;background:#fff;opacity:1;visibility:visible;transform:none;cursor:text}
.top .in .srch.pin input{display:block}
.top .in .srch .qr{left:var(--side);right:var(--side);width:auto;top:100%;margin-top:4px;max-height:65vh}
.top .in nav{display:none;position:absolute;left:var(--side);right:auto;top:100%;margin:6px 0 0;width:auto;min-width:320px;max-width:calc(100% - 2*var(--side));z-index:20;background:#fff;border:1px solid var(--line);border-radius:12px;box-shadow:0 12px 32px rgba(0,0,0,.14);padding:8px;grid-template-columns:1fr 1fr;gap:4px;overflow:visible;order:0}
.top .in nav.open{display:grid}
.top nav a,.top nav a:not(.po){display:block;padding:12px;border:0;border-radius:8px;font-size:14px;color:var(--fg);transform:none !important}
.top nav a.on{background:#eef6f0;color:#1f6b45}.top nav a:hover,.top nav a:focus-visible{background:#f4f4f1}.top .in nav a.ns{display:none}}
@media (max-width:1100px){:root{--bh:40px;--nf:24px}}
@media (max-width:800px){:root{--bh:40px;--nf:21px}.top .in .mb,.top .in .qb{padding:0}.mbt,.qbt{display:none}
.top .in .sbm{display:none}.top .in .qb{margin-right:calc((var(--ic)*.96 - var(--bw))/2)}.top .in{column-gap:12px}
.top .in nav{right:var(--side);min-width:0;max-width:none}
.top .in nav a.ns{display:block;grid-column:1/-1;margin-top:4px;background:var(--fg);color:#fff;text-align:center;font-weight:600}.top .in nav a.ns:hover,.top .in nav a.ns:focus-visible{background:#1f6b45;color:#fff}}
@media (max-width:520px){:root{--bh:38px;--nf:18px}}
@media (max-width:440px){:root{--bh:38px;--nf:16px}.top .in>b .brand,.top .in>b .brand span{letter-spacing:.04em}}
@media (max-width:400px){:root{--nf:15px}}
@media (max-width:374px){:root{--bh:36px;--nf:14px}.top .in>b .brand,.top .in>b .brand span{letter-spacing:.02em}}
@media (max-width:340px){:root{--bh:34px;--nf:12px}.top .in{column-gap:8px}}

.vfi{max-width:88rem;margin:0 auto;padding:6px var(--side) 48px}
.vintro p{max-width:72rem}
.routes{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));grid-auto-rows:1fr;gap:12px;margin:18px 0 0}
.routes[hidden]{display:none}
.routes a{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:12px;padding:16px 18px;background:#fff;color:inherit;text-decoration:none;min-height:150px}
.routes a:hover{border-color:var(--ver);box-shadow:0 2px 10px rgba(0,0,0,.06)}
.routes .n{font-weight:700;color:var(--ver);font-size:1.5rem;line-height:1.1}
.routes .u{color:var(--mute);font-size:.8rem;margin-bottom:8px}
.routes b{display:block;font-size:1.02rem;line-height:1.3}
.routes i{font-style:normal;color:var(--mute);font-size:.86rem;margin-top:4px}
.routes .seex{margin-top:auto;padding-top:12px;color:var(--ver);font-weight:600;font-size:.88rem}
@media (max-width:980px){.routes{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:440px){.routes{grid-template-columns:1fr;grid-auto-rows:auto}.routes a{min-height:0}}
.callout{display:flex;align-items:center;gap:20px;flex-wrap:wrap;border:1px solid var(--line);border-left:4px solid var(--ver);border-radius:12px;background:#fff;padding:18px 22px;margin:18px 0 6px}
.callout div{flex:1 1 300px}.callout b{display:block;font-size:1.15rem;margin-bottom:4px}.callout span{color:var(--mute);font-size:.95rem}
.callout a.btn{display:inline-block;background:var(--fg);color:#fff;text-decoration:none;font-weight:600;padding:10px 18px;border-radius:8px;white-space:nowrap}
.callout a.btn:hover{background:var(--ver)}
.vpanel{margin-top:20px}
.vpanel[hidden]{display:none}
.vpanel:target{animation:none}
.vbar{display:flex;align-items:center;gap:16px;flex-wrap:wrap;padding-bottom:14px;border-bottom:1px solid var(--line)}
.vback{display:inline-flex;align-items:center;gap:6px;background:var(--fg);color:#fff !important;text-decoration:none;font-weight:600;font-size:.92rem;padding:10px 16px;border-radius:8px}
.vback:hover{background:#000}
.vbar h2{font-family:@SERIF@;font-weight:400;font-size:2rem;margin:0;line-height:1.1}
.vbar .cnt{color:var(--mute);font-size:.95rem}
.vgrid{display:grid;grid-template-columns:1fr;gap:26px;margin-top:22px}
.vgrid>div:first-child{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:48px;align-content:start}
.vgrid>div:first-child>*{grid-column:1}
.vgrid>div:first-child>.thm{grid-column:2;grid-row:1/span 4;align-self:start;margin:0}
@media (max-width:1000px){.vgrid>div:first-child{grid-template-columns:1fr}.vgrid>div:first-child>.thm{grid-column:1;grid-row:auto;margin:0 0 18px}}
.vgrid p{line-height:1.6;margin:0 0 12px}
.vgrid h3,.vfoot h3{font-size:1.02rem;margin:0 0 8px}
.thm{border-left:3px solid var(--ver);background:var(--soft);padding:12px 16px;border-radius:0 8px 8px 0;line-height:1.6;margin:0 0 18px}
.try{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px}
.try p{color:var(--mute);font-size:.93rem}
.trow{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:48px;align-items:start}
@media (max-width:600px){.trow{grid-template-columns:1fr}}
.vecs{display:flex;gap:8px;flex-wrap:wrap;margin:4px 0 14px}
.vecs .vc{text-align:center}
.vecs .vc span{display:block;font-size:.72rem;color:var(--mute);margin-bottom:3px}
.vecs button{font:700 1.15rem ui-monospace,Menlo,monospace;min-width:84px;height:56px;border-radius:8px;border:2px solid var(--line);background:#fff;cursor:pointer}
.vecs button:hover{border-color:#5fa77d}
.vecs button:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.pairs2{list-style:none;margin:0;padding:0;font-size:.9rem;line-height:1.9}
.pairs2 .ok{color:var(--ver);font-weight:700}.pairs2 .no{color:#b3261e;font-weight:700}
.verdict{margin-top:10px;font-weight:700}
.verdict.ok{color:var(--ver)}.verdict.no{color:#b3261e}
.arrg{display:inline-grid;justify-self:start;grid-template-columns:auto repeat(4,56px);gap:3px;font:600 1.05rem ui-monospace,Menlo,monospace}
.arrg div{min-width:48px;height:36px;display:flex;align-items:center;justify-content:center;border-radius:4px}
.arrg .hd{color:var(--mute);font-size:.7rem}
.arrg .b{color:var(--mute);font-size:.7rem;font-weight:500;justify-content:flex-start;padding-right:4px}
.arrg .s0{background:#f2f2ee}.arrg .s1{background:#d7ebde}.arrg .s2{background:#9fcdb0}
.vfoot{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px 40px;margin-top:28px}
.vfoot>div:nth-child(3){grid-column:1/-1}
.runh{display:flex;justify-content:space-between;align-items:center}
.runh h3{margin:0}
.copy{font:600 .82rem system-ui;padding:6px 12px;border-radius:7px;border:1px solid var(--line);background:#fff;cursor:pointer}
.copy:hover{border-color:#5fa77d}
pre.out{white-space:pre-wrap;word-break:break-all}
.out{background:#1d1d1f;color:#e8e8e3;border-radius:10px;padding:14px 18px;font:.8rem/1.6 ui-monospace,Menlo,monospace;white-space:pre-wrap;margin:0 0 10px}
.out .c{color:#9fcdb0}.out .x{color:#ff8a80}
.vfoot p{line-height:1.6;margin:0 0 8px}
.facts{display:flex;gap:28px;flex-wrap:wrap;margin:6px 0 8px}
.facts b{display:block;font-size:1.5rem;line-height:1.1}.facts span{font-size:.82rem;color:var(--mute)}
@media (max-width:1000px){.vgrid,.vfoot{grid-template-columns:1fr;gap:24px}}
@media (max-width:560px){.trow{grid-template-columns:1fr}}

.cw{position:relative}
.cw .code{padding-right:76px}
.cpb{position:absolute;top:8px;right:8px;font:600 .8rem system-ui;padding:6px 12px;border-radius:7px;box-shadow:0 1px 2px rgba(0,0,0,.08);border:1px solid #555;background:#2b2b2d;color:#e8e8e3;cursor:pointer}
.cpb:hover{background:#3a3a3d}
.steps{list-style:none;counter-reset:st;margin:0;padding:0}
.steps>li{counter-increment:st;margin:0 0 18px;padding-left:38px;position:relative}
.steps>li:before{content:counter(st);position:absolute;left:0;top:0;width:26px;height:26px;border-radius:50%;background:var(--fg);color:#fff;font:700 .8rem system-ui;display:flex;align-items:center;justify-content:center}
.steps>li>p{margin:2px 0 8px}
.steps .exp{font-size:.86rem;color:var(--mute)}
.steps .exp code{color:var(--fg);word-break:break-all}
.chk.one{grid-template-columns:1fr}
.chk .intro{max-width:60rem}

.cyc{gap:1px;background:var(--line);border:1px solid var(--line);margin-top:6px}
.cyc div{height:var(--c,22px);background:#fff}
.cyc .x1{background:#1f6b45}.cyc .x0{background:#fff}
.cyc .hd{background:var(--bg);font:600 calc(var(--c,22px)*.45) ui-monospace,Menlo,monospace;color:var(--mute);display:flex;align-items:center;justify-content:center;cursor:pointer}
.cyc .hd.sel{background:var(--acc);color:#fff}.cyc .hd.rep{background:#c98a00;color:#fff}
.cyc .x1.sel{background:#1f4e8c}.cyc .x0.sel{background:#cfe0f5}
.cyc .x1.rep{background:#9a6a00}.cyc .x0.rep{background:#f7e3b5}
.pchips{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 10px}
.pchips button{font:600 .9rem system-ui;padding:7px 12px;border-radius:8px;border:1px solid var(--line);background:#fff;cursor:pointer}
.pchips button[aria-pressed=true]{background:var(--fg);color:#fff;border-color:var(--fg)}
.cstat{display:flex;gap:26px;flex-wrap:wrap;margin:10px 0}
.cstat b{display:block;font-size:1.35rem;line-height:1.1}.cstat span{font-size:.8rem;color:var(--mute)}
.cpick{font-size:.9rem;line-height:1.7;margin-top:8px}

.pgrid{gap:2px;font:600 .85rem ui-monospace,Menlo,monospace}
.pgrid div{min-width:0;height:var(--c,40px);font-size:calc(var(--c,40px)*.42);display:flex;align-items:center;justify-content:center;border-radius:4px;background:#f2f2ee}
.pgrid .s1{background:#9fcdb0}.pgrid .hd{background:none;color:var(--mute);font-size:.8rem}
.pgrid .row{cursor:pointer}.pgrid .pick{outline:2px solid var(--acc);outline-offset:-2px}
.pgrid .gone{opacity:.25;text-decoration:line-through}
.prow{display:flex;gap:40px;align-items:flex-start}
.prow>div{flex:1 1 0;min-width:0}
.zg,.pgrid,.cyc,.fgr{display:grid !important;width:max-content;max-width:100%}
.fgr{gap:2px;font:600 .85rem ui-monospace,Menlo,monospace}
.fgr div{min-width:0;height:var(--c,40px);font-size:calc(var(--c,40px)*.42);display:flex;align-items:center;justify-content:center;border-radius:4px;background:#f2f2ee}
.fgr .s1{background:#cfe0f5}.fgr .s2{background:#9fcdb0}
.fgr .hd{background:none;color:var(--mute);font-size:.8rem}
.fgr .lab{background:none;color:var(--mute);font-size:.78rem;justify-content:flex-start;padding-right:8px;white-space:nowrap}
.fgr .row{cursor:pointer}
.fgr .zr{box-shadow:inset 0 0 0 2px #c98a00}.fgr .lab.zr,.fgr .lab.rr{box-shadow:none;font-weight:700;color:var(--fg)}
.fgr .rr{box-shadow:inset 0 0 0 2px var(--acc)}
.fgr .gone{opacity:.25;text-decoration:line-through}
.fgr .chg{box-shadow:inset 0 -3px 0 #b3261e}
.sgr{display:grid !important;width:max-content;max-width:100%;gap:2px;font:600 .8rem ui-monospace,Menlo,monospace}
.sgr div{min-width:0;height:var(--c,30px);font-size:calc(var(--c,30px)*.46);display:flex;align-items:center;justify-content:center;border-radius:3px;background:#f2f2ee}
.sgr .hd{background:none;color:var(--mute);font-size:.75rem;cursor:pointer}.sgr .hd.sel{background:var(--acc);color:#fff}
.sgr .sel{outline:2px solid var(--acc);outline-offset:-2px}
.sgr .lab{background:none;color:var(--mute);font-size:.75rem;justify-content:flex-start;padding-right:6px}
.srow{display:flex;gap:28px;align-items:center;flex-wrap:wrap;margin-bottom:16px}.srow h4{font-size:.85rem;margin:0 0 6px;color:var(--mute);font-weight:600}.sgw{flex:0 1 640px;min-width:0}.srow .sst{flex:1 1 220px;min-width:200px}
.sst{font-size:.92rem;line-height:1.5}.sst .ok{color:var(--ver);font-weight:700}.sst .no{color:#b3261e;font-weight:700}.sst .off{color:var(--mute)}
.xpane[hidden]{display:none}
.xg{display:grid !important;width:max-content;max-width:100%;gap:2px;font:600 .82rem ui-monospace,Menlo,monospace}
.xg div{min-width:0;height:var(--c,34px);font-size:calc(var(--c,34px)*.44);display:flex;align-items:center;justify-content:center;border-radius:4px;background:#f2f2ee}
.xg .s1{background:#cfe0f5}.xg .s2{background:#9fcdb0}.xg .s3{background:#e6d3a3}
.xg .hd{background:none;color:var(--mute);font-size:.78rem}.xg .hd.pk{cursor:pointer}.xg .hd.sel{background:var(--acc);color:#fff}
.xg .lab{background:none;color:var(--mute);font-size:.76rem;justify-content:flex-start;padding-right:8px;white-space:nowrap}
.xg .sel{outline:2px solid var(--acc);outline-offset:-2px}.xg .off{opacity:.25}
.xg .one{background:#d7ebde;color:var(--ver)}.xg .zero{background:#f6d5d2;color:#b3261e}
.wlist{list-style:none;padding:0;margin:6px 0;font-size:.9rem;line-height:1.8}.wlist .ok{color:var(--ver);font-weight:700}.wlist .no{color:#b3261e;font-weight:700}
.fkey{font-size:.82rem;color:var(--mute);margin:2px 0 10px}.fkey i{display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:-1px;margin:0 4px 0 10px}
@media (max-width:820px){.prow{flex-direction:column;gap:18px}.prow>div{width:100%;flex:none !important}}
.prow h4{font-size:.85rem;margin:0 0 6px;color:var(--mute);font-weight:600}
.pnote{font-size:.9rem;margin-top:10px}

.zchips{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 10px}
.zchips button{font:600 .88rem system-ui;padding:7px 12px;border-radius:8px;border:1px solid var(--line);background:#fff;cursor:pointer}
.zchips button[aria-pressed=true]{background:var(--fg);color:#fff;border-color:var(--fg)}
.zg{gap:2px;font:600 .82rem ui-monospace,Menlo,monospace}
.zg div{min-width:0;height:var(--c,40px);font-size:calc(var(--c,40px)*.42);display:flex;align-items:center;justify-content:center;border-radius:4px;background:#f2f2ee}
.zg .hd{background:none;color:var(--mute);font-size:.8rem;cursor:pointer}
.zg .hd.sel{background:var(--acc);color:#fff}
.zg .s1{background:#9fcdb0}.zg .b1{box-shadow:inset 0 -3px 0 #c98a00}
.zg .h0{background:#eef3fb}.zg .h1{background:#cfe0f5}.zg .h2{background:#9dbce6}
.zg .sel{outline:2px solid var(--acc);outline-offset:-2px}
.zg .lab{background:none;color:var(--mute);font-size:.8rem;justify-content:flex-start;padding-right:8px}

.vpanel:not([hidden]){display:flex;flex-direction:column}
.vpanel>.vgrid{display:contents}
.vpanel>.vbar{order:0}
.vpanel>.vgrid>div:first-child{order:1;margin-top:22px}
.vpanel>.vfoot{order:2}
.vpanel>.vgrid>.try{order:3;margin-top:30px}
.code,.out{overflow-wrap:anywhere;background:#f6f7f4 !important;color:var(--fg) !important;border:1px solid var(--line);border-left:3px solid var(--ver)}
.out .c,.code .c{color:#0b6e3a !important;font-weight:600}.out .x,.code .x{color:#b3261e !important;font-weight:600}
.cpb{background:#fff !important;color:var(--fg) !important;border:1px solid var(--line) !important}
.cpb:hover{border-color:#5fa77d !important}
""".replace("@SERIF@", SERIF)


class Site:
    def __init__(self, out, preview):
        self.out = out
        self.preview = preview
        self.urls = []

    def href(self, depth, path):
        frag = ""
        if "#" in path:
            path, frag = path.split("#", 1)
            frag = "#" + frag
        if path == "" or path.endswith("/"):
            path = path + ("index.html" if self.preview else "")
        return "../" * depth + path + frag

    def write(self, path, text, sitemap=True):
        full = os.path.join(self.out, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)
        if sitemap and path.endswith(".html"):
            self.urls.append(path[:-len("index.html")] if path.endswith("index.html") else path)

    def page(self, path, title, desc, body, active="", jsonld=None, script=""):
        depth = path.count("/")
        absolute = path == "404.html" and not self.preview
        h = (lambda p: "/" + p) if absolute else (lambda p: self.href(depth, p))
        root = "/" if absolute else "../" * depth
        nav = "".join('<a href="%s"%s>%s</a>' % (h(p), ' class=on' if n == active else "", n) for n, p in NAV)
        nav += '<a class=ns href="%s">Submit</a>' % h("submit/")
        canon = ('<meta name="robots" content="noindex">' if path == "404.html" else
                 '<link rel="canonical" href="%s">' % (BASE + (path[:-len("index.html")] if path.endswith("index.html") else path)))
        ld = '<script type="application/ld+json">%s</script>' % jsonld if jsonld else ""
        doc = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
               '<title>%s</title><meta name="description" content="%s">%s'
               '<link rel="stylesheet" href="%s"><link rel="alternate" type="text/plain" title="llms.txt" href="%s">%s</head><body><a class=skip href="#main">Skip to content</a>'
               '<header class=top><div class=in><b><a class=brand href="%s"><svg class=logo viewBox="0 0 61 22" aria-hidden="true"><rect x="1.0" y="3.0" width="8" height="8" rx="1.6" fill="#b9dcc6" style="transform:rotate(0deg);animation-name:lg0"/><rect x="11.0" y="6.0" width="8" height="8" rx="1.6" fill="#5fa77d" style="transform:rotate(14deg);animation-name:lg1"/><rect x="21.0" y="11.0" width="8" height="8" rx="1.6" fill="#1f6b45" style="transform:rotate(-22deg);animation-name:lg2"/><rect x="31.0" y="6.0" width="8" height="8" rx="1.6" fill="#5fa77d" style="transform:rotate(14deg);animation-name:lg3"/><rect x="41.0" y="3.0" width="8" height="8" rx="1.6" fill="#b9dcc6" style="transform:rotate(0deg);animation-name:lg4"/><rect x="51.0" y="11.0" width="8" height="8" rx="1.6" fill="#1f6b45" style="transform:rotate(-22deg);animation-name:lg5"/></svg><span>Covering Array Tools</span></a></b><button type=button class=mb aria-label="Menu" aria-expanded="false" aria-controls="nv"><svg width="18" height="14" viewBox="0 0 18 14" aria-hidden="true"><path d="M1 1h16M1 7h16M1 13h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span class=mbt>Menu</span></button><nav id=nv aria-label="Main">%s</nav><span class=sp></span>'
               '<div class=srch><button type=button class=qb aria-label="Search" aria-expanded="false" aria-controls="q"><svg width="17" height="17" viewBox="0 0 17 17" aria-hidden="true"><circle cx="7" cy="7" r="5.5" fill="none" stroke="currentColor" stroke-width="1.9"/><path d="M11.2 11.2l4.3 4.3" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/></svg><span class=qbt>Search</span></button><input id=q type=search placeholder="Search sizes, arrays, papers, people" autocomplete=off aria-label="Search" role=combobox aria-autocomplete=list aria-controls=qr aria-expanded=false><div id=qr class=qr role=listbox aria-label="Search results"></div><span id=qn class=vh aria-live=polite></span></div><a class="sbm%s" href="%s">Submit</a></div></header><div id=main tabindex=-1>%s</div>'
               '<div class=foot><div class=in><span>Maintained by <a href="%s">Christopher Smolen</a>. Built from the <a href="%s">ca-tools repository on GitHub</a>, with the full history of the table. This build: commit <span class=mono>%s</span>, %s</span>'
               '<span>Cite: DOI <a href="https://doi.org/%s">%s</a></span><span>Data CC BY 4.0</span><span><a href="%s">About</a></span><span><a href="%s">For AI</a></span><span><a href="mailto:%s">%s</a></span></div></div>'
               '<script src="%s" data-root="%s" data-preview="%s" defer></script>%s%s</body></html>') % (
            E(title), E(desc), canon, h("assets/site.css"), h("llms.txt"), ld, h(""), nav, " on" if active == "Submit" else "", h("submit/"), body,
            h("about/"), REPO_URL, self.commit, self.date, DOI, DOI, h("about/"), h("for-ai/"), CONTACT, CONTACT, h("assets/search.js"), root, "1" if self.preview else "", script, "" if self.preview else COUNTER)
        self.write(path, doc)


SEARCH_JS = r"""(function(){document.querySelectorAll('.code').forEach(function(c){var w=document.createElement('div');w.className='cw';c.parentNode.insertBefore(w,c);w.appendChild(c);var b=document.createElement('button');b.type='button';b.className='cpb';b.textContent='Copy';w.appendChild(b);b.addEventListener('click',function(){var t=c.innerText.replace(/\s+$/,'')+'\n';function ok(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy'},1500)}try{navigator.clipboard.writeText(t).then(ok,function(){b.textContent='Select and copy'})}catch(e){b.textContent='Select and copy'}})})})();(function(){var b=document.querySelector('.mb'),n=document.getElementById('nv');if(!b||!n)return;function sh(o){n.classList.toggle('open',o);b.setAttribute('aria-expanded',o?'true':'false')}b.addEventListener('click',function(){sh(!n.classList.contains('open'))});document.addEventListener('keydown',function(e){if(e.key=='Escape'&&n.classList.contains('open')){sh(false);b.focus()}});document.addEventListener('click',function(e){if(n.classList.contains('open')&&!n.contains(e.target)&&!b.contains(e.target))sh(false)})})();(function(){var me=document.currentScript,root=me.getAttribute('data-root')||'',pv=me.getAttribute('data-preview')=='1',q=document.getElementById('q'),box=document.getElementById('qr'),loaded=false,act=-1,items=[];
function load(cb){if(loaded){cb();return}var s=document.createElement('script');s.src=root+'assets/sindex.js';s.onload=function(){loaded=true;cb()};document.head.appendChild(s)}
function norm(x){return x.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim()}
function url(p){if(pv&&(p===''||p.slice(-1)=='/'))p+='index.html';return root+p}
var G={x:'Size',c:'Cells',a:'Arrays',p:'Papers',u:'People',m:'Methods'};
function close(){box.classList.remove('on');q.setAttribute('aria-expanded','false');q.removeAttribute('aria-activedescendant')}
function sizes(raw,res){var m=raw.match(/^\s*can\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)\s*$/i),c,e,i,t,k,vv,n;if(m){t=+m[1];k=+m[2];vv=+m[3]}else{m=raw.match(/^\s*ca\s*\(\s*(\d+)\s*;\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)\s*$/i);if(!m)return false;n=+m[1];t=+m[2];k=+m[3];vv=+m[4];for(i=0;i<SI.length;i++){e=SI[i];if(e[0]=='a'&&e[3].indexOf('ca/'+n+'/'+t+'/'+k+'/'+vv+'/')==0)res.x.push([0,e])}}c='t'+t+'/v'+vv+'/';for(i=0;i<SI.length;i++){e=SI[i];if(e[0]=='c'&&e[3]==c){res.x.push([1,['x','CAN('+t+', '+k+', '+vv+')','best known size, lower bound, credit and array','size/?t='+t+'&k='+k+'&v='+vv,'',0]]);break}}return res.x.length>0}
function run(){var v=norm(q.value);if(!v){close();return}var tk=v.split(' '),res={x:[],c:[],a:[],p:[],u:[],m:[]};if(!sizes(q.value,res)){
for(var i=0;i<SI.length;i++){var e=SI[i],k=e[4],ok=true;for(var j=0;j<tk.length;j++){var t=tk[j];if(/^\d+$/.test(t)){if((' '+k+' ').indexOf(' '+t+' ')<0){ok=false;break}}else if(k.indexOf(t)<0){ok=false;break}}
if(ok){var sc=(k.indexOf(v)>=0?0:1)*1000+e[1].length;res[e[0]].push([sc,e])}}}
var h='',n=0;items=[];['x','c','u','m','a','p'].forEach(function(g){var r=res[g].sort(function(x,y){return x[0]-y[0]});if(!r.length)return;h+='<div class=g role=presentation>'+G[g]+(r.length>6?' ('+r.length+')':'')+'</div>';
r.slice(0,6).forEach(function(x){var e=x[1],u=url(e[3])+(e[5]?'#k='+e[5]:'');h+='<a href="'+u+'" data-i='+n+' id=qo'+n+' role=option aria-selected=false><b>'+e[1]+'</b><span>'+e[2]+'</span></a>';items.push(u);n++})});
box.innerHTML=n?h:'<div class=none>Nothing found for '+q.value.replace(/</g,'&lt;')+'</div>';box.classList.add('on');q.setAttribute('aria-expanded','true');act=n?0:-1;mark();document.getElementById('qn').textContent=n?n+(n==1?' result':' results'):'Nothing found'}
function mark(){var a=box.querySelectorAll('a');for(var i=0;i<a.length;i++){a[i].classList.toggle('act',i==act);a[i].setAttribute('aria-selected',i==act?'true':'false')}if(act>=0&&a[act])q.setAttribute('aria-activedescendant',a[act].id);else q.removeAttribute('aria-activedescendant')}
var st=null,sent='';function track(){var t=q.value.trim().toLowerCase().replace(/\s+/g,' ').slice(0,80);if(t.length<2||t==sent||!window.goatcounter||!goatcounter.count)return;sent=t;goatcounter.count({path:'search: '+t,title:document.getElementById('qn').textContent,event:true})}
q.addEventListener('focus',function(){load(function(){})});q.addEventListener('input',function(){load(run);clearTimeout(st);st=setTimeout(track,1500)});q.addEventListener('blur',function(){clearTimeout(st);track()});
q.addEventListener('keydown',function(ev){if(ev.key=='ArrowDown'){act=Math.min(act+1,items.length-1);mark();ev.preventDefault()}else if(ev.key=='ArrowUp'){act=Math.max(act-1,0);mark();ev.preventDefault()}
else if(ev.key=='Enter'){clearTimeout(st);track();if(act>=0&&items[act])location.href=items[act];ev.preventDefault()}else if(ev.key=='Escape'){close();q.blur()}});
document.addEventListener('keydown',function(ev){if(ev.key=='/'&&document.activeElement!==q&&!/input|textarea/i.test(document.activeElement.tagName)){q.focus();ev.preventDefault()}});
document.addEventListener('click',function(ev){if(!ev.target.closest('.srch'))close()})})();
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a||!window.goatcounter||!goatcounter.count)return;var h=a.href,m=h.match(/^https:\/\/(raw\.githubusercontent\.com|zenodo\.org\/records)\/.*?([^\/?#]+)(?:[?#].*)?$/)||h.match(/^[^?#]*?([^\/?#]+\.(?:csv|json|txt|gz|zip|rda|R))(?:[?#].*)?$/);if(!m)return;goatcounter.count({path:'download: '+(m[2]||(a.host==location.host?a.pathname.replace(/^\//,''):m[1])),title:location.pathname,event:true})});
(function(){var w=document.querySelector('.srch'),bt=w&&w.querySelector('.qb'),q=document.getElementById('q'),r=document.getElementById('qr');if(!bt||!q)return;var pin=false,hov=false;
function op(){w.classList.add('open');bt.setAttribute('aria-expanded','true')}
function cl(){pin=false;w.classList.remove('open','pin');bt.setAttribute('aria-expanded','false');if(r)r.classList.remove('on')}
function hold(){pin=true;w.classList.add('pin');op();setTimeout(function(){q.focus()},30)}
w.addEventListener('mouseenter',function(){hov=true;op()});
w.addEventListener('mouseleave',function(){hov=false;if(!pin)cl()});
bt.addEventListener('click',function(){if(pin&&matchMedia('(max-width:1310px)').matches){cl();return}hold()});
q.addEventListener('focus',function(){pin=true;w.classList.add('pin');op();if(q.value)q.dispatchEvent(new Event('input'))});
q.addEventListener('keydown',function(e){if(e.key=='Escape'){cl();bt.focus()}});
w.addEventListener('focusout',function(e){if(!e.relatedTarget||!w.contains(e.relatedTarget)){if(!hov)cl();else{pin=false;w.classList.remove('pin')}}});
document.addEventListener('keydown',function(e){if(e.key=='/'&&!pin&&!/input|textarea/i.test(document.activeElement.tagName)){e.preventDefault();hold()}});
document.addEventListener('mousedown',function(e){if(!w.contains(e.target)&&w.classList.contains('open')){cl();if(document.activeElement===q)q.blur()}})})();
(function(){var b=document.querySelector('.brand');if(!b||!b.animate)return;var rs=b.querySelectorAll('.logo rect'),R=[0,14,-22,14,0,-22],D=[4,1,-4,1,4,-4],busy=false;
function tf(y,r){return 'translateY('+y+'px) rotate('+r+'deg)'}
b.addEventListener('mouseenter',function(){if(busy||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
for(var i=0;i<rs.length;i++){var a=rs[i].getAnimations().filter(function(x){return x.animationName});if(a.length){var t=(a[0].currentTime||0)-8000;if(t>=0&&t%50000<4700)return}}
busy=true;setTimeout(function(){busy=false},1240);
for(var i=0;i<rs.length;i++){var r=R[i],d=D[i],rr=r?r:(i%2?-9:9),ox=-d*0.45-(d?0:1),orr=(r?rr*1.7:rr)-r;
rs[i].animate([{transform:tf(0,r)},{transform:tf(ox,r+orr),offset:.3,easing:'cubic-bezier(.35,0,.35,1)'},{transform:tf(-ox*.35,r-orr*.35),offset:.58,easing:'cubic-bezier(.35,0,.35,1)'},{transform:tf(ox*.12,r+orr*.12),offset:.8,easing:'cubic-bezier(.35,0,.35,1)'},{transform:tf(0,r)}],{duration:820,delay:(rs.length-1-i)*80,easing:'linear',composite:'replace'})}
})})();
"""


def git_commit(repo):
    g = os.path.join(repo, ".git")
    try:
        head = open(os.path.join(g, "HEAD")).read().strip()
        if head.startswith("ref: "):
            ref = head[5:]
            p = os.path.join(g, ref)
            if os.path.exists(p):
                return open(p).read().strip()[:7]
            for line in open(os.path.join(g, "packed-refs")):
                if line.strip().endswith(ref):
                    return line.split()[0][:7]
        return head[:7]
    except OSError:
        return "unknown"


def split_ref(r):
    m = re.match(r"^((?:[^,]+, )*?[^,]+ and [^,]+?), (.*)$", r)
    if m and all(re.match(r"^(?:[A-Z][a-z]*\.?[ -]?)*[A-Z][\w'-]+(?: II| Jr\.?)?$", fold(p.strip())) for p in re.split(r", | and ", m.group(1))):
        return m.group(1), m.group(2)
    if ", " in r:
        return tuple(r.split(", ", 1))
    return "", r


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


NAME_ORDER = {"Bai XunDi": ("Bai", "XunDi"), "Tran Van Trung": ("Tran Van Trung", "")}


def name_parts(n):
    n = re.sub(r"\s+", " ", n).strip()
    if n in NAME_ORDER:
        return NAME_ORDER[n]
    tk = re.sub(r" (II|Jr\.?)$", "", n).split(" ")
    dot = [i for i, x in enumerate(tk) if x.endswith(".")]
    if dot:
        return " ".join(tk[dot[-1] + 1:]), " ".join(tk[:dot[-1] + 1])
    if len(tk) == 1:
        return tk[0], ""
    return tk[-1], " ".join(tk[:-1])


def person_key(sur, given):
    return fold(sur).lower(), fold(given)[:1].lower()


def outside_parens(s):
    o, d = [], 0
    for ch in s:
        if ch == "(":
            d += 1
        elif ch == ")":
            d = max(0, d - 1)
        elif not d:
            o.append(ch)
    return "".join(o)


def credit_names(c):
    """The people named in a credit. Words that describe the work and come before a name are dropped
    ("then the post-optimisation of Nayeri" is Nayeri, "orthogonal array of Bush" is Bush), and a piece with no
    name in it ("symbols fused") gives none."""
    c = re.sub(r"\b(19|20)\d\d\b", "", outside_parens(pub(c)))
    out = []
    for x in re.split(r",|\band\b|\bwith\b|\bor\b", c):
        x = x.strip()
        if not x or re.search(r"\d", x):
            continue
        x = re.sub(r"^.*\b(?:of|by|in)\s+(?=[A-Z])", "", x)
        x = re.sub(r"^(?:[a-z][\w-]*\s+)+(?=[A-Z])", "", x)
        if re.search(r"[A-Z]", x):
            out.append(x)
    return out


def title_of(rest):
    m = re.search(r", (?=in:|Zenodo|arXiv|PhD|Ph\.D|https?:|[A-Z][^,]*\d)", rest)
    return rest[:m.start()] if m else rest


def year_of(r, rid=""):
    if rid.startswith("web-"):
        return ""
    m = re.search(r"(\d{4})[a-z]?$", rid)
    if m:
        return m.group(1)
    m = re.findall(r"\((\d{4})\)", r) or re.findall(r"\b(19\d\d|20\d\d)\b", r)
    return m[-1] if m else ""


KHASH = ("<script>(function(){var m=location.hash.match(/^#k=(\\d+)$/);if(!m)return;var k=+m[1],rs=document.querySelectorAll('table.lg tbody tr[id^=k]');"
         "for(var i=0;i<rs.length;i++){var p=rs[i].cells[0].textContent.replace(/,/g,'').split(' to '),a=+p[0],b=+(p[1]||p[0]);if(k>=a&&k<=b){rs[i].classList.add('hit');rs[i].scrollIntoView({block:'center'});break}}})()</script>"
         "<script>(function(){var bs=document.querySelectorAll('.chips button'),rs=document.querySelectorAll('table.lg tbody tr'),n=document.getElementById('fn'),"
         "bar=document.getElementById('fbar'),bt=document.getElementById('fbt');if(!n)return;"
         "var L={arr:'with an array on file',ver:'that are verified',opt:'that are optimal',new:'new since the first release on 23 August 2026'};"
         "function setF(f,show){var c=0;bs.forEach(function(x){x.setAttribute('aria-pressed',x.getAttribute('data-f')===f?'true':'false')});"
         "rs.forEach(function(r){var on=(' '+r.getAttribute('data-f')+' ').indexOf(' '+f+' ')>=0;r.hidden=!on;if(on)c++});n.textContent='';"
         "if(f=='all'){bar.hidden=true;if(location.hash=='#new')history.replaceState(null,'',location.pathname)}else{bar.hidden=false;"
         "bt.innerHTML='Showing <b>'+c+(c==1?' size':' sizes')+'</b> '+L[f]+(c?'.':'. There are none yet for this t and v.');"
         "if(show){bar.scrollIntoView({block:'center'});bar.classList.remove('hit');void bar.offsetWidth;bar.classList.add('hit')}}}"
         "bs.forEach(function(b){b.addEventListener('click',function(){setF(b.getAttribute('data-f'),false)})});"
         "document.getElementById('fball').addEventListener('click',function(){setF('all',false)});"
         "function fromHash(){if(location.hash=='#new')setF('new',true)}fromHash();window.addEventListener('hashchange',fromHash)})()</script>")
COUNTER = '<script data-goatcounter="https://coveringarraytools.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'
TIER_WORD = {"VERIFIED": "verified", "CITED": "cited", "SCREENED": "screened", "DISPUTED": "disputed", "FAILED_PENDING_RECHECK": "failed, pending recheck"}
SOURCE_NAME = {"S1": "Colbourn's tables", "S4": "NIST covering array library", "S5": "Dwyer CA_Database", "S6": "CAs R package data"}


PUBLIC_TEXT = [
    (r"\s*\(tools/own_arrays/[\w.-]*\)", ""),
    (r"\(tools/own_arrays/[\w.-]+[,:;]\s*", "("),
    (r",\s*tools/own_arrays/[\w.-]+(?=[,)])", ""),
    (r"\s*\btools/own_arrays/[\w.-]+", ""),
    (r"\bthe first version of [\w.-]+:\s*", "first version: "),
    (r",\s*formerly published on his site \(no longer online\)", ""),
    (r"\bpostop ?NCK\b", "post-optimization (Nayeri, Colbourn and Konjevod)"),
    (r"\bthis project's\b", "the table's"),
    (r"\bext2\.c\s+", ""),
    (r" \(the search\)", " (search)"),
    (r",?\s*entered by [a-z][a-z0-9.-]*-20\d\d-[a-z0-9.-]+", ""),
    (r"\barray_sha256 ", "sha256 "),
]


def pub(c):
    for a, b in PUBLIC_TEXT:
        c = re.sub(a, b, c)
    return c


def credit_or_source(R, r):
    c = R.credit_of(r) if r else ""
    if c:
        return pub(c)
    return source_name(r) if r else ""


CAS_DATA = {"TJ2level_CAs": "J. Torres-Jimenez, via the CAs R package",
            "CAEX_CAs": "Torres-Jimenez, Acevedo-Juarez and Avila-George 2021, via the CAs R package"}


def source_name(r):
    if r.get("source_id") == "S6":
        m = re.match(r"CAs data (\w+)", r.get("source_detail") or "")
        if m and m.group(1) in CAS_DATA:
            return CAS_DATA[m.group(1)]
    return SOURCE_NAME.get(r.get("source_id", ""), "source not named")


def segments(c):
    out, d, cur = [], 0, ""
    i = 0
    while i < len(c):
        ch = c[i]
        if ch == "(":
            d += 1
        elif ch == ")":
            d = max(0, d - 1)
        if not d and ch == ")" and c[i + 1:i + 3] == ", ":
            out.append(cur + ch)
            cur = ""
            i += 3
            continue
        cur += ch
        i += 1
    if cur.strip():
        out.append(cur)
    segs = []
    for x in out:
        x = x.strip()
        m = re.match(r"^(.*?)\s*\((.*)\)$", x, re.S)
        name, role = (m.group(1), m.group(2)) if m else (x, "")
        r = role.lower()
        if re.match(r"^(19|20)\d\d$", role):
            name, role, r = name + " " + role, "", ""
        if r.startswith(("the derivation", "the array", "the search", "this project's", "the post-optimisation")):
            kind = "builder"
        elif "function" in r and "package" in r:
            kind = "tool"
        elif re.match(r"^(the method|the doubling|the product|the direct product|corollary|lemma|theorem|construction)", r):
            kind = "method"
        elif "ingredient" in r or "starting array" in r or r.startswith("the construction of the"):
            kind = "ingredient"
        elif re.search(r"\bsearch\b", r):
            kind = "builder"
        elif "the size" in r:
            kind = "size"
        elif re.match(r"^(the method|the doubling|the product|the direct product|corollary|lemma|theorem|construction)", r):
            kind = "method"
        else:
            kind = "author" if re.search(r"\b(19|20)\d\d\b", name) else "plain"
        segs.append(dict(name=pub(name).strip(), kind=kind))
    return segs


def names(segs, kinds):
    return "; ".join(s["name"] for s in segs if s["kind"] in kinds)


def builders_of(c):
    segs = segments(c)
    b = names(segs, ("builder",))
    if not b and all(s["kind"] == "plain" for s in segs):
        b = names(segs, ("plain",))
    return b


SOURCE_PEOPLE = {"TJ2level_CAs": ["J. Torres-Jimenez"], "CAEX_CAs": ["J. Torres-Jimenez", "B. Acevedo-Juarez", "H. Avila-George"]}
KEEPERS = {"S5": "Aaron Dwyer"}


def source_people(r):
    m = re.match(r"CAs data (\w+)", r.get("source_detail") or "") if r.get("source_id") == "S6" else None
    return SOURCE_PEOPLE.get(m.group(1), []) if m else []


def builder_segs(segs):
    b = [s for s in segs if s["kind"] == "builder"]
    return b or ([s for s in segs if s["kind"] == "plain"] if all(s["kind"] == "plain" for s in segs) else [])


def reach_segs(c):
    segs = segments(c)
    for ks in (("size",), None, ("author", "method", "plain"), ("ingredient",), ("tool",)):
        got = builder_segs(segs) if ks is None else [s for s in segs if s["kind"] in ks]
        if got:
            return got
    return []


def array_by_text(R, r):
    c = R.credit_of(r) if r else ""
    if not c:
        return ("from " + source_name(r)) if r else ""
    b = builders_of(c)
    return ("built by " + b) if b else ("credit: " + names(segments(c), ("size", "author", "ingredient", "method", "plain")))


def row_who(R, r):
    c = R.credit_of(r)
    if not c:
        return source_name(r)
    return builders_of(c) or names(segments(c), ("size", "author", "ingredient", "method", "plain"))


def reached_by(R, r):
    c = R.credit_of(r)
    if c:
        segs = segments(c)
        return (names(segs, ("size",)) or builders_of(c) or names(segs, ("author", "method", "plain")) or names(segs, ("ingredient",)) or names(segs, ("tool",))), []
    refs = [i for i in (r.get("builds_on") or "").split(";") if i in R.REFS]
    if refs:
        return "", refs
    src = source_name(r)
    lab = pub(R.page_text(R.construction_of(r) or ""))
    return ("%s (%s)" % (src, lab) if lab and r.get("source_id") == "S1" else src), []


def fam(ver, rungs):
    s = ver / rungs if rungs else 0
    return "f4" if s >= .9 else "f3" if s >= .5 else "f2" if s > .1 else "f1" if ver else "f0"


PREVIEW_CELLS = 200000



PY_RATE = 2.3e6     # entry reads per second of ca_verify.py on one core (CA(83; 4, 83, 2): 1.5e8 in 66 s, 2026-12-15)
PY_LIMIT = 1.5e8    # above this the array page leads with the C checker
C_RATE = 5e9       # entry reads per second of ca_verify.c on one core (conservative: 2.1e12 in 21.6 s on 2 cores, binary; 8e9 one-hot, 2026-12-15)
CLONE = "git clone --depth 1 https://github.com/chrispbsmolen/ca-tools\ncd ca-tools"
EXP_RE = re.compile(r"^(smc-1|smc-1-affine)(\+pairs (\d+(?:,\d+)*))?((?:\+fuse \d+>\d+|\+fuse2 \d+)*)$")


def human_time(sec):
    if sec < 90:
        return "about a minute or less"
    if sec < 5400:
        return "about %d minutes" % round(sec / 60)
    if sec < 2 * 86400:
        return "about %d hours" % round(sec / 3600)
    return "about %d days" % round(sec / 86400)


def cphf_steps(x):
    """the commands that recheck a CPHF certificate row of CERTIFICATES.csv, as (title, explanation, code, expect)"""
    n, k, q, t = (int(z) for z in re.match(r"CPHF\((\d+); (\d+), (\d+), (\d+)\)", x["family"]).groups())
    m = EXP_RE.match(x["expansion"])
    if not m:
        return None
    affine = m.group(1) == "smc-1-affine"
    pairs = m.group(3)
    fuses = re.findall(r"\+(fuse \d+>\d+|fuse2 \d+)", m.group(4))
    if pairs and fuses or len(fuses) > 1:
        return None
    F = "table/certificates/" + x["file"]
    kept = kept_families().get(x["file"])
    if kept:
        F = x["file"]
    base = "./cphfcheck %s %d %d" % (F, t, q)
    st = [("Get the table and build the checker", "A shallow copy of the repository and the C program that checks hash families.",
           CLONE + "\ncc -O3 -o cphfcheck tools/cphf/cphfcheck.c -lm", "")]
    if kept:
        st.append(("Download the family", "The family is kept on Zenodo instead of in the repository, because its file is above 1 MiB. "
                   "The download is refused unless its SHA-256 is the one the table lists.",
                   "python3 tools/external_family.py --fetch %s %s %s" % (kept["location"], kept["sha256"], F),
                   "It ends with <code>SHA-256 %s matches</code>." % kept["sha256"]))
    st += [
          ("See how long the exact check takes", "It looks for a shortcut the family allows (a symmetry, or rows that progress regularly) and estimates the time on this computer for each exact method.",
           base + " estimate", "The last line names the cheapest method and its time in seconds."),
          ("Run the exact check", "Every set of %d columns, directly or through the shortcut the estimate chose." % t,
           base + " auto", "It ends with <code>uncovered 0</code> and <code>RESULT: CPHF(%d; %d, %d, %d)</code>." % (n, k, q, t)),
          ("Confirm it is the family in the table", "The family written in its canonical form, then its SHA-256.",
           base + " canon family.txt\nsha256sum family.txt", "<code>%s</code>" % x["family_sha256"])]
    if x["array_sha256"]:
        ex = " affine" if affine else ""
        if pairs:
            code = ("mkfifo ex.fifo ca.fifo\nsha256sum < ca.fifo &\npython3 tools/cphf_cert.py pairs %d %d %d %s ex.fifo ca.fifo &\n%s expand ex.fifo affine; wait\nrm ex.fifo ca.fifo" % (n, q, t, pairs, base))
            why = "The array is written into a pipe, the repeated runs of the paired rows are left out, and the result is hashed without being stored."
        elif fuses and fuses[0].startswith("fuse2"):
            vv = int(fuses[0].split()[1])
            code = ("cc -O3 -o fuse2 tools/cphf/fuse2.c\nmkfifo ex.fifo\n./fuse2 %d %d 1000 1 < ex.fifo &\n%s expand ex.fifo%s; wait\nrm ex.fifo" % (vv, t, base, ex))
            why = "The array is written into a pipe, symbol %d is removed with two runs (Colbourn, K&eacute;ri, Rivas Soriano and Schlage-Puchta 2010, Lemma 3.1), and fuse2 prints the hash of the result." % vv
        elif fuses:
            a, b = fuses[0].split()[1].split(">")
            code = ("mkfifo ex.fifo\nawk '{for(i=1;i<=NF;i++)if($i==%s)$i=%s}1' ex.fifo | sha256sum &\n%s expand ex.fifo%s; wait\nrm ex.fifo" % (a, b, base, ex))
            why = "The array is written into a pipe, symbol %s is written as %s, and the result is hashed without being stored." % (a, b)
        else:
            code = "mkfifo ca.fifo\nsha256sum < ca.fifo &\n%s expand ca.fifo%s; wait\nrm ca.fifo" % (base, ex)
            why = "The array is written into a pipe and hashed without being stored."
        st.append(("Build the array and compare its hash", why, code, "<code>%s</code>" % x["array_sha256"]))
    return st


def cons_steps(x):
    return [("Get the table", "A shallow copy of the repository. The checker needs only Python.", CLONE, ""),
            ("Check the certificate and rebuild the array", "It checks every hypothesis of the theorem the certificate uses, exactly, then builds the array and hashes it.",
             "python3 tools/construction_cert.py table/constructions/" + x["file"],
             "It ends with <code>CERTIFICATE VALID</code>, after a line with <code>N = %s</code>, <code>k = %s</code> and <code>sha256 = %s</code>." % (x["N"], x["k"], x["array_sha256"]))]


def steps_html(st):
    return "<ol class=steps>%s</ol>" % "".join(
        '<li><p><b>%s.</b> %s</p><div class=code>%s</div>%s</li>' % (E(a), b, E(c), ('<p class=exp>Expect: %s</p>' % d) if d else "")
        for a, b, c, d in st)

def previewable(m):
    return not m["file"].endswith(".gz") and int(m["N"]) * int(m["k"]) <= PREVIEW_CELLS and not (m.get("location") or "").startswith("http")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--sparse-list", action="store_true")
    a = ap.parse_args()
    tools = os.path.join(a.repo, "tools")
    tdir = os.path.join(a.repo, "table")
    _kp = os.path.join(tdir, "certificates", "EXTERNAL_FAMILIES.csv")
    if os.path.exists(_kp):
        with open(_kp, newline="", encoding="utf-8") as f:
            _KEPT.update((x["file"], x) for x in csv.DictReader(f))
    if a.sparse_list:
        for m in csv.DictReader(open(os.path.join(tdir, "MANIFEST.csv"), newline="", encoding="utf-8")):
            if previewable(m):
                print("/table/arrays/" + m["file"])
        print("/table/certificates/CERTIFICATES.csv")
        print("/table/constructions/CONSTRUCTIONS.csv")
        return
    sys.path.insert(0, tools)
    sys.path.insert(0, tdir)
    import render_table as R
    import builds_on
    import lower_bounds
    sys.setrecursionlimit(100000)
    rows, manifest = R.load(tdir)
    import build_frame
    by_id = dict(zip(build_frame.row_ids(rows), rows))
    first = {}
    with open(os.path.join(tdir, "ca_frame.csv"), newline="", encoding="utf-8") as f:
        for fr in csv.DictReader(f):
            if fr["basis"] == "row" and fr["first_reached"] in by_id:
                first[(int(fr["t"]), int(fr["v"]), int(fr["k"]), int(fr["N"]))] = by_id[fr["first_reached"]]
    R.REFS.update(builds_on.load(tdir))
    owner = {}
    for r in rows:
        for part in (r.get("builds_on") or "").split(";"):
            if part.strip().startswith("new "):
                owner.setdefault(part.strip()[4:].strip(), r)

    def own_methods(r):
        """[(label, address)] of the methods in a row's builds_on that are a contributor's own, given by a link:
        the row's author's ('new') and those of the arrays it was built from ('from')."""
        out = []
        for part in ((r.get("builds_on") or "") if r else "").split(";"):
            m = re.match(r"(?:new|from) (\S+)$", part.strip())
            if m:
                o = owner.get(m.group(1))
                who = builders_of(R.credit_of(o) or "") if o else ""
                pair = ("method of " + who if who else "method of the starting array", builds_on.url(m.group(1)))
                if pair not in out:
                    out.append(pair)
        return out

    certs = {}
    cfile0 = os.path.join(tdir, "certificates", "CERTIFICATES.csv")
    if os.path.exists(cfile0):
        for x in csv.DictReader(open(cfile0, newline="", encoding="utf-8")):
            m = re.match(r"CPHF\((\d+); (\d+), (\d+), (\d+)\)", x["family"])
            if m:
                cf = dict(family="CPHF(%s; %s, %s, %s)" % m.groups(), t=int(m.group(4)), q=int(m.group(3)), file=x["file"], sha=x["array_sha256"], fsha=x["family_sha256"])
                certs.setdefault(x["array_sha256"], cf)
                certs.setdefault("f:" + x["family_sha256"], cf)

    def cert_of(r):
        if not r:
            return None
        return certs.get(r.get("array_sha256") or "-") or certs.get("f:" + (r.get("family_sha256") or "-"))
    _, lb = lower_bounds.load(os.path.join(tdir, "lower_bounds.csv"))
    for r in lb:
        R.LB.setdefault((r[0], r[1]), []).append(r)
    R.LB_CLOSED.update(lower_bounds.closed_steps(lb, os.path.join(tdir, "ca_frame.csv"), os.path.join(tdir, "ca_table.csv")))
    ext = {}
    xp = os.path.join(tdir, "EXTERNAL.csv")
    if os.path.exists(xp):
        for e in csv.DictReader(open(xp, newline="", encoding="utf-8")):
            ext[e["sha256"]] = e["location"]
    arrays = list(manifest)
    seen_sha = {m["sha256"] for m in manifest}
    if os.path.exists(xp):
        for e in csv.DictReader(open(xp, newline="", encoding="utf-8")):
            if e["sha256"] in seen_sha:
                continue
            seen_sha.add(e["sha256"])
            member = e["location"].split("::")[1] if "::" in e["location"] else ""
            arrays.append(dict(file=os.path.basename(member or e["location"].split("?")[0]), member=member, t=e["t"], v=e["v"], k=e["k"], N=e["N"],
                               sha256=e["sha256"], verify_stamp=e.get("verify_stamp", ""), location=e["location"]))
    site = Site(a.out, a.preview)
    site.commit = git_commit(a.repo)
    site.date = max(r["entered"] for r in rows)
    os.makedirs(os.path.join(a.out, "assets"), exist_ok=True)
    open(os.path.join(a.out, "assets", "site.css"), "w").write(CSS)

    tv = collections.defaultdict(list)
    for r in rows:
        tv[(r["t"], r["v"])].append(r)
    by_sha = collections.defaultdict(list)
    for r in rows:
        if r["array_sha256"]:
            by_sha[r["array_sha256"]].append(r)
    man = {m["sha256"]: m for m in arrays}

    def ca(n, t, k, v):
        return "CA(%s; %d, %s, %d)" % (format(n, ","), t, format(k, ","), v)

    array_path = {}
    stc = collections.Counter()
    groups = collections.defaultdict(list)
    for m in arrays:
        groups[(int(m["N"]), int(m["t"]), int(m["k"]), int(m["v"]))].append(m["sha256"])
    for key, shas in groups.items():
        base = "ca/%d/%d/%d/%d/" % key
        if len(shas) == 1:
            array_path[shas[0]] = base
        else:
            for s in shas:
                array_path[s] = base + s[:8] + "/"

    import priority
    known = priority.known_slugs(a.repo)
    try:
        ls = subprocess.run(["git", "-C", a.repo, "ls-tree", "-d", "--name-only", "HEAD", "submissions/", "table/constructions/"], capture_output=True, text=True).stdout
        known |= {os.path.basename(x) for x in ls.split()}
    except OSError:
        pass
    prio = priority.row_dates(rows, tdir, known)
    by_maint = set()      # submissions the maintainer entered for others: submissions/ENTERED_BY_MAINTAINER.txt
    try:                  # (his own, smolen-..., are recognised by name)
        with open(os.path.join(a.repo, "submissions", "ENTERED_BY_MAINTAINER.txt"), encoding="utf-8") as f:
            by_maint = {ln.split("#")[0].strip() for ln in f if ln.split("#")[0].strip()}
    except OSError:
        pass
    def maint_slug(r):
        """the submission of a row that the maintainer entered for others, or None"""
        if not r or MAINTAINER in (R.credit_of(r) or "") + array_by_text(R, r):
            return None
        sls = priority.slugs_in(r.get("notes"), known) + ([r["snapshot_id"]] if r.get("snapshot_id") in known else [])
        return next((x for x in sls if x.startswith("smolen-") or x in by_maint), None)

    gpos, fsnap = {}, {}
    for i, r in enumerate(rows):
        key = (r.get("snapshot_id") or "", r.get("entered") or "")
        gpos[id(r)] = (prio[i], fsnap.setdefault(key, i) if key[0] else i, i)

    def reach_pieces(rs, n, k0, k1):
        cand = [r for r in R.counted(rs) if r["N"] <= n and r["k"] >= k0]
        out, k = [], k0
        while k <= k1:
            live = [r for r in cand if r["k"] >= k]
            w = min(live, key=lambda r: gpos[id(r)])
            hi = min([r["k"] for r in live] + [k1])
            rb = reached_by(R, w)
            same = sorted(re.findall(r"[^\W\d]+|\d{4}", (rb[0] or " ".join(R.ref_label(i) for i in rb[1])).replace(" and ", " ")))
            if out and out[-1][4] == same:
                out[-1][1] = hi
                if rb[0] and not out[-1][3][0]:
                    out[-1][2:4] = [w, (rb[0], tuple(rb[1]))]
            else:
                out.append([k, hi, w, (rb[0], tuple(rb[1])), same])
            k = hi + 1
        return out

    cons_sha = {}
    cfile1 = os.path.join(tdir, "constructions", "CONSTRUCTIONS.csv")
    if os.path.exists(cfile1):
        for x in csv.DictReader(open(cfile1, newline="", encoding="utf-8")):
            if x.get("array_sha256"):
                cons_sha.setdefault(x["array_sha256"], x["file"])
    cons_rows = list(csv.DictReader(open(cfile1, newline="", encoding="utf-8"))) if os.path.exists(cfile1) else []
    cert_rows = list(csv.DictReader(open(cfile0, newline="", encoding="utf-8"))) if os.path.exists(cfile0) else []
    cons_path = {x["file"]: "cert/c/%s/" % re.sub(r"\.cert\.json$", "", x["file"]) for x in cons_rows}
    nfile = collections.Counter(x["file"] for x in cert_rows)
    cphf_path = {}
    for x in cert_rows:
        b0 = "cert/f/%s/" % re.sub(r"\.txt$", "", x["file"])
        cphf_path[(x["file"], x["array_sha256"], x["N"])] = b0 if nfile[x["file"]] == 1 else b0 + "%s-%s/" % (x["N"], (x["array_sha256"] or x["family_sha256"])[:8])
    cons_page = {}
    for x in cons_rows:
        if x.get("array_sha256"):
            cons_page.setdefault(x["array_sha256"], cons_path[x["file"]])
    cphf_page = {}
    for x in cert_rows:
        if x.get("array_sha256"):
            cphf_page.setdefault(x["array_sha256"], cphf_path[(x["file"], x["array_sha256"], x["N"])])
    wfile = os.path.join(tdir, "withdrawn_files.csv")
    withdrawn = {x["sha256"] for x in csv.DictReader(open(wfile, newline="", encoding="utf-8"))} if os.path.exists(wfile) else set()
    fdrv = collections.defaultdict(list)
    with open(os.path.join(tdir, "ca_frame.csv"), newline="", encoding="utf-8") as f:
        for fr in csv.DictReader(f):
            if fr["basis"] == "derived":
                fdrv[(int(fr["t"]), int(fr["v"]))].append((int(fr["k"]), int(fr["N"])))

    cells = {}
    for (t, v), rs in sorted(tv.items()):
        st = R.stair(rs)
        dis = {(r["k"], r["N"]) for r in rs if r["tier"] == "DISPUTED"}
        rungs = []
        for n, k0, k1, ev in st:
            ver = [e for e in ev if e["tier"] == "VERIFIED"]
            sha = next((e["array_sha256"] for e in sorted(ver, key=lambda e: e["source_id"] != "S8") if e["array_sha256"] in array_path), "")
            best = next((e for e in sorted(ver, key=lambda e: e["source_id"] != "S8") if sha and e["array_sha256"] == sha), None) or (sorted(ver, key=lambda e: e["source_id"] != "S8") + list(ev))[0]
            f = R.floor_at(t, v, k0)
            f0 = lower_bounds.lower_bound(t, k0, v)[0]
            f1 = lower_bounds.lower_bound(t, k1, v)[0]
            of = R.optimal_from(t, v, k0, k1, n) if (t, v, k1, n) in R.LB_CLOSED else None
            rungs.append(dict(N=n, k0=k0, k1=k1, floor=f0, floor_k_to=f1, floor_row=f, closed=of == k0, opt_from=of,
                              verified=bool(ver), credit=credit_or_source(R, best), construction=pub(R.page_text(R.construction_of(best) or "")),
                              builds_on=[i for i in (best.get("builds_on") or "").split(";") if i in R.REFS], own=own_methods(best), sha=sha,
                              entered=best["entered"], row=best, cert=next((cert_of(e) for e in ev if cert_of(e)), None), cert_row=next((e for e in ev if cert_of(e)), None), first=first.get((t, v, k1, n)) or min(ev, key=lambda e: e["entered"]), pieces=reach_pieces(rs, n, k0, k1), disputed=not ver and (k1, n) in dis,
                              ccert=next((cons_sha[e["array_sha256"]] for e in ver if e["array_sha256"] in cons_sha), "") if not sha else "",
                              gone=not sha and any(e["array_sha256"] in withdrawn for e in ver), new=all(e["entered"] > SNAPSHOT_DATE for e in ev)))
        cells[(t, v)] = dict(t=t, v=v, rungs=rungs, kmax=max(r["k"] for r in rs), kmin=min(r["k"] for r in rs), last=max(r["entered"] for r in rs),
                             nver=sum(1 for x in rungs if x["verified"]), nopt=sum(1 for x in rungs if x["opt_from"] is not None),
                             nnew=sum(1 for x in rungs if x["new"]))

    def cell_path(t, v):
        return "t%d/v%d/" % (t, v)

    def row_path(t, v, k):
        rs = cells[(t, v)]["rungs"] if (t, v) in cells else []
        x = next((x for x in rs if x["k0"] <= k <= x["k1"]), rs[-1] if rs and k > rs[-1]["k1"] else None)
        return cell_path(t, v) + ("#k%d" % x["k1"] if x else "")

    def ref_path(rid):
        return "library/%s/" % re.sub(r"[^A-Za-z0-9._-]", "-", rid)

    def tile(c, d, h):
        cls = fam(c["nver"], len(c["rungs"]))
        return ('<a class="el %s" href="%s" data-tv="%d-%d"><span class=vh>t=%d v=%d: </span><div class=tp>k to %s</div><div class=n>%d<small>sizes</small></div>'
                '<div class=ft><div class=st><span><b>%d</b> verified</span><span><b>%d</b> optimal</span></div><span class=dt>%s</span></div></a>') % (
            cls, h(cell_path(c["t"], c["v"])), c["t"], c["v"], c["t"], c["v"], format(c["kmax"], ","), len(c["rungs"]), c["nver"], c["nopt"], datetime.date.fromisoformat(c["last"][:10]).strftime("%b %Y"))

    h0 = lambda p: site.href(0, p)

    def block(ts, vs, label):
        s = '<p class=bl>%s</p><div class=bsc><div class=blk><span></span>' % label + "".join('<span class=h>v%d</span>' % v for v in vs) + "".join("<span></span>" for _ in range(12 - len(vs)))
        for t in ts:
            s += '<span class=r>t%d</span>' % t
            for v in vs:
                c = cells.get((t, v))
                s += tile(c, 0, h0) if c else '<span class="el none"></span>'
            s += "".join("<span></span>" for _ in range(12 - len(vs)))
        return s + "</div></div>"

    main_ts = [t for t in range(2, 7)]
    hi_ts = sorted(t for (t, v) in cells if t >= 7)
    nrows = len(rows)
    nver = sum(1 for r in rows if r["tier"] == "VERIFIED")
    narr = len(arrays)
    nopt = sum(c["nopt"] for c in cells.values())
    look = {}
    for (t, v), c in cells.items():
        look["%d-%d" % (t, v)] = dict(r=[[x["k1"], x["N"], x["opt_from"] or 0, 1 if x["verified"] else 0] for x in c["rungs"]],
                                      f=[[r[2], r[3], r[4]] for r in R.LB.get((t, v), ())],
                                      s=[len(c["rungs"]), c["nver"], c["nopt"], c["nnew"], c["kmax"], c["rungs"][0]["N"], c["rungs"][0]["k1"], c["last"], c["kmin"]],
                                      p=h0(cell_path(t, v)))
    jsonld = json.dumps({"@context": "https://schema.org", "@type": "Dataset", "@id": BASE + "#dataset",
                         "name": "Covering Array Tools: best known covering arrays CA(N; t, k, v)",
                         "alternateName": ["covering array table", "ca-tools table"],
                         "description": "Best known sizes of covering arrays CA(N; t, k, v) for strengths 2 to 6 with up to 25 symbols and binary arrays at strengths 7 to 10, with proven lower bounds, credit, construction, published sources and checked arrays to download. %d entries and %d arrays to download." % (nrows, narr),
                         "url": BASE, "sameAs": REPO_URL, "identifier": "https://doi.org/" + DOI,
                         "keywords": ["covering arrays", "covering array number", "CAN(t,k,v)", "covering array table", "combinatorial testing"],
                         "creator": {"@type": "Person", "name": "Christopher Smolen"},
                         "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True, "dateModified": site.date,
                         "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": RAW + "table/ca_table.csv"}]},
                        ensure_ascii=False).replace("</", "<\\/")
    home = ('<div class=hero id=lookup><div class=in><div><h1>Best known covering arrays, with evidence.</h1>'
            '<p>Every entry names who built it or where it comes from and how it was built, and most name the published work they build on. Verified entries say where to get the checked array (a file to download, a public deposit, or the certificate that builds it) or that its file is no longer stored. '
            'Proven lower bounds sit beside every size. The table grows by pull request and rebuilds on every merge.</p></div>'
            '<form class=look onsubmit="return look()"><h2>Look up a size</h2><div class=lf><span><label for=lt>strength t</label><input id=lt value=3 inputmode=numeric></span>'
            '<span><label for=lv>symbols v</label><input id=lv value=3 inputmode=numeric></span><span><label for=lk>columns k</label><input id=lk value=6 inputmode=numeric></span>'
            '<button>Find</button></div><div class=ans id=ans role=status aria-live=polite><span class=mute>Enter t, v and k, then Find.</span></div></form></div></div>'
            '<div class=hstats><span></span><div><b class=num>%s</b><span>entries</span></div><div><b class=num>%s</b><span>verified entries</span></div>'
            '<div><b class=num>%s</b><span>arrays to download</span></div><div><b class=num>%s</b><span>optimal sizes</span></div>'
            '<div><b>2 to 6</b><span>strengths, v to 25</span></div><div><b>7 to 10</b><span>strengths, binary</span></div></div>'
            '<main class=wrapw><div class="key top">%s<span>tile: k reached, sizes, verified sizes, optimal sizes, month of last change</span></div>%s%s%s</main>'
            '<aside class=panel id=panel role=dialog aria-labelledby=pt><div class=hd><span id=pl></span><button class=x id=px onclick="closeP()" aria-label="Close summary">&times;</button></div>'
            '<h2 class=big id=pt tabindex=-1></h2><p class=nm id=pn></p><dl><dt>sizes</dt><dd id=p0></dd><dt>verified</dt><dd id=p1></dd><dt>optimal</dt><dd id=p2></dd>'
            '<dt><a id=p3a href="%s#new-since-the-first-release">new since the first release</a></dt><dd id=p3></dd><dt>columns covered</dt><dd id=p4></dd><dt>first size</dt><dd id=p5></dd></dl><a class=go id=pgo></a></aside>') % (
        format(nrows, ","), format(nver, ","), format(narr, ","), format(nopt, ","),
        "".join('<span><i class=%s></i>%s</span>' % kv for kv in [("f4", "all sizes verified"), ("f3", "mostly verified"), ("f2", "partly verified"), ("f1", "a few verified"), ("f0", "cited only")]),
        block(main_ts, list(range(2, 14)), "alphabets 2 to 13"), block(main_ts, list(range(14, 26)), "alphabets 14 to 25"),
        block(hi_ts, [2], "binary, strengths 7 to 10") if hi_ts else "", h0("learn/"))
    script = ("<script>var D=%s;var cur=null;function fmt(n){return n.toLocaleString('en-US')}"
              "function openP(id){var c=D[id];if(!c)return;var p=id.split('-');document.querySelectorAll('.el.sel').forEach(function(e){e.classList.remove('sel')});"
              "if(cur===id){closeP();return}cur=id;document.querySelector('[data-tv=\"'+id+'\"]').classList.add('sel');var s=c.s;"
              "document.getElementById('pl').textContent='last change '+s[7];document.getElementById('pt').textContent='t='+p[0]+' v='+p[1];"
              "document.getElementById('pn').textContent='Strength '+p[0]+' covering arrays on '+p[1]+' symbols';"
              "document.getElementById('p0').textContent=fmt(s[0]);document.getElementById('p1').textContent=fmt(s[1]);document.getElementById('p2').textContent=fmt(s[2]);"
              "document.getElementById('p3').textContent=fmt(s[3]);document.getElementById('p3a').href=c.p+'#new';document.getElementById('p4').textContent=s[8]+' to '+fmt(s[4]);"
              "document.getElementById('p5').textContent='CA('+fmt(s[5])+'; '+p[0]+', '+s[6]+', '+p[1]+')';var g=document.getElementById('pgo');g.href=c.p;g.textContent='Open t='+p[0]+' v='+p[1];"
              "document.getElementById('panel').classList.add('open');document.getElementById('pt').focus()}"
              "var last=null;function closeP(){if(last)last.focus();cur=null;document.getElementById('panel').classList.remove('open');document.querySelectorAll('.el.sel').forEach(function(e){e.classList.remove('sel')})}"
              "document.querySelectorAll('.el[data-tv]').forEach(function(e){e.addEventListener('click',function(ev){ev.preventDefault();last=e;openP(e.dataset.tv)})});"
              "document.addEventListener('keydown',function(ev){if(ev.key=='Escape'&&cur)closeP()});"
              "document.addEventListener('click',function(ev){if(cur&&!ev.target.closest('#panel')&&!ev.target.closest('.el[data-tv]')){last=null;closeP()}});"
              "function flash(a){a.classList.remove('hit');void a.offsetWidth;a.classList.add('hit')}"
              "function say(a,m){a.innerHTML='<span class=mute>'+m+'</span>';flash(a);return false}"
              "function look(){var tv=document.getElementById('lt').value.trim(),vv=document.getElementById('lv').value.trim(),kv=document.getElementById('lk').value.trim(),a=document.getElementById('ans');"
              "if(!/^\\d+$/.test(tv)||!/^\\d+$/.test(vv)||!/^\\d+$/.test(kv))return say(a,'Enter whole numbers for t, v and k.');"
              "var t=+tv,v=+vv,k=+kv;if(k<t)return say(a,'k must be at least t: an array of strength '+t+' needs at least '+t+' columns.');"
              "var c=D[t+'-'+v];if(!c)return say(a,'The table has no entries for t = '+t+' and v = '+v+'.');"
              "var r=null;for(var i=0;i<c.r.length;i++){if(c.r[i][0]>=k){r=c.r[i];break}}"
              "if(!r)return say(a,'The table covers k up to '+fmt(c.s[4])+' for t = '+t+' and v = '+v+'.');"
              "var f=null;for(var j=0;j<c.f.length;j++){if(c.f[j][0]<=k&&k<=c.f[j][1]){f=c.f[j][2]}}"
              "var op=r[2]&&k>=r[2];if(op)f=r[1];a.innerHTML='CAN('+t+', '+fmt(k)+', '+v+') '+(op?'= ':'&le; ')+'<b>'+fmt(r[1])+'</b> '+(op?'<span class=\"tag opt\">optimal</span>':(r[3]?'<span class=\"tag ver\">verified</span>':'<span class=\"tag lit\">cited</span>'))"
              "+'<br><span class=mute>'+(f?'Lower bound '+fmt(f)+'. ':'')+'</span><a href=\"size/?t='+t+'&k='+k+'&v='+v+'\">Open this size</a>';flash(a);return false}</script>") % json.dumps(look, separators=(",", ":"))
    lbmap = {key: val["f"] for key, val in look.items()}
    site.write("assets/lb.json", json.dumps(lbmap, separators=(",", ":")), False)
    sjs = r"""<script>(function(){var R='../',P=new URLSearchParams(location.search),t=+P.get('t'),k=+P.get('k'),v=+P.get('v'),out=document.getElementById('sz'),lb=null;
['st','sk','sv'].forEach(function(id,i){var x=[t,k,v][i];if(x)document.getElementById(id).value=x});
function F(n){return n==null?'':(+n).toLocaleString('en-US')}
function E(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function U(a,b,c){return '?t='+a+'&k='+b+'&v='+c}
function J(u){return fetch(R+u).then(function(r){if(!r.ok)throw 0;return r.json()})}
function rung(d,kk){for(var i=0;i<d.rungs.length;i++){var x=d.rungs[i];if(x.k_from<=kk&&kk<=x.k_to)return x}return null}
function floorAt(tt,vv,kk,x){var f=lb&&lb[tt+'-'+vv],b=null;if(f)for(var i=0;i<f.length;i++)if(f[i][0]<=kk&&kk<=f[i][1])b=f[i][2];var a=x&&x.floor;return b!=null&&(a==null||b>=a)?[b,1]:[a,0]}
function say(h){out.innerHTML='<p class=mute>'+h+'</p>'}
if(!t||!k||!v){say('Enter t, k and v above, then Find.');return}
if(k<t){say('k must be at least t: an array of strength '+t+' needs at least '+t+' columns.');return}
document.title='CAN('+t+', '+F(k)+', '+v+'): best known covering array size';
J('assets/lb.json').catch(function(){return null}).then(function(l){lb=l;return J('t'+t+'/v'+v+'.json')}).then(function(d){
var x=rung(d,k);if(!x){say('The table has t = '+t+' and v = '+v+' for k up to '+F(d.rungs[d.rungs.length-1].k_to)+'. <a href="'+R+'t'+t+'/v'+v+'/">Open the table for t='+t+' v='+v+'</a>.');return}
var fl=floorAt(t,v,k,x),op=x.optimal_from&&k>=x.optimal_from,gap=fl[0]!=null?x.N-fl[0]:null;
var tag=op?'<span class="tag opt">optimal</span>':(x.status=='cited'?'<span class="tag lit">cited</span>':'<span class="tag ver">verified</span>');
var bo=(x.builds_on||[]).map(function(id,i){return '<a href="'+R+'library/'+id+'/">'+E((x.builds_on_names||[])[i]||id)+'</a>'}).concat((x.own_methods||[]).map(function(m){return '<a href="'+E(m.url)+'">'+E(m.label)+'</a>'})).join(', ');
var arr=x.array_page?'<a href="'+x.array_page+'">CA('+F(x.N)+'; '+t+', '+F(x.k_to)+', '+v+')</a>'+(x.k_to>k?' <span class=mute>(take any '+F(k)+' of its columns)</span>':''):(x.family?'<a href="'+R+x.family_page+'">'+E(x.family)+'</a> <span class=mute>(family on file, expands to the array)</span>':'<span class=mute>none on file</span>');
var h='<div class=szh><div><p class=crumb><a href="'+R+'t'+t+'/v'+v+'/">t='+t+' v='+v+'</a> / k = '+F(k)+'</p><h1>CAN('+t+', '+F(k)+', '+v+') '+(op?'=':'&le;')+' '+F(x.N)+'</h1>'
+'<p>'+tag+' The smallest known covering array of strength '+t+' on '+F(k)+' columns with '+v+' symbols has '+F(x.N)+' rows.</p></div></div>'
+'<div class=szg><dl class=szd><dt>best known size</dt><dd>'+F(x.N)+' rows, for every k from '+F(x.k_from)+' to '+F(x.k_to)+'</dd>'
+'<dt>lower bound</dt><dd>'+(fl[0]!=null?(fl[1]?'':'at least ')+F(fl[0])+(gap!=null?', gap '+F(gap):''):'not on record')+'</dd>'
+'<dt>earliest known source</dt><dd>'+E(x.first_reached_by||'')+'</dd><dt>construction</dt><dd>'+E(x.construction||'')+(bo?'<br><span class=mute>builds on</span> '+bo:'')+'</dd>'
+'<dt>array</dt><dd>'+arr+(x.array_by?'<br><span class=mute>'+E(x.array_by)+'</span>':'')+'</dd></dl>'
+'<div><h2>Neighbouring sizes</h2><div class=nb id=nb></div><p class=mute style="font-size:.85rem;margin-top:14px"><a href="'+R+'t'+t+'/v'+v+'/#k'+x.k_to+'">See this size in the table</a></p></div></div>';
var cut=h.indexOf('<div class=szg>');document.getElementById('szhead').innerHTML=h.slice(0,cut);out.innerHTML=h.slice(cut);
var nb=[['k - 1',t,k-1,v],['k + 1',t,k+1,v],['t - 1',t-1,k,v],['t + 1',t+1,k,v],['v - 1',t,k,v-1],['v + 1',t,k,v+1]].filter(function(n){return n[1]>=2&&n[3]>=2&&n[2]>=n[1]});
var box=document.getElementById('nb');box.innerHTML=nb.map(function(n,i){return '<a id=nb'+i+' href="'+U(n[1],n[2],n[3])+'"><span>'+n[0]+'</span><b>CAN('+n[1]+', '+F(n[2])+', '+n[3]+')</b><i>&nbsp;</i></a>'}).join('');
nb.forEach(function(n,i){J('t'+n[1]+'/v'+n[3]+'.json').then(function(dd){var y=rung(dd,n[2]);document.querySelector('#nb'+i+' i').textContent=y?'≤ '+F(y.N):'not in the table'}).catch(function(){document.querySelector('#nb'+i+' i').textContent='not in the table'})})
}).catch(function(){say('The table has no entries for t = '+t+' and v = '+v+'.')})})()</script>"""
    sbody = ('<main class=wrapw><div class=sztop><div id=szhead></div><form class="look szf" action="./" method=get><h2>Look up a size</h2><div class=lf><span><label for=st>strength t</label><input id=st name=t inputmode=numeric></span>'
             '<span><label for=sk>columns k</label><input id=sk name=k inputmode=numeric></span><span><label for=sv>symbols v</label><input id=sv name=v inputmode=numeric></span><button>Find</button></div></form></div>'
             '<div id=sz aria-live=polite></div></main>')
    site.page("size/index.html", "Look up a covering array size CAN(t, k, v)", "The best known size, lower bound, credit and array for any strength t, columns k and symbols v in the covering array table.", sbody, "Table", None, sjs)

    site.page("index.html", "Covering Array Tools: best known covering arrays, with evidence",
              "Best known covering array sizes CA(N; t, k, v) with proven lower bounds, credit, construction and checked arrays to download.",
              home, "Table", jsonld, script)

    def rule_p(t, v, c, h):
        nd = sum(1 for k, _ in fdrv.get((t, v), []) if k <= c["kmax"])
        return ('<p class=mute style="font-size:.88rem">Sizes follow the table\'s <a href="%s#counting-rule">Colbourn rule</a>: cited and verified rows count.%s</p>' % (
            h("learn/"), (' The <a href="%stable/ca_frame.csv">frame file</a>, which also counts proven derived sizes, has a smaller N at %s of its steps in this range.' % (
                RAW, format(nd, ","))) if nd else ""))

    LBG = [("Every combination must appear", "A covering array needs at least v<sup>t</sup> rows, one for each combination.", ["R0"]),
           ("Fixing a symbol", "Fix one column to one symbol and the rows left over form a smaller array, so the lower bound for strength t comes from the lower bound for t minus 1.", ["R2"]),
           ("Values proven in papers", "Bounds proven in a published paper or a public preprint, by search or by proof. A bound from a preprint is marked preprint.", ["R5"]),
           ("Kleitman and Spencer", "The classical bounds for binary arrays, exact at strength 2.", ["R3", "R7", "R8"]),
           ("Counting set systems", "Bounds from how many columns a given number of rows can support.", ["R10", "R16", "R17"]),
           ("Strength 2 above v squared", "Strength 2 arrays on v &ge; 4 symbols need at least v<sup>2</sup>+3 rows once k is past v+1.", ["R12"]),
           ("No orthogonal array of index one", "When no perfect array exists at a size, the lower bound rises above it.", ["R13", "R14", "R15"]),
           ("Binary strength 3 stretches", "Extra rows forced at the ends of stretches of binary strength 3.", ["R6"])]
    PUBLISHED_SNAPSHOTS = {"wagner-colbourn-simos-2022-cphfs"}

    def fr_here(row):
        """The 'first reached here' note: only for an array submitted here whose credit names no
        earlier work for the size. Not for collection rows (NIST S4, Dwyer S5, CAs data S6), rows
        whose credit gives the size to a paper, or submissions of published data."""
        if row is not None and row.get("source_id") == "S1" and not (row.get("builds_on") or "").strip():
            return "as of Colbourn's 2024 table; the original source of this size is not recorded"
        if row is None or row.get("tier") == "CITED" or row.get("source_id") in ("S4", "S5", "S6"):
            return ""
        notes = row.get("notes") or ""
        snap = row.get("snapshot_id") or ""
        if "the size" in notes or snap in PUBLISHED_SNAPSHOTS or snap.startswith(("doi:", "arXiv:")):
            return ""
        return "first public here, %s; no earlier source known" % ((row.get("entered") or "")[:4] or "date not recorded")

    lb_slug = lambda name: "rule-" + "-".join(re.sub(r"[^a-z0-9]+", " ", name.lower()).split())
    rule_grp = {r: (i + 1, name) for i, (name, _, rs) in enumerate(LBG) for r in rs}

    def lb_sup(t, k, v, h):
        g = rule_grp.get(lower_bounds.lower_bound(t, k, v)[1])
        if not g:
            return ""
        pre = ('<sup class=lbr><a href="%s#preprint" title="A bound from a public preprint, not yet published in a journal">preprint</a></sup>' % h("bounds/")
               if lower_bounds.status(t, k, v) == "preprint" else "")
        return '<sup class=lbr><a href="%s#%s" title="Lower bound: %s">%s</a></sup>%s' % (h("bounds/"), lb_slug(g[1]), E(g[1]), "abcdefghij"[g[0] - 1], pre)

    for (t, v), c in cells.items():
        path = cell_path(t, v) + "index.html"
        d = 2
        h = lambda p, d=d: site.href(d, p)
        trs = []
        for x in c["rungs"]:
            gap = x["N"] - x["floor"] if x["floor"] is not None else None
            lbt = (format(x["floor"], ",") + lb_sup(t, x["k0"], v, h)) if x["floor"] is not None else ""
            gpt = format(gap, ",") if gap is not None else ""
            if x["floor"] is not None and x["floor_k_to"] is not None and x["floor_k_to"] != x["floor"]:
                lbt = "%s%s to %s%s" % (format(x["floor"], ","), lb_sup(t, x["k0"], v, h), format(x["floor_k_to"], ","), lb_sup(t, x["k1"], v, h))
                gpt = "%s to %s" % (format(x["N"] - x["floor_k_to"], ","), format(gap, ","))
            if x["closed"]:
                status = '<span class="tag opt">optimal</span>'
            elif x["opt_from"] is not None:
                status = '<span class="tag opt">optimal at k = %s</span>' % (format(x["k1"], ",") if x["opt_from"] == x["k1"] else "%s to %s" % (format(x["opt_from"], ","), format(x["k1"], ",")))
            elif x["verified"]:
                status = '<span class="tag ver">verified</span>'
            else:
                status = '<span class="tag lit">cited</span>'
            if x["disputed"]:
                status += '<a class="tag dis" href="%s#disputed">disputed</a>' % h("learn/")
            bo = ", ".join('<a href="%s">%s</a>' % (h(ref_path(i)), E(R.ref_label(i))) for i in x["builds_on"])
            bo = ", ".join(([bo] if bo else []) + ['<a href="%s">%s</a>' % (E(u), E(w)) for w, u in x["own"]])
            arr = ('<a href="%s">%s</a>' % (h(array_path[x["sha"]]), ca(x["N"], t, x["k1"], v))) if x["sha"] else (
                ('<a href="%s">construction certificate</a><span class=sub>builds the array; checked exactly; rebuild it yourself</span>' % h(cons_path[x["ccert"]])) if x["ccert"] else
                ('<span class=mute>checked; file no longer stored</span><span class=sub><a href="%stable/withdrawn_files.csv">why</a></span>' % RAW) if x["gone"] else '<span class=mute>none on file</span>')
            also = sorted((int(m["k"]), m["sha256"]) for m in arrays if int(m["t"]) == t and int(m["v"]) == v and int(m["N"]) == x["N"]
                          and x["k0"] <= int(m["k"]) <= x["k1"] and m["sha256"] != x["sha"] and m["sha256"] in array_path)
            if also:
                arr += '<span class="sub also">also on file: %s</span>' % ", ".join('<a href="%s">%s</a>' % (h(array_path[s2]), ca(x["N"], t, k2, v)) for k2, s2 in also)
            kr = format(x["k1"], ",") if x["k0"] == x["k1"] else "%s to %s" % (format(x["k0"], ","), format(x["k1"], ","))
            con = x["construction"]
            key = h("learn/") + "#colbourn-labels"
            if x["row"].get("source_id") == "S1" and con:
                con_h = '<a class=ck href="%s">%s</a>' % (key, E(con))
            else:
                con_h = E(con)
            if x["sha"] and con and x["row"].get("tier") == "VERIFIED" and x["row"].get("source_id") != "S1":
                con_h = '<span class=sub>array on file</span>' + con_h

            def rb_html(p):
                fh = fr_here(p[2])
                return rb_html0(p) + ('<span class=sub>%s</span>' % fh if fh else "")

            def rb_html0(p):
                rb, rrefs = p[3]
                if rb:
                    return ('<a class=ck href="%s">%s</a>' % (key, E(rb))) if p[2].get("source_id") == "S1" else E(rb)
                return " ".join('<span class=rbi><a href="%s">%s</a>%s</span>' % (h(ref_path(i)), E(R.ref_label(i)), "," if j < len(rrefs) - 1 else "") for j, i in enumerate(rrefs))
            ps = x["pieces"]
            rbh = rb_html(ps[0]) if len(ps) == 1 else "".join('<span class=sub>%s</span>%s' % (
                "k = " + format(p[0], ",") if p[0] == p[1] else "k = %s to %s" % (format(p[0], ","), format(p[1], ",")), rb_html(p)) for p in ps)
            if x["sha"]:
                arr += '<span class=sub>%s</span>' % E(array_by_text(R, x["row"]))
            cf = x["cert"]
            if cf and x["sha"]:
                arr += '<span class=sub>family: <a href="%s">%s</a></span>' % (h("cphf/t%d/q%d/" % (cf["t"], cf["q"])), E(cf["family"]))
            elif cf:
                arr = '<a href="%s">%s</a><span class=sub>family on file, <a href="%s">rebuild it yourself</a></span>%s' % (
                    h("cphf/t%d/q%d/" % (cf["t"], cf["q"])), E(cf["family"]), h(next(v for kk, v in cphf_path.items() if kk[0] == cf["file"] and (kk[1] == cf["sha"] or not cf["sha"]))), ('<span class=sub>%s</span>' % E(array_by_text(R, x["cert_row"]))) if R.credit_of(x["cert_row"]) else "")
            trs.append('<tr id="k%d" class="%s" data-f="%s"><td class=n>%s</td><td class="n big">%s</td><td class=n>%s</td><td class=n>%s</td><td>%s</td>'
                       '<td class=rb>%s</td><td>%s%s</td><td class=a>%s</td></tr>' % (
                           x["k1"], "closed" if x["closed"] else "", " ".join(["all"] + (["arr"] if (x["sha"] or x["cert"] or x["ccert"]) else []) + (["ver"] if x["verified"] else []) + (["opt"] if x["opt_from"] is not None else []) + (["new"] if x["new"] else [])), kr, format(x["N"], ","), lbt,
                           gpt, status, rbh,
                           con_h, ('<span class=sub>builds on %s</span>' % bo) if bo else "", arr))
        body = ('<div class=pageh><div class=in><div><p class=crumb><a href="%s">Table</a> / t=%d v=%d</p><h1>t=%d v=%d</h1>'
                '<p>Strength %d covering arrays on %d symbols. The smallest known number of rows N for every k up to %s, with the proven lower bound beside it. The small letter beside a lower bound names the rule that proves it, listed on the lower bounds page.</p><p class=mute style="font-size:.88rem">The earliest known source is the earliest public record of each size the table knows of: a paper, a preprint, a table or a submission here. An earlier one may exist. Corrections are welcome by <a href="%s/issues">issue</a> or email.</p>%s</div>'
                '<div class=btns><a href="%s">JSON</a><a href="%s">CSV</a><a class=d href="https://doi.org/%s">Cite</a></div></div></div>'
                '<div class=stats><div><b class=num>%d</b><span>sizes</span></div><div><b class=num>%d</b><span>verified</span></div>'
                '<div><b class=num>%d</b><span>optimal</span></div><div><b class=num>%d</b><span><a href="%s">new since the first release</a></span></div>'
                '<div><b class=num>%s</b><span>last change</span></div></div>'
                '<main class=wrapw><div class=chips role=group aria-label="Show"><span class=l>Show</span><button type=button data-f=all aria-pressed=true>All sizes</button><button type=button data-f=arr aria-pressed=false>With an array on file</button><button type=button data-f=ver aria-pressed=false>Verified</button><button type=button data-f=opt aria-pressed=false>Optimal</button><button type=button data-f=new aria-pressed=false>New since the first release</button><a class=q href="%s" title="What counts as new">?</a><span class=mute id=fn aria-live=polite></span></div>'
                '<div class=fbar id=fbar hidden><span id=fbt></span><button type=button id=fball>Show all sizes</button></div>'
                '<table class=lg><thead><tr><th class=n>k</th><th class=n>best N</th><th class=n>lower bound</th><th class=n>gap</th><th>status</th>'
                '<th>earliest known source</th><th>construction</th><th>array</th></tr></thead><tbody>%s</tbody></table></main>') % (
            h(""), t, v, t, v, t, v, format(c["kmax"], ","), REPO_URL, rule_p(t, v, c, h), h("t%d/v%d.json" % (t, v)), h("t%d/v%d.csv" % (t, v)), DOI,
            len(c["rungs"]), c["nver"], c["nopt"], c["nnew"], "#new", c["last"], h("learn/") + "#new-since-the-first-release", "".join(trs))
        cld = json.dumps({"@context": "https://schema.org", "@type": "Dataset",
                          "name": "CAN(t, k, v) best known covering array sizes, t=%d v=%d" % (t, v),
                          "description": "Best known sizes N of covering arrays CA(N; %d, k, %d) for k up to %s, with proven lower bounds, credit, construction and the sha256 of each stored array." % (t, v, format(c["kmax"], ",")),
                          "url": BASE + path[:-len("index.html")], "identifier": "https://doi.org/" + DOI,
                          "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
                          "creator": {"@type": "Person", "name": "Christopher Smolen"}, "dateModified": c["last"][:10],
                          "isPartOf": {"@id": BASE + "#dataset"},
                          "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": BASE + "t%d/v%d.json" % (t, v)},
                                           {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": BASE + "t%d/v%d.csv" % (t, v)}]}, ensure_ascii=False)
        site.page(path, "CAN(%d, k, %d): strength %d covering arrays on %d symbols" % (t, v, t, v),
                  "Best known covering array sizes CA(N; %d, k, %d) for k up to %s, with lower bounds, credit and arrays." % (t, v, format(c["kmax"], ",")), body, "Table", cld, KHASH)
        recs = [dict(k_from=x["k0"], k_to=x["k1"], N=x["N"], floor=x["floor"], floor_k_to=x["floor_k_to"], optimal_from=x["opt_from"],
                     status="optimal" if x["closed"] else ("verified" if x["verified"] else "cited"),
                     credit=x["credit"], construction=x["construction"], builds_on=x["builds_on"], array_sha256=x["sha"],
                     array_page=(BASE + array_path[x["sha"]]) if x["sha"] else "",
                     first_reached_by="; ".join(((("k = %d: " % p[0] if p[0] == p[1] else "k = %d to %d: " % (p[0], p[1])) if len(x["pieces"]) > 1 else "") + (p[3][0] or ", ".join(R.ref_label(i) for i in p[3][1])) + (" (%s)" % fr_here(p[2]) if fr_here(p[2]) else "")) for p in x["pieces"]),
                     builds_on_names=[R.ref_label(i) for i in x["builds_on"]],
                     own_methods=[dict(label=w, url=u) for w, u in x["own"]],
                     disputed=x["disputed"],
                     array_by=array_by_text(R, x["row"]) if x["sha"] else ((array_by_text(R, x["cert_row"]) if R.credit_of(x["cert_row"]) else "") if x["cert"] else ""),
                     family=x["cert"]["family"] if x["cert"] else "", family_page=("cphf/t%d/q%d/" % (x["cert"]["t"], x["cert"]["q"])) if x["cert"] else "") for x in c["rungs"]]
        site.write("t%d/v%d.json" % (t, v), json.dumps(dict(t=t, v=v, source=REPO_URL, doi=DOI, counting_rule="Colbourn rule, table/CONVENTIONS.md section 4: CITED and VERIFIED rows count", rungs=recs), ensure_ascii=False, indent=1), False)
        with open(os.path.join(a.out, "t%d/v%d.csv" % (t, v)), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["t", "v", "k_from", "k_to", "N", "floor", "floor_k_to", "optimal_from", "status", "credit", "construction", "builds_on", "array_sha256", "first_reached_by"])
            for x in recs:
                w.writerow([t, v, x["k_from"], x["k_to"], x["N"], x["floor"] if x["floor"] is not None else "", x["floor_k_to"] if x["floor_k_to"] is not None else "", x["optimal_from"] or "", x["status"], x["credit"], x["construction"], ";".join(x["builds_on"]), x["array_sha256"], x["first_reached_by"]])

    for sha, path in array_path.items():
        m = man[sha]
        t, v, k, n = int(m["t"]), int(m["v"]), int(m["k"]), int(m["N"])
        rs = sorted(by_sha.get(sha, []), key=lambda r: r["source_id"] != "S8")
        r = rs[0] if rs else None
        d = path.count("/")
        h = lambda p, d=d: site.href(d, p)
        f = R.floor_at(t, v, k)
        lbk = lower_bounds.lower_bound(t, k, v)
        closed = lbk[0] == n
        con = pub(R.page_text(R.construction_of(r))) if r else ""
        bo = [i for i in ((r.get("builds_on") or "").split(";") if r else []) if i in R.REFS]
        fn = m["file"]
        loc = (m.get("location") or "").strip()
        if loc.startswith("http") and m.get("member"):
            dl = loc.split("::")[0]
            dll = "Download the deposit archive"
        elif loc.startswith("http"):
            dl = loc.split("::")[0]
            dll = "Download " + fn
        elif sha in ext:
            dl = ext[sha].split("::")[0]
            dll = "Download from the deposit"
        else:
            dl = RAW + "table/arrays/" + fn
            dll = "Download " + fn
        preview = ""
        fp = os.path.join(tdir, "arrays", fn)
        if previewable(m) and os.path.exists(fp):
            lines = [l.rstrip("\n") for l in open(fp, encoding="utf-8")][:80]
            preview = "\n".join("%3d  %s" % (i + 1, l if len(l) < 160 else l[:158] + " …") for i, l in enumerate(lines))
            if n > 80:
                preview += "\n     %d more rows in the file" % (n - 80)
        refs = "".join('<li><a href="%s">%s</a>%s</li>' % (h(ref_path(i)), E(R.REFS[i]["reference"]),
                                                         ((' <a href="https://arxiv.org/abs/%s">%s</a>' % (R.REFS[i]["doi"][6:], R.REFS[i]["doi"])) if R.REFS[i]["doi"].lower().startswith("arxiv:") else (' report %s' % E(R.REFS[i]["doi"][7:])) if R.REFS[i]["doi"].lower().startswith("report:") else (' <a href="https://doi.org/%s">doi:%s</a>' % (R.REFS[i]["doi"], R.REFS[i]["doi"]))) if R.REFS[i].get("doi") else "") for i in bo)
        refs += "".join('<li><a href="%s">%s</a></li>' % (E(u), E(w)) for w, u in own_methods(r))
        tag = '<span class="tag opt">optimal</span>' if closed else '<span class="tag ver">verified</span>'
        rung = next((x for x in cells[(t, v)]["rungs"] if x["k0"] <= k <= x["k1"]), None) if (t, v) in cells else None
        if rung is None:
            stxt = "beyond the table's range for t=%d v=%d" % (t, v)
        elif n <= rung["N"]:
            stxt = "best known" if rung["sha"] == sha or n < rung["N"] else "ties best known"
        else:
            stxt = 'above best known (best is %s, <a href="%s">see the table row</a>)' % (format(rung["N"], ","), h(row_path(t, v, k)))
        stc[stxt.split(" (")[0]] += 1
        bb = array_by_text(R, r) if r else ""
        full = (pub(R.credit_of(r)) or source_name(r)) if r else ""
        if bb.startswith("built by "):
            by_dd = "<dt>built by</dt><dd>%s</dd>" % E(bb[9:]) + ("<dt>credit</dt><dd>%s</dd>" % E(full) if full != bb[9:] else "")
        else:
            by_dd = "<dt>%s</dt><dd>%s</dd>" % ("credit" if R.credit_of(r) else "from", E(full)) if r else ""
        ent = r["entered"] if r else ""
        sl = maint_slug(r)
        if sl:
            ent += ', by %s, the table\'s maintainer (submission <a href="%s/tree/main/submissions/%s">%s</a>)' % (
                MAINTAINER, REPO_URL, E(sl), E(sl))
        fr_dd = ""
        cf = cert_of(r)
        if cf:
            fr_dd += '<dt>family</dt><dd><a href="%s">%s</a>, <a href="%s">certificate</a></dd>' % (h("cphf/t%d/q%d/" % (cf["t"], cf["q"])), E(cf["family"]), fam_url(cf["file"]))
        if rung is not None and n == rung["N"]:
            pc = next(p for p in rung["pieces"] if p[0] <= k <= p[1])
            rb, rrefs = pc[3]
            fh = fr_here(pc[2])
            fr_dd += "<dt>earliest known source of the size</dt><dd>%s%s</dd>" % ((E(rb) if rb else " ".join('<span class=rbi><a href="%s">%s</a>%s</span>' % (h(ref_path(i)), E(R.ref_label(i)), "," if j < len(rrefs) - 1 else "") for j, i in enumerate(rrefs))), ('<span class=sub>%s</span>' % fh if fh else ""))
        unpack = ("unzip %s %s\n" % (os.path.basename(loc.split("::")[0]), m["member"])) if m.get("member") else ("gunzip %s\n" % fn) if fn.endswith(".gz") else ""
        afile = m["member"] if m.get("member") else fn[:-3] if fn.endswith(".gz") else fn
        work = n * math.comb(k, t)
        pyl = "python3 ca_verify.py %s %d %d" % (afile, t, v)
        cl = "cc -O3 -pthread -o ca_verify ca_verify.c\n./ca_verify %s %d %d" % (afile, t, v)
        what = "It looks at every set of %d columns and confirms each one shows all %s combinations of the %d symbols." % (t, format(v ** t, ","), v)
        if work <= PY_LIMIT:
            how = ('<p>Download the array and the checker <a href="%sca_verify.py">ca_verify.py</a>, which needs only Python. %s</p>' % (RAW, what))
            code = unpack + pyl
            alt = ' For large arrays the faster C checker <a href="%sca_verify.c">ca_verify.c</a> gives the same answer.' % RAW
        else:
            how = ('<p>Download the array and the C checker <a href="%sca_verify.c">ca_verify.c</a>, which needs a C compiler (cc or gcc on Linux, the command line tools of Xcode on a Mac). %s</p>' % (RAW, what))
            code = unpack + cl
            alt = ' The Python checker <a href="%sca_verify.py">ca_verify.py</a> gives the same answer but takes far longer.' % RAW
            csec = work / C_RATE
            if csec > 3600:
                alt += (' On one core this check takes %s. It runs on 4 threads by default (set the number after v, up to 64), '
                        'and it splits across computers: run <span class=mono>./ca_verify %s %d %d 4 0/8</span> through <span class=mono>7/8</span>, and the array is a covering array when all eight print VERIFIED.') % (human_time(csec), afile, t, v)
        rebuild = ""
        cf_sha = cons_page.get(sha) or cphf_page.get(sha)
        if cf_sha:
            if work > PY_LIMIT and work / C_RATE > 86400:
                how = ('<p>Checking every set of %d columns of this array directly takes %s on one core, so the table checked it through its certificate, a short recipe that builds it. '
                       '<a href="%s"><b>Rebuild it from the certificate and check it</b></a>, which is a small fraction of the work.</p><p>To check the array itself anyway, download it and the C checker <a href="%sca_verify.c">ca_verify.c</a>.</p>') % (t, human_time(work / C_RATE), h(cf_sha), RAW)
                alt = alt.replace(' On one core this check takes %s.' % human_time(work / C_RATE), '')
            else:
                rebuild = ' This array also has a certificate: <a href="%s">rebuild it from the certificate and check that</a>.' % h(cf_sha)
        chk_html = ('<section class=chk id=check><div><h2>Verify this array</h2>%s</div>'
                    '<div><div class=code>%s</div><p class=mute>A correct array prints <span class=mono>VERIFIED: CA(N=%d; t=%d, k=%d, v=%d)</span>. '
                    'Anything missing is listed by column and value.%s%s</p></div></section>') % (how, E(code), n, t, k, v, alt, rebuild)
        body = ('<main class=wrapw><div class=arr><section><p class=crumb><a href="%s">Table</a> / <a href="%s">t=%d v=%d</a> / k = %s</p>'
                '<h1 style="font-size:2rem;margin:0 0 4px">%s %s</h1><p class=mute style="margin:0 0 20px">An array of %s rows and %s columns on %d symbols in which every %d columns show all %s combinations.</p>'
                '<dl>%s%s<dt>entered</dt><dd>%s</dd><dt>construction</dt><dd>%s</dd><dt>lower bound</dt><dd>%s</dd>'
                '<dt>verify stamp</dt><dd>%s</dd><dt>status</dt><dd>%s</dd></dl>%s</section>'
                '<aside><a class=dlb href="%s">%s</a><div class=dls><a href="%s">Table row</a><a href="%s">Verify it</a></div>'
                '<div class=sha>sha256 %s</div>%s</aside></div>%s</main>') % (
            h(""), h(cell_path(t, v)), t, v, format(k, ","), ca(n, t, k, v), tag, format(n, ","), format(k, ","), v, t, format(v ** t, ","),
            by_dd, fr_dd, ent, E(con), (format(f[4], ",") + ", " + E(pub(f[6])) + (" (preprint bound, not yet published)" if f[9:10] == ["preprint"] else "")) if f else format(lbk[0], ","),
            E(m["verify_stamp"]), stxt, ('<h2>Builds on</h2><ol>%s</ol>' % refs) if refs else "",
            dl, E(dll), h(row_path(t, v, k)), "#check", sha,
            ('<h2 style="font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);margin:24px 0 8px">The array</h2><div class=grid tabindex=0 role=region aria-label="The array, first rows">%s</div>' % E(preview)) if preview else "",
            chk_html)
        site.page(path + "index.html", "%s covering array" % ca(n, t, k, v),
                  "A verified covering array %s: %s rows, strength %d, %s columns, %d symbols, with credit, construction and download." % (ca(n, t, k, v), format(n, ","), t, format(k, ","), v),
                  body, "Table")

    CONS_NAMES = {"powercz-1": "Power construction (Colbourn and Zhou 2012, Theorem 2.2 with Lemma 2.3)",
                  "powercz-2": "Power construction with relabelled blocks (Colbourn and Zhou 2012)",
                  "fuse-1": "Fusing symbols (Colbourn, Kéri, Rivas Soriano and Schlage-Puchta 2010, Lemma 3.1)",
                  "cyclo-1": "Cyclotomy (Colbourn 2010), checked by its symmetry", "bush-1": "Bush orthogonal array (Bush 1952)",
                  "derive-1": "Derived array", "product-1": "Direct product", "product-ctj-1": "Product with constant rows (Colbourn and Torres-Jimenez 2013, Corollary 4.3)",
                  "sms51-1": "Shokri, Moura and Stevens, Theorem 5.1", "sms65-1": "Shokri, Moura and Stevens, Theorem 6.2",
                  "sm-xplication-1": "Shokri and Moura, x-plication", "roux-1": "Roux-type doubling (Martirosyan and Colbourn 2005, Corollary 2.2)",
                  "weightclass-1": "Weight classes, checked by their symmetry", "zerosum-1": "Zero-sum orthogonal array of index one"}

    def cert_page(path, title, kind_dd, dl_url, dl_label, sha_line, steps, intro, t, v, k, n, sha):
        d = path.count("/")
        h = lambda p, d=d: site.href(d, p)
        apage = array_path.get(sha)
        tgt = ('<a href="%s">%s</a>, the array page' % (h(apage), ca(n, t, k, v))) if apage else ('<a href="%s">%s</a>' % (h(row_path(t, v, k)), ca(n, t, k, v)))
        body = ('<main class=wrapw><div class=arr><section><p class=crumb><a href="%s">Table</a> / <a href="%s">t=%d v=%d</a> / k = %s / certificate</p>'
                '<h1 style="font-size:2rem;margin:0 0 4px">%s</h1><p class=mute style="margin:0 0 20px">A certificate: a short recipe that builds %s. '
                'The table checks the recipe exactly instead of storing the array, and anyone can do the same with the steps below.</p>'
                '<dl><dt>builds</dt><dd>%s</dd>%s</dl></section>'
                '<aside><a class=dlb href="%s">%s</a><div class=dls><a href="%s">Table row</a><a href="#check">How to rebuild it</a></div><div class=sha>%s</div></aside></div>'
                '<section class="chk one" id=check><div class=intro><h2>Rebuild and verify</h2><p>%s Run these in a terminal. They work on Linux and on a Mac with the command line tools of Xcode, where <code>sha256sum</code> is <code>shasum -a 256</code>.</p></div>'
                '<div>%s</div></section></main>') % (
            h(""), h(cell_path(t, v)), t, v, format(k, ","), E(title), ca(n, t, k, v), tgt, kind_dd, dl_url, E(dl_label), h(row_path(t, v, k)), sha_line, intro, steps_html(steps))
        site.page(path + "index.html", "%s: rebuild and verify" % title, "How to rebuild %s from its certificate and check it exactly." % ca(n, t, k, v), body, "Table")

    for x in cons_rows:
        t, v, k, n = int(x["t"]), int(x["v"]), int(x["k"]), int(x["N"])
        kind = CONS_NAMES.get(x["construction"], x["construction"])
        dd = ("<dt>construction</dt><dd>%s</dd><dt>the table's check</dt><dd>%s</dd>" % (E(kind), E(x["check"])) +
              ("<dt>how it works</dt><dd><a href=\"%s/blob/main/tools/CONSTRUCTION_CERT.md\">tools/CONSTRUCTION_CERT.md</a>, the theorem, its hypotheses and the proof the checker follows</dd>" % REPO_URL))
        cert_page(cons_path[x["file"]], "Construction certificate for " + ca(n, t, k, v), dd, RAW + "table/constructions/" + x["file"], "Download the certificate",
                  "array sha256 %s" % x["array_sha256"], cons_steps(x),
                  "The checker reads the certificate, checks each hypothesis of the theorem exactly, builds the array and compares its hash with the table's.", t, v, k, n, x["array_sha256"])
    for x in cert_rows:
        st = cphf_steps(x)
        if not st:
            continue
        t, v, k, n = int(x["t"]), int(x["v"]), int(x["k"]), int(x["N"])
        dd = ("<dt>family</dt><dd>%s, <a href=\"%s\">all families for t = %s, q = %s</a></dd><dt>expansion</dt><dd>%s</dd><dt>the table's check</dt><dd>%s</dd>"
              "<dt>how it works</dt><dd><a href=\"%s\">How entries are verified</a> walks through a small family by hand</dd>") % (
            E(x["family"]), site.href(cphf_path[(x["file"], x["array_sha256"], x["N"])].count("/"), "cphf/t%s/q%s/" % (re.match(r"CPHF\(\d+; \d+, (\d+), (\d+)\)", x["family"]).group(2), re.match(r"CPHF\(\d+; \d+, (\d+), (\d+)\)", x["family"]).group(1))),
            re.match(r"CPHF\(\d+; \d+, (\d+), (\d+)\)", x["family"]).group(2), re.match(r"CPHF\(\d+; \d+, (\d+), (\d+)\)", x["family"]).group(1),
            E(x["expansion"]), E(x["check"]), site.href(cphf_path[(x["file"], x["array_sha256"], x["N"])].count("/"), "learn/verified/#cphf"))
        cert_page(cphf_path[(x["file"], x["array_sha256"], x["N"])], x["family"] + " for " + ca(n, t, k, v), dd, fam_url(x["file"]), "Download the family",
                  "family sha256 %s" % x["family_sha256"] + (("<br>array sha256 %s" % x["array_sha256"]) if x["array_sha256"] else ""), st,
                  "The family is checked exactly, then expanded into the array, and both hashes are compared with the table's.", t, v, k, n, x["array_sha256"])

    use = collections.defaultdict(list)
    for r in rows:
        for i in (r.get("builds_on") or "").split(";"):
            if i in R.REFS:
                use[i].append(r)
    flo = collections.defaultdict(list)
    for r in lb:
        for i in set(filter(None, r[7].split(";"))):
            if i in R.REFS:
                flo[i].append(r)
    cards = []
    for rid in sorted(R.REFS, key=lambda i: (-len(use[i]), -len(flo[i]))):
        ref = R.REFS[rid]["reference"]
        au, rest = split_ref(ref)
        ti = title_of(rest)
        j = rest[len(ti) + 2:]
        jh = "Web page" if rid.startswith("web-") else "In proceedings" if j.startswith(("in:", "Proc. ")) else (re.split(r"\s\(\d{4}\)|:\d|\s\d+(?:-\d+)?(?:\(\d+\))?(?=[\s,(]|$)", j)[0].rstrip(" ,") or j)
        u = use[rid]
        na = len({x["array_sha256"] for x in u if x["array_sha256"]})
        cap = ", ".join(s for s in [("%s %s" % (format(len(u), ","), "entry" if len(u) == 1 else "entries")) if u else "", ("%d array%s" % (na, "" if na == 1 else "s")) if na else "",
                                     ("%d lower bound%s" % (len(flo[rid]), "" if len(flo[rid]) == 1 else "s")) if flo[rid] else ""] if s)
        doi = R.REFS[rid].get("doi") or ""
        cards.append(('<div data-s="%s">' % E(fold(" ".join([ti, au, jh, year_of(ref, rid), doi, rid])).lower(), quote=True)) + '<a class=pg href="%s"><div class=j>%s</div><h2>%s</h2><p class=au>%s</p><div class=ln>%s</div><div class=y><span>%s</span><span style="overflow:hidden;text-overflow:ellipsis">%s</span></div></a><p class=cap>%s</p></div>' % (
            site.href(1, ref_path(rid)), E(jh), E(ti), E(au), "<i></i>" * 7, year_of(ref, rid), E(("doi:" + doi) if doi and not doi.lower().startswith(("arxiv", "report:")) else ("report " + doi[7:]) if doi.lower().startswith("report:") else doi), cap))
        d = 2
        h = lambda p, d=d: site.href(d, p)
        prs = []
        for x in sorted(u, key=lambda r: (r["t"], r["v"], r["k"], r["N"]))[:400]:
            link = h(array_path[x["array_sha256"]]) if x["array_sha256"] in array_path else h(row_path(x["t"], x["v"], x["k"]))
            c2 = pub(R.page_text(R.construction_of(x) or ""))
            prs.append('<div class=pr><span><a href="%s">%s</a><span class=k>%s</span></span><span>%s</span><span class=c>%s</span></div>' % (
                link, ca(x["N"], x["t"], x["k"], x["v"]), TIER_WORD.get(x["tier"], x["tier"].lower()), E(c2), E(row_who(R, x))))
        more = ('<p class=lede>%s more entries build on it. The full list is in the table data.</p>' % format(len(u) - 400, ",")) if len(u) > 400 else ""
        fls = "".join('<div class=fl>CAN(%d, %s, %d) &ge; %s</div>' % (r[0], (format(r[2], ",") if r[2] == r[3] else "%s to %s" % (format(r[2], ","), format(r[3], ","))), r[1], format(r[4], ",")) for r in flo[rid])
        body = ('<main class=wrapw><div class=paper><p class=crumb><a href="%s">Library</a> / %s</p><div class=hd><div class=j>%s</div><h1>%s</h1><p class=au>%s</p>'
                '<div class=btns>%s</div></div>%s%s</div></main>') % (
            h("library/"), E(R.ref_label(rid)), E(j), E(ti), E(au),
            ('<span class=d>Report %s</span>' % E(doi[7:])) if doi.lower().startswith("report:") else ('<a class=d href="https://doi.org/%s">doi:%s</a>' % (doi, doi)) if doi and not doi.lower().startswith("arxiv") else ('<a class=d href="https://arxiv.org/abs/%s">%s</a>' % (doi.split(":", 1)[-1], doi) if doi else ""),
            ('<h2>In the table</h2><p class=lede>%s %s build on this paper.</p>%s%s' % (format(len(u), ","), "row" if len(u) == 1 else "rows", "".join(prs), more)) if u else "",
            ('<h2>Lower bounds that cite it</h2>%s' % fls) if fls else "")
        site.page(ref_path(rid) + "index.html", "%s, %s" % (ti, R.ref_label(rid)), "%s. What in the covering array table builds on it." % ref[:150], body, "Library")
    lib = ('<div class="pageh serifh"><div class=in><div><h1>Library</h1><p>Every paper the table rests on. Most entries link the paper, and the rest give the full reference. Each says what in the table is built on it. Open one to see those arrays and lower bounds.</p></div>'
           '<div class=lfind><label for=lq class=vh>Search the library</label><svg width="17" height="17" viewBox="0 0 17 17" aria-hidden="true"><circle cx="7" cy="7" r="5.5" fill="none" stroke="currentColor" stroke-width="1.9"/><path d="M11.2 11.2l4.3 4.3" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/></svg>'
           '<input id=lq type=search autocomplete=off spellcheck=false placeholder="Title, author, journal or year"><span id=ln class=mute aria-live=polite>%d papers</span></div></div></div>'
           '<main class=wrapw><div class=lib id=lib>%s</div><p class=lnone id=lnone hidden>No paper in the library matches that. If one is missing, <a href="mailto:%s">tell us</a>.</p></main>') % (len(cards), "".join(cards), CONTACT)
    lscript = ("<script>(function(){var q=document.getElementById('lq'),cs=document.querySelectorAll('#lib>div'),n=document.getElementById('ln'),z=document.getElementById('lnone'),all=cs.length;"
               "function f(){var t=q.value.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().split(/\\s+/).filter(Boolean),k=0;"
               "cs.forEach(function(c){var s=c.getAttribute('data-s'),on=t.every(function(w){return s.indexOf(w)>=0});c.hidden=!on;if(on)k++});"
               "n.textContent=t.length?k+' of '+all+' papers':all+' papers';z.hidden=k>0}q.addEventListener('input',f)})()</script>")
    site.page("library/index.html", "Library: the papers behind the covering array table", "Every paper the covering array table rests on, with the arrays and lower bounds built on each.", lib, "Library", None, lscript)

    people = {}

    def person(key, shown):
        p = people.get(key)
        if p is None:
            p = people[key] = dict(key=key, names=set(), rows=[], held=[], papers=[], floors=set())
        p["names"].add(shown)
        return p

    for rid in R.REFS:
        au, _ = split_ref(R.REFS[rid]["reference"])
        for n in filter(None, (x.strip() for x in re.split(r", | and ", au))):
            p = person(person_key(*name_parts(n)), n)
            if rid not in p["papers"]:
                p["papers"].append(rid)
    by_sur = collections.defaultdict(set)

    def index_names():
        by_sur.clear()
        for k in people:
            by_sur[k[0]].add(k)

    def resolve(n):
        f = fold(n).lower()
        if len(by_sur.get(f, ())) == 1:
            return people[next(iter(by_sur[f]))]
        sur, given = name_parts(n)
        k = person_key(sur, given)
        if not given and len(by_sur.get(k[0], ())) == 1:
            return people[next(iter(by_sur[k[0]]))]
        p = person(k, n)
        by_sur[k[0]].add(k)
        return p

    index_names()
    credited = collections.defaultdict(list)
    roles = collections.defaultdict(dict)
    for r in rows:
        if r["tier"] not in ("VERIFIED", "CITED"):
            continue
        c = R.credit_of(r)
        if c:
            segs = segments(c)
            bset = {id(x) for x in builder_segs(segs)}
            for sg in segs:
                role = "built" if id(sg) in bset else "own" if sg["kind"] in ("size", "author", "plain", "method") else "used"
                for n in credit_names(sg["name"]):
                    p = resolve(n)
                    old = roles[id(p)].get(id(r))
                    if old is None or ("built", "own", "used").index(role) < ("built", "own", "used").index(old):
                        roles[id(p)][id(r)] = role
                    credited[id(p)].append(r)
        else:
            for n in source_people(r):
                p = resolve(n)
                roles[id(p)].setdefault(id(r), "built")
                credited[id(p)].append(r)
    for p in people.values():
        seen = set()
        p["rows"] = [r for r in credited.get(id(p), []) if not (id(r) in seen or seen.add(id(r)))]
        p["role"] = roles.get(id(p), {})
        p["kept"] = 0
    for src, n in KEEPERS.items():
        resolve(n)["kept"] = sum(1 for r in rows if r["source_id"] == src and r["tier"] == "VERIFIED")
    for c in cells.values():
        for x in c["rungs"]:
            got = {}
            for pc in x["pieces"]:
                w = pc[2]
                cr = R.credit_of(w)
                refs = [] if cr else reached_by(R, w)[1]
                ns = [n for sg in reach_segs(cr) for n in credit_names(sg["name"])] if cr else ([] if refs else source_people(w))
                for n in ns:
                    q = resolve(n)
                    got[id(q)] = q
                for q in people.values():
                    if any(rid in q["papers"] for rid in refs):
                        got[id(q)] = q
            for q in got.values():
                q["held"].append(x)
    for p in people.values():
        for rid in p["papers"]:
            p["floors"].update(id(r) for r in flo[rid])

    def shown_name(p):
        return max(sorted(p["names"]), key=lambda n: (len(re.sub(r"[^A-Za-z]", "", name_parts(n)[1])), sum(1 for ch in n if ord(ch) > 127), len(n)))

    ppl = [p for p in people.values() if p["rows"] or p["papers"] or p["kept"]]
    for p in ppl:
        p["name"] = shown_name(p)
        p["sur"], p["given"] = name_parts(p["name"])
        p["ver"] = sum(1 for r in p["rows"] if r["tier"] == "VERIFIED" and p["role"].get(id(r)) == "built")
        p["cit"] = sum(1 for r in p["rows"] if p["role"].get(id(r)) == "own" or (r["tier"] == "CITED" and p["role"].get(id(r)) == "built"))
        p["used"] = sum(1 for r in p["rows"] if p["role"].get(id(r)) == "used")
        p["built"] = len({id(r) for rid in p["papers"] for r in use[rid]})
        p["cells"] = sorted({(x["row"]["t"], x["row"]["v"]) for x in p["held"]} | {(r["t"], r["v"]) for r in p["rows"]})
    ppl.sort(key=lambda p: (fold(p["sur"]).lower(), fold(p["given"]).lower()))
    slugs = collections.Counter(re.sub(r"[^a-z0-9]+", "-", fold(p["sur"]).lower()).strip("-") for p in ppl)
    for p in ppl:
        b = re.sub(r"[^a-z0-9]+", "-", fold(p["sur"]).lower()).strip("-")
        p["slug"] = b if slugs[b] == 1 else b + "-" + re.sub(r"[^a-z]", "", fold(p["given"]).lower())[:3]
        p["path"] = "contributors/%s/" % p["slug"]
    # Addresses these pages had before 2026-12-16, when descriptive words in credits were still read as separate
    # people ("then the post-optimisation of Nayeri"), which forced the real person onto a longer address.
    for old_slug, new_slug in (("bose-rc", "bose"), ("bush-ka", "bush"), ("colbourn-cha", "colbourn"), ("dwyer-aar", "dwyer"),
                               ("nayeri-p", "nayeri"), ("smolen-chr", "smolen")):
        if any(p["slug"] == new_slug for p in ppl) and not any(p["slug"] == old_slug for p in ppl):
            to = "../%s/" % new_slug
            site.write("contributors/%s/index.html" % old_slug, '<!doctype html><meta charset=utf-8><title>Moved</title>'
                       '<meta http-equiv=refresh content="0; url=%s"><p>This page moved to <a href="%s">%s</a>.</p>' % (to, to, to), sitemap=False)

    def plural(n, one, many=None):
        return "%s %s" % (format(n, ","), one if n == 1 else (many or one + "s"))

    def summary(p):
        return ", ".join(s for s in [plural(p["ver"], "array built", "arrays built") if p["ver"] else "",
                                     plural(p["kept"], "array from their collection", "arrays from their collection") if p["kept"] else "", plural(p["cit"], "credited size") if p["cit"] else "",
                                     plural(len(p["held"]), "best known size first shown", "best known sizes first shown") if p["held"] else "",
                                     plural(p["used"], "entry uses their work", "entries use their work") if p["used"] and not (p["ver"] or p["cit"] or p["papers"]) else "",
                                     plural(len(p["papers"]), "paper") if p["papers"] else "", plural(len(p["floors"]), "lower bound") if p["floors"] else ""] if s)

    def initials(p):
        w = [x for x in re.split(r"[\s.]+", p["name"]) if x[:1].isalpha()]
        return (w[0][0] + w[-1][0]).upper() if len(w) > 1 else w[0][0].upper()

    h1 = lambda q: site.href(1, q)
    letters = {}
    cards = []
    for p in ppl:
        L = fold(p["sur"])[0].upper()
        cards.append('<a class=pc href="%s" data-l="%s" data-n="%s"><i aria-hidden="true">%s</i><span><b>%s</b><span>%s</span></span></a>' % (
            h1(p["path"]), L, E(fold(p["name"]).lower()), initials(p), E(p["name"]), summary(p)))
        letters.setdefault(L, p)
    az = '<button type=button data-l="" aria-pressed="true">All</button>' + "".join(
        ('<button type=button data-l="%s" aria-pressed="false">%s</button>' % (L, L)) if L in letters else '<span aria-hidden="true">%s</span>' % L for L in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    body = ('<div class=pageh><div class=in><div><h1>Contributors</h1><p>Everyone whose arrays, constructions, papers or proofs the table rests on, with what each contributed. '
            'Built from the table\'s own credits and its library.</p>'
            '<p class=mute style="font-size:.9rem">How the counts are made, from each entry\'s credit. Arrays built: verified arrays whose credit names the person as builder, and two collections whose arrays carry no credit: the binary arrays of Torres-Jimenez and the CA Extender arrays of Torres-Jimenez, Acevedo-Juarez and Avila-George, both kept in the CAs package. Arrays from their collection: arrays the table took from a collection the person keeps (Aaron Dwyer\'s CA_Database), credited to their builders. '
            'Credited sizes: entries whose credit names their construction, method or result. Entries that use their work: their array or method was an ingredient or a tool. '
            'Best known sizes first shown: the people the credit of the first row to reach the size names for the size; when it names no one for the size, its builder; when it names no builder, the authors of its method or result. An entry with no credit counts for the authors of the papers it builds on, as on the table pages, and otherwise for the collections above.</p></div></div></div>'
            '<main class=wrapw><div class=pf><label for=pq class=vh>Find a contributor by name</label><input id=pq type=search placeholder="Find a name" autocomplete=off></div>'
            '<div class=az role=group aria-label="Show surnames starting with">%s</div><p class=pn id=pn aria-live=polite>%s</p>'
            '<div class=pp id=pp>%s</div></main>') % (az, plural(len(cards), "contributor"), "".join(cards))
    pscript = ("<script>(function(){var q=document.getElementById('pq'),n=document.getElementById('pn'),bs=document.querySelectorAll('.az button'),"
               "cs=document.querySelectorAll('#pp .pc'),L='';function run(){var t=q.value.trim().toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,''),c=0;"
               "cs.forEach(function(e){var s=(!L||e.dataset.l===L)&&(!t||e.dataset.n.indexOf(t)>=0);e.hidden=!s;if(s)c++});"
               "n.textContent=(c===1?'1 contributor':c.toLocaleString('en-US')+' contributors')+(L?' with surnames starting '+L:'')+(t?' matching \u201c'+q.value.trim()+'\u201d':'')}"
               "bs.forEach(function(b){b.addEventListener('click',function(){L=b.dataset.l;bs.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});run()})});"
               "q.addEventListener('input',run)})()</script>")
    site.page("contributors/index.html", "Contributors to the covering array table", "Everyone whose arrays, published sizes, papers or proofs the covering array table rests on, with what each contributed.", body, "Contributors", script=pscript)

    for p in ppl:
        h = lambda q: site.href(2, q)
        st = [(p["ver"], "array built", "arrays built"), (p["kept"], "array from their collection", "arrays from their collection"), (p["cit"], "credited size", "credited sizes"), (p["used"], "entry uses their work", "entries use their work"), (len(p["held"]), "best known size first shown", "best known sizes first shown"),
              (len(p["papers"]), "paper in the library", "papers in the library"), (p["built"], "entry builds on their papers", "entries build on their papers"),
              (len(p["floors"]), "lower bound from their papers", "lower bounds from their papers")]
        stats = "".join('<div><b class=num>%s</b><span>%s</span></div>' % (format(n, ","), one if n == 1 else many) for n, one, many in st if n)
        held = collections.Counter((x["row"]["t"], x["row"]["v"]) for x in p["held"])
        left = ""
        if held:
            left += '<h2>Best known sizes first shown</h2><ul class=cnt>%s</ul>' % "".join(
                '<li><a href="%s">t=%d v=%d</a><span class=num>%s</span></li>' % (h(cell_path(t, v)), t, v, plural(n, "size")) for (t, v), n in sorted(held.items()))
        if p["rows"]:
            rs = sorted(p["rows"], key=lambda r: (r["entered"], r["t"], r["v"], r["k"]), reverse=True)
            items = "".join('<li><span class=d>%s</span><a href="%s">%s</a><span class="tag %s">%s</span></li>' % (
                r["entered"], h(array_path[r["array_sha256"]]) if r["array_sha256"] in array_path else h(row_path(r["t"], r["v"], r["k"])),
                ca(r["N"], r["t"], r["k"], r["v"]), "ver" if r["tier"] == "VERIFIED" else "dis" if r["tier"] == "DISPUTED" else "lit", TIER_WORD.get(r["tier"], r["tier"].lower())) for r in rs[:15])
            more = ('<p class=mute>%s more in the <a href="%s">table data</a>.</p>' % (format(len(rs) - 15, ","), RAW + "table/ca_table.csv")) if len(rs) > 15 else ""
            left += '<h2>Latest entries</h2><ul class=ent>%s</ul>%s' % (items, more)
        right = ""
        if p["papers"]:
            pl = []
            for rid in sorted(p["papers"], key=lambda i: (-len(use[i]), -len(flo[i]), year_of(R.REFS[i]["reference"], i))):
                au, rest = split_ref(R.REFS[rid]["reference"])
                what = ", ".join(s for s in [plural(len(use[rid]), "entry builds", "entries build") + " on it" if use[rid] else "",
                                             plural(len(flo[rid]), "lower bound") if flo[rid] else ""] if s)
                pl.append('<li><a href="%s">%s</a><span>%s%s</span></li>' % (h(ref_path(rid)), E(title_of(rest)), year_of(R.REFS[rid]["reference"], rid), (", " + what) if what else ""))
            right += '<h2>Papers in the library</h2><ul class=pap>%s</ul>' % "".join(pl)
        if not left and not right:
            continue
        lede = []
        if p["rows"]:
            lede.append("Credited on %s in the table" % plural(len(p["rows"]), "entry", "entries"))
        if p["papers"]:
            lede.append(("author of " if lede else "Author of ") + plural(len(p["papers"]), "paper") + " in the library")
        pbody = ('<div class=pageh><div class=in><div class=ph><i aria-hidden="true">%s</i><div><p class=crumb><a href="%s">Contributors</a> / %s</p><h1>%s</h1><p>%s.</p></div></div></div></div>'
                 '<div class=stats>%s</div><main class=wrapw><div class=two3><div>%s</div><div>%s</div></div></main>') % (
            initials(p), h("contributors/"), E(p["sur"]), E(p["name"]), " and ".join(lede), stats, left, right)
        site.page(p["path"] + "index.html", "%s: contributor to the covering array table" % p["name"],
                  "%s in the covering array table: %s." % (p["name"], summary(p) or "credited entries"), pbody, "Contributors")

    about = ('<div class=pageh><div class=in><div><h1>About</h1><p>Covering Array Tools is an open table of the best known covering arrays. Every entry names who built it or where it comes from and how it was built. Verified entries say where to get the checked array. Proven lower bounds sit beside every size.</p></div></div></div>'
             '<main class=wrapw><div class=ab>'
             '<section><h2>Who maintains it</h2><p>Maintained by Christopher Smolen (<a href="https://orcid.org/0009-0002-9537-7961">ORCID</a>), first released on %s. It starts from Charles J. Colbourn\'s covering array tables as of November 2024, '
             'preserved in Ulrike Groemping\'s <a href="https://github.com/ugroempi/CAs">CAs R package</a>, and adds every array submitted and checked here and published bounds from the literature.</p></section>'
             '<section><h2>How arrays are checked</h2><p>Every array is checked before it is entered: every set of t columns must show every combination of symbols. A size marked verified has an array checked exactly. '
             'An array whose file is in the pull request and is too large for the exact check in the time the public check has enters as screened, checked on random column windows, and counts only once its exact check passes. '
             'Arrays kept in public deposits and covering perfect hash family certificates are checked exactly after the merge, in parts that together cover every set of columns once when they are large; one too large even for that enters as screened. A size marked cited is traceable to a dated table or a publication, with no array checked here yet.</p></section>'
             '<section><h2>How it changes</h2><p>Anyone can submit an array, a published size or a correction to a credit. The checks run in public on GitHub, and the site rebuilds itself after every change. '
             'The literature is to be checked every month, from December 2026. Each submission is listed on <a href="%s">Updates</a>.</p></section>'
             '<section><h2>Licence and citation</h2><p>The data compiled here is <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> and the code is MIT, except r/cafast and r/countkernel, which follow code of the CAs package closely and are GPL (&gt;= 3). Data from other sources keeps its own terms, and each row names its source. '
             'Cite the table with <a href="https://doi.org/%s">doi:%s</a>, and cite the authors of the rows you use. '
             'A new release, with its own DOI, is made every month; if you need a citable release that includes your entry before the next one, for example for a paper, ask.</p></section>'
             '<section><h2>Contact</h2><p><a href="mailto:%s">%s</a> for corrections, missing papers or anything else. A problem with a row can also be raised as a <a href="%s/issues">GitHub issue</a>. The site counts page views, downloads and searches with <a href="https://www.goatcounter.com/">GoatCounter</a>, which sets no cookies and keeps nothing about who you are.</p></section>'
             '<section><h2>Credit</h2><p>Arrays come from many builders and papers. Each size names its earliest known source and who built the array on file, which are not always the same, and <a href="%s">Contributors</a> gathers everyone named, with what each contributed.</p></section>'
             '</div></main>') % (datetime.date.fromisoformat(SNAPSHOT_DATE).strftime("%-d %B %Y"), site.href(1, "changelog/"), DOI, DOI, CONTACT, CONTACT, REPO_URL, site.href(1, "contributors/"))
    site.page("about/index.html", "About Covering Array Tools", "Who keeps the covering array table, how arrays are checked, how it changes, and how to cite it.", about, "About")

    lab2id = {R.ref_label(i): i for i in R.REFS}

    def rl(lab):
        return ('<a href="%s">%s</a>' % (site.href(1, ref_path(lab2id[lab])), E(lab))) if lab in lab2id else E(lab)

    def colbourn_key():
        return [("Power CTq^s", "The power construction of %s. A hash family is made from the Bush orthogonal array over q symbols with strength s, so it has q^s columns, and each of its rows is replaced by a small covering array. Power CT11^3 reaches 1,331 columns." % rl("Colbourn and Torres-Jimenez 2010")),
                ("T followed by a number", "Levels removed from one row of that hash family: T7 removes seven. Each T after the first acts on another row. A row with fewer levels needs a smaller covering array, so the result has fewer rows and fewer columns."),
                ("c", "The small covering array put in for a row has constant rows, rows with one symbol throughout, and the construction uses them to save rows. All 38 rows with a c come out at the size Colbourn gives."),
                ("+1, +2", "That many columns added to the hash family, so its rows have q plus that many levels. All 191 rows with a plus sign come out at the size Colbourn gives."),
                ("S followed by a number", "That many rows of the hash family each lose one level. Most S entries are on q^3, where the levels removed are planes through one point. All 50 rows with an S come out at the size Colbourn gives. This is the spike of Lemma 3.6 of %s." % rl("Colbourn and Torres-Jimenez 2010")),
                ("Arc", "Arc(a) on q^2: a rows of the hash family each lose one level, the levels removed being lines that meet pairwise, as in an arc of the plane over q. 501 of the 563 rows with an Arc come out at the size Colbourn gives; the other 62 combine an Arc on every row with a T and are kept at Colbourn\'s size. In the longer form Arc(a):x twos,y ones, x rows lose two levels and y rows lose one."),
                ("Power N-CT", "The same construction with a hash family of N rows. The table works out N for each of the 39 settings of strength, levels and q: these values give 2,033 of the 2,093 N-CT rows exactly, and one more or one fewer fits none of them. For 32 of the settings a hash family of that size has been built here and checked exactly, a set of directions of the plane over q; for 4, an exhaustive search shows no such set of directions exists; 3 are being searched."),
                ("Power CZ", "The power construction of %s, which uses quilted arrays in place of covering arrays." % rl("Colbourn and Zhou 2012")),
                ("Derive from strength t + 1", "Take an array of strength one higher, keep the rows with one symbol in one column, and delete that column. The result has strength one lower and at most one v-th of the rows, by choosing the symbol that appears least."),
                ("Add a factor", "Adds a column to a known array at the cost of more rows."),
                ("Author codes", "A code in parentheses names who found the array or hash family: " + ", ".join("%s is %s" % (E(c), rl(l)) for c, l in (
                    ("TJ-RT", "Torres-Jimenez and Rodriguez-Tello 2012"), ("TJ-AG-I", "Torres-Jimenez et al. 2017"), ("LCDST", "Lobb et al. 2012"), ("CKRS", "Colbourn et al. 2010"),
                    ("CCL", "Cohen et al. 2008"), ("Nurmela", "Nurmela 2004"), ("Zekaoui", "Zekaoui 2006"), ("Younis", "Younis and Zamli 2011"),
                    ("CL", "Colbourn and Lanus 2018"), ("CLS", "Colbourn et al. 2018"), ("WCS", "Wagner et al. 2022"),
                    ("TJ-RC", "Torres-Jimenez and Rodriguez-Cristerna 2017"))) +
                 ". TJ-IM is Torres-Jimenez and Izquierdo-Marquez, and each row links the paper of theirs it uses. TJ-AG is Torres-Jimenez and Avila-George, and the rows link %s. "
                 "C marks Colbourn\'s own constructions, and TATA appears on one Brick by Brick row." % (rl("Torres-Jimenez et al. 2018"),))]

    def colbourn_key_html():
        tags = {"T followed by a number", "c", "+1, +2", "S followed by a number", "Arc"}
        items = colbourn_key()
        sub = "".join('<div><dt>%s</dt><dd>%s</dd></div>' % (E(x), y) for x, y in items if x in tags)
        out = []
        for x, y in items:
            if x in tags:
                continue
            if x == "Power CTq^s":
                out.append('<div class=gk><dt>%s</dt><dd>%s<p class=gkh>The parts that can follow the base in a Power CT label:</p><dl class="gl gls">%s</dl></dd></div>' % (E(x), y, sub))
            else:
                out.append('<div><dt>%s</dt><dd>%s</dd></div>' % (E(x), y))
        return "".join(out)

    import lexicon
    fams, pats = lexicon.load()
    famd = {f["family"]: f for f in fams}
    famcache = {}

    def fam_of(r):
        txt = r.get("construction") or ""
        if txt not in famcache:
            famcache[txt] = lexicon.family(txt, pats) or "other"
        return famcache[txt] or "other"

    M = {f["family"]: dict(f=f, head=[], first=[], rows=0, ver=0, refs=collections.Counter()) for f in fams}
    for r in rows:
        if r["tier"] not in ("VERIFIED", "CITED"):
            continue
        m = M[fam_of(r)]
        m["rows"] += 1
        if r["tier"] == "VERIFIED" and r["array_sha256"] in array_path:
            m["ver"] += 1
        for i in (r.get("builds_on") or "").split(";"):
            if i in R.REFS:
                m["refs"][i] += 1
    for c in cells.values():
        for x in c["rungs"]:
            M[fam_of(x["row"])]["head"].append(x)
            M[fam_of(x["first"])]["first"].append(x)
    KIND = [("direct", "Direct constructions", "Arrays written down from an algebraic or combinatorial object."),
            ("recursive", "Built from smaller arrays", "Arrays made by combining, extending or cutting down arrays already known."),
            ("search", "Computer search", "Arrays found by a search program."),
            ("data", "Collections", "Published sets of arrays, credited to their collection when the method of each array is not recorded."),
            ("", "Other", "Rows with a name and no description.")]
    mlist = [m for m in M.values() if m["rows"]]
    for m in mlist:
        fid = m["f"]["family"]
        m["title"] = METHOD_TITLES.get(fid, fid)
        m["slug"] = "-".join(re.sub(r"[^a-z0-9]+", " ", fold(m["title"]).lower().replace("'s", "")).split())
        m["path"] = "methods/%s/" % m["slug"]
        m["opt"] = sum(1 for x in m["head"] if x["opt_from"] is not None)
        m["cells"] = collections.Counter((x["row"]["t"], x["row"]["v"]) for x in m["head"])
        m["fcells"] = collections.Counter((x["row"]["t"], x["row"]["v"]) for x in m["first"])

    def mline(m):
        return ", ".join(s for s in [plural(len(m["first"]), "size first shown", "sizes first shown") if m["first"] else "",
                                     plural(len(m["head"]), "best known size", "best known sizes") if m["head"] else "",
                                     plural(m["ver"], "array on file", "arrays on file") if m["ver"] else ""] if s) or plural(m["rows"], "entry", "entries")

    GSLUG = {"direct": "direct-constructions", "recursive": "built-from-smaller-arrays", "search": "computer-search", "data": "collections"}
    tiles = []
    cert_n = len({c["file"] for c in certs.values()})
    if cert_n:
        tiles.append('<a class=mopt href="%s"><b>Covering perfect hash families</b><p>Families on file, each checked, and the arrays they give.</p><div class=ft><span class=ct>%s</span><span class=go>Open &rarr;</span></div></a>' % (
            site.href(1, "cphf/"), plural(cert_n, "family", "families")))
    other = [m for m in mlist if m["f"]["kind"] not in GSLUG]
    for kid, kname, kdesc in KIND:
        ms = sorted((m for m in mlist if m["f"]["kind"] == kid), key=lambda m: (-len(m["first"]), -len(m["head"]), -m["rows"], m["title"]))
        if not ms or kid not in GSLUG:
            continue
        gp = "methods/%s/" % GSLUG[kid]
        tiles.append('<a class=mopt href="%s"><b>%s</b><p>%s</p><div class=ft><span class=ct>%s</span><span class=go>Open &rarr;</span></div></a>' % (
            site.href(1, gp), E(kname), E(kdesc), plural(len(ms), "method", "methods")))
        grows = "".join('<tr><td><a href="%s">%s</a><span>%s</span></td><td class=n data-l="first shown">%s</td><td class=n data-l="best known">%s</td><td class=n data-l="arrays">%s</td></tr>' % (
            site.href(2, m["path"]), E(m["title"]), E(m["f"]["meaning"]), format(len(m["first"]), ","), format(len(m["head"]), ","), format(m["ver"], ","))
            for m in ms)
        gbody = ('<div class=pageh><div class=in><div><p class=crumb><a href="%s">Methods</a> / %s</p><h1>%s</h1><p>%s %s.</p></div></div></div>'
                 '<main class=wrapw><div class=gmw><table class=gm><thead><tr><th>method</th><th class=n>sizes first shown</th><th class=n>best known sizes</th><th class=n>arrays on file</th></tr></thead><tbody>%s</tbody></table></div></main>') % (
            site.href(2, "methods/"), E(kname), E(kname), E(kdesc), plural(len(ms), "method", "methods"), grows)
        site.page(gp + "index.html", "%s: covering array methods" % kname, "%s %s." % (kdesc, plural(len(ms), "method", "methods")), gbody, "Methods")
    body = ('<div class=pageh><div class=in><div><h1>Methods</h1><p>Every way the sizes in the table were made. Choose a kind of method to see each one, the papers it rests on and where it gives a best known size.</p></div></div></div>'
            '<main class=wrapw><div class=callout><div><b>How entries are verified</b><span>Every way the table checks an entry, each with a worked example you can follow by hand and commands you can run yourself.</span></div><a class=btn href="%s">See the examples &rarr;</a></div><nav class=mopts aria-label="Kinds of method">%s</nav>%s<p class=mute style="margin-top:26px;font-size:.88rem">Each entry is placed in a method by its construction text, using the list in <a href="%s">table/lexicon.csv</a>. Corrections are welcome by issue or email.</p></main>') % (
        site.href(1, "learn/verified/"), "".join(tiles), "".join('<p class=mute style="margin-top:22px;font-size:.88rem">%s: <a href="%s">%s</a>, %s.</p>' % (
            "Entries with a name and no description", site.href(1, m["path"]), E(m["title"]), plural(m["rows"], "entry", "entries")) for m in other),
        REPO_URL + "/blob/main/table/lexicon.csv")
    site.page("methods/index.html", "Methods: how the covering arrays in the table are made", "Every construction behind the best known covering array sizes, grouped by kind, with its papers and where it is used.", body, "Methods")

    for m in mlist:
        h = lambda q: site.href(2, q)
        kname = next(n for k, n, _ in KIND if k == m["f"]["kind"])
        st = [(len(m["first"]), "size first shown", "sizes first shown"), (len(m["head"]), "best known size", "best known sizes"),
              (m["ver"], "array on file", "arrays on file"), (m["opt"], "optimal size", "optimal sizes"), (len(m["cells"] | m["fcells"]), "cell", "cells")]
        stats = "".join('<div><b class=num>%s</b><span>%s</span></div>' % (format(n, ","), one if n == 1 else many) for n, one, many in st if n)
        refs = "".join('<li><a href="%s">%s</a><span>%s</span></li>' % (h(ref_path(i)), E(R.ref_label(i)), plural(n, "entry builds", "entries build") + " on it")
                       for i, n in m["refs"].most_common(8))
        keys = sorted(set(m["cells"]) | set(m["fcells"]))
        trs = "".join('<tr><td><a href="%s">t=%d v=%d</a></td><td class=n>%s</td><td class=n>%s</td></tr>' % (
            h(cell_path(t, v)), t, v, format(m["fcells"][(t, v)], ",") if m["fcells"][(t, v)] else "", format(m["cells"][(t, v)], ",") if m["cells"][(t, v)] else "")
            for t, v in keys)
        cas = ('<p class=mute>In the CAs R package this is %s.</p>' % E(m["f"]["cas_label"])) if m["f"]["cas_label"] else ""
        if m["f"]["family"] in ("cphfCA", "scphfCA"):
            cas += '<p><a href="%s">The covering perfect hash families on file</a></p>' % h("cphf/")
        kcrumb = ('<a href="%s">%s</a>' % (h("methods/%s/" % GSLUG[m["f"]["kind"]]), E(kname))) if m["f"]["kind"] in GSLUG else E(kname)
        pbody = ('<div class=pageh><div class=in><div><p class=crumb><a href="%s">Methods</a> / %s</p><h1>%s</h1><p>%s</p>%s</div></div></div>'
                 '<div class=stats>%s</div><main class=wrapw><div class=two3><div><h2>Where it gives a best known size</h2>%s</div><div>%s</div></div></main>') % (
            h("methods/"), kcrumb, E(m["title"]), E(m["f"]["meaning"]), cas, stats,
            ('<table class=mt><thead><tr><th>cell</th><th class=n>sizes first shown</th><th class=n>best known sizes</th></tr></thead><tbody>%s</tbody></table>' % trs) if trs else '<p class=mute>No best known size in the table uses it at present.</p>',
            ('<h2>Papers it rests on</h2><ul class=pap>%s</ul>' % refs) if refs else '<h2>Papers it rests on</h2><p class=mute>No paper is linked to these entries yet.</p>')
        site.page(m["path"] + "index.html", "%s: covering array method" % m["title"], "%s. %s" % (m["title"], m["f"]["meaning"]), pbody, "Methods")

    cph = []
    cfile = os.path.join(tdir, "certificates", "CERTIFICATES.csv")
    if os.path.exists(cfile):
        by_arr = {}
        by_fam = {}
        for r in rows:
            if r["tier"] == "VERIFIED":
                if r["array_sha256"]:
                    by_arr.setdefault(r["array_sha256"], r)
                if r.get("family_sha256"):
                    by_fam.setdefault(r["family_sha256"], r)
        seenf = {}
        for x in csv.DictReader(open(cfile, newline="", encoding="utf-8")):
            if x["file"] in seenf:
                seenf[x["file"]]["checks"].append(x["check"].split(":")[0])
                continue
            m = re.match(r"CPHF\((\d+); (\d+), (\d+), (\d+)\)(.*)", x["family"])
            if not m:
                continue
            n, k, q, t = map(int, m.groups()[:4])
            r = by_arr.get(x["array_sha256"]) or by_fam.get(x["family_sha256"])
            N = int(x["N"])
            rung = next((y for y in cells[(t, q)]["rungs"] if y["k0"] <= k <= y["k1"]), None) if (t, q) in cells else None
            cph.append(dict(n=n, k=k, q=q, t=t, N=N, extra=m.group(5).strip(" ,"), file=x["file"], exp=x["expansion"], checks=[x["check"].split(":")[0]], row=r,
                            best=bool(rung and rung["N"] == N), credit=row_who(R, r) if r else ""))
            seenf[x["file"]] = cph[-1]
    cgroups = collections.defaultdict(list)
    for x in cph:
        cgroups[(x["t"], x["q"])].append(x)
    for g in cgroups.values():
        for x in g:
            x["top"] = not any(y is not x and y["n"] <= x["n"] and y["k"] >= x["k"] and (y["n"], -y["k"]) < (x["n"], -x["k"]) for y in g)
    if cph:
        qs = sorted({x["q"] for x in cph})
        ts = sorted({x["t"] for x in cph})
        h1 = lambda p: site.href(1, p)
        head = "".join('<th scope=col>q=%d</th>' % q for q in qs)
        body_rows = []
        for t in ts:
            tds = []
            for q in qs:
                g = cgroups.get((t, q))
                if g:
                    tds.append('<td><a class=ct href="%s"><b>%d</b><span>%s</span><span>%s</span></a></td>' % (
                        h1("cphf/t%d/q%d/" % (t, q)), len(g), "family" if len(g) == 1 else "families",
                        (lambda a, b: "n = %d" % a if a == b else "n %d to %d" % (a, b))(min(x["n"] for x in g), max(x["n"] for x in g))))
                else:
                    tds.append("<td></td>")
            body_rows.append('<tr><th scope=row>t=%d</th>%s</tr>' % (t, "".join(tds)))
        cbody = ('<div class=pageh><div class=in><div><h1>Covering perfect hash families</h1><p>A covering perfect hash family CPHF(n; k, q, t) is an n by k array of vectors over the field with q elements, '
                 'chosen so that for every t columns some row has t independent vectors in them. Covering perfect hash families were introduced by '
                 '<a href="%s">Sherwood, Martirosyan and Colbourn 2006</a>. Each one gives a covering array CA(n(q^t - 1) + 1; t, k, q). A Sherwood family (SCPHF), a covering perfect hash family of a restricted kind, gives CA(n(q^t - q) + q; t, k, q). '
                 '%s of the best known sizes in the table come from covering perfect hash families.</p></div></div></div>'
                 '<div class=stats><div><b class=num>%s</b><span>families on file</span></div><div><b class=num>%s</b><span>give a best known size</span></div>'
                 '<div><b class=num>%s</b><span>strengths</span></div><div><b class=num>%s</b><span>field sizes</span></div></div>'
                 '<main class=wrapw><p>Every family here is stored as a certificate, checked exactly over all sets of t columns, and expands to an array in the table. '
                 'Sizes cited from Colbourn\'s tables come without their families, so only those sizes are in the table.</p>'
                 '<div class=ctw><table class=ctg><thead><tr><th scope=col>t \\ q</th>%s</tr></thead><tbody>%s</tbody></table></div>'
                 '<p class=mute style="font-size:.88rem">All families: <a href="%s">table/certificates/CERTIFICATES.csv</a>. Every family has its own page with the commands to rebuild and recheck it, linked from the list for its t and q, and the details are in <a href="%s">tools/cphf/README.md</a>.</p></main>') % (
            h1(ref_path("cphf-smc2006")) if "cphf-smc2006" in R.REFS else REPO_URL, format(sum(len(M[f]["head"]) for f in ("cphfCA", "scphfCA") if f in M), ","), format(len(cph), ","), format(sum(1 for x in cph if x["best"]), ","), len(ts), len(qs), head, "".join(body_rows),
            REPO_URL + "/blob/main/table/certificates/CERTIFICATES.csv", REPO_URL + "/blob/main/tools/cphf/README.md")
        site.page("cphf/index.html", "Covering perfect hash families: certificates on file", "Covering perfect hash families CPHF(n; k, q, t) behind the covering array table, each checked exactly, with the array it gives.", cbody, "Methods")
        for (t, q), g in sorted(cgroups.items()):
            h = lambda p: site.href(3, p)
            trs = []
            for x in sorted(g, key=lambda x: (x["n"], -x["k"])):
                ca_h = ca(x["N"], t, x["k"], q)
                if x["row"] is not None and x["row"]["array_sha256"] in array_path:
                    ca_l = '<a href="%s">%s</a>' % (h(array_path[x["row"]["array_sha256"]]), ca_h)
                else:
                    ca_l = '<a href="%s">%s</a>' % (h(row_path(t, q, x["k"])), ca_h)
                tags = ('<span class="tag opt">best on file</span>' if x["top"] else "") + (' <span class="tag ver">best known size</span>' if x["best"] else "")
                msl = maint_slug(x["row"]) if x["row"] is not None else None
                ent = ('<span class=sub>entered by %s, the table\'s maintainer (submission <a href="%s/tree/main/submissions/%s">%s</a>)</span>'
                       % (MAINTAINER, REPO_URL, E(msl), E(msl))) if msl else ""
                cpk = next((pp for kk, pp in cphf_path.items() if kk[0] == x["file"] and str(kk[2]) == str(x["N"])), None)
                trs.append('<tr><td class=n>%d</td><td class=n>%s</td><td class=a>%s</td><td>%s</td><td>%s%s</td><td><a href="%s">%s</a><span class=sub>%s</span>%s</td></tr>' % (
                    x["n"], format(x["k"], ","), ca_l, tags, E(x["credit"]), ent, fam_url(x["file"]), E(x["file"]),
                    E(("Sherwood form, " if "affine" in x["exp"] else "") + "; ".join(x["checks"])), ('<span class=sub><a href="%s">rebuild and verify it yourself</a></span>' % h(cpk)) if cpk else ""))
            pb = ('<div class=pageh><div class=in><div><p class=crumb><a href="%s">CPHFs</a> / t=%d q=%d</p><h1>CPHF(n; k, %d, %d)</h1>'
                  '<p>Covering perfect hash families of strength %d over the field with %d elements on file, smallest n first. Best on file marks the families no other here beats: none has n as small with k as large.</p></div></div></div>'
                  '<main class=wrapw><table class=lg><thead><tr><th class=n>n</th><th class=n>k</th><th>gives</th><th>status</th><th>built by</th><th>certificate</th></tr></thead><tbody>%s</tbody></table></main>') % (
                h("cphf/"), t, q, q, t, t, q, "".join(trs))
            site.page("cphf/t%d/q%d/index.html" % (t, q), "CPHF(n; k, %d, %d): covering perfect hash families" % (q, t),
                      "Covering perfect hash families of strength %d over GF(%d) on file, with the covering arrays they give." % (t, q), pb, "Methods")

    board_rows = ["000", "011", "101", "110"]
    btns = "".join('<button class="%s" data-r=%d data-c=%d aria-label="row %d, column %d: %s">%s</button>' % ("o" if ch == "1" else "z", i, j, i + 1, j + 1, ch, ch) for i, r in enumerate(board_rows) for j, ch in enumerate(r))
    gl = [("t, strength", "How many columns at a time must show every combination."), ("v, symbols", "How many values a cell can take. On and off is v = 2."),
          ("k, columns", "How many factors, settings or parameters the array covers."), ("N, rows", "How many rows, or tests, the array uses. Smaller is better."),
          ("Size", "A stretch of k where the smallest known N stays the same. Each cell of the table is a staircase of sizes, one per row of its table."),
          ("Lower bound", "A proven bound on N: no array can have fewer rows. Sometimes called the floor."),
          ("Earliest known source", "The earliest public record of the size the table knows of: the paper, preprint, table or submission that first showed it, dated by when it first appeared in public (a paper's online or print date, an arXiv paper's first version, a deposit, a pull request here). It is the best source known, not a ruling on priority; an earlier one may exist, and corrections are welcome. Rows from Colbourn's tables name the papers they build on, or Colbourn's tables with his label when they name none. When an earlier entry reached the same N over part of a size's range of k, each part is named with its own range. An array submitted here that is the earliest known source of its size is marked \"first public here\" with its year. A size from Colbourn's tables whose label names no paper is marked \"as of Colbourn's 2024 table\": its original source is not recorded yet."),
          ("Array", "The array file kept for that size and who built it. It can be a later array of the same size: the builder of the file is not always the first to reach the size."),
          ("Verified", "An explicit array of that size was checked here exactly: every set of t columns, or, for a construction certificate, every step of the recipe that builds it. The size says where the array is: a file to download, a public deposit, or the family or construction certificate that builds it. Six verified best known sizes rest on arrays checked in August 2026 whose files are no longer stored, because their only public source is the CAs package; their rows keep the size, the hash and the check."),
          ("Cited", "The size is traceable to a dated table or a publication. No array for it has been checked here yet."),
          ("Optimal", "The best known size equals the proven lower bound, so nothing smaller exists, and the size is verified. A cited size at its lower bound is shown as cited."),
          ("Disputed", "A cited size whose recorded construction, built and checked here, did not give a covering array at that size. The cited size stays as recorded and still counts; the dispute says what failed and how it was checked, not that the size cannot be reached."),
          ("Screened", "An array too large for the public exact check, checked on random column windows only. It is listed but does not count as best known until its exact check passes."),
          ("Failed, pending recheck", "Three rows of 23 August 2026, kept as history. Each was explained and replaced by a verified row at the true size."),
          ("Counting rule", "Best known sizes follow the table's Colbourn rule: cited and verified rows count; screened rows, disputed rows and sizes derived by rule do not. The frame file ca_frame.csv also counts proven derived sizes, so at some k it has a smaller value than the page."),
          ("New since the first release", "The table was first published on 23 August 2026. A size is new when every entry that sets it was entered after that date.")]
    learn = ('<main><div class=hero><div class=in><div><p class=crumb>Learn</p><h1 style="font-family:%s;font-weight:400">What is a covering array?</h1>'
             '<p style="font-family:%s;font-size:1.1rem;line-height:1.55">A grid of symbols, chosen so that any few columns, looked at together, show every possible combination somewhere in their rows.</p>'
             '<p style="font-family:%s;font-size:1.1rem;line-height:1.55;margin-top:10px">Here are three on and off switches. Every pair of switches is seen in all four combinations, 00, 01, 10 and 11, using only four rows instead of eight. '
             'That is a covering array of strength 2, written CA(4; 2, 3, 2).</p></div>'
             '<div><div class=board><div class=bg><span class=h>col 1</span><span class=h>col 2</span><span class=h>col 3</span>%s</div><div class=pairs id=pairs aria-live=polite></div></div>'
             '<p class=cap>Tap a cell to change it and watch a combination go missing.</p></div></div></div>'
             '<div class=prose><h2>Why they matter</h2><div class=two><div><p>Studies of real software failures found most were triggered by one or two settings, fewer by three or more, and nearly all by six or fewer (<a href="https://doi.org/10.1109/TSE.2004.24">Kuhn, Wallace and Gallo 2004</a>, and later NIST studies). Testing every combination of settings is out of reach. Ten on and off switches already give 1,024 cases.</p>'
             '<p>A covering array of strength 2 tests every pair of those ten switches in 6 rows. Strength 3 catches every triple. The smaller the array, the fewer tests to run, which is why the race for the smallest N has gone on for decades.</p></div>'
             '<div class=statc><div><b>1,024</b><span>tests for every combination of 10 switches</span></div><div><b>6</b><span>tests for every pair, CA(6; 2, 10, 2)</span></div></div></div>'
             '<h2>See it in the table</h2><div class=lv><div><b><a href="%s">t=2 v=2</a></b><span>on and off, every pair</span></div><div><b><a href="%s">t=3 v=2</a></b><span>on and off, every triple</span></div>'
             '<div><b><a href="%s">t=2 v=3</a></b><span>three values, every pair</span></div><div><b><a href="%s">t=3 v=3</a></b><span>three values, every triple</span></div></div>'
             '<h2>How entries are verified</h2><div class=callout><div><b>A worked example for every way of checking</b><span style="font-family:%s;font-size:1rem">Every verified size in the table was checked here, either by reading every set of t columns or by checking the recipe that builds the array. Each way has a small example you can follow by hand and the commands to check it yourself.</span></div><a class=btn href="%s">See the examples &rarr;</a></div>'
             '<h2>How to read the table</h2><dl class=gl>%s</dl>'
             '<h2 id=colbourn-labels tabindex=-1>Construction labels from Colbourn\'s tables</h2><p>Rows that come from Colbourn\'s tables carry his short label for how each size was made. This key gives the meaning of each part.</p><dl class=gl>%s</dl>'
             '<p class=fine>The readings of c, +, S, Arc and the N-CT row counts were worked out for this table by Christopher Smolen from the recorded sizes and checked against every power entry; the method and counts are in the <a href="%s/blob/main/r/livingtable/README.md">ca-tools living table notes</a>. '
             'Rows that rest on the S or Arc readings stay CITED at Colbourn\'s size until an array built from them is checked here.</p></div></main>') % (
        SERIF, SERIF, SERIF, btns, site.href(1, "t2/v2/"), site.href(1, "t3/v2/"), site.href(1, "t2/v3/"), site.href(1, "t3/v3/"),
        SERIF, site.href(1, "learn/verified/"),
        "".join('<div id="%s"><dt>%s</dt><dd>%s</dd></div>' % (re.sub(r"[^a-z0-9]+", "-", x.lower()).strip("-"), E(x), E(y)) for x, y in gl),
        colbourn_key_html(), REPO_URL)
    lscript = ("<script>function upd(){var b=[].slice.call(document.querySelectorAll('.bg button'));var g=[[],[],[],[]];b.forEach(function(x){g[+x.dataset.r][+x.dataset.c]=x.textContent});"
               "var out='';[[0,1],[0,2],[1,2]].forEach(function(p){var s={};g.forEach(function(r){s[r[p[0]]+r[p[1]]]=1});var seen=Object.keys(s).sort();"
               "var all=seen.length==4,miss=['00','01','10','11'].filter(function(z){return !s[z]});out+='<div><span>columns '+(p[0]+1)+' and '+(p[1]+1)+'</span><b>'+seen.join(' ')+'</b><span class='+(all?'ok':'miss')+'>'+(all?'all 4':'missing: '+miss.join(' '))+'</span></div>'});"
               "document.getElementById('pairs').innerHTML=out}"
               "document.querySelectorAll('.bg button').forEach(function(x){x.addEventListener('click',function(){x.textContent=x.textContent=='1'?'0':'1';x.className=x.textContent=='1'?'o':'z';x.setAttribute('aria-label','row '+(+x.dataset.r+1)+', column '+(+x.dataset.c+1)+': '+x.textContent);upd()})});upd();</script>")
    site.page("learn/index.html", "What is a covering array? Learn to read the table", "What a covering array is, why it matters for testing, and how to read the covering array table.", learn, "Learn", None, lscript)

    # How entries are verified (worked examples; one section per verification route)
    h0v = lambda p: site.href(2, p)
    vroutes = [("plain", "Every column set checked", 3315, True), ("cphf", "Covering perfect hash families", 280, True), ("cyclo", "Cyclotomy, by symmetry", 140, True),
               ("product", "Products of two arrays", 91, True), ("powercz", "Power construction (Colbourn and Zhou)", 50, True),
               ("fuse", "Fused and Bush orthogonal arrays", 35, True), ("sms", "Shokri, Moura and Stevens", 19, True),
               ("small", "Zero sum, Roux doubling, weight classes", 8, True),
               ("derived", "Derived sizes", 1208, True), ("bounds", "Lower bounds", 876, True)]
    vunit = {"plain": "verified entries", "derived": "derived sizes", "bounds": "ranges of k with a proven bound"}
    vsub = {"plain": "Read in full, large deposited arrays included."}
    rcards = "".join(('<a href="#%s" data-r="%s"%s><span class=n>%s</span><span class=u>%s</span><b>%s</b>%s<span class=seex>See the example &rarr;</span></a>' % (k, k, "", format(c, ","), vunit.get(k, "verified entries"), E(n), ("<i>%s</i>" % vsub[k]) if k in vsub else "")) if live else
                     ('<span class="rt soon"><b>%s</b><i>%sexample coming</i></span>' % (E(n), ("%s entries, " % format(c, ",")) if c else ""))
                     for k, n, c, live in vroutes)
    vbody = ('<div class="pageh vintro"><div class=in><div><p class=crumb><a href="%s">Learn</a></p><h1>How entries are verified</h1>'
             '<p>Most verified sizes are checked the plain way: every set of t columns of the array is read, and every combination of symbols has to be there. '
             'Some arrays are too large for that, or are built by a construction the table can check more directly. Pick a way below to see it on a small example you can follow by hand, '
             'checked by the same programs the table runs.</p></div></div></div>'
             '<main id=main class=vfi>'
             '<nav class=routes id=routes aria-label="How entries are verified">%s</nav>'
             '<section class=vpanel id=plain data-panel=plain hidden>'
             '<div class=vbar><a class=vback href="#" data-close>&larr; Back</a><h2>Every column set checked</h2><span class=cnt>3,315 verified entries</span></div>'
             '<div class=vgrid><div>'
             '<p>Most verified sizes are checked this way. The checker reads the array, and for every set of t columns it looks for every one of the v<sup>t</sup> combinations of symbols. Nothing is taken on trust. The file is the evidence, and anyone can run the same check on it. Two checkers do it, written separately: ca_verify.c, in C and built for speed, and ca_verify.py, 92 lines of plain Python that can be read in one sitting.</p>'
             '<div class=thm><b>The definition.</b> A covering array CA(N; t, k, v) is an array of N rows and k columns over v symbols in which every set of t columns shows every t-tuple of symbols in at least one row. There is nothing more to prove. The check is the definition, carried out for every set of columns.</div>'
             '<h3>Large arrays</h3>'
             '<p>The work grows with N times the number of sets of t columns. Arrays above 1 MiB are kept in public Zenodo deposits, each listed with its hash and credited to its builder. Their pages give the download, the hash to compare and the C commands, with a time estimate and how to split the work across several computers. An array too large to check in full on the table\'s own runners is listed as screened, checked on random windows of columns, and it does not count as best known until the full check passes.</p></div>'
             '<div class=try><h3>Example: CA(6; 2, 10, 2)</h3>'
             '<p>Six rows, ten columns, strength 2: 45 pairs of columns, each of which has to show 00, 01, 10 and 11. This is the smallest possible array for ten columns. Tap any cell to flip it and see which pairs of columns lose a combination.</p>'
             '<div class=zchips id=pc></div><div class=prow><div style="flex:1.3 1 0"><div class=xg id=pg></div></div><div style="flex:1 1 0"><div class=pnote id=pn aria-live=polite style="margin-top:0"></div></div></div></div></div>'
             '<div class=vfoot><div><div class=runh><h3>Commands to check it</h3></div>'
             '<p>In a copy of the repository, from its top folder. The first command builds the C checker. The last one breaks a copy of the array by flipping its first entry.</p>'
             '<pre class="code out" id=runplain>cc -O3 -pthread -o ca_verify ca_verify.c\n./ca_verify table/arrays/CA_366_6_25_2.txt 6 2\npython3 ca_verify.py table/arrays/CA_366_6_25_2.txt 6 2\n\nawk \'NR==1{$1=1-$1}1\' table/arrays/CA_366_6_25_2.txt &gt; bad.txt\n./ca_verify bad.txt 6 2</pre></div>'
             '<div><h3>What they print</h3>'
             '<div class=out>read 366 rows x 25 columns over v=2 (t=6, 4 threads)\nchecked 177100 column sets in 0.04 s (avx2, binary planes)\n<span class=c>VERIFIED: CA(N=366; t=6, k=25, v=2) - all 177100 column sets fully cover all 64 tuples</span>\n<span class=c>VERIFIED: CA(N=366; t=6, k=25, v=2)</span>\n\n...\n<span class=x>  missing: columns (0,3,4,8,13,24) tuple (1,0,0,1,1,0)</span>\n...\n<span class=x>NOT A COVERING ARRAY: 8 of 177100 column sets have gaps (8 missing tuples total)</span></div>'
             '<p class=fine>The Python checker takes about a minute here. The C time depends on your computer.</p></div>'
             '<div><h3>In the table</h3>'
             '<p>Michael Kuwahara\'s <a href="%s">CA(366; 6, 25, 2)</a>, five rows below the previous best, was checked this way when it was submitted and again on main. Every one of the 177,100 sets of 6 columns shows all 64 tuples.</p>'
             '<div class=facts><div><b>3,315</b><span>verified entries checked this way</span></div><div><b>629</b><span>array files, 23 GB, kept in public deposits</span></div><div><b>2</b><span>checkers written separately, in C and in Python</span></div></div>'
             '<p class=fine>Every array page gives the commands for its own array. The checkers: <a href="%s/blob/main/ca_verify.c">ca_verify.c</a> and <a href="%s/blob/main/ca_verify.py">ca_verify.py</a>.</p></div></div>'
             '</section>'
             '<section class=vpanel id=cphf data-panel=cphf hidden>'
             '<div class=vbar><a class=vback href="#" data-close>&larr; Back</a><h2>Covering perfect hash families</h2><span class=cnt>280 verified entries</span></div>'
             '<div class=vgrid><div>'
             '<p>The table does not check these covering arrays directly. It checks a much smaller object, a covering perfect hash family, and a theorem turns that into the array.</p>'
             '<div class=thm><b>The theorem.</b> A covering perfect hash family CPHF(n; k, q, t), with q a prime power, is a grid of n rows and k columns whose entries are vectors of length t with entries 0 to q&minus;1. '
             'For every set of t columns, some row must hold linearly independent vectors in those columns. '
             'Sherwood, Martirosyan and Colbourn (<a href="https://doi.org/10.1002/jcd.20067">2006</a>) showed it gives a covering array CA(n(q<sup>t</sup>&minus;1)+1; t, k, q): '
             'the all-zero run, plus a run for every row and every nonzero vector &beta;, where each column holds &beta; &middot; (that column\'s vector), mod q.</div>'
             '<h3>Why it works</h3>'
             '<p>Take two columns with independent vectors u and w, and any pair of symbols (a, b) we want to see there. The equations &beta; &middot; u = a and &beta; &middot; w = b have exactly one solution &beta;, '
             'because u and w are independent. For (0, 0) that is &beta; = 0, the all-zero run. For any other pair it is a nonzero &beta;, which is one of the runs. So every pair of symbols appears.</p></div>'
             '<div class=try><h3>Example: q = 3, t = 2, one row, four columns</h3>'
             '<p>Two vectors are independent when neither is a multiple of the other. Tap a vector to change it.</p>'
             '<div class=trow><div><div class=vecs id=vecs></div><ul class=pairs2 id=vpairs aria-live=polite></ul><div class=verdict id=vverdict></div></div>'
             '<div class=arrg id=varr aria-label="The covering array the family gives"></div></div></div></div>'
             '<div class=vfoot><div><div class=runh><h3>Commands to check it</h3></div>'
             '<p>In a copy of the repository (<code>git clone %s</code>), from its top folder. Each vector is written as one number, 3a + b for (a, b), so (0,1), (1,0), (1,1), (1,2) are 1 3 4 5.</p>'
             '<pre class="code out" id=runcphf>cc -O3 -pthread -o ca_verify ca_verify.c\ncc -O3 -o cphfcheck tools/cphf/cphfcheck.c -lm\n\nprintf \'1 3 4 5\\n\' &gt; toy.txt\n./cphfcheck toy.txt 2 3 full\n./cphfcheck toy.txt 2 3 expand toy_ca.txt\n./ca_verify toy_ca.txt 2 3\n\nprintf \'1 3 4 2\\n\' &gt; bad.txt\n./cphfcheck bad.txt 2 3 full</pre>'
             '<p class=fine>The last vector of bad.txt is 2, which is (0,2), twice (0,1).</p></div>'
             '<div><h3>What they print</h3>'
             '<div class=out>CPHF candidate: n=1 k=4 q=3 t=2 mode=full\nchecked 6 t-sets, uncovered 0\n<span class=c>RESULT: CPHF(1; 4, 3, 2) - gives CA(9; 2, 4, 3)</span>\nwrote CA(9; 2, 4, 3)\nread 9 rows x 4 columns over v=3 (t=2, 4 threads)\nchecked 6 column sets in 0.00 s (avx2, one-hot lanes)\n<span class=c>VERIFIED: CA(N=9; t=2, k=4, v=3) - all 6 column sets fully cover all 9 tuples</span>\nCPHF candidate: n=1 k=4 q=3 t=2 mode=full\nchecked 6 t-sets, <span class=x>uncovered 1</span>\n<span class=x>first uncovered: 0 3</span></div>'
             '<p class=fine>toy_ca.txt holds the same 9 runs as the array above. The thread count and the "avx2" note depend on your computer.</p></div>'
             '<div><h3>In the table</h3>'
             '<p>Each of these entries keeps its family as a certificate, checked exactly over every set of t columns after the merge. The array is rebuilt from the family when needed, and its SHA-256 is recorded in the row. '
             'For example, <a href="%s">CA(2663; 5, 121, 3)</a>:</p>'
             '<div class=facts><div><b>11</b><span>rows in the family</span></div><div><b>2,663</b><span>rows in the array it gives</span></div><div><b>198,792,594</b><span>sets of 5 columns, all accounted for</span></div></div>'
             '<p class=fine>Its family also has a cyclic symmetry, so only 8,214,570 of those sets had to be checked directly, and the symmetry covers the rest. Each of the 280 entries has a page with its family and the commands to check it, linked from its row in the table. Ten of them were first checked in October 2026 by repcheck, an earlier program for the same check, and their pages now use cphfcheck like the rest. How to rebuild and recheck any family: <a href="%s/blob/main/tools/cphf/README.md">tools/cphf/README.md</a>.</p></div></div>'
             '</section>'
             '<section class=vpanel id=cyclo data-panel=cyclo hidden>'
             '<div class=vbar><a class=vback href="#" data-close>&larr; Back</a><h2>Cyclotomy, checked by its symmetry</h2><span class=cnt>140 verified entries</span></div>'
             '<div class=vgrid><div>'
             '<p>A cyclotomic array is built from a prime p. Whether it has strength t is not a theorem for a given p. It has to be computed. The table computes it exactly, but it uses the array\'s own symmetry to check far fewer column sets.</p>'
             '<div class=thm><b>The array.</b> Pick a prime p, a number of symbols v that divides p&minus;1, and a primitive root g mod p, so every nonzero x mod p is g<sup>e</sup> for one e. '
             'Row r, column c holds e mod v, where c &minus; r = g<sup>e</sup>, and 0 where c = r (Colbourn, <a href="https://doi.org/10.1007/s10623-009-9333-8">2010</a>). '
             'With v = 2 that is 1 where c &minus; r is a non-square mod p and 0 where it is a square.</div>'
             '<h3>Why fewer sets are enough</h3>'
             '<p>Moving every row and every column along by one, so r becomes r + 1 and c becomes c + 1, leaves c &minus; r unchanged, so the array maps onto itself with its rows in a new order. '
             'Multiplying rows and columns by a square a does the same, because a(c &minus; r) has the same symbol as c &minus; r. A set of columns and its image under these moves show exactly the same combinations. '
             'Every set can be moved to one that contains column 0 and either column 1 or column g, so only those sets need checking.</p></div>'
             '<div class=try><h3>Example: v = 2, strength 3</h3>'
             '<p>Pick a prime. Then tap three column numbers to choose a set: it is shown in blue, and the set it moves to, containing column 0 and 1 or g, in gold.</p>'
             '<div class=prow><div style="flex:1 1 0"><div class=pchips id=cp></div><div class=cstat id=cst></div><div class=cpick id=cpk aria-live=polite></div></div><div style="flex:1.7 1 0"><div id=cgrid></div></div></div></div></div>'
             '<div class=vfoot><div><div class=runh><h3>Commands to check it</h3></div>'
             '<p>In a copy of the repository, from its top folder. The certificate for p = 19 is a few lines of JSON. The same certificate with p = 13 fails.</p>'
             '<pre class="code out" id=runcyc>cat &gt; c19.json &lt;&lt;\'EOF\'\n{"format": "construction-cert-1", "construction": "cyclo-1",\n "t": 3, "v": 2, "p": 19, "g": 2, "form": "plain",\n "expected": {"N": 19, "k": 19,\n  "array_sha256": "e47e4c6d8a68adf49d43c6a078c9cdf64eacb7b2abd37b6c3ee455f993e679a9"}}\nEOF\npython3 tools/construction_cert.py c19.json\n\ncat &gt; c13.json &lt;&lt;\'EOF\'\n{"format": "construction-cert-1", "construction": "cyclo-1",\n "t": 3, "v": 2, "p": 13, "g": 2, "form": "plain",\n "expected": {"N": 13, "k": 13,\n  "array_sha256": "64bf8345d86f971d7f6b7dc507e37aaceec9e5a889d8773c0e7aa409561ff171"}}\nEOF\npython3 tools/construction_cert.py c13.json</pre></div>'
             '<div><h3>What they print</h3>'
             '<div class=out>certificate c19.json: cyclo-1, t = 3, v = 2, p = 19, g = 2, plain form, 19 columns of 19\npass [cyclo_params]\npass [cyclo_symmetry]\npass [cyclo_coverage]\n...\nN = 19  k = 19  t = 3  v = 2  sha256 = e47e4c6d...\n<span class=c>CERTIFICATE VALID</span>\n\ncertificate c13.json: cyclo-1, t = 3, v = 2, p = 13, g = 2, plain form, 13 columns of 13\npass [cyclo_params]\npass [cyclo_symmetry]\n<span class=x>FAIL [cyclo_coverage] columns 0 and 1 (in check order): missing: columns (0,1,7) tuple (1,1,1)\nFAIL [cyclo_coverage] columns 0 and 2 (in check order): missing: columns (0,2,11) tuple (1,1,1)</span>\n...\n<span class=x>CERTIFICATE REJECTED: 2 failure(s) in cyclo_coverage</span></div>'
             '<p class=fine>Shortened: the ... stand for the checks of the symbols, the size and the hash, which pass in both runs, and the hash of the certificate file itself.</p></div>'
             '<div><h3>In the table</h3>'
             '<p>Ulrike Gr&ouml;mping\'s <a href="%s">CA(24172; 4, 6043, 6)</a> stacks four shifted copies of the cyclotomic array for p = 6043. It was checked this way. Every set of 4 columns can be moved to one containing column 0 and one of g<sup>0</sup> to g<sup>5</sup>, so:</p>'
             '<div class=facts><div><b>55,509,568,044,910</b><span>sets of 4 columns</span></div><div><b>109,372,340</b><span>checked directly</span></div></div>'
             '<p class=fine>About one set in 500,000. Each of the 140 entries has a page with its certificate and the commands to rebuild and check it, linked from its row in the table. The proof in full: <a href="%s/blob/main/tools/CONSTRUCTION_CERT.md">tools/CONSTRUCTION_CERT.md</a>, section cyclo-1.</p></div></div>'
             '</section>'
             '<section class=vpanel id=product data-panel=product hidden>'
             '<div class=vbar><a class=vback href="#" data-close>&larr; Back</a><h2>Products of two arrays</h2><span class=cnt>91 verified entries</span></div>'
             '<div class=vgrid><div>'
             '<p>Two covering arrays of strength 2 on the same symbols multiply into one with far more columns. The table checks each ingredient once, checks the conditions of the theorem, and builds the product, instead of reading every pair of its columns.</p>'
             '<div class=thm><b>The product.</b> Take A with N<sub>1</sub> rows and k<sub>1</sub> columns and B with N<sub>2</sub> rows and k<sub>2</sub> columns. The product has a column for every pair (i, j), so k<sub>1</sub>k<sub>2</sub> columns. '
             'Each row of A gives a row whose column (i, j) holds A\'s entry in column i. Each row of B gives a row whose column (i, j) holds B\'s entry in column j. That is N<sub>1</sub> + N<sub>2</sub> rows. '
             'Colbourn and Torres-Jimenez (<a href="%s">2013</a>, Corollary 4.3) showed that up to v of those rows can be left out: rows of A that differ from each other in every column, and rows of B that do the same, relabelled to read one symbol each, all different.</div>'
             '<h3>Why it works</h3>'
             '<p>Take two columns (i, j) and (i\', j\'). If j and j\' differ, the rows from B show every pair in them, because B covers columns j and j\'. If j = j\', then i and i\' differ and the rows from A show every pair of different symbols. '
             'A row that reads the same symbol c in every column only ever shows the pair (c, c), and the theorem shows that pair is always shown by another row that stays. So it can go.</p></div>'
             '<div class=try><h3>Example: two copies of CA(4; 2, 3, 2)</h3>'
             '<p>Tap a row of A and a row of B to leave them out. Each is relabelled to read one symbol across, 0 for A and 1 for B. The product shrinks from 8 rows to 6, and every pair of its 9 columns is still covered.</p>'
             '<div class=prow><div style="flex:4 1 0"><h4>A</h4><div class=pgrid id=pa></div></div><div style="flex:4 1 0"><h4>B</h4><div class=pgrid id=pb></div></div><div style="flex:10 1 0"><h4 id=pph>The product</h4><div class=pgrid id=pp></div></div></div><div class=pnote id=pn aria-live=polite></div></div></div>'
             '<div class=vfoot><div><div class=runh><h3>Commands to check it</h3></div>'
             '<p>In a copy of the repository, from its top folder. The first certificate leaves out row 0 of each ingredient. The second tries to leave out rows 0 and 1 of A, which agree in column 0.</p>'
             '<pre class="code out" id=runprod>cat &gt; prod.json &lt;&lt;\'EOF\'\n{"format": "construction-cert-1", "construction": "product-ctj-1", "t": 2, "v": 2,\n "first": {"rows": [[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]]},\n "second": {"rows": [[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]]},\n "constant": [[0], [0]],\n "expected": {"N": 6, "k": 9,\n  "array_sha256": "9930408cf8881e9f6b551900a9a79621d8336e7010675c4aedc5ac8bfcfcf2ae"}}\nEOF\npython3 tools/construction_cert.py prod.json --write prod.txt\n./ca_verify prod.txt 2 2\n\nsed \'s/"constant": \\[\\[0\\], \\[0\\]\\]/"constant": [[0, 1], []]/\' prod.json &gt; bad.json\npython3 tools/construction_cert.py bad.json</pre>'
             '<p class=fine>ca_verify is built with <code>cc -O3 -pthread -o ca_verify ca_verify.c</code>, as in the first example.</p></div>'
             '<div><h3>What they print</h3>'
             '<div class=out>...\nN = 6  k = 9  t = 2  v = 2  sha256 = 9930408c...\n<span class=c>CERTIFICATE VALID</span>\n<span class=c>VERIFIED: CA(N=6; t=2, k=9, v=2) - all 36 column sets fully cover all 4 tuples</span>\n\n<span class=x>FAIL [ctj_constant] top: rows 0 and 1 of the first ingredient agree in column 0, so they cannot both be made constant with distinct symbols</span>\n<span class=x>FAIL [sha256] the rebuilt array has canonical sha256 123cbe46..., the certificate claims 9930408c...</span>\n<span class=x>CERTIFICATE REJECTED: 2 failure(s) in ctj_constant, sha256</span></div>'
             '<p class=fine>Shortened: the ... stand for the lines that name the certificate and list the checks that pass, and long hashes are cut.</p></div>'
             '<div><h3>In the table</h3>'
             '<p>Bai XunDi\'s <a href="%s">CA(335; 2, 2210, 10)</a> is the product of Christopher Smolen\'s CA(120; 2, 13, 10) and Alexander LaVerdi\'s CA(225; 2, 170, 10), with ten rows of the second left out:</p>'
             '<div class=facts><div><b>120 + 225</b><span>rows in the ingredients</span></div><div><b>&minus;10</b><span>rows left out</span></div><div><b>335 &times; 2,210</b><span>the product</span></div></div>'
             '<p class=fine>Each of the 91 entries has a page with its certificate and the commands to rebuild and check it, linked from its row in the table. The proof in full: <a href="%s/blob/main/tools/CONSTRUCTION_CERT.md">tools/CONSTRUCTION_CERT.md</a>, section product-ctj-1.</p></div></div>'
             '</section>'
             '<section class=vpanel id=powercz data-panel=powercz hidden>'
             '<div class=vbar><a class=vback href="#" data-close>&larr; Back</a><h2>Power construction (Colbourn and Zhou)</h2><span class=cnt>50 verified entries</span></div>'
             '<div class=vgrid><div>'
             '<p>The array is assembled from a few small arrays, one per row of a pattern called a hash family. The table checks four conditions of the theorem exactly, then builds the array and compares its hash. It never reads the sets of columns of the large array.</p>'
             '<div class=thm><b>The theorem.</b> Take a hash family H with M rows and k columns, where the columns are the polynomials of degree below e over the field with q elements and each row is the polynomials evaluated at one point. Give each row i a small array Q<sub>i</sub> on q columns, the ingredient. '
             'Block i of the array is Q<sub>i</sub> with each column c replaced by its column H[i][c], and the blocks are stacked. Colbourn and Zhou (<a href="%s">2012</a>, Theorem 2.2 with Lemma 2.3) showed it is a CA(N; t, k, v) when '
             '<b>(W)</b> every ingredient has at least t columns, <b>(A)</b> two columns of H agree in at most e&minus;1 rows, which holds because two different polynomials of degree below e agree at fewer than e points, '
             '<b>(Q)</b> every ingredient shows the kinds of tuples it claims, a kind being how many times each symbol appears, and <b>(S)</b> every kind of tuple is claimed in more than (e&minus;1)&tau; rows, &tau; being the number of pairs of unequal values in it.</div>'
             '<h3>Why it works</h3>'
             '<p>Pick t columns and a tuple to find. A pair of positions wanting different values can be merged only in a row of H where the two columns agree, and by (A) that happens in at most e&minus;1 rows. So at most (e&minus;1)&tau; rows are spoiled, and by (S) some row whose ingredient claims this kind of tuple keeps every such pair apart. That ingredient has a run showing the tuple, by (Q) and (W), and its block copies the run into the chosen columns.</p></div>'
             '<div class=try><h3>Example: t = 2, v = 2, polynomials c<sub>0</sub> + c<sub>1</sub>x over GF(3)</h3>'
             '<p>Nine columns, the nine polynomials. Row 0 of H evaluates them at x = 0 and uses CA(4; 2, 3, 2), which shows every pair. Row 1 evaluates at x = 1 and uses three runs that show only the pairs 01 and 10. Tap two column numbers to see which row of H keeps them apart.</p>'
             '<div class=zchips id=zc></div>'
             '<div class=prow><div><h4>H, the hash family</h4><div class=zg id=zh></div></div><div><h4>The array: block 0, then block 1</h4><div class=zg id=za></div></div></div>'
             '<div class=pnote id=zn aria-live=polite></div></div></div>'
             '<div class=vfoot><div><div class=runh><h3>Commands to check it</h3></div>'
             '<p>In a copy of the repository, from its top folder. The second run drops row 1 of H, so the kind 01 is claimed in only one row, and (S) fails.</p>'
             '<pre class="code out" id=runpcz>cat &gt; pcz.json &lt;&lt;\'EOF\'\n{"format": "construction-cert-1", "construction": "powercz-1",\n "t": 2, "v": 2, "e": 2, "field": {"q": 3, "p": 3, "m": 1},\n "family": {"type": "reed-solomon", "rows": [\n   {"point": 0, "forbidden": [], "ingredient": "full"},\n   {"point": 1, "forbidden": [], "ingredient": "mixed"}]},\n "ingredients": {\n   "full": {"rows": [[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]], "covers": {"all": true}},\n   "mixed": {"rows": [[1, 0, 0], [0, 1, 0], [0, 0, 1]], "covers": {"weights": [1, 1]}}},\n "expected": {"N": 7, "k": 9,\n  "array_sha256": "772d70057dc58856fc094c7bed1f8dcff08811fd1f9f8d3073e5a49b1b639384"}}\nEOF\npython3 tools/construction_cert.py pcz.json --write pcz.txt\n./ca_verify pcz.txt 2 2\n\npython3 -c "import json; c = json.load(open(\'pcz.json\')); c[\'family\'][\'rows\'].pop(); del c[\'ingredients\'][\'mixed\']; c[\'expected\'][\'N\'] = 4; json.dump(c, open(\'bad.json\', \'w\'))"\npython3 tools/construction_cert.py bad.json</pre></div>'
             '<div><h3>What they print</h3>'
             '<div class=out>...\n<span class=c>pass [agreement]</span>\n<span class=c>pass [quilting]</span>\n<span class=c>pass [species]</span>\n...\n<span class=c>CERTIFICATE VALID</span>\n<span class=c>VERIFIED: CA(N=7; t=2, k=9, v=2) - all 36 column sets fully cover all 4 tuples</span>\n\n...\n<span class=x>FAIL [species] weight 1 (tau = 1) is declared in 1 rows; Lemma 2.3 needs more than (e-1)*tau = 1, i.e. at least 2</span>\n<span class=x>FAIL [sha256] the rebuilt array has canonical sha256 8370a8b8..., the certificate claims 772d7005...</span>\n<span class=x>CERTIFICATE REJECTED: 2 failure(s) in sha256, species</span></div>'
             '<p class=fine>Shortened: the ... stand for the other checks, the table of kinds and the lines that name the certificate, and long hashes are cut.</p></div>'
             '<div><h3>In the table</h3>'
             '<p>Christopher Smolen\'s <a href="%s">CA(184; 4, 729, 2)</a> matches the size Colbourn\'s table gives for this construction, now with the array itself checked. Its hash family has 9 rows over GF(9), with e = 3, and four small ingredients: one cut from the Paley CA(24; 4, 12, 2), two found by annealing, and the complement of one of those two.</p>'
             '<div class=facts><div><b>11,671,285,626</b><span>sets of 4 columns in the array</span></div><div><b>184</b><span>rows from 9 blocks</span></div><div><b>under a second</b><span>to check the certificate</span></div></div>'
             '<p class=fine>Each of the 50 entries has a page with its certificate and the commands to rebuild and check it, linked from its row in the table. The proof in full: <a href="%s/blob/main/tools/CONSTRUCTION_CERT.md">tools/CONSTRUCTION_CERT.md</a>, section Power CZ.</p></div></div>'
             '</section>'
             '<section class=vpanel id=fuse data-panel=fuse hidden>'
             '<div class=vbar><a class=vback href="#" data-close>&larr; Back</a><h2>Fused and Bush orthogonal arrays</h2><span class=cnt>35 verified entries</span></div>'
             '<div class=vgrid><div>'
             '<p>These arrays start from an orthogonal array of Bush, built from polynomials over a finite field, where every tuple of symbols appears in exactly one row. Fusing a symbol then gives up one symbol to save two rows, and it can be repeated. The table checks that the field is a field and that the sizes fit the theorems, then builds the array and compares its hash. It never reads the sets of columns of the large array.</p>'
             '<div class=thm><b>The theorems.</b> Bush (<a href="%s">1952</a>): for a prime power q, t &le; q and t &le; k &le; q+1, take one row for each polynomial f = a<sub>0</sub> + a<sub>1</sub>x + &hellip; + a<sub>t&minus;1</sub>x<sup>t&minus;1</sup> over the field with q elements. Column x holds f(x), and when k = q+1 one more column holds a<sub>t&minus;1</sub>. The first k columns are an orthogonal array OA(q<sup>t</sup>; t, k, q), which is also a covering array. '
             '<br><br>Colbourn, K&eacute;ri, Rivas Soriano and Schlage-Puchta (<a href="%s">2010</a>, Lemma 3.1): let A be a CA(N; t, k, v+1) with t &ge; 2, and pick two different rows z and r. In each column swap the symbol of row z with v, so row z reads v everywhere. Delete rows z and r, and in every other row replace a v by the entry of row r in that column, or by 0 if that entry is v. The result is a CA(N&minus;2; t, k, v).</div>'
             '<h3>Why it works</h3>'
             '<p>For Bush, t columns fix t values of a polynomial of degree below t, and exactly one such polynomial takes any t given values at t points. The same holds when the last column, the top coefficient, is one of the t. '
             'For fusing, take t columns and a tuple with no v in it. Some row shows it, and it is not row z, which is all v. If that row is not row r, it has no v in these columns, so nothing in it changes. If it is row r, take the row showing the same tuple with v in place of its first symbol. That row is not z or r, and the replacement puts row r\'s first symbol back, so it shows the tuple now. This is where t &ge; 2 is needed.</p></div>'
             '<div class=try><h3>Example: OA(9; 2, 4, 3) over GF(3), fused to a CA(7; 2, 4, 2)</h3>'
             '<p>The nine rows are the polynomials a<sub>0</sub> + a<sub>1</sub>x. Columns 0, 1 and 2 hold the values at x = 0, 1, 2 and column 3 holds a<sub>1</sub>. Symbol 2 is fused away. Tap a row of the first array to make it row r, and the row r before it becomes row z. Any two rows work. Skip the swap to see what goes wrong without it.</p>'
             '<div class=zchips id=fc></div>'
             '<div class=fkey><i style="box-shadow:inset 0 0 0 2px #c98a00"></i>row z<i style="box-shadow:inset 0 0 0 2px var(--acc)"></i>row r<i style="box-shadow:inset 0 -3px 0 #b3261e"></i>changed</div>'
             '<div class=prow><div><h4>The Bush array</h4><div class=fgr id=fa></div></div><div><h4 id=fbh>After the swap</h4><div class=fgr id=fb></div></div><div><h4>The fused array</h4><div class=fgr id=fr></div></div></div>'
             '<div class=pnote id=fn aria-live=polite></div></div></div>'
             '<div class=vfoot><div><div class=runh><h3>Commands to check it</h3></div>'
             '<p>In a copy of the repository, from its top folder. The certificate names only the field, the sizes and rows z and r, and the checker builds the rest. The second run gives the same row twice, which the lemma does not allow.</p>'
             '<pre class="code out" id=runfuse>cat &gt; fuse.json &lt;&lt;\'EOF\'\n{"format": "construction-cert-1", "construction": "fuse-1", "t": 2, "v": 2,\n "input": {"bush": {"field": {"q": 3, "p": 3, "m": 1}, "k": 4}},\n "rows": [0, 1],\n "expected": {"N": 7, "k": 4,\n  "array_sha256": "0bfd727bbd822aee65309da6661148a1efac64a8fb8bfc62343fdd62d119495b"}}\nEOF\npython3 tools/construction_cert.py fuse.json --write fuse.txt\n./ca_verify fuse.txt 2 2\n\nsed \'s/"rows": \\[0, 1\\]/"rows": [3, 3]/\' fuse.json &gt; bad.json\npython3 tools/construction_cert.py bad.json</pre></div>'
             '<div><h3>What they print</h3>'
             '<div class=out>...\n<span class=c>pass [bush]</span>\n<span class=c>pass [fuse_strength]</span>\n<span class=c>pass [fuse_rows]</span>\n...\n<span class=c>CERTIFICATE VALID</span>\n<span class=c>VERIFIED: CA(N=7; t=2, k=4, v=2) - all 6 column sets fully cover all 4 tuples</span>\n\n...\n<span class=x>FAIL [fuse_rows] rows [3, 3] are not two distinct rows of the input of every fuse (9 rows at the last)</span>\n...\n<span class=x>CERTIFICATE REJECTED: 2 failure(s) in assembly, fuse_rows</span></div>'
             '<p class=fine>Shortened: the ... stand for the other checks and the lines that name the certificate. With rows [0, 1] the fused array is rows 0 0 0 0, 1 1 0 1, 1 0 1 1, 0 1 1 1, 1 0 1 0, 1 1 0 0 and 0 1 1 0, the same as the example above with z = 0 and r = 1.</p></div>'
             '<div><h3>In the table</h3>'
             '<p>Christopher Smolen\'s <a href="%s">CA(707271; 4, 30, 24)</a> matches the size Colbourn\'s table gives for this construction, now with the array itself checked. It is the Bush OA(29<sup>4</sup>; 4, 30, 29) fused five times, from 29 symbols down to 24, two rows each time.</p>'
             '<div class=facts><div><b>707,281 &minus; 10</b><span>rows, Bush array less five fuses</span></div><div><b>27,405</b><span>sets of 4 columns, 331,776 tuples each</span></div><div><b>about 13 seconds</b><span>to rebuild and check from the certificate</span></div></div>'
             '<p class=fine>Each of the 35 entries has a page with its certificate and the commands to rebuild and check it, linked from its row in the table. Eight are Bush arrays on their own, with no fuse. The proofs in full: <a href="%s/blob/main/tools/CONSTRUCTION_CERT.md">tools/CONSTRUCTION_CERT.md</a>, section fuse-1.</p></div></div>'
             '</section>'
             '<section class=vpanel id=sms data-panel=sms hidden>'
             '<div class=vbar><a class=vback href="#" data-close>&larr; Back</a><h2>Shokri, Moura and Stevens</h2><span class=cnt>19 verified entries</span></div>'
             '<div class=vgrid><div>'
             '<p>These arrays come from linear algebra over a finite field. Each column is a vector of length t. When t columns are linearly independent, the q<sup>t</sup> combinations of the rows show every tuple on them. One way of labeling the columns always leaves some sets of t columns dependent, so the construction uses three labelings. The hard part is that no set of t columns is dependent in all three, which Shokri, Moura and Stevens prove with the geometry of Moebius planes. The table does not rely on that proof. For the given q it lists the hyperplanes and checks the property exactly, then builds the array and compares its hash.</p>'
             '<div class=thm><b>The theorem.</b> Shokri, Moura and Stevens (<a href="%s">2025</a>, Theorem 5.1): let q be an odd prime power and &alpha; a primitive element of the field with q<sup>4</sup> elements, each power of &alpha; written as a vector of length 4 over the field with q elements. For j = 1, 2, 3 let G<sub>j</sub> be the matrix with (q<sup>2</sup>+1)/2 columns whose column i is &alpha; to the power l<sub>j</sub>(q+1)c<sub>i</sub>, with l = 1, 2, 4. Block j is the q<sup>4</sup> combinations uG<sub>j</sub>. If no 4 columns lie in a common hyperplane in all three labelings, the three blocks, with two of their three all-zero rows removed, are a CA(3q<sup>4</sup>&minus;2; 4, (q<sup>2</sup>+1)/2, q).'
             '<br><br>Their Theorem 6.2: with G<sub>0</sub> the first labeling on all q<sup>2</sup>+1 columns, H<sub>2</sub> and H<sub>4</sub> the second and third on the (q<sup>2</sup>+1)/2 columns of one half, and R a CA(N; 3, (q<sup>2</sup>+1)/2, q), the rows A(G<sub>0</sub>), then A(H<sub>2</sub>) | A(H<sub>2</sub>), then A(H<sub>4</sub>) | A(H<sub>4</sub>)+1, then R | R+e for each of the other q&minus;2 nonzero e are a CA(3q<sup>4</sup> + (q&minus;2)N; 4, q<sup>2</sup>+1, q). '
             '<br><br>The x-plication of Shokri and Moura (<a href="%s">2025</a>, Theorem 5.2.6 of Shokri\'s thesis): take x copies of the q<sup>2</sup>+q+1 columns of a projective plane over GF(q), labeled two ways, G<sub>1</sub> and G<sub>2</sub>. Row block 0 is A(G<sub>1</sub>) and row block 1 is A(G<sub>2</sub>), further blocks are a CA of strength 2, block r shifted on copy l by D[r][l] for a difference covering array D, and a last block covers the sets of three copies. The result is a CA of strength 3 with x(q<sup>2</sup>+q+1) columns.</div>'
             '<h3>Why it works</h3>'
             '<p>If 4 columns of G are independent, u &rarr; uG on those columns hits every vector of length 4, so the block shows every tuple there, each exactly once. If they are dependent, only q<sup>3</sup> of the q<sup>4</sup> tuples appear. Four vectors are dependent exactly when they lie in a common hyperplane, and with &alpha; primitive every hyperplane is a rotation of one set of exponents. So the condition on all three labelings becomes a finite search, and the checker runs it in full. At q = 25 the search meets 1,480,648 triples of columns, in about a second.</p>'
             '<p>Theorem 6.2 doubles the columns by pairing column x with its twin x + (q<sup>2</sup>+1)/2. Four columns with different x are covered as in Theorem 5.1. Two pairs of twins are independent in G<sub>0</sub>, which the checker tests. One pair of twins plus two other columns: a tuple whose two twin entries differ by d comes from the block that adds d on the right half, since H<sub>2</sub>, H<sub>4</sub> and R are independent on the three different x. x-plication works the same way with three columns. Different positions in the plane are independent in G<sub>1</sub> or G<sub>2</sub>. Two in the same position on different copies are handled by the shift D. Three in the same position on three copies are handled by the last block.</p></div>'
             '<div class=try><h3>Examples: Theorem 5.1, Theorem 6.2 and x-plication</h3>'
             '<div class=zchips id=smx></div><div class=xpane id=sm1><h4 style="margin-top:12px">Theorem 5.1 at q = 5, a CA(1873; 4, 13, 5)</h4>'
             '<p>Here are G<sub>1</sub>, G<sub>2</sub> and G<sub>3</sub> for q = 5, each 4 rows by 13 columns. Tap four column numbers to see which labelings keep them independent. Each block has 625 rows, and the array has 3 &times; 625 &minus; 2 = 1,873.</p>'
             '<div class=zchips id=sc></div>'
             '<div class=srow><div class=sgw><h4>G<sub>1</sub>, block 1</h4><div class=sgr id=sg0></div></div><div class=sst id=ss0></div></div>''<div class=srow><div class=sgw><h4>G<sub>2</sub>, block 2</h4><div class=sgr id=sg1></div></div><div class=sst id=ss1></div></div>''<div class=srow><div class=sgw><h4>G<sub>3</sub>, block 3</h4><div class=sgr id=sg2></div></div><div class=sst id=ss2></div></div>'
             '<div class=pnote id=sn aria-live=polite></div></div>'
             '<div class=xpane id=sm2 hidden><h4 style="margin-top:12px">Theorem 6.2 at q = 3, a CA(294; 4, 10, 3)</h4><p>Ten columns in two halves. Column x + 5 is the twin of column x. The rows are A(G<sub>0</sub>), 81 rows; A(H<sub>2</sub>) | A(H<sub>2</sub>), 81; A(H<sub>4</sub>) | A(H<sub>4</sub>)+1, 81; and R | R+2, 51, with R the CA(51; 3, 5, 3) from two orthogoval planes. Tap four columns. Each of the 81 tuples is colored by the block that shows it, tried in the order the proof uses. Tap a block below to leave it out.</p>'
             '<div id=b2p style="margin:4px 0 10px"></div><div class=zchips id=b2o></div><div class=prow><div style="flex:1.4 1 0"><h4>The 81 tuples on your columns</h4><div class=xg id=b2g></div></div><div style="flex:1 1 0"><div class=pnote id=b2n aria-live=polite style="margin-top:28px"></div></div></div></div>'
             '<div class=xpane id=sm3 hidden><h4 style="margin-top:12px">x-plication at q = 3, a CA(87; 3, 39, 3)</h4><p>Three copies of the 13 points of the projective plane over GF(3), so 39 columns. The rows are A(G<sub>1</sub>) shifted by D[0], 27 rows; A(G<sub>2</sub>) shifted by D[1], 27; a CA(15; 2, 13, 3) shifted by D[2], 15; and a last block of 18 rows, constant on each copy. Tap three columns. Each of the 27 tuples is colored by the block that shows it. Tap a block below to leave it out.</p>'
             '<div id=b3p style="margin:4px 0 10px"></div><div class=zchips id=b3o></div><div class=prow><div style="flex:1.4 1 0"><h4>The 27 tuples on your columns</h4><div class=xg id=b3g></div></div><div style="flex:1 1 0"><div class=pnote id=b3n aria-live=polite style="margin-top:28px"></div></div></div></div>'
             '</div></div>'
             '<div class=vfoot><div><div class=runh><h3>Commands to check it</h3></div>'
             '<p>In a copy of the repository, from its top folder. The certificate names the field, the quartic that gives &alpha; and the choice of columns, and the checker builds the rest. The second run gives all three labelings the same multiplier, so they are one labeling three times.</p>'
             '<pre class="code out" id=runsms>cat &gt; sms.json &lt;&lt;\'EOF\'\n{"format": "construction-cert-1", "construction": "sms51-1", "t": 4, "v": 5,\n "field": {"q": 5, "p": 5, "m": 1},\n "quartic": [2, 0, 2, 1, 1],\n "p": "0000000000000",\n "expected": {"N": 1873, "k": 13,\n  "array_sha256": "9e649a73b6dc267dfb580a81f9b24c6ed3817f562e7c382b150898e50727c333"}}\nEOF\npython3 tools/construction_cert.py sms.json --write sms.txt\n./ca_verify sms.txt 4 5\n\npython3 -c "import json; c = json.load(open(\'sms.json\')); c[\'multipliers\'] = [1, 1, 1]; json.dump(c, open(\'bad.json\', \'w\'))"\npython3 tools/construction_cert.py bad.json\n\npython3 tools/sms_theorem62.py 3 --certificate c62.json &gt; a62.txt\npython3 tools/construction_cert.py c62.json\n./ca_verify a62.txt 4 3\n\npython3 tools/sm_xplication.py q 3 --certificate cx.json &gt; ax.txt\npython3 tools/construction_cert.py cx.json\n./ca_verify ax.txt 3 3</pre>'
             '<p>The last two groups build the examples for Theorem 6.2 and x-plication with the table\'s own scripts, which write a certificate beside the array. The checker then rebuilds each array from its certificate alone and compares the hash.</p></div>'
             '<div><h3>What they print</h3>'
             '<div class=out>...\n<span class=c>pass [quartic]</span>\n<span class=c>pass [hyperplanes]</span>\n<span class=c>pass [actm]</span>\n...\n<span class=c>CERTIFICATE VALID</span>\n<span class=c>VERIFIED: CA(N=1873; t=4, k=13, v=5) - all 715 column sets fully cover all 625 tuples</span>\n\n...\n<span class=x>FAIL [actm] columns [0, 4, 8, 10] of the full ovoid (distinct x) are dependent in all three labelings (multipliers [1, 1, 1])</span>\n<span class=x>FAIL [sha256] the rebuilt array has canonical sha256 300c4df1..., the certificate claims 9e649a73...</span>\n<span class=x>CERTIFICATE REJECTED: 2 failure(s) in actm, sha256</span>\n\n...\n<span class=c>CERTIFICATE VALID (0.00 s)</span>\n<span class=c>VERIFIED: CA(N=294; t=4, k=10, v=3) - all 210 column sets fully cover all 81 tuples</span>\n...\n<span class=c>CERTIFICATE VALID (0.00 s)</span>\n<span class=c>VERIFIED: CA(N=87; t=3, k=39, v=3) - all 9139 column sets fully cover all 27 tuples</span></div>'
             '<p class=fine>Shortened: the ... stand for the other checks and the lines that name the certificate, and long hashes are cut. The quartic is x<sup>4</sup> + x<sup>3</sup> + 2x<sup>2</sup> + 2, constant term first in the file.</p></div>'
             '<div><h3>In the table</h3>'
             '<p>Shokri, Moura and Stevens give the size <a href="%s">CA(1171873; 4, 313, 25)</a> in their paper. The array was built here from their Theorem 5.1 over GF(25) and checked through its certificate. Katsutoshi Hashimoto has since lowered this size to 1,171,825 with a covering perfect hash family. Their Theorem 6.2 gives <a href="%s">CA(1890050; 4, 626, 25)</a> from the same field, with a strength 3 ingredient of 31,225 rows, and x-plication gives Shokri and Moura\'s <a href="%s">CA(74425; 3, 16275, 25)</a>, 25 copies of the 651 points of the plane over GF(25). Each certificate checks in about half a minute.</p>'
             '<div class=facts><div><b>392,292,290</b><span>sets of 4 columns, 390,625 tuples each</span></div><div><b>3 &times; 390,625 &minus; 2</b><span>rows from three blocks</span></div><div><b>about 7 seconds</b><span>to rebuild and check from the certificate</span></div></div>'
             '<p class=fine>Each of the 19 entries has a page with its certificate and the commands to rebuild and check it, linked from its row in the table. Four come from Theorem 5.1, five from Theorem 6.2 and ten from x-plication. The proofs in full: <a href="%s/blob/main/tools/CONSTRUCTION_CERT.md">tools/CONSTRUCTION_CERT.md</a>, sections sms51-1, sms65-1 and sm-xplication-1.</p></div></div>'
             '</section>'
             '<section class=vpanel id=small data-panel=small hidden>'
             '<div class=vbar><a class=vback href="#" data-close>&larr; Back</a><h2>Zero sum, Roux doubling, weight classes</h2><span class=cnt>8 verified entries</span></div>'
             '<div class=vgrid><div>'
             '<p>Three short constructions, each checked by its own reason rather than by reading every set of columns. The zero sum array and the weight classes are built from nothing but their parameters. Roux doubling glues three arrays already in the table into one with twice the columns. The table checks the conditions each proof needs, builds the array and compares its hash.</p>'
             '<div class=thm><b>The theorems.</b> <i>Zero sum</i> (<a href="%s">Hedayat, Sloane and Stufken 1999</a>): the v<sup>t</sup> rows (x<sub>1</sub>, &hellip;, x<sub>t</sub>, x<sub>1</sub> + &hellip; + x<sub>t</sub> mod v) are an OA(v<sup>t</sup>; t, t+1, v), for every v, prime power or not. '
             '<br><br><i>Weight classes</i> (<a href="%s">Johnson and Entringer 1989</a>, <a href="%s">Torres-Jimenez, Izquierdo-Marquez, Gonz&aacute;lez-G&oacute;mez and Avila-George 2015</a>): take every binary vector of length k whose number of ones is in a set W. It is a CA of strength t exactly when, for every a from 0 to t, some weight in W lies between a and a + k &minus; t. '
             '<br><br><i>Roux doubling</i> (<a href="%s">Martirosyan and Colbourn 2005</a>, Corollary 2.2): from A of strength t, C of strength t&minus;1, both over v symbols, and E of strength t&minus;2 over v<sup>2</sup> symbols, each with h columns, the rows [A|A], then [C|C+d] for d = 1 to v&minus;1, then [E div v|E mod v] are a CA of strength t with 2h columns.</div>'
             '<h3>Why it works</h3>'
             '<p>Zero sum: any t of the t+1 columns fix the missing one, since it is the sum minus the others, so every t-tuple appears exactly once. Weight classes: swapping columns turns a vector of weight w into another of weight w, so every set of t columns looks the same as the first t. A tuple with a ones there extends to a row of weight w exactly when the other k&minus;t columns can hold w&minus;a ones. '
             'Roux: call column j and column j+h twins. Without twins, the rows [A|A] do it. With one pair of twins, tuples that agree on the pair come from [A|A], and tuples that differ by d come from the block of d. With two or more pairs, E carries both entries of each pair in one symbol.</p></div>'
             '<div class=try><h3>Example: three small arrays</h3>'
             '<div class=zchips id=xc></div>'
             '<div class=xpane id=xz><p>Pick v. The array has v<sup>2</sup> rows (x, y, x + y mod v). The grid counts how often each pair of symbols appears on the two columns you choose. Every count is 1, even for v = 6, where there is no field with 6 elements.</p><div class=zchips id=xzv></div><div class=zchips id=xzp></div><div class=xg id=xzg></div><div class=pnote id=xzn aria-live=polite></div></div>'
             '<div class=xpane id=xw hidden><p>k = 5 columns, strength t = 3. Tap the weights to include. Johnson and Entringer take the weights 1 and 4, which gives 10 rows.</p><div class=zchips id=xwb></div><div class=prow><div><h4>The rule, for each number a of ones in a 3-tuple</h4><ul class=wlist id=xwl></ul></div><div><h4 id=xwh>The rows</h4><div class=xg id=xwg></div></div></div><div class=pnote id=xwn aria-live=polite></div></div>'
             '<div class=xpane id=xr hidden><p>t = 3, v = 2, h = 3. A is all 8 rows of length 3, C is CA(4; 2, 3, 2) and E is the 4 rows 000, 111, 222, 333 over 4 symbols. Columns 0 to 2 and 3 to 5 are twins. Tap three columns to see which block shows each tuple. Leave out the C block to see what goes wrong.</p><div class=zchips id=xrb></div><div class=prow><div style="flex:1 1 0"><h4>The array, 8 + 4 + 4 rows</h4><div class=xg id=xrg></div></div><div style="flex:1.2 1 0"><h4>The 8 tuples on your columns</h4><div class=xg id=xrt></div><div class=pnote id=xrn aria-live=polite></div></div></div></div>'
             '</div></div>'
             '<div class=vfoot><div><div class=runh><h3>Commands to check it</h3></div>'
             '<p>In a copy of the repository, from its top folder. The two certificates need nothing but their parameters. The last run drops the weight 4, so a 3-tuple with two ones has no weight to come from.</p>'
             '<pre class="code out" id=runsmall>cat &gt; zs.json &lt;&lt;\'EOF\'\n{"format": "construction-cert-1", "construction": "zerosum-1", "t": 2, "v": 6,\n "expected": {"N": 36, "k": 3,\n  "array_sha256": "27908032404f2433ec2aa61c23082e494135ef58631040d37f5652a0ab39a62a"}}\nEOF\npython3 tools/construction_cert.py zs.json --write zs.txt\n./ca_verify zs.txt 2 6\n\ncat &gt; wc.json &lt;&lt;\'EOF\'\n{"format": "construction-cert-1", "construction": "weightclass-1", "t": 3, "v": 2, "k": 5,\n "weights": [1, 4], "expected": {"N": 10, "k": 5,\n  "array_sha256": "d2cc6a57cb0173ea6b0fe83f1858dffecfb4cd14e9fb6e29f3aff9ed8d2171dd"}}\nEOF\npython3 tools/construction_cert.py wc.json --write wc.txt\n./ca_verify wc.txt 3 2\n\nsed \'s/"weights": \\[1, 4\\]/"weights": [1]/\' wc.json &gt; bad.json\npython3 tools/construction_cert.py bad.json</pre></div>'
             '<div><h3>What they print</h3>'
             '<div class=out>...\n<span class=c>pass [zs_coverage]</span>\n...\n<span class=c>CERTIFICATE VALID</span>\n<span class=c>VERIFIED: CA(N=36; t=2, k=3, v=6) - all 3 column sets fully cover all 36 tuples</span>\n...\n<span class=c>pass [wc_coverage]</span>\n...\n<span class=c>CERTIFICATE VALID</span>\n<span class=c>VERIFIED: CA(N=10; t=3, k=5, v=2) - all 10 column sets fully cover all 8 tuples</span>\n\n...\n<span class=x>FAIL [wc_coverage] no weight of [1] covers a t-tuple with 2 ones (it needs a weight in 2..4)</span>\n<span class=x>FAIL [N] the array has N = 5 rows, the certificate claims 10</span>\n...\n<span class=x>CERTIFICATE REJECTED: 3 failure(s) in N, sha256, wc_coverage</span></div>'
             '<p class=fine>Shortened: the ... stand for the other checks and the lines that name the certificate. A Roux certificate names its three ingredients by rows of the table, so it is checked from a copy of the repository. Its page gives the command.</p></div>'
             '<div><h3>In the table</h3>'
             '<p>Bai XunDi\'s <a href="%s">CA(142190; 5, 2908, 5)</a> is a Roux doubling at h = 1,454 that beats the previous best of 144,290. Its ingredients are Christopher Smolen\'s CA(49985; 5, 1562, 5) and Arhan Canli\'s CA(7445; 4, 1454, 5) and CA(62425; 3, 3738, 25), each rebuilt from its own certificate and matched to its hash. '
             'The zero sum <a href="%s">CA(11390625; 6, 7, 15)</a> has 15 symbols, so no field gives it, and the weight class <a href="%s">CA(142506; 10, 29, 2)</a> uses the weights 5 and 25.</p>'
             '<div class=facts><div><b>49,985 + 4 &times; 7,445 + 62,425</b><span>rows of the Roux doubling</span></div><div><b>about 50 seconds</b><span>to rebuild its ingredients and check it</span></div><div><b>under a second</b><span>for the zero sum and weight class certificates</span></div></div>'
             '<p class=fine>Each of the 8 entries has a page with its certificate and the commands to rebuild and check it, linked from its row in the table. Five are zero sum arrays, two are Roux doublings and one is a weight class array. The proofs in full: <a href="%s/blob/main/tools/CONSTRUCTION_CERT.md">tools/CONSTRUCTION_CERT.md</a>, sections roux-1, weightclass-1 and zerosum-1.</p></div></div>'
             '</section>'
             '<section class=vpanel id=derived data-panel=derived hidden>'
             '<div class=vbar><a class=vback href="#" data-close>&larr; Back</a><h2>Derived sizes</h2><span class=cnt>1,208 computed sizes</span></div>'
             '<div class=vgrid><div>'
             '<p>Some sizes come from no array of their own. They follow from arrays already in the table by a proven rule, such as fusing a symbol or adding a column. These are derived sizes. They are arithmetic, not arrays, so the check is the arithmetic. Every one is written with its working, each ingredient named as CAN(t, k, v) = N, and the whole list is rebuilt from the table on every change to main. A second program, written without the first one\'s code, recomputes every line.</p>'
             '<div class=thm><b>The rules the best known sizes use.</b> From Colbourn, K&eacute;ri, Rivas Soriano and Schlage-Puchta (<a href="%s">2010</a>): '
             '<br><br><i>Fuse</i>, Lemma 3.1: CAN(t, k, v) &le; CAN(t, k, v+1) &minus; 2. '
             '<br><i>Derive</i>, (7): CAN(t, k, v) &le; CAN(t+1, k+1, v) / v, rounded down. '
             '<br><i>Add a column</i>, Theorem 3.2: CAN(t, k, v) &le; CAN(t, k&minus;1, v) + v(v&minus;1) CAN(t&minus;2, k&minus;2, v). '
             '<br><br>The list of derived sizes also uses composition, products, Power CT and a few more, at the points where they beat the counted sizes. Only fuse, derive and add a column count toward the best known sizes, on 630 lines of the frame file.</div>'
             '<h3>Why it works</h3>'
             '<p>Fuse is the lemma in the fused arrays example. Derive keeps the rows that have the rarest symbol of one column, at most 1/v of the rows, and drops that column, which costs one strength. To add a column, copy the last column. Sets of t columns that do not use both copies are covered by the old array. Sets that do are covered where the copies agree, and for each ordered pair of different symbols x, y, a strength t&minus;2 array on the other columns with x and y written in the two copies covers the rest.</p></div>'
             '<div class=try><h3>Example: adding a column to OA(8; 3, 4, 2)</h3>'
             '<p>The zero sum array OA(8; 3, 4, 2) gets a fifth column, a copy of column 3. For t = 3 the strength 1 array is just the two constant rows, so each of the pairs (0, 1) and (1, 0) adds 2 rows: 8 + 2 &times; 1 &times; 2 = 12. An added row is named by the pair it puts in columns 3 and 4 and the symbol it repeats in columns 0 to 2. Tap three columns to see where each tuple comes from. Leave out the added rows to see why they are there.</p>'
             '<div class=zchips id=dc></div>'
             '<div class=prow><div style="flex:1 1 0"><h4>The array, 8 + 4 rows</h4><div class=xg id=dg></div></div><div style="flex:1.2 1 0"><h4>The 8 tuples on your columns</h4><div class=xg id=dt></div><div class=pnote id=dn aria-live=polite></div></div></div></div></div>'
             '<div class=vfoot><div><div class=runh><h3>Commands to check it</h3></div>'
             '<p>In a copy of the repository, from its top folder. The first command rebuilds every derived size from the table and writes table/derived.csv, and takes a few minutes. git then compares it with the file on main, and prints nothing when they agree. The last line shows one working.</p>'
             '<pre class="code out" id=runder>python3 tools/derive_table.py\ngit status --short table\ngrep "^3,4,15180," table/derived.csv</pre></div>'
             '<div><h3>What they print</h3>'
             '<div class=out>round 1: 66184 changed (27 s)\n...\nround 8: 0 changed (182 s)\n<span class=c>3,4,15180,832,844,1.42,add1,"CAN(3,15179,4)=784 + 4x(4-1)x4",1</span></div>'
             '<p class=fine>The rounds repeat the rules until nothing changes. The times depend on your computer. git prints nothing, since the rebuilt file is the same as the one on main. The line reads t, v, k, N, the counted size there, how much smaller N is in percent, the rule and its working.</p></div>'
             '<div><h3>In the table</h3>'
             '<p><a href="%s">CA(832; 3, 15180, 4)</a> adds one column to the covering perfect hash family array CA(784; 3, 15179, 4): 784 + 4 &times; 3 &times; 4 = 832 rows. No array of that size is on file, but the size is proven, so it counts as the best known there, below the 844 the counted rows give.</p>'
             '<div class=facts><div><b>1,208</b><span>derived sizes in table/derived.csv</span></div><div><b>630</b><span>of them count toward the best known sizes</span></div><div><b>every change to main</b><span>rebuilds and rechecks them</span></div></div>'
             '<p class=fine>How the frame file uses them, and the rules in full: <a href="%s/blob/main/table/README.md">table/README.md</a>, sections derived.csv and the frame file.</p></div></div>'
             '</section>'
             '<section class=vpanel id=bounds data-panel=bounds hidden>'
             '<div class=vbar><a class=vback href="#" data-close>&larr; Back</a><h2>Lower bounds</h2><span class=cnt>876 ranges, 175 sizes proven exact</span></div>'
             '<div class=vgrid><div>'
             '<p>Every size in the table is an upper bound: someone built an array that big. A lower bound proves that no smaller array exists. Where the two meet, the size is exact, and the table marks it optimal. The bounds are computed from published theorems by one program, which writes each range of k with its bound, the rule and the paper. Its tests recompute every rule on their own and check each range against it.</p>'
             '<div class=thm><b>Three of the rules.</b> '
             '<br><br><i>Counting</i>: CAN(t, k, v) &ge; v<sup>t</sup>. '
             '<br><i>Fixing a symbol</i> (<a href="%s">2011</a>): CAN(t, k, v) &ge; v CAN(t&minus;1, k&minus;1, v). '
             '<br><i>Kleitman and Spencer</i> (<a href="%s">1973</a>, Theorem 1): CAN(2, k, 2) is the least N with C(N&minus;1, &lceil;N/2&rceil;) &ge; k, exactly. '
             '<br><br>The table uses 14 rules in all, among them Katona, Poljak and Tuza, Stevens, Moura and Mendelsohn, Choi, Kim and Oh, and the bounds on orthogonal arrays of Bush and of Kounias and Petros.</div>'
             '<h3>Why it works</h3>'
             '<p>Counting: t columns have v<sup>t</sup> tuples to show, one row each at best. Fixing a symbol: the rows with symbol s in one column, with that column dropped, cover every (t&minus;1)-tuple on the rest, so each of the v symbols needs CAN(t&minus;1, k&minus;1, v) rows of its own. Kleitman and Spencer: put a row of zeros first. Each other column is then a set of rows, and two columns cover all four pairs exactly when the two sets meet and neither contains the other, since the row of zeros gives 00. They counted the largest such family exactly.</p></div>'
             '<div class=try><h3>Example: binary strength 2, exact</h3>'
             '<p>Pick N. The columns are a 0 on top, then every way of placing &lceil;N/2&rceil; ones in the other N&minus;1 rows. Two of those sets always meet and never contain each other, so every pair of columns shows 00, 01, 10 and 11, and Kleitman and Spencer showed no N-row array has more columns. Tap two column numbers to see their pairs.</p>'
             '<div class=zchips id=bc></div>'
             '<div class=prow><div style="flex:2 1 0"><h4 id=bh>The array</h4><div class=xg id=bg></div></div><div style="flex:1 1 0"><h4>CAN(2, k, 2), exact</h4><div class=xg id=bt></div></div></div><div class=pnote id=bn aria-live=polite></div></div></div>'
             '<div class=vfoot><div><div class=runh><h3>Commands to check it</h3></div>'
             '<p>In a copy of the repository, from its top folder. The first command rebuilds every bound and writes table/lower_bounds.csv, git compares it with the file on main, and the last line shows the exact values for binary strength 2 up to 15 columns.</p>'
             '<pre class="code out" id=runlb>python3 tools/lower_bounds.py\ngit status --short table\ngrep "^2,2,[0-9]*,[0-9]*,[4-7],R3" table/lower_bounds.csv | cut -d, -f1-6</pre></div>'
             '<div><h3>What they print</h3>'
             '<div class=out>lower_bounds.csv: 876 ranges covering every k up to the largest of the table and the frame for 124 (t, v)\n<span class=c>2,2,3,3,4,R3</span>\n<span class=c>2,2,4,4,5,R3</span>\n<span class=c>2,2,5,10,6,R3</span>\n<span class=c>2,2,11,15,7,R3</span></div>'
             '<p class=fine>git prints nothing, since the rebuilt file is the same as the one on main. Each line reads t, v, the range of k, the bound and the rule.</p></div>'
             '<div><h3>In the table</h3>'
             '<p>175 sizes are exact. 123 of them meet the counting bound v<sup>t</sup>, which the zero sum and Bush orthogonal arrays reach, since every tuple appears in them exactly once. 18 are binary strength 2, like <a href="%s">CA(6; 2, 10, 2)</a>, the array in the example with N = 6.</p>'
             '<div class=facts><div><b>876</b><span>ranges of k, each with its bound and theorem</span></div><div><b>175</b><span>sizes in the table proven exact</span></div><div><b>14</b><span>published rules</span></div></div>'
             '<p class=fine>The rules with their theorems and papers: <a href="%s/blob/main/tools/lower_bounds.py">tools/lower_bounds.py</a>. Every range with its reference: <a href="%s/blob/main/table/lower_bounds.csv">table/lower_bounds.csv</a>.</p></div></div>'
             '</section>'
             '</main>') % (h0v("learn/"), rcards, h0v(next(array_path[m["sha256"]] for m in arrays if (m["N"], m["t"], m["k"], m["v"]) == ("366", "6", "25", "2"))), REPO_URL, REPO_URL, REPO_URL, h0v(row_path(5, 3, 121)), REPO_URL, h0v(cons_path["groemping-2026-12-cycshift-6/CA_24172_4_6043_6.cert.json"]), REPO_URL, h0v(ref_path("pca-ct2013")), h0v(cons_path["bai-xundi-2026-12-cert/CA_335_2_2210_10.cert.json"]), REPO_URL, h0v(ref_path("power-cz2012")), h0v(cons_path["smolen-2026-11-powercz729/CA_184_4_729_2.cert.json"]), REPO_URL, h0v(ref_path("oa-bush1952")), h0v(ref_path("fuse-ckrs2010")), h0v(cons_path["smolen-2026-11-bush-fuse-1/CA_707271_4_30_24.cert.json"]), REPO_URL, h0v(ref_path("mobius-sms2025")), h0v(ref_path("lfsr-sm2025")), h0v(cons_path["smolen-2026-11-sms-certificates/CA_1171873_4_313_25.cert.json"]), h0v(cons_path["smolen-2026-11-sms-certificates/CA_1890050_4_626_25.cert.json"]), h0v(cons_path["smolen-2026-11-sm-xplication/CA_74425_3_16275_25.cert.json"]), REPO_URL, h0v(ref_path("oa-hss1999")), h0v(ref_path("cube-je1989")), h0v(ref_path("direct-tiga2015")), h0v(ref_path("recur-mc2005")), h0v(cons_path["bai-xundi-2026-12-cert2/CA_142190_5_2908_5.cert.json"]), h0v(cons_path["smolen-2026-11-zerosum-t6/CA_11390625_6_7_15.cert.json"]), h0v(cons_path["smolen-2026-11-t10-k29-weight-classes/CA_142506_10_29_2.cert.json"]), REPO_URL, h0v(ref_path("fuse-ckrs2010")), h0v(row_path(3, 4, 15180)), REPO_URL, h0v(ref_path("lb-lkklf2011")), h0v(ref_path("binary-ks1973")), h0v(row_path(2, 2, 10)), REPO_URL, REPO_URL)
    vscript = r"""<script>window.vfit=function(el,cols,lab,mx){if(!el)return;var box=el.parentNode,w=box.clientWidth;if(!w)return;var lw=0;if(lab){var t=el.querySelector('.lab,.hd');lw=lab?Math.max(40,(el.querySelector('.lab')||{offsetWidth:56}).offsetWidth||56):0}var gap=parseFloat(getComputedStyle(el).columnGap)||2,c=Math.floor((w-lw-gap*cols)/cols);c=Math.max(12,Math.min(mx||52,c));el.style.gridTemplateColumns=(lab?'auto ':'')+'repeat('+cols+','+c+'px)';el.style.setProperty('--c',Math.round(Math.min(c,44)*.92)+'px')};
(function(){var cols=[];for(var a=0;a<3;a++)for(var b=0;b<3;b++)cols.push([a,b]);var Q=[[[0,0,0],[0,1,1],[1,0,1],[1,1,0]],[[1,0,0],[0,1,0],[0,0,1]]],both=true,sel=[];
function H(){var r=[cols.map(function(c){return c[0]%3})];if(both)r.push(cols.map(function(c){return (c[0]+c[1])%3}));return r}
function draw(){var h=H(),A=[];h.forEach(function(row,i){Q[i].forEach(function(q,j){A.push([i,j,row.map(function(x){return q[x]})])})});
document.getElementById('zc').innerHTML='<button type=button data-z=1 aria-pressed='+both+'>Both rows of H</button><button type=button data-z=0 aria-pressed='+(!both)+'>Only row 0 of H</button>';
document.querySelectorAll('#zc button').forEach(function(x){x.addEventListener('click',function(){both=x.dataset.z=='1';draw()})});
var g='<div class=lab></div>';cols.forEach(function(c,i){g+='<div class="hd'+(sel.indexOf(i)>=0?' sel':'')+'" data-c='+i+' title="'+c[0]+' + '+c[1]+'x">'+i+'</div>'});
h.forEach(function(row,i){g+='<div class=lab>x = '+i+'</div>';row.forEach(function(x,c){g+='<div class="h'+x+(sel.indexOf(c)>=0?' sel':'')+'">'+x+'</div>'})});
var zh=document.getElementById('zh');vfit(zh,9,1);zh.innerHTML=g;
var a='<div class=lab></div>';cols.forEach(function(c,i){a+='<div class="hd'+(sel.indexOf(i)>=0?' sel':'')+'" data-c='+i+'>'+i+'</div>'});
A.forEach(function(r){a+='<div class=lab>Q'+r[0]+' run '+r[1]+'</div>';r[2].forEach(function(x,c){a+='<div class="s'+x+(r[0]==1?' b1':'')+(sel.indexOf(c)>=0?' sel':'')+'">'+x+'</div>'})});
var za=document.getElementById('za');vfit(za,9,1);za.innerHTML=a;
var bad=0;for(var p=0;p<9;p++)for(var q=p+1;q<9;q++){var s={};A.forEach(function(r){s[r[2][p]+''+r[2][q]]=1});if(Object.keys(s).length<4)bad++}
var n=document.getElementById('zn'),msg=(bad?'<span style="color:#b3261e;font-weight:700">'+bad+' of 36 pairs of columns miss a pair of symbols. The kinds 01 and 10 are claimed in one row only, and (S) needs more than (e&minus;1)&times;1 = 1.</span>':'<span style="color:var(--ver);font-weight:700">All 36 pairs of columns show all 4 pairs of symbols: a CA(7; 2, 9, 2).</span>');
if(sel.length==2){var c1=sel[0],c2=sel[1],sep=h.map(function(row,i){return row[c1]!=row[c2]?i:-1}).filter(function(i){return i>=0});
msg+='<br>Columns '+c1+' and '+c2+' are '+cols[c1][0]+' + '+cols[c1][1]+'x and '+cols[c2][0]+' + '+cols[c2][1]+'x. '+(sep.length?'Row'+(sep.length>1?'s ':' ')+sep.join(' and ')+' of H keep'+(sep.length>1?'':'s')+' them apart, so 01 and 10 come from block'+(sep.length>1?'s ':' ')+sep.join(' and ')+'. ':'No row of H keeps them apart, so they read the same in every run and 01 and 10 never appear. ')+'00 and 11 come from block 0, where row 0 shows every pair.'}
else msg+=' Tap two column numbers.';n.innerHTML=msg;
document.querySelectorAll('#zh .hd,#za .hd').forEach(function(x){x.addEventListener('click',function(){var c=+x.dataset.c,i=sel.indexOf(c);if(i>=0)sel.splice(i,1);else{if(sel.length==2)sel=[];sel.push(c)}draw()})})}
draw();window.addEventListener('resize',draw)})();
(function(){var A=[[0,0,0],[0,1,1],[1,0,1],[1,1,0]],sa=[],sb=[];
function relabel(M,R,base){var X=M.map(function(r){return r.slice()});for(var c=0;c<3;c++){var m={};R.forEach(function(r,i){m[X[r][c]]=base+i});var src=[0,1].filter(function(s){return !(s in m)}),used=R.map(function(r,i){return base+i}),dst=[0,1].filter(function(s){return used.indexOf(s)<0});src.forEach(function(s,i){m[s]=dst[i]});X.forEach(function(r){r[c]=m[r[c]]})}return X}
function okS(R,M){for(var i=0;i<R.length;i++)for(var j=i+1;j<R.length;j++)for(var c=0;c<3;c++)if(M[R[i]][c]==M[R[j]][c])return [R[i],R[j],c];return null}
function grid(id,M,R,cl){var h='<div class=hd></div>';for(var c=0;c<3;c++)h+='<div class=hd>'+c+'</div>';M.forEach(function(r,n){h+='<div class="hd row" data-'+cl+'='+n+'>row '+n+'</div>';r.forEach(function(x){h+='<div class="row s'+x+(R.indexOf(n)>=0?' pick':'')+'" data-'+cl+'='+n+'>'+x+'</div>'})});var g=document.getElementById(id);vfit(g,3,1);g.innerHTML=h}
function draw(){var badA=okS(sa,A),badB=okS(sb,A),tot=sa.length+sb.length,over=tot>2;
grid('pa',A,sa,'a');grid('pb',A,sb,'b');
var Ar=relabel(A,sa.length&&!badA&&!over?sa:[],0),Br=relabel(A,sb.length&&!badB&&!over?sb:[],sa.length),rows=[];
Ar.forEach(function(r,n){if(sa.indexOf(n)<0||badA||over)rows.push(['A'+n,[0,1,2].map(function(i){return [0,1,2].map(function(){return r[i]})}).reduce(function(a,b){return a.concat(b)})])});
Br.forEach(function(r,n){if(sb.indexOf(n)<0||badB||over)rows.push(['B'+n,[0,1,2].map(function(){return r}).reduce(function(a,b){return a.concat(b)})])});
var h='<div class=hd></div>';for(var i=0;i<3;i++)for(var j=0;j<3;j++)h+='<div class=hd>'+i+','+j+'</div>';rows.forEach(function(r){h+='<div class=hd>'+r[0]+'</div>';r[1].forEach(function(x){h+='<div class=s'+x+'>'+x+'</div>'})});
var g=document.getElementById('pp');vfit(g,9,1);g.innerHTML=h;
var bad=0;for(var a=0;a<9;a++)for(var b=a+1;b<9;b++){var s={};rows.forEach(function(r){s[r[1][a]+''+r[1][b]]=1});if(Object.keys(s).length<4)bad++}
document.getElementById('pph').textContent='The product: '+rows.length+' rows, 9 columns (i, j)';
var n=document.getElementById('pn');
if(badA||badB){var z=badA||badB;n.innerHTML='<span style="color:#b3261e;font-weight:700">Rows '+z[0]+' and '+z[1]+' of '+(badA?'A':'B')+' agree in column '+z[2]+', so they cannot both read one symbol each. Nothing is left out.</span>'}
else if(over){n.innerHTML='<span style="color:#b3261e;font-weight:700">At most v = 2 rows can be left out in all.</span>'}
else n.innerHTML=(bad?'<span style="color:#b3261e;font-weight:700">'+bad+' of 36 column pairs miss a pair of symbols.</span>':'<span style="color:var(--ver);font-weight:700">All 36 pairs of columns show all 4 pairs of symbols: a CA('+rows.length+'; 2, 9, 2).</span>')+(tot?'':' Tap a row of A and a row of B to leave them out.');
document.querySelectorAll('#pa .row,#pb .row').forEach(function(x){x.addEventListener('click',function(){var isA='a' in x.dataset,n=+(isA?x.dataset.a:x.dataset.b),L=isA?sa:sb,i=L.indexOf(n);if(i>=0)L.splice(i,1);else L.push(n);draw()})})}
draw();window.addEventListener('resize',draw)})();
(function(){var P=[7,11,13,19,23],cur=19,sel=[];function prim(p){for(var g=2;g<p;g++){var s={},x=1;for(var i=1;i<p;i++){x=x*g%p;s[x]=1}if(Object.keys(s).length==p-1)return g}}
function C(n,k){if(k<0||k>n)return 0;var r=1;for(var i=1;i<=k;i++)r=r*(n-k+i)/i;return Math.round(r)}
function build(p){var g=prim(p),lg={},x=1;for(var i=0;i<p-1;i++){lg[x]=i;x=x*g%p}var A=[];for(var r=0;r<p;r++){var row=[];for(var c=0;c<p;c++)row.push(c==r?0:lg[((c-r)%p+p)%p]%2);A.push(row)}return {A:A,g:g,lg:lg}}
function cov(A,S){var s={};A.forEach(function(r){s[S.map(function(c){return r[c]}).join('')]=1});return Object.keys(s).length}
function rep(p,b,S){var s1=S[0],d=((S[1]-s1)%p+p)%p,e=b.lg[d],inv=function(x){var r=1,e2=p-2,bb=x%p;while(e2){if(e2&1)r=r*bb%p;bb=bb*bb%p;e2>>=1}return r};var a=(e%2==0)?inv(d):b.g*inv(d)%p;return S.map(function(x){return a*((x-s1)%p+p)%p%p}).sort(function(u,v){return u-v})}
function draw(){var b=build(cur),A=b.A,p=cur,bad=0;for(var i=0;i<p;i++)for(var j=i+1;j<p;j++)for(var k=j+1;k<p;k++)if(cov(A,[i,j,k])<8)bad++;
document.getElementById('cp').innerHTML=P.map(function(q){return '<button type=button data-p='+q+' aria-pressed='+(q==cur)+'>p = '+q+'</button>'}).join('');
document.querySelectorAll('#cp button').forEach(function(x){x.addEventListener('click',function(){cur=+x.dataset.p;sel=[];draw()})});
var red=C(p-2,1)+C(p-3,1);document.getElementById('cst').innerHTML='<div><b>'+C(p,3).toLocaleString()+'</b><span>sets of 3 columns</span></div><div><b>'+red+'</b><span>checked using the symmetry</span></div><div><b class='+(bad?'"no" style="color:#b3261e"':'"ok" style="color:var(--ver)"')+'>'+(bad?bad+' uncovered':'none uncovered')+'</b><span>'+(bad?'not strength 3':'a CA('+p+'; 3, '+p+', 2)')+'</span></div>';
var R=sel.length==3?rep(p,b,sel.slice().sort(function(u,v){return u-v})):[];
var h='<div class=cyc>';for(var c=0;c<p;c++)h+='<div class="hd'+(sel.indexOf(c)>=0?' sel':R.indexOf(c)>=0?' rep':'')+'" data-c='+c+' role=button tabindex=0 aria-label="column '+c+'">'+c+'</div>';
A.forEach(function(r){r.forEach(function(x,c){h+='<div class="x'+x+(sel.indexOf(c)>=0?' sel':R.indexOf(c)>=0?' rep':'')+'"></div>'})});h+='</div>';document.getElementById('cgrid').innerHTML=h;vfit(document.querySelector('#cgrid .cyc'),p,0,30);
document.querySelectorAll('#cgrid .hd').forEach(function(x){function t(){var c=+x.dataset.c,i=sel.indexOf(c);if(i>=0)sel.splice(i,1);else{if(sel.length==3)sel=[];sel.push(c)}draw()}x.addEventListener('click',t);x.addEventListener('keydown',function(e){if(e.key=='Enter'||e.key==' '){e.preventDefault();t()}})});
var pk=document.getElementById('cpk');if(sel.length<3){pk.textContent=sel.length?'Columns '+sel.join(', ')+' chosen. Tap '+(3-sel.length)+' more.':'Dark cells are 1, white are 0. Column g = '+b.g+' here.'}else{var S=sel.slice().sort(function(u,v){return u-v}),n1=cov(A,S),n2=cov(A,R);pk.innerHTML='Columns '+S.join(', ')+' show <b>'+n1+' of 8</b> combinations. They move to columns '+R.join(', ')+', which show <b>'+n2+' of 8</b>, the same answer, and contain 0 and '+(R.indexOf(1)>=0?'1':'g = '+b.g)+'.'}}
draw();window.addEventListener('resize',draw)})();
(function(){var q=3,v=2,A=[],z=0,r=1,swap=true;for(var a1=0;a1<3;a1++)for(var a0=0;a0<3;a0++)A.push({l:(function(){var m=a1?(a1>1?a1:'')+'x':'';return a0&&m?a0+' + '+m:m||String(a0)})(),x:[0,1,2].map(function(x){return (a0+a1*x)%q}).concat([a1])});
function grid(id,rows,cls){var h='<div class=lab></div>';for(var c=0;c<4;c++)h+='<div class=hd>'+(c<3?'x = '+c:'a<sub>1</sub>')+'</div>';rows.forEach(function(o){var k=o.k||'';h+='<div class="lab '+k+'"'+(o.i!=null?' data-i='+o.i:'')+'>'+o.l+'</div>';o.x.forEach(function(s,c){h+='<div class="s'+s+' '+k+(o.ch&&o.ch[c]?' chg':'')+(o.i!=null&&cls?' row':'')+'"'+(o.i!=null&&cls?' data-i='+o.i:'')+'>'+s+'</div>'})});var g=document.getElementById(id);vfit(g,4,1,48);g.innerHTML=h}
function mark(i){return i==z?'zr':i==r?'rr':''}
function draw(){
document.getElementById('fc').innerHTML='<button type=button data-s=1 aria-pressed='+swap+'>With the swap</button><button type=button data-s=0 aria-pressed='+(!swap)+'>Skip the swap</button>';
document.querySelectorAll('#fc button').forEach(function(x){x.addEventListener('click',function(){swap=x.dataset.s=='1';draw()})});
grid('fa',A.map(function(o,i){return {l:o.l,x:o.x,i:i,k:mark(i)}}),1);
var B=A.map(function(o){return o.x.slice()});if(swap)for(var c=0;c<4;c++){var s=A[z].x[c];B.forEach(function(row){if(row[c]==s)row[c]=v;else if(row[c]==v)row[c]=s})}
document.getElementById('fbh').textContent=swap?'After the swap':'No swap';
grid('fb',B.map(function(x,i){return {l:A[i].l,x:x,k:mark(i)+((i==z||i==r)?' gone':''),ch:x.map(function(s,c){return s!=A[i].x[c]})}}),0);
var R=B[r],F=[];B.forEach(function(x,i){if(i==z||i==r)return;var y=x.map(function(s,c){return s==v?(R[c]!=v?R[c]:0):s});F.push({l:A[i].l,x:y,ch:y.map(function(s,c){return s!=x[c]})})});
grid('fr',F,0);
var miss=[];for(var a=0;a<4;a++)for(var b=a+1;b<4;b++){var seen={};F.forEach(function(o){seen[o.x[a]+''+o.x[b]]=1});['00','01','10','11'].forEach(function(p){if(!seen[p])miss.push('columns '+a+' and '+b+' never show '+p)})}
var n=document.getElementById('fn'),head='Row z is f = '+A[z].l+' and row r is f = '+A[r].l+'. ';
if(!miss.length)n.innerHTML=head+'<span style="color:var(--ver);font-weight:700">All 6 pairs of columns show all 4 pairs of symbols: a CA(7; 2, 4, 2).</span>'+(swap?'':' This choice of rows happens to work without the swap, but others do not.');
else n.innerHTML=head+'<span style="color:#b3261e;font-weight:700">Not a covering array: '+miss.slice(0,3).join(', ')+(miss.length>3?' and '+(miss.length-3)+' more':'')+'.</span> Without the swap, row z is not all 2, so deleting it loses tuples the lemma never replaces.';
document.querySelectorAll('#fa .row,#fa .lab[data-i]').forEach(function(x){x.style.cursor='pointer';x.addEventListener('click',function(){var i=+x.dataset.i;if(i==z||i==r)return;z=r;r=i;draw()})})}
draw();window.addEventListener('resize',draw)})();
(function(){var q=5,G=[[[1,2,3,4,4,2,3,0,3,1,4,0,0],[0,2,1,0,4,3,4,2,2,3,1,2,0],[0,0,0,3,3,3,4,3,2,3,3,0,3],[0,3,2,4,0,2,2,1,0,1,0,1,3]],[[1,3,4,3,3,4,0,3,1,0,3,4,1],[0,1,4,4,2,1,0,0,2,1,3,2,2],[0,0,3,4,2,3,3,0,3,2,2,1,3],[0,2,0,2,0,0,3,1,4,2,2,4,0]],[[1,4,3,0,1,3,1,1,1,3,1,0,3],[0,4,2,0,2,3,2,2,3,2,0,2,4],[0,3,2,3,3,2,3,0,3,1,0,4,2],[0,0,0,3,4,2,0,4,4,0,2,4,3]]],k=13,sel=[],only=false;
function rank(M){M=M.map(function(r){return r.slice()});var r=0;for(var c=0;c<M[0].length&&r<M.length;c++){var p=-1;for(var i=r;i<M.length;i++)if(M[i][c]%q){p=i;break}if(p<0)continue;var t=M[r];M[r]=M[p];M[p]=t;var inv=1;while(M[r][c]*inv%q!=1)inv++;M[r]=M[r].map(function(x){return x*inv%q});for(var i=0;i<M.length;i++)if(i!=r&&M[i][c]%q){var f=M[i][c];M[i]=M[i].map(function(x,j){return ((x-f*M[r][j])%q+q)%q})}r++}return r}
function sub(g,S){return g.map(function(row){return S.map(function(c){return row[c]})})}
var dep=[0,0,0],all3=0,tot=0,first=null;for(var a=0;a<k;a++)for(var b=a+1;b<k;b++)for(var c=b+1;c<k;c++)for(var d=c+1;d<k;d++){var S=[a,b,c,d],rk=G.map(function(g){return rank(sub(g,S))});tot++;rk.forEach(function(x,j){if(x<4)dep[j]++});if(rk.every(function(x){return x<4}))all3++;if(!first&&rk[0]<4)first=S}
sel=first.slice();
function seen(S,j){var s={};for(var u=0;u<625;u++){var v=[Math.floor(u/125),Math.floor(u/25)%5,Math.floor(u/5)%5,u%5];s[S.map(function(c){var x=0;for(var i=0;i<4;i++)x+=v[i]*G[j][i][c];return x%q}).join('')]=1}return Object.keys(s).length}
function draw(){
document.getElementById('sc').innerHTML='<button type=button data-o=0 aria-pressed='+(!only)+'>All three blocks</button><button type=button data-o=1 aria-pressed='+only+'>Only block 1</button>';
document.querySelectorAll('#sc button').forEach(function(x){x.addEventListener('click',function(){only=x.dataset.o=='1';draw()})});
var S=sel.slice().sort(function(a,b){return a-b}),full=S.length==4,union={};
G.forEach(function(g,j){var h='<div class=lab></div>';for(var c=0;c<k;c++)h+='<div class="hd'+(sel.indexOf(c)>=0?' sel':'')+'" data-c='+c+'>'+c+'</div>';g.forEach(function(row,i){h+='<div class=lab>'+(i+1)+'</div>';row.forEach(function(x,c){h+='<div class="'+(sel.indexOf(c)>=0?'sel':'')+'">'+x+'</div>'})});var el=document.getElementById('sg'+j);vfit(el,k,1,44);el.innerHTML=h;
var st=document.getElementById('ss'+j),on=!(only&&j>0);
if(!full)st.innerHTML='<span class=off>'+dep[j]+' of '+tot+' sets of 4 columns are dependent here.</span>';
else{var r=rank(sub(g,S)),n=seen(S,j);st.innerHTML=(on?'':'<span class=off>Left out. </span>')+(r==4?'<span class=ok>Independent</span>, block '+(j+1)+' shows all 625 tuples.':'<span class=no>Dependent</span> (rank '+r+'), block '+(j+1)+' shows only '+n+'.');
if(on){for(var u=0;u<625;u++){var v=[Math.floor(u/125),Math.floor(u/25)%5,Math.floor(u/5)%5,u%5];union[S.map(function(c){var x=0;for(var i=0;i<4;i++)x+=v[i]*g[i][c];return x%q}).join('')]=1}}}});
var n=document.getElementById('sn');
if(!full)n.innerHTML='Tap '+(4-S.length)+' more column number'+(4-S.length>1?'s':'')+'. Of the '+tot+' sets of 4 columns, '+(all3?all3+' are':'none are')+' dependent in all three labelings.';
else{var m=Object.keys(union).length;n.innerHTML='Columns '+S.join(', ')+': '+(m==625?'<span style="color:var(--ver);font-weight:700">all 625 tuples are shown'+(only?'':' by the blocks together')+'.</span>':'<span style="color:#b3261e;font-weight:700">only '+m+' of 625 tuples are shown.</span> Block 1 alone is not enough, which is why there are three.')+(only?'':' Of the '+tot+' sets of 4 columns, '+(all3?all3+' are':'none are')+' dependent in all three labelings, so every set is covered.')}
document.querySelectorAll('.sgr .hd[data-c]').forEach(function(x){x.addEventListener('click',function(){var c=+x.dataset.c,i=sel.indexOf(c);if(i>=0)sel.splice(i,1);else{if(sel.length==4)sel=[];sel.push(c)}draw()})})}
draw();window.addEventListener('resize',draw)})();
(function(){var mode='z',zv=6,zp=[0,1],W=[1,4],rs=[],noC=false;
function chips(id,items,cur,cb){var el=document.getElementById(id);el.innerHTML=items.map(function(it){return '<button type=button data-x="'+it[0]+'" aria-pressed='+(it[0]==cur)+'>'+it[1]+'</button>'}).join('');el.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){cb(b.dataset.x)})})}
function C(n,k){var r=1;for(var i=1;i<=k;i++)r=r*(n-k+i)/i;return Math.round(r)}
function drawZ(){chips('xzv',[2,3,4,5,6,7].map(function(v){return [v,'v = '+v]}),zv,function(x){zv=+x;drawZ()});
chips('xzp',[['0,1','columns x and y'],['0,2','columns x and x + y'],['1,2','columns y and x + y']],zp.join(','),function(x){zp=x.split(',').map(Number);drawZ()});
var v=zv,cnt=[];for(var i=0;i<v;i++){cnt.push([]);for(var j=0;j<v;j++)cnt[i].push(0)}
for(var x=0;x<v;x++)for(var y=0;y<v;y++){var r=[x,y,(x+y)%v];cnt[r[zp[0]]][r[zp[1]]]++}
var nm=['x','y','x + y'],h='<div class=lab></div>';for(var j=0;j<v;j++)h+='<div class=hd>'+j+'</div>';for(var i=0;i<v;i++){h+='<div class=lab>'+nm[zp[0]]+' = '+i+'</div>';for(var j=0;j<v;j++)h+='<div class='+(cnt[i][j]==1?'one':'zero')+'>'+cnt[i][j]+'</div>'}
var g=document.getElementById('xzg');vfit(g,v,1,40);g.innerHTML=h;
document.getElementById('xzn').innerHTML='Rows: '+(v*v)+'. Each of the '+(v*v)+' pairs ('+nm[zp[0]]+', '+nm[zp[1]]+') appears exactly once'+(v==6?', with no field of 6 elements anywhere in the construction':'')+'. Down the side is '+nm[zp[0]]+', across the top is '+nm[zp[1]]+'.'}
function drawW(){var k=5,t=3;chips('xwb',[0,1,2,3,4,5].map(function(w){return [w,'weight '+w]}),-1,function(x){x=+x;var i=W.indexOf(x);if(i>=0)W.splice(i,1);else W.push(x);W.sort();drawW()});
document.querySelectorAll('#xwb button').forEach(function(b){b.setAttribute('aria-pressed',W.indexOf(+b.dataset.x)>=0)});
var L='',bad=0;for(var a=0;a<=t;a++){var ok=W.filter(function(w){return w>=a&&w<=a+k-t});if(!ok.length)bad++;L+='<li>'+a+(a==1?' one':' ones')+': needs a weight from '+a+' to '+(a+k-t)+'. '+(ok.length?'<span class=ok>Weight '+ok.join(' or ')+'</span>':'<span class=no>None</span>')+'</li>'}
document.getElementById('xwl').innerHTML=L;
var rows=[];W.forEach(function(w){for(var m=0;m<32;m++){var c=0;for(var b=0;b<5;b++)c+=(m>>b)&1;if(c==w){var r=[];for(var b=0;b<5;b++)r.push((m>>b)&1);rows.push(r)}}});
var h='';for(var c=0;c<5;c++)h+='<div class=hd>'+c+'</div>';rows.forEach(function(r){r.forEach(function(x){h+='<div class=s'+x+'>'+x+'</div>'})});
var g=document.getElementById('xwg');vfit(g,5,0,34);g.innerHTML=h;document.getElementById('xwh').textContent='The rows: '+rows.length;
var miss=0;for(var A=0;A<5;A++)for(var B=A+1;B<5;B++)for(var D=B+1;D<5;D++){var s={};rows.forEach(function(r){s[''+r[A]+r[B]+r[D]]=1});if(Object.keys(s).length<8)miss++}
document.getElementById('xwn').innerHTML=bad?'<span style="color:#b3261e;font-weight:700">Not strength 3: '+miss+' of 10 sets of 3 columns miss a tuple.</span> The rule fails for '+bad+' value'+(bad>1?'s':'')+' of a, and when it fails every set of 3 columns misses the same kind of tuple.':'<span style="color:var(--ver);font-weight:700">A CA('+rows.length+'; 3, 5, 2): all 10 sets of 3 columns show all 8 tuples.</span>'}
function drawR(){chips('xrb',[[0,'All three blocks'],[1,'Leave out C']],noC?1:0,function(x){noC=x=='1';drawR()});
var A=[],Cc=[[0,0,0],[0,1,1],[1,0,1],[1,1,0]],E=[[0,0,0],[1,1,1],[2,2,2],[3,3,3]],X=[];for(var m=0;m<8;m++)A.push([(m>>2)&1,(m>>1)&1,m&1]);
A.forEach(function(r,i){X.push(['A'+i,r.concat(r),0])});Cc.forEach(function(r,i){X.push(['C'+i+' + 1',r.concat(r.map(function(x){return (x+1)%2})),1])});E.forEach(function(r,i){X.push(['E'+i,r.map(function(x){return x>>1}).concat(r.map(function(x){return x&1})),2])});
var h='<div class=lab></div>';for(var c=0;c<6;c++)h+='<div class="hd pk'+(rs.indexOf(c)>=0?' sel':'')+'" data-c='+c+'>'+c+'</div>';
X.forEach(function(r){var off=noC&&r[2]==1;h+='<div class="lab'+(off?' off':'')+'">'+r[0]+'</div>';r[1].forEach(function(x,c){h+='<div class="s'+x+(rs.indexOf(c)>=0?' sel':'')+(off?' off':'')+'">'+x+'</div>'})});
var g=document.getElementById('xrg');vfit(g,6,1,34);g.innerHTML=h;
var T=document.getElementById('xrt'),n=document.getElementById('xrn');
if(rs.length<3){T.innerHTML='';n.innerHTML='Tap '+(3-rs.length)+' more column number'+(3-rs.length>1?'s':'')+' in the array.'}
else{var S=rs.slice().sort(function(a,b){return a-b}),t='<div class=hd>tuple</div><div class=hd>from</div>',miss=0;
for(var m=0;m<8;m++){var tu=[(m>>2)&1,(m>>1)&1,m&1],src=X.filter(function(r){return !(noC&&r[2]==1)&&S.every(function(c,i){return r[1][c]==tu[i]})}).map(function(r){return r[0]});if(!src.length)miss++;t+='<div>'+tu.join('')+'</div><div class='+(src.length?'one':'zero')+' style="justify-content:flex-start;padding:0 8px">'+(src.length?src.slice(0,2).join(', '):'missing')+'</div>'}
T.style.gridTemplateColumns='auto auto';T.style.setProperty('--c','30px');T.innerHTML=t;
var tw=S.filter(function(c){return c<3&&S.indexOf(c+3)>=0});n.innerHTML=(tw.length?'Columns '+tw[0]+' and '+(tw[0]+3)+' are twins. Tuples that agree on them come from [A|A], and tuples that differ come from the C block. ':'No twins among them, so [A|A] shows every tuple. ')+(miss?'<span style="color:#b3261e;font-weight:700">'+miss+' of 8 tuples missing.</span>':'<span style="color:var(--ver);font-weight:700">All 8 tuples shown.</span>')+' With t = 3 no choice of columns has two pairs of twins, so E is not needed here. It is from t = 4 on, as in the table\'s entries at t = 5.'}
document.querySelectorAll('#xrg .hd.pk').forEach(function(x){x.addEventListener('click',function(){var c=+x.dataset.c,i=rs.indexOf(c);if(i>=0)rs.splice(i,1);else{if(rs.length==3)rs=[];rs.push(c)}drawR()})})}
function draw(){chips('xc',[['z','Zero sum'],['w','Weight classes'],['r','Roux doubling']],mode,function(x){mode=x;draw()});
['z','w','r'].forEach(function(m){document.getElementById('x'+m).hidden=m!=mode});if(mode=='z')drawZ();else if(mode=='w')drawW();else drawR()}
rs=[0,3,1];draw();window.addEventListener('resize',draw)})();
(function(){var sel=[0,3,4],noX=false;
function draw(){var el=document.getElementById('dc');el.innerHTML='<button type=button data-x=0 aria-pressed='+(!noX)+'>All rows</button><button type=button data-x=1 aria-pressed='+noX+'>Leave out the added rows</button>';el.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){noX=b.dataset.x=='1';draw()})});
var X=[];for(var m=0;m<8;m++){var r=[(m>>2)&1,(m>>1)&1,m&1];r.push((r[0]+r[1]+r[2])%2);r.push(r[3]);X.push(['row '+m,r,0])}
[[0,1],[1,0]].forEach(function(p){[0,1].forEach(function(c){X.push([p[0]+''+p[1]+', all '+c,[c,c,c,p[0],p[1]],1])})});
var h='<div class=lab></div>';for(var c=0;c<5;c++)h+='<div class="hd pk'+(sel.indexOf(c)>=0?' sel':'')+'" data-c='+c+'>'+c+'</div>';
X.forEach(function(r){var off=noX&&r[2];h+='<div class="lab'+(off?' off':'')+'">'+r[0]+'</div>';r[1].forEach(function(x,c){h+='<div class="s'+x+(sel.indexOf(c)>=0?' sel':'')+(off?' off':'')+'">'+x+'</div>'})});
var g=document.getElementById('dg');vfit(g,5,1,40);g.innerHTML=h;
var T=document.getElementById('dt'),n=document.getElementById('dn');
if(sel.length<3){T.innerHTML='';n.innerHTML='Tap '+(3-sel.length)+' more column number'+(3-sel.length>1?'s':'')+' in the array.'}
else{var S=sel.slice().sort(function(a,b){return a-b}),t='<div class=hd>tuple</div><div class=hd>from</div>',miss=0;
for(var m=0;m<8;m++){var tu=[(m>>2)&1,(m>>1)&1,m&1],src=X.filter(function(r){return !(noX&&r[2])&&S.every(function(c,i){return r[1][c]==tu[i]})}).map(function(r){return r[0]});if(!src.length)miss++;t+='<div>'+tu.join('')+'</div><div class='+(src.length?'one':'zero')+' style="justify-content:flex-start;padding:0 8px">'+(src.length?src.slice(0,2).join('; '):'missing')+'</div>'}
T.style.gridTemplateColumns='auto auto';T.style.setProperty('--c','30px');T.innerHTML=t;
var both=S.indexOf(3)>=0&&S.indexOf(4)>=0;n.innerHTML=(both?'Columns 3 and 4 are the two copies. Tuples that agree there come from the old array, and the others from the added rows. ':'These columns do not use both copies, so the old array shows every tuple. ')+(miss?'<span style="color:#b3261e;font-weight:700">'+miss+' of 8 tuples missing.</span>':'<span style="color:var(--ver);font-weight:700">All 8 tuples shown, so a CA(12; 3, 5, 2).</span>')}
document.querySelectorAll('#dg .hd.pk').forEach(function(x){x.addEventListener('click',function(){var c=+x.dataset.c,i=sel.indexOf(c);if(i>=0)sel.splice(i,1);else{if(sel.length==3)sel=[];sel.push(c)}draw()})})}
draw();window.addEventListener('resize',draw)})();
(function(){var N=6,sel=[0,1];
function comb(n,k){var out=[];(function go(st,a){if(a.length==k){out.push(a.slice());return}for(var i=st;i<n;i++){a.push(i);go(i+1,a);a.pop()}})(0,[]);return out}
function C(n,k){var r=1;for(var i=1;i<=k;i++)r=r*(n-k+i)/i;return Math.round(r)}
function draw(){var el=document.getElementById('bc');el.innerHTML=[4,5,6,7].map(function(x){return '<button type=button data-x='+x+' aria-pressed='+(x==N)+'>N = '+x+'</button>'}).join('');el.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){N=+b.dataset.x;sel=[0,1];draw()})});
var m=Math.ceil(N/2),cols=comb(N-1,m).map(function(S){var c=[0];for(var r=0;r<N-1;r++)c.push(S.indexOf(r)>=0?1:0);return c}),k=cols.length;
var h='<div class=lab></div>';for(var c=0;c<k;c++)h+='<div class="hd pk'+(sel.indexOf(c)>=0?' sel':'')+'" data-c='+c+'>'+c+'</div>';
for(var r=0;r<N;r++){h+='<div class=lab>'+r+'</div>';cols.forEach(function(col,c){h+='<div class="s'+col[r]+(sel.indexOf(c)>=0?' sel':'')+'">'+col[r]+'</div>'})}
var g=document.getElementById('bg');vfit(g,k,1,40);g.innerHTML=h;document.getElementById('bh').textContent='The array: '+N+' rows, '+k+' columns';
var t='<div class=hd>k</div><div class=hd>CAN</div>',lo=2;for(var n=4;n<=9;n++){var hi=C(n-1,Math.ceil(n/2));t+='<div'+(n==N?' class=one':'')+' style="padding:0 8px">'+(lo+1==hi?hi:(lo+1)+' to '+hi)+'</div><div'+(n==N?' class=one':'')+'>'+n+'</div>';lo=hi}
var T=document.getElementById('bt');T.style.gridTemplateColumns='auto auto';T.style.setProperty('--c','30px');T.innerHTML=t;
var bad=0;for(var a=0;a<k;a++)for(var b=a+1;b<k;b++){var s={};for(var r=0;r<N;r++)s[cols[a][r]+''+cols[b][r]]=1;if(Object.keys(s).length<4)bad++}
var msg=(bad?'':'<span style="color:var(--ver);font-weight:700">All '+(k*(k-1)/2)+' pairs of columns show all four pairs: a CA('+N+'; 2, '+k+', 2), and '+N+' rows is the least possible for '+k+' columns.</span>');
if(sel.length==2){var a=sel[0],b=sel[1],rows={};for(var r=0;r<N;r++){var p=cols[a][r]+''+cols[b][r];(rows[p]=rows[p]||[]).push(r)}msg+='<br>Columns '+a+' and '+b+': '+['00','01','10','11'].map(function(p){return p+' in row'+((rows[p]||[]).length>1?'s ':' ')+(rows[p]||['none']).join(', ')}).join('; ')+'.'}else msg+=' Tap two column numbers.';
document.getElementById('bn').innerHTML=msg;
document.querySelectorAll('#bg .hd.pk').forEach(function(x){x.addEventListener('click',function(){var c=+x.dataset.c,i=sel.indexOf(c);if(i>=0)sel.splice(i,1);else{if(sel.length==2)sel=[];sel.push(c)}draw()})})}
draw();window.addEventListener('resize',draw)})();
(function(){var mode='1';
var cfg={'2':{q:3,t:4,k:10,raw:'000000000002020110120101022021001122100202102020110112210020002211200102211200100120101022002120222002202102020122221211000212022202011012010100112210001001122102120222000111000212001210111002111121220110120101002002211202220001210121011100000121011102002211200102202102112122012210202011011222212110110211112110011221001200100112111000212010120101021211021111111212201210111000211210111000112001001110220210201221002002110120101010002120221202220001110002120210020022111201010220111121220110102202101212201222112210020010211112121220122221221211021121111212202010102202222000121021220122222021020201220122221221002002212002211200220001210121020201102001001122221120010021102111122012222121222212110221211021112020110120222121102121202220002022200012220210202021011100022000121011221002002221120010012011012010000000000000011000110002200022012100121001221012210120201202021200212002101021010211202112022220222202200022000221102211001020010200110001100012100121010120101201020010200100101001011110111101122011220110001100020210202102002020020201002010002010020100212002120022000220122021220212210122101222112221101121011210120101201010110101110221102211000110001101111011111211112111102111021111011110120011200112012120121202012020102111021110222102221020010200100101001010021100211000210002112201122011201112011121211212121001210012111121111212212122211012110121112211122112021120220112201122022220222200022000202212022120202202022021020210200202002020001200012001220012212002120021211212112122221222221102211022121221212210222102222122221222220222202220122201201222012220100201002011120111210022100221010210102102121021000001111100102112100020111012020221010002121102020222010001010111212201110122210121212020022111002202010101210211210220012001201101002121100110112212002221100000021111020012011201011221220001221120020102012101001111122200210110210001211120021001021102202100100200110112122102002112012201201211120222112022201011001221121110022211102212100210020211011012221200111212220211220220011102222100101102122110212210201001121122121022021012201200121200020111100022111010101212121020021011120212010212120202011222220000110102212111112222201121122022211200220121222020002102102102201120122020211010222001001121221010021222200000112200200110200010111220100012112020201010220200010122122002002222100002210120212021111022222121002021222120002022011001222211000221212010201221000021112110202210202200100120022011002012101202000002222202202211210110120020001122200102011212000121020102002212211002120210120102220211111110000010010022021221201101112200011210122020111202101210110020022110201021201210001022222221111121121100102002012212220011122021200101222010212021221101100221012102012021112100011202001202210211020212121010002112210001001202200121220101020022122100122220111220101120100210221010202021211102200211121120100112020012121011002002112000012220012122012110210021210101020222100110222022012112201011202021221101102201111200',blocks:[[0,81,'A(G0)','#cfe0f5'],[81,162,'A(H2) | A(H2)','#9fcdb0'],[162,243,'A(H4) | A(H4)+1','#e6d3a3'],[243,294,'R | R+2','#d9c6ec']],sel:[0,5,1,9],off:{},pre:'b2',
 lab:function(c){return c},grp:function(c){return c<5?0:1},gname:['left half','right half'],
 order:function(S){var x=S.map(function(c){return c%5}),u={};x.forEach(function(v){u[v]=(u[v]||0)+1});var tw=Object.keys(u).filter(function(v){return u[v]>1}).length;return tw==0?[[0,1,2,3],'Four different x. As in Theorem 5.1, one of the three labelings is independent on them, and its block shows every tuple.']:tw==1?[[1,2,3,0],'One pair of twins. A tuple whose twin entries are equal comes from A(H2) | A(H2), one where they differ by 1 from A(H4) | A(H4)+1, and by 2 from R | R+2.']:[[0,1,2,3],'Two pairs of twins. They are independent in G0, so A(G0) shows every tuple.']}},
'3':{q:3,t:3,k:39,raw:'000000000000000000000000000000000000000001110211210100111021121010011102112101002220122120200222012212020022201221202010022201221201002220122120100222012212011102112101001110211210100111021121010012212020011101221202001110122120200111020011102112102001110211210200111021121021121010022202112101002220211210100222022201221202002220122120200222012212020100222012212010022201221201002220122120101002220122110100222012211010022201221102112101002210211210100221021121010022110211210100211021121010021102112101002111021121010011102112101001110211210100112101002220111210100222011121010022201120200111021112020011102111202001110211121010022201212101002220121210100222012122120200111012212020011101221202001110200111021121020011102112102001110211210201221202001120122120200112012212020011202001110211220200111021122020011102112210100222012221010022201222101002220122211210100222021121010022202112101002220212020011102121202001110212120200111021220122120200122012212020012201221202001221202001110222120200111022212020011102222012212020022201221202002220122120200000000000000011111111111112222222222222020212210222010102002100012121011021112010121120111012120220122212020100120002012112011100212022012221102010012000221002021221022211010200210002212101102111022200101211210001121202202111220201001021221022200110200210001122101102111220011100202122112221101020022000221210110001012112011111212022012222202010012000101211201110021202201222110201001200022121120111002020220122211010100120002212111002021221022211010200210002212101102110020212210222110102002100022121011021100202122102221101020021000221210110211120111002021220122211010200120002212101122102220010120021000112120110211122020112011100202122012221101020012000221210102220010121121000112120220211122020100202122102220001020021000111210110211122222001012112000011212022011112202010012212210222001002002100011211011021112202211201110020202201222110101001200022121201110020212201222110102001200022121011221022200101200210001121201102111220201220010121120100112120220121122020100120210222001012102100011212021021112202010200101211201101121202201221220201001200012012012111020120120100021201201202221120120120111101201201200002012012012222201201201111212012012000010120120122220021021021222021021021011121021021020001102102102222102102102111102102102100002210210210222210210210211110210210210000000111222012122200011120101112220001202111222000120100011122201202220001112012222000111201111122200012000001112220122000222111021222211100021011110002221020111000222102200022211102112221110002100222111000210211100022210210002221110210000000000000022222222222221111111111111111111111000000000000022222222222221111222222222000011111111122220000000001111000000000000011111111111111111111111111111111111111122222222222222222222222222222222222222200000000000000000000000000000000000000022222222222220000000000000111111111111100000000000001111111111111222222222222211111111111112222222222222000000000000000000000000002222222222222111111111111111111111111110000000000000222222222222222222222222221111111111111000000000000022222222222222222222222222111111111111100000000000000000000000000222222222222211111111111111111111111111000000000000000000000000001111111111111111111111111111111111111112222222222222222222222222222222222222220000000000000000000000000011111111111110000000000000111111111111122222222222221111111111111222222222222200000000000002222222222222',blocks:[[0,27,'A(G1) + D[0]','#cfe0f5'],[27,54,'A(G2) + D[1]','#9fcdb0'],[54,69,'CA(15; 2, 13, 3) + D[2]','#e6d3a3'],[69,87,'last block','#d9c6ec']],sel:[0,13,26],off:{},pre:'b3',
 lab:function(c){return c%13},grp:function(c){return Math.floor(c/13)},gname:['copy 0','copy 1','copy 2'],
 order:function(S){var i=S.map(function(c){return c%13}),u={};i.forEach(function(v){u[v]=1});var n=Object.keys(u).length;return n==3?[[0,1,2,3],'Three different positions in the plane. G1 or G2 is independent on them, so A(G1) or A(G2) shows every tuple.']:n==2?[[0,1,2,3],'Two columns share a position on different copies. The shift D lines up their difference, so the tuples come from the shifted blocks.']:[[3,0,1,2],'All three share a position, one on each copy. The shifted blocks show the tuples that D gives them, and the last block shows the rest.']}}};
function draw2(m){var C=cfg[m],q=C.q,t=C.t,k=C.k,P=C.pre;
var el=document.getElementById(P+'p'),h='';for(var g=0;g<C.gname.length;g++){h+='<div class=zchips style="align-items:center;margin:0 0 6px"><span style="font-size:.8rem;color:var(--mute);min-width:9.5em">'+C.gname[g]+'</span>';for(var c=0;c<k;c++)if(C.grp(c)==g)h+='<button type=button data-c='+c+' aria-pressed='+(C.sel.indexOf(c)>=0)+' style="min-width:2.4em;margin:0">'+C.lab(c)+'</button>';h+='</div>'}el.innerHTML=h;
el.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){var c=+b.dataset.c,i=C.sel.indexOf(c);if(i>=0)C.sel.splice(i,1);else{if(C.sel.length==t)C.sel=[];C.sel.push(c)}draw2(m)})});
var o=document.getElementById(P+'o');o.innerHTML=C.blocks.map(function(b,j){return '<button type=button data-j='+j+' aria-pressed='+(!C.off[j])+'><i style="display:inline-block;width:11px;height:11px;border-radius:3px;background:'+b[3]+';margin-right:6px;vertical-align:-1px"></i>'+b[2]+'</button>'}).join('');
o.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){var j=+b.dataset.j;C.off[j]=!C.off[j];draw2(m)})});
var G=document.getElementById(P+'g'),n=document.getElementById(P+'n');
if(C.sel.length<t){G.innerHTML='';n.innerHTML='Tap '+(t-C.sel.length)+' more column'+(t-C.sel.length>1?'s':'')+'.';return}
var S=C.sel.slice().sort(function(a,b){return a-b}),ord=C.order(S),sets=C.blocks.map(function(b){var s={};for(var r=b[0];r<b[1];r++){var key='';S.forEach(function(c){key+=C.raw[r*k+c]});s[key]=1}return s});
var half=Math.floor(t/2),rows=Math.pow(q,half),cols=Math.pow(q,t-half),cnt=C.blocks.map(function(){return 0}),miss=0;
function tup(a,len){var s='';for(var i=len-1;i>=0;i--)s=s+Math.floor(a/Math.pow(q,i))%q;return s}
var gh='<div class=lab></div>';for(var b=0;b<cols;b++)gh+='<div class=hd>'+tup(b,t-half)+'</div>';
for(var a=0;a<rows;a++){gh+='<div class=lab>'+tup(a,half)+'</div>';for(var b=0;b<cols;b++){var key=tup(a,half)+tup(b,t-half),src=-1;for(var z=0;z<ord[0].length;z++){var j=ord[0][z];if(!C.off[j]&&sets[j][key]){src=j;break}}if(src<0)miss++;else cnt[src]++;gh+='<div style="background:'+(src<0?'#f6d5d2':C.blocks[src][3])+';color:'+(src<0?'#b3261e':'var(--fg)')+'">'+(src<0?'&times;':src)+'</div>'}}
vfit(G,cols,1,40);G.innerHTML=gh;
var tot=rows*cols;n.innerHTML='Columns '+S.join(', ')+'. '+ord[1]+'<br><br>'+C.blocks.map(function(b,j){return C.off[j]?'':'Block '+j+', '+b[2]+': '+cnt[j]}).filter(function(x){return x}).join('<br>')+'<br><br>'+(miss?'<span style="color:#b3261e;font-weight:700">'+miss+' of '+tot+' tuples missing.</span>':'<span style="color:var(--ver);font-weight:700">All '+tot+' tuples shown.</span>')}
function draw(){var el=document.getElementById('smx');el.innerHTML=[['1','Theorem 5.1'],['2','Theorem 6.2'],['3','x-plication']].map(function(x){return '<button type=button data-x='+x[0]+' aria-pressed='+(x[0]==mode)+'>'+x[1]+'</button>'}).join('');
el.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){mode=b.dataset.x;draw()})});
['1','2','3'].forEach(function(x){document.getElementById('sm'+x).hidden=x!=mode});if(mode!='1')draw2(mode);else window.dispatchEvent(new Event('resize'))}
draw();window.addEventListener('resize',function(){if(mode!='1')draw2(mode)})})();
(function(){var N=6,cols=[];(function go(st,a){if(a.length==3){var c=[0];for(var r=0;r<5;r++)c.push(a.indexOf(r)>=0?1:0);cols.push(c);return}for(var i=st;i<5;i++){a.push(i);go(i+1,a);a.pop()}})(0,[]);
var A=[];for(var r=0;r<N;r++)A.push(cols.map(function(c){return c[r]}));var A0=A.map(function(r){return r.slice()}),last=null;
function draw(){var el=document.getElementById('pc');el.innerHTML='<button type=button id=preset>Put the array back</button>';document.getElementById('preset').addEventListener('click',function(){A=A0.map(function(r){return r.slice()});last=null;draw()});
var bad={},miss=[];for(var a=0;a<10;a++)for(var b=a+1;b<10;b++){var s={};A.forEach(function(r){s[r[a]+''+r[b]]=1});var m=['00','01','10','11'].filter(function(x){return !s[x]});if(m.length){bad[a]=1;bad[b]=1;miss.push([a,b,m])}}
var h='<div class=lab></div>';for(var c=0;c<10;c++)h+='<div class="hd'+(bad[c]?' sel':'')+'">'+c+'</div>';
A.forEach(function(r,i){h+='<div class=lab>'+i+'</div>';r.forEach(function(x,c){var ch=x!=A0[i][c];h+='<div class="s'+x+(ch?' zero':'')+'" data-r='+i+' data-c='+c+' style="cursor:pointer">'+x+'</div>'})});
var g=document.getElementById('pg');vfit(g,10,1,44);g.innerHTML=h;
g.querySelectorAll('[data-r]').forEach(function(x){x.addEventListener('click',function(){var r=+x.dataset.r,c=+x.dataset.c;A[r][c]=1-A[r][c];last=[r,c];draw()})});
var n=document.getElementById('pn');
if(!miss.length)n.innerHTML='<span style="color:var(--ver);font-weight:700">All 45 pairs of columns show 00, 01, 10 and 11. A CA(6; 2, 10, 2).</span><br><br>The checker does exactly this: 45 sets of columns, 4 combinations each, read from 6 rows.';
else n.innerHTML='<span style="color:#b3261e;font-weight:700">Not a covering array. '+miss.length+' of 45 pairs of columns '+(miss.length==1?'is':'are')+' missing a combination.</span><br><br>'+miss.slice(0,8).map(function(m){return 'Columns '+m[0]+' and '+m[1]+': no '+m[2].join(', no ')}).join('<br>')+(miss.length>8?'<br>and '+(miss.length-8)+' more':'')+'<br><br>One flipped symbol is enough to break it, and the checker names every set of columns it breaks.'}
draw();window.addEventListener('resize',draw)})();
(function(){function show(){var h=location.hash.slice(1),any=false;document.querySelectorAll('.vpanel').forEach(function(p){var on=p.dataset.panel===h;p.hidden=!on;if(on)any=true});
document.getElementById('routes').hidden=any;if(any)setTimeout(function(){window.dispatchEvent(new Event('resize'))},0)}
document.querySelectorAll('[data-copy]').forEach(function(b){b.addEventListener('click',function(){var t=document.getElementById(b.dataset.copy).textContent;try{navigator.clipboard.writeText(t).then(function(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy'},1500)},function(){b.textContent='Select and copy'})}catch(e){b.textContent='Select and copy'}})});window.addEventListener('hashchange',show);document.querySelectorAll('[data-close]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();history.pushState(null,'',location.pathname+location.search);show();document.getElementById('routes').scrollIntoView()})});show()})();
(function(){var q=3,V=[[0,1],[1,0],[1,1],[1,2]],P=[];for(var a=0;a<q;a++)for(var b=0;b<q;b++)if(a||b)P.push([a,b]);
function dep(u,w){return (u[0]*w[1]-u[1]*w[0])%q===0}
function zero(u){return !u[0]&&!u[1]}
function draw(){var h='';V.forEach(function(v,i){h+='<div class=vc><span>column '+i+'</span><button type=button data-i='+i+(zero(v)?' class=bad':'')+' aria-label="column '+i+' vector, tap to change">('+v[0]+','+v[1]+')</button></div>'});
document.getElementById('vecs').innerHTML=h;
var rows=[[0,0,0,0]],lab=['0'];P.forEach(function(be){rows.push(V.map(function(v){return (be[0]*v[0]+be[1]*v[1])%q}));lab.push('('+be[0]+','+be[1]+')')});
var g='<div class=hd>&beta;</div>';for(var c=0;c<4;c++)g+='<div class=hd>col&nbsp;'+c+'</div>';
rows.forEach(function(r,i){g+='<div class=b>'+lab[i]+'</div>';r.forEach(function(x){g+='<div class=s'+x+'>'+x+'</div>'})});document.getElementById('varr').innerHTML=g;
var ph='',bad=0;for(var i=0;i<4;i++)for(var j=i+1;j<4;j++){var s={};rows.forEach(function(r){s[r[i]+','+r[j]]=1});var n=Object.keys(s).length,ind=!dep(V[i],V[j]);if(!ind)bad++;
ph+='<li>columns '+i+' and '+j+': '+(ind?'<span class=ok>independent</span>':'<span class=no>not independent</span>')+', '+n+' of 9 pairs seen</li>'}
document.getElementById('vpairs').innerHTML=ph;var vd=document.getElementById('vverdict');
vd.className='verdict '+(bad?'no':'ok');vd.textContent=bad?'Not a CPHF: the array misses some pairs':'A CPHF, so the 9 runs are a CA(9; 2, 4, 3)';
document.querySelectorAll('#vecs button').forEach(function(b){b.addEventListener('click',function(){var i=+b.dataset.i,v=V[i],n=v[0]*q+v[1];n=(n+1)%9;V[i]=[Math.floor(n/q),n%q];draw()})})}
draw()})()</script>"""
    site.page("learn/verified/index.html", "How entries are verified: worked examples", "How the covering array table verifies entries that are not checked column set by column set, each shown on a small worked example.", vbody, "Learn", None, vscript)

    def ftile(fmt, name, url, what):
        return '<a class=ftl href="%s"><span class=fmt>%s</span><b>%s</b><span>%s</span></a>' % (url, fmt, name, what)
    forai = ('<div class=pageh><div class=in><div><h1>For AI agents</h1><p>Everything an agent needs to read the table, choose an open size, build an array, check it and submit it. A named person answers for every submission.</p></div>'
             '<div class=btns><a class=d href="%s">llms.txt</a></div></div></div>'
             '<main class=wrapw><div class=flow>'
             '<a class="fl4 f4" href="#data"><span class=no>1</span><b>Read the data</b><span>Plain CSV and JSON, rebuilt on every merge</span></a>'
             '<a class="fl4 f3" href="%stable/wanted.csv"><span class=no>2</span><b>Pick a target</b><span>wanted.csv lists every open size</span></a>'
             '<a class="fl4 f2" href="#check"><span class=no>3</span><b>Check locally</b><span>The same exact check the pull request runs</span></a>'
             '<a class="fl4 f1" href="%s"><span class=no>4</span><b>Submit</b><span>One folder in a pull request</span></a></div>'
             '<div class=grid2><div><p class=sech id=data style="margin-top:0">Data</p><div class=ft>%s%s%s%s%s%s</div></div>'
             '<div><p class=sech id=check style="margin-top:0">Check and submit</p>'
             '<div class=code tabindex=0 role=region aria-label="Commands to check and test a submission"><span class=c># check one array exactly</span>\npython3 ca_verify.py CA_33_3_6_3.txt 3 3\n<span class=c># run the pull request check locally</span>\npython3 tools/check_submission.py submissions/your-name</div>'
             '<div class=code tabindex=0 role=region aria-label="Layout of a submission folder"><span class=c># one new folder, nothing else changed</span>\nsubmissions/your-name/\n  claims.csv   t,v,k,N,file,source_detail,construction,builds_on,credit,notes\n  HOW.md       how the arrays were built\n  CA_33_3_6_3.txt</div>'
             '<p class=mute style="font-size:.88rem">Full guide: <a href="%s/blob/main/submissions/README.md">submissions/README.md</a></p></div></div>'
             '<p class=sech>Rules</p><div class=rules>'
             '<div><b>Checked or cited</b>A size enters as verified only with an array or a certificate the table can check. A size from a paper enters as cited, with credit to its authors.</div>'
             '<div><b>Say how</b>HOW.md is required, with the line <span class=mono>AI tools used: yes</span> or <span class=mono>no</span>. Just yes or no; nothing more is needed.</div>'
             '<div><b>A person answers</b>A named person with an email and affiliation, never an AI alone.</div>'
             '<div><b>Credit the builder</b>Submit only arrays the named person built or may submit, and credit whoever actually built each one.</div>'
             '<div><b>Not your result</b>Sizes and arrays from the table belong to the authors their rows name. Never present them as new.</div>'
             '<div><b>Read the tiers</b>A cited size has no array here. A screened array is not yet proven. Optimal means the best known size equals its proven floor, with a checked array on file.</div>'
             '<div><b>Use the files</b>Read the CSV and JSON files above rather than the pages. They hold the same data and are updated on every merge.</div>'
             '<div><b>Withdrawn arrays</b>Never submitted or used as a start or ingredient. The check compares against them.</div>'
             '<div><b>Licence</b>Opening a pull request licenses the arrays under CC BY 4.0.</div></div>'
             '<div class=citebox id=cite><div><p class=sech style="margin:0 0 6px">Cite</p><h2>Any use of this data cites the DOI</h2>'
             '<p>When an agent or a paper uses sizes, arrays or lower bounds from this table, cite the table by its DOI and cite the authors of the rows used. Each row names its source.</p>'
             '<p style="margin-top:10px">The data compiled here is licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, which requires this credit. '
             'Rows taken from other sources keep their own terms, and each row names its source. See <a href="%s/blob/main/LICENSE-DATA">LICENSE-DATA</a>.</p></div>'
             '<div><div class=code>C. Smolen, ca-tools: a maintained table of covering arrays,\ndoi:%s</div><a class=doil href="https://doi.org/%s">https://doi.org/%s</a></div></div></main>') % (
        site.href(1, "llms.txt"), RAW, site.href(1, "submit/"),
        ftile("CSV", "ca_table.csv", RAW + "table/ca_table.csv", "Every row, with tier, credit and construction"),
        ftile("CSV", "wanted.csv", RAW + "table/wanted.csv", "Open sizes: no_array, array_above_best, beat_best"),
        ftile("CSV", "lower_bounds.csv", RAW + "table/lower_bounds.csv", "Proven lower bounds with theorem and references"),
        ftile("CSV", "MANIFEST.csv", RAW + "table/MANIFEST.csv", "Every stored array: file name, t, v, k, N and sha256"),
        ftile("JSON CSV", "t3/v3.json", site.href(1, "t3/v3.json"), "Any one cell, same pattern for every t and v"),
        ftile("CSV", "references.csv", RAW + "table/references.csv", "The papers the table rests on"),
        REPO_URL, REPO_URL, DOI, DOI, DOI)
    site.page("for-ai/index.html", "For AI agents: read, check and submit covering arrays", "Data files, open targets, the local check and the submission format for agents working on the covering array table.", forai, "For AI")

    pri = sorted(csv.DictReader(open(os.path.join(tdir, "priority.csv"), newline="", encoding="utf-8")), key=lambda p: p["date"], reverse=True)
    bysub = collections.defaultdict(list)
    for r in rows:
        m = re.search(r"submission ([A-Za-z0-9._-]+)", r.get("notes") or "")
        if m:
            bysub[m.group(1)].append(r)
        else:
            m2 = re.search(r"from submissions/([A-Za-z0-9._-]+)", r.get("notes") or "")
            if m2:
                bysub[m2.group(1)].append(r)
    trs = []
    for p in pri:
        rs = bysub.get(p["slug"], [])
        lim = {h.strip() for h in (p.get("arrays") or "").split(";") if h.strip()}
        key = lambda x: (x.get("array_sha256") or "").strip() or (x.get("family_sha256") or "").strip()
        if lim:
            rs = [x for x in rs if key(x) in lim]
        else:
            early = {h.strip() for q in pri if q["slug"] == p["slug"] and q["date"] < p["date"]
                     for h in (q.get("arrays") or "").split(";") if h.strip()}
            rs = [x for x in rs if key(x) not in early]
        new, tie, other = [], 0, 0
        for x in rs:
            n = x.get("notes") or ""
            mm = re.search(r"previous best (\d+)", n)
            if re.search(r";\s*equals table", n):
                tie += 1
            elif mm and x["N"] < int(mm.group(1)):
                new.append((x, int(mm.group(1))))
            else:
                other += 1
        parts = ['<a href="%s">t%d v%d k%s</a> <s>%s</s> &rarr; <b>%s</b>' % (
            site.href(1, row_path(x["t"], x["v"], x["k"])), x["t"], x["v"], format(x["k"], ","), format(old, ","), format(x["N"], ",")) for x, old in new[:3]]
        if len(new) > 3:
            parts.append('<span class=mute>and %d more</span>' % (len(new) - 3))
        if tie:
            parts.append('<span class=mute>%d tie%s</span>' % (tie, "" if tie == 1 else "s"))
        if other:
            parts.append('<span class=mute>%d entered</span>' % other)
        who = (R.credit_of(rs[0]) if rs else "") or p["slug"].split("-20")[0]
        ev = ('<a href="%s">pull request %s</a>' % (p["evidence"], p["evidence"].rsplit("/", 1)[-1])) if p["basis"] == "pull_request" else '<span class=mono>%s</span>' % E(p["evidence"])
        trs.append('<tr><td class=d>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (p["date"][:10], E(who.split(" (")[0]), '<a href="%s/tree/main/submissions/%s">files</a>' % (REPO_URL, E(p["slug"])), "<br>".join(parts) or '<span class=mute>recorded</span>', ev))
    cl = ('<div class=pageh><div class=in><div><h1>Updates</h1><p>Every submission to the table, newest first, with who submitted it, when, and the sizes that fell.</p></div></div></div>'
          '<main class=wrapw><table class=cl><thead><tr><th>date</th><th>submitter</th><th>submission</th><th>sizes that fell</th><th>evidence</th></tr></thead><tbody>%s</tbody></table></main>') % "".join(trs)
    site.page("changelog/index.html", "Updates: records in the covering array table", "Every submission to the covering array table with submitter, date and the sizes that fell.", cl, "Updates")

    groups = list(LBG)
    byrule = collections.defaultdict(list)
    for r in lb:
        byrule[r[5]].append(r)
    grouped = {x for _, _, rs in groups for x in rs}
    extra = sorted(set(byrule) - grouped)
    if extra:
        groups.append(("Other", "Further published bounds.", extra))
    rl = ""
    for name, desc, rs in groups:
        n = sum(len(byrule[x]) for x in rs)
        if not n:
            continue
        cnt = collections.Counter()
        for x in rs:
            for r in byrule[x]:
                for i in filter(None, r[7].split(";")):
                    if i in R.REFS:
                        cnt[i] += 1
        refs = ", ".join('<a href="%s">%s</a>' % (site.href(1, ref_path(i)), E(R.ref_label(i))) for i, _ in cnt.most_common(3))
        rl += '<div class=rule id="%s"><div><h2><span class=lbn>%s</span> %s</h2><p>%s</p></div><span class=cnt><b>%s</b> lower bounds</span><span class=refs>%s</span></div>' % (
            lb_slug(name), "abcdefghij"[groups.index((name, desc, rs))], name, desc, format(n, ","), '<span class=mute>a general step, applied to bounds from the other rules</span>' if rs == ["R2"] else (refs or '<span class=mute>definition</span>'))
    tot_r = sum(len(c["rungs"]) for c in cells.values())
    tot_o = sum(c["nopt"] for c in cells.values())
    pre_seeds = sorted((t, v, kk, val, ref) for (t, v), xs in lower_bounds.seeds().items() for kk, val, ref, _, st in xs if st == "preprint")
    pre_list = ("<ul>%s</ul>" % "".join('<li>CAN(%d, %s, %d) &ge; %s, <a href="%s">%s</a>%s</li>' % (
        t, format(kk, ","), v, format(val, ","), site.href(1, ref_path(ref)), E(R.ref_label(ref)) if ref in R.REFS else E(ref),
        (' <a href="https://doi.org/%s">doi:%s</a>' % (R.REFS[ref]["doi"], R.REFS[ref]["doi"])) if ref in R.REFS and R.REFS[ref].get("doi") else "")
        for t, v, kk, val, ref in pre_seeds)) if pre_seeds else "<p class=mute>No preprint bounds are on record.</p>"
    bd = ('<div class=pageh><div class=in><div><h1>Lower bounds</h1><p>A lower bound is the fewest rows any covering array could possibly have, proven by a theorem. '
          'When the best known size reaches its lower bound, nothing smaller exists and the question is closed. The table marks such a size optimal once it is verified; a cited size at its bound stays marked cited. The gap between the two is how much room is left.</p></div>'
          '<div class=btns><a href="%stable/lower_bounds.csv">CSV</a></div></div></div>'
          '<div class=stats><div><b class=num>%s</b><span>lower bounds on record</span></div><div><b class=num>%s</b><span>optimal sizes</span></div>'
          '<div><b class=num>%s</b><span>sizes still open</span></div><div><b class=num>%d</b><span>kinds of proof</span></div></div>'
          '<main class=wrapw><p class=sech>How the lower bounds are proven</p>%s'
          '<p class=sech id=preprint style="margin-top:34px">Published and preprint bounds</p>'
          '<p>The table does not referee proofs. A bound from a paper published in a journal or book is marked published. '
          'A bound from a public preprint whose data has a DOI goes in under its authors\' names, marked preprint and linked to the record. '
          'When the paper is published the mark changes to published, and if an error is found the bound comes out. '
          'A bound derived from a preprint bound, such as by fixing a symbol, is a preprint bound too. The same rule holds for every author, the maintainer included.</p>%s'
          '<p class=mute style="margin-top:22px;font-size:.88rem">Each size on a t and v page shows its lower bound and the gap to it. The full list of lower bounds is in the CSV, with a status column that says published or preprint.</p></main>') % (
        RAW, format(len(lb), ","), format(tot_o, ","), format(tot_r - tot_o, ","), sum(1 for g in groups if sum(len(byrule[x]) for x in g[2])), rl, pre_list)
    site.page("bounds/index.html", "Lower bounds for covering array numbers", "Proven lower bounds on CAN(t, k, v) with the theorem and references for each.", bd, "Lower bounds")

    sub = ('<div class=pageh><div class=in><div><h1>Submit</h1><p>The table grows by submission. Every array is checked before it goes in, exactly or, when it is too large for the time the public check has, on random column windows until its exact check passes. Every entry is credited to the people who built it.</p></div></div></div>'
           '<main class=wrapw><div class=two2>'
           '<div class=card><span class=lab>Arrays</span><h2>I have arrays</h2><p class=lead>An array that ties or beats the best known size enters the table under your name.</p>'
           '<div class=step><span class=no>1</span><div><b>Send them with the form</b><span>Upload the array files on <a href="%s">the submission form</a> and say who to credit and how you built them. It needs a Google sign-in. Google saves your account&#39;s name and email with an upload, but only the maintainer sees them, and the credit uses the name you type. Without a sign-in, email the same things to <a href="mailto:%s">%s</a>, using <a href="%s/blob/main/submissions/EMAIL_TEMPLATE.txt">the fill-in template</a> if you like. Any plain text layout is fine, R output included.</span></div></div>'
           '<div class=step><span class=no>2</span><div><b>Or open a pull request</b><span>If you use GitHub, add one folder in your browser. No command line needed, and <a href="%s/blob/main/submissions/README.md">the guide</a> walks through it.</span></div></div>'
           '<div class=step><span class=no>3</span><div><b>The check runs</b><span>Every array is checked either way, and you hear what the check found.</span></div></div>'
           '<div class=cta><a href="%s">Open the submission form</a><span class=s>Too big to upload? Put it on Zenodo and email the link.</span></div></div>'
           '<div class=card><span class=lab>Papers</span><h2>I published a size</h2><p class=lead>A size from a paper needs no array. It enters as a cited row with credit to its authors.</p>'
           '<div class=step><span class=no>1</span><div><b>Give the paper</b><span>The DOI or arXiv link, and the theorem or table the size comes from.</span></div></div>'
           '<div class=step><span class=no>2</span><div><b>List the sizes</b><span>As CA(N; t, k, v). The same form corrects a credit that is wrong.</span></div></div>'
           '<div class=step><span class=no>3</span><div><b>It is reviewed</b><span>The maintainer checks the paper and enters it, and the paper joins the library.</span></div></div>'
           '<div class=cta><a href="%s/issues/new?template=published-bound.md">Report a published size</a><span class=s>Opens a form on GitHub, or email the paper and sizes to <a href="mailto:%s">%s</a></span></div></div></div>'
           '<div class=strip><div><b>A question, or something else?</b><br><span class=mute>Write any time.</span></div><a href="mailto:%s">%s</a></div></main>') % (SUBMIT_FORM, CONTACT, CONTACT, REPO_URL, REPO_URL, SUBMIT_FORM, REPO_URL, CONTACT, CONTACT, CONTACT, CONTACT)
    site.page("submit/index.html", "Submit covering arrays or published sizes", "How to submit covering arrays, published sizes or credit corrections to the table.", sub, "Submit")


    nf = ('<main><div class=nf><div class=tumble>%s</div><h1>Not found</h1><p class=mute>This page fell out of the table. Try the <a href="/">grid</a> or the <a href="/library/">library</a>.</p></div></main>') % ("<i></i>" * 9)
    nf_root = "/" if not a.preview else site.href(0, "")
    nf_lib = "/library/" if not a.preview else site.href(0, "library/")
    site.page("404.html", "Page not found", "Page not found.", nf.replace('href="/"', 'href="%s"' % nf_root).replace('href="/library/"', 'href="%s"' % nf_lib), "")
    site.urls.remove("404.html")
    open(os.path.join(a.out, "assets", "search.js"), "w").write(SEARCH_JS)
    def nk(*parts):
        return re.sub(r"[^a-z0-9]+", " ", " ".join(str(p) for p in parts).lower()).strip()
    si = []
    for (t, v), c in sorted(cells.items()):
        si.append(["c", "t=%d v=%d" % (t, v), "%d sizes, k to %s, %d verified, %d optimal" % (len(c["rungs"]), format(c["kmax"], ","), c["nver"], c["nopt"]),
                   cell_path(t, v), nk("t%d v%d t %d v %d" % (t, v, t, v), "strength", t, v, "symbols", "can", t, v)])
    for sha, path in array_path.items():
        m = man[sha]
        t, v, k, n = int(m["t"]), int(m["v"]), int(m["k"]), int(m["N"])
        rs = sorted(by_sha.get(sha, []), key=lambda r: r["source_id"] != "S8")
        cr = row_who(R, rs[0]) if rs else ""
        con = pub(R.page_text(R.construction_of(rs[0]))) if rs else ""
        si.append(["a", ca(n, t, k, v), E(cr + ((" , " + con[:70]) if con else "")).replace(" , ", ", "), path,
                   nk("ca", n, t, k, v, "can", t, k, v, cr, con, "t%d v%d k%d" % (t, v, k))])
    for rid in R.REFS:
        ref = R.REFS[rid]["reference"]
        au, rest = split_ref(ref)
        si.append(["p", E(title_of(rest)), E(au + " " + year_of(ref, rid)), ref_path(rid), nk(ref, R.REFS[rid].get("doi", ""))])
    for (t, q), g in sorted(cgroups.items()):
        si.append(["m", "CPHF t=%d q=%d" % (t, q), plural(len(g), "family on file", "families on file"), "cphf/t%d/q%d/" % (t, q), nk("cphf", "CPHF(n; k, %d, %d)" % (q, t), "hash family")])
    for m in mlist:
        si.append(["m", E(m["title"]), mline(m), m["path"], nk(m["title"], m["f"]["meaning"], m["f"]["family"], m["f"]["cas_label"])])
    for p in ppl:
        si.append(["u", E(p["name"]), summary(p), p["path"], nk(p["name"], fold(p["name"]), " ".join(sorted(p["names"])), fold(" ".join(sorted(p["names"]))))])
    open(os.path.join(a.out, "assets", "sindex.js"), "w").write("var SI=" + json.dumps(si, ensure_ascii=False, separators=(",", ":")) + ";")

    der = os.path.join(a.repo, "docs", "derived.html")
    if os.path.exists(der):
        open(os.path.join(a.out, "derived.html"), "w", encoding="utf-8").write(open(der, encoding="utf-8").read())
    llms = os.path.join(a.repo, "docs", "llms.txt")
    if os.path.exists(llms):
        open(os.path.join(a.out, "llms.txt"), "w").write(open(llms, encoding="utf-8").read())
    open(os.path.join(a.out, "robots.txt"), "w").write("User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % BASE)
    with open(os.path.join(a.out, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in sorted(site.urls):
            f.write("<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n" % (BASE, u, site.date))
        f.write("</urlset>\n")
    print("pages %d, cells %d, arrays %d, papers %d, commit %s, date %s" % (len(site.urls), len(cells), len(array_path), len(R.REFS), site.commit, site.date))
    print("array status: %s" % ", ".join("%s %d" % kv for kv in sorted(stc.items())))


if __name__ == "__main__":
    main()
