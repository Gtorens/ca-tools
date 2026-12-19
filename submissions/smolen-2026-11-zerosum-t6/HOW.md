# smolen-2026-11-zerosum-t6: five optimal strength-6 sizes at k = 7

The arrays are not stored (each is over 50 MiB as text). Each has a construction certificate in this folder, and tools/construction_cert.py rebuilds it.

Construction: the zero-sum orthogonal array OA(v^6; 6, 7, v) of index one, for v = 15, 18, 20, 21 and 22: every 6-tuple over 0..v-1 followed by the sum of its entries mod v. It needs no field, so it works for these orders, which are not prime powers. N = v^6 is optimal. The table cited each size ("composition") with no array.

Built from: nothing.

Program: tools/construction_cert.py of this repository, kind zerosum-1 (tools/CONSTRUCTION_CERT.md, "zerosum-1"). Any 6 of the 7 columns hold every 6-tuple exactly once, because a left-out entry is the sum minus the others. Rebuild one with `python3 tools/construction_cert.py submissions/smolen-2026-11-zerosum-t6/CA_11390625_6_7_15.cert.json --write CA.txt`.

AI tools used: yes
