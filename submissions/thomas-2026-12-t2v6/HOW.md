# CA(62; 2, 22, 6)

Submitted by email on 2026-12-19 by Ryan Thomas (SoupLabs, independent researcher). His own write-up is in
NOTES_FROM_SUBMITTER.md, as sent.

Construction: column extension of a table array followed by focused tabu search and weighted local repair
(tabu search for covering arrays as in Nurmela 2004).

Built from: CA_62_2_21_6.txt of submissions/batzorig-2026-12-t2 (Lkhagvajargal Batzorig), one column appended
after a random column permutation.

Program: the submitter's C++ engine (engine.cpp). First campaign: focused tabu search, master seed 2201, best
attempt 132, seed 5075631077377630603, reaching two missing pairs (parent_two_gaps.txt). Second campaign: master
seed 223311, randomized cell perturbations of that array (start.txt), weighted focused tabu repair; the winning
attempt used seed 788929513202111181 with a limit of 800,000 moves and reached zero missing pairs after 99 moves.
Replay: g++ -std=c++17 -O3 -DNDEBUG engine.cpp -o engine; ./engine 62 22 6 800000 788929513202111181 0 < start.txt.
engine.cpp, start.txt and parent_two_gaps.txt are held by the submitter and are to be added to this folder.

AI tools used: yes
