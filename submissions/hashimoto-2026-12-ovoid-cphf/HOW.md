# How it was built

Construction:
1. Tangent-plane hyperplane-avoiding Sherwoodization on elliptic quadric ovoids (Hashimoto 2026, Theorems 3.2 and 3.3, doi:10.5281/zenodo.24707785): any strength-4 CPHF(n; k, q, 4) supported on a proper subset (k <= q^2) of an ovoid O in PG(3, q), including any 1-column puncture of a full-ovoid ACM(n, q) on k = q^2 + 1 columns, avoids the unique Barlotti-Panella tangent plane at an omitted ovoid point P_omit. Stereographic / basis-completion normalization mapping that tangent plane to X_0 = 0 places every remaining point in the affine chart X_0 = 1 without changing 4-column linear independence, yielding an affine Sherwood family SCPHF(n; k, q, 4) of size n(q^4 - q) + q.
2. Corollary 3.5 Sherwoodized ACTM(3, q) (6 certificates: q in {11, 13, 17, 19, 23, 25}, k = (q^2 + 1)/2, N = 3q^4 - 2q): applies Theorem 3.2 / 3.3 hyperplane-avoiding basis completion to each of the 3 rows G^{l(q+1)} (l in {1, 2, 4}) of the algebraic 3-row truncated Moebius plane construction of Shokri, Moura and Stevens (2025, arXiv:2510.13122v3, Theorem 5.1), saving 2q - 2 runs for every odd prime power q.
3. Coset-affine Singer full-ovoids ACM(3, 7) and ACM(4, q) and punctured ovoids (16 certificates: q in {7, 11, 13, 16, 17, 19, 23, 25}, k in {q^2, q^2 + 1}): for q = 16 (characteristic 2), Theorem 4.1 gives Z_257-equivariant Singer power permutations (1, 242, 14, 109) on the Ebert quadric xz + yt = 0 in PG(3, 16). For odd prime powers q in {7, 11, 13, 17, 19, 23, 25}, Theorem 4.3 resolves the antipodal fixed-point obstruction of pure Singer multipliers on M(q) = PG(1, q^2) via Z_{k_0}-equivariant coset-affine bijections phi_{m, s, eps}(2u + c) on Z_{q^2 + 1} ~= Z_2 x Z_{k_0} (k_0 = (q^2 + 1)/2).
4. Extended 3-row elliptic quadric sub-ovoids (3 certificates: SCPHF(3; 42, 8, 4), SCPHF(3; 46, 9, 4), and SCPHF(3; 105, 16, 4)): simulated annealing over PGL(2, q^2)-normalized ovoid permutations on M(q) followed by tangent-plane Sherwoodization at an omitted ovoid point.

Built from:
- The 19 full-ovoid, punctured full-ovoid, and 3-row sub-ovoid certificates (q in {7, 8, 9, 11, 13, 16, 17, 19, 23, 25}) were built from scratch from finite-field arithmetic on PG(1, q^2) (no base covering arrays).
- The 6 half-ovoid certificates SCPHF_3_{(q^2+1)/2}_q_4.txt (q in {11, 13, 17, 19, 23, 25}) apply our tangent-plane hyperplane-avoiding Sherwoodization (Theorem 3.2 / Corollary 3.5) directly to the open algebraic generator matrices G^{l(q+1)} (l = 1, 2, 4; all-zero selector vector p = 0^k, matching tools/sms_theorem51.py) of K. Shokri, L. Moura and B. Stevens, arXiv:2510.13122v3, Theorem 5.1 (reference id mobius-sms2025).

Program:
- Repository (MIT / Apache-2.0): https://github.com/ramuza0113-sketch/ovoid-cphf-ca-lean4 (Release v1.0.0)
- Zenodo Software Archive (Lean 4 v4.35.0 formal proofs, .npz permutation witnesses with exact Z_{k_0} parameters, and standalone Python/NumPy verifier artifacts/verify_all_ovoid_records.py): https://doi.org/10.5281/zenodo.24707684
- Zenodo Preprint (mathematical proofs of Theorems 3.2, 3.3, 4.1, 4.3, Corollary 3.5, Proposition 4.5, and Table 1 parameters): https://doi.org/10.5281/zenodo.24707785
- Exact Z_{k_0} coset-affine parameters ((m_2, s_2, eps_2), (m_3, s_3, eps_3), (m_4, s_4, eps_4)) stored in artifacts/witnesses/acm4_equiv_q*.npz:
  - q = 7 (ACM(3, 7)): ((12, 3, 0), (19, 8, 0))
  - q = 11 (ACM(4, 11)): ((39, 3, 0), (36, 21, 0), (39, 40, 0))
  - q = 13 (ACM(4, 13)): ((36, 46, 0), (83, 13, 0), (49, 70, 0))
  - q = 16 (ACM(4, 16)): pure Singer multipliers (242, 14, 109) mod 257
  - q = 17 (ACM(4, 17)): ((66, 126, 0), (91, 109, 0), (103, 67, 0))
  - q = 19 (ACM(4, 19)): ((34, 3, 0), (115, 53, 0), (11, 2, 0))
  - q = 23 (ACM(4, 23)): ((156, 216, 0), (219, 161, 0), (108, 43, 0))
  - q = 25 (ACM(4, 25)): ((300, 45, 0), (120, 29, 0), (291, 128, 1))

AI tools used: yes (Google DeepMind Antigravity was used to assist with algebraic formulation exploration, search/conversion scripts, and Lean 4 tactic formalization; every submitted certificate was exhaustively verified with cphfcheck across all C(k, 4) column 4-subsets, and all underlying theorems were formally proved in Lean 4 v4.35.0 with zero sorry declarations and zero custom axioms).
