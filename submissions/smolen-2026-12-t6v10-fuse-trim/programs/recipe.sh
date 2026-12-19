#!/bin/sh
# Rebuilds CA_1767610_6_12_10.txt from the table's CA(1771559; 6, 12, 10) (run from the repository root).
set -e
cc -O3 -o /tmp/greedy submissions/smolen-2026-12-t6v10-fuse-trim/programs/greedy.c
gunzip -c table/arrays/CA_1771559_6_12_10.txt.gz > /tmp/CA_1771559_6_12_10.txt
/tmp/greedy 6 10 /tmp/CA_1771559_6_12_10.txt /tmp/CA_1767610_6_12_10.txt
sha256sum /tmp/CA_1767610_6_12_10.txt
