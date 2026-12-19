# smolen-2026-12-engine-below-1: five arrays below the table by published constructions on table arrays

Construction: two published constructions applied to arrays already in this table.
- Chateauneuf-Kreher doubling (Chateauneuf and Kreher 2002): a strength 3 array on h columns and a strength 2 array on h
  columns give a strength 3 array on 2h columns. CA(7607; 3, 34, 15) and CA(7653; 3, 36, 15).
- The product of Colbourn and Torres-Jimenez 2013, Corollary 4.3: two strength 2 arrays, with rows that differ in every
  column removed from the product. CA(353; 2, 2548, 10), CA(1515; 2, 1176, 23) and CA(507; 2, 4066, 12).
Each one improves on the cited best known size: 7615, 7657, 354, 1518 (and 1516 at k = 1157), 510.

Built from: arrays of this table only, named by file in claims.csv with their builders:
- CA(4079; 3, 17, 15), Arihant Bansal; CA(252; 2, 17, 15), Oleksii Kukuiev
- CA(4083; 3, 18, 15), Craig Vander Galien; CA(255; 2, 18, 15), projection construction (Colbourn 2008) through CAs
- CA(136; 2, 15, 10) and CA(199; 2, 18, 12), cover starters of Meagher and Stevens 2005
- CA(220; 2, 170, 10) and CA(312; 2, 226, 12), Alexander LaVerdi and Christopher Smolen
- CA(529; 2, 24, 23), fused Bush orthogonal array; CA(996; 2, 49, 23), Li Haoqian

Program: programs/build.py with programs/laws.py and programs/recipes.json. From this folder:
`python3 programs/build.py programs/recipes.json rebuilt ../..` rebuilds all five arrays byte for byte from the table
arrays (Python 3 with numpy; no R needed). Each array was checked exactly with ca_verify on all column t-sets.

AI tools used: yes
