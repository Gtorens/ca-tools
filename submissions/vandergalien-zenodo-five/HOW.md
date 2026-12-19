Construction: Column extension, hole repair, and pruning. At each extension, assign a binary entry to each existing row in the new column, add rows to cover missing interactions, then remove redundant rows.

Built from: Willy Nilsson's table/arrays/CA_4192_9_23_2.txt (strength 9) and table/arrays/CA_6235_10_19_2.txt (strength 10). Each extension uses the previous width as its immediate parent.

Program: The campaign's extension and pruning search recorded the following seeds and intermediate row counts, in order of increasing width. For strength 9, start at width 23 and extend with seeds 1903, 1921, 5101, 5107, 5110, 60013, 60052, 60078 and 70013. The respective row counts after pruning are 4542, 4873, 5136, 5399, 5645, 5885, 6112, 6326 and 6519. For strength 10, first apply tabu repair at width 19 (seed 67, step limit 2000, sample_subsets 0), giving 6232 rows. Extend with seeds 389, 547, 1903, 1921, 5104, 5110, 60013, 60052 and 60156. The respective counts are 7050, 7680, 8497, 9222, 9868, 10492, 11081, 11627 and 12154. The exact output rows are in the five ZIP members named in external.csv.

AI tools used: yes

Published dataset: https://zenodo.org/records/24896062
