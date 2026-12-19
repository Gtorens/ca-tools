# How this array was built

Author: O. Uğur (independent researcher)

Construction: column extension at fixed N by tabu search (Nurmela 2004 style), all cells free.

Built from: Oleksii Kukuiev's `CA_47_2_38_5.txt` in the table, which starts from Christopher Smolen's
`CA_46_2_36_5.txt`. 1,560 of the 1,786 cells in the first 38 columns are unchanged.

Program: `programs/ca_extend.py` with `programs/ca_solver.py` (Python, numpy, numba), two runs:

```sh
python ca_extend.py --base CA_47_2_38_5.txt --add-cols 1 --t 2 --v 5 --steps 3000000 --workers 16 --seed 62000 --out CA_47_2_39_5.txt
# one missing pair left (start_47_39_miss1.txt)
python ca_extend.py --base start_47_39_miss1.txt --add-cols 0 --t 2 --v 5 --steps 8000000 --workers 16 --seed 71000 --out CA_47_2_39_5.txt
# worker 4 (seed 71004) finished it in 590,018 steps; a rerun of that worker gives the same array
```

The same array is in https://github.com/0xAttrition/covering-array-47-2-39-5 with a Lean proof.

Submitted by email to contact@coveringarraytools.org on 2026-12-06 and entered by the maintainer in this format.

AI tools used: yes
