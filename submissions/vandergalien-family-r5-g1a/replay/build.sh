#!/bin/sh
set -eu
cd "$(dirname "$0")"
for name in obligations packer role_pack role_oblig deletion supplement; do
    c++ -std=c++17 -O3 -fPIC -shared "$name.cpp" -o "$name.so"
done
c++ -std=c++17 -O3 format.cpp -o format
