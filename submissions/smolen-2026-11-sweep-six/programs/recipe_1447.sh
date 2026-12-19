#!/bin/bash
# CA(32; 2, 1447, 3): the 32-row line of smolen-2026-11-t2v3-32rows-recipe, run on from the table's CA(32; 2, 1390, 3)
# (table/arrays/CA_32_2_1390_3.txt, array_sha256 31bb965d...). Step 1 rebuilds the profile product 32@1155
# (sha256 e277a927...); step 2 is the Mac probe run t2v3_32_push_s2_T05 of 2026-11-10 (seed 12, T 0.5), stopped once
# the array at 1447 columns is saved. Run from this folder with the repository's table/ two levels up.
cd "$(dirname "$0")"
cc -O3 -o ext2t ext2t.c -lm || exit 1
python3 pprod.py CA_15_2_20_3.txt 0 3 CA_20_2_61_3_ingredient.txt 0 3 p32_1155.txt
cp ../../../table/arrays/CA_32_2_1390_3.txt s32_1390.txt
mkdir -p out
./ext2t p32_1155.txt 32 1155 0 235 12 3500 0.5 out/t32s2 -chain 400 -frl 1 -ntry 200 -kick 400000 -i s32_1390.txt & PID=$!
while [ ! -f out/t32s2_32_1447.txt ] && kill -0 $PID 2>/dev/null; do sleep 5; done; sleep 3; kill $PID 2>/dev/null
cp out/t32s2_32_1447.txt CA_32_2_1447_3.txt
