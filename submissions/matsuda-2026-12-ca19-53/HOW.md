Construction: Tabu search with missing-tuple-guided multi-cell row repair (extending Nurmela 2004 tabu search), starting from CA_18_2_52_3.txt with one column and one row appended and all entries unlocked during search.

Built from: table/arrays/CA_18_2_52_3.txt

Program: Custom C++20 10-thread tabu search (`ca_solver.cpp`, compiled with `g++ -O3 -std=c++20 -pthread ca_solver.cpp -o ca_solver.exe`), run with:
`./ca_solver.exe --t 2 --k 53 --v 3 --N 19 --threads 10 --seconds 90 --stall-seconds 90 --seed 999002 --seed-ext CA_18_2_52_3.txt --out CA_19_2_53_3.txt`
Thread 6 (extension seed) reached U = 0 in 118,953 moves (2,260,107 evaluations). Independently verified with Python (`verify_ca.py`), Node.js (`verify_ca.js`), and Lean 4.36.0 (`CA_19_2_53_3_Proof.lean`, pure-kernel `by decide`, axioms: `[propext]`).
LLMs used in development and search orchestration: Google Antigravity (Gemini) and OpenAI Codex.

AI tools used: yes
