# CA(339; 3, 37, 5)

Submitted by email on 2026-12-17 by John Dashiel Gettings (independent researcher). The program files in
programs/ are copied, with his permission (email of 2026-12-19) and under CC BY 4.0, from his pull request
https://github.com/elder-plinius/V3R1T4S/pull/1508 (folder
known-knowns/covering-array-living-table-upper-bounds/2026-12-17-dashgetlow-2c0df751).

Construction: projective blocks of Raaphorst, Moura and Stevens with Mickael Bergeron's shifted copies of
columns (the RMScopies method of the R package CAs). Two projective blocks of 121 and 123 rows, with different
symbol permutations, 75 plane rows and 20 grid rows, then a coordinated repair walk on four exceptional columns.
No starting array was used.

Built from: N/A (built from scratch; the construction follows Raaphorst, Moura and Stevens 2014 and Bergeron's
shifted-copy extension)

Program: programs/rebuild339.py writes the 339 rows from six fixed schedules with no input
(python3 programs/rebuild339.py > rebuilt.txt; compare with CA_339_3_37_5.txt). The search that found the
schedules is programs/build.py, programs/three.cpp, programs/mixwalk.cpp and programs/threemat.py, with the saved
logs three.out and walk3.out; programs/RUN_IT_YOURSELF.md gives the replay (mixwalk 3, repair walk seed 0,
step 2716) and programs/HOW_WE_FOUND_IT.md the search history. programs/check.py is his exhaustive checker.

AI tools used: yes
