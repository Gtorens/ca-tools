# 8 strength-5 and strength-6 arrays (k = 18 to 27) from Bai XunDi's deposit doi:10.5281/zenodo.23787055 that the table does not have yet

Submitted by the maintainer on Bai XunDi's behalf (the deposit is CC BY 4.0). Found by the full-table audit of
2026-11-10 (finding H2) and the literature ledger (living_table/literature_coverage/ledger/deposit-bai2026.csv). Each
array is smaller than every row of table/ca_table.csv and every line of table/ca_frame.csv at the same t and v and
k' >= k (main cbc5c0a, checked 2026-11-29). These eight were listed here on 2026-11-10 and not entered until now. The delay is the maintainer's, so the priority date of this folder is the date of the deposit, 2026-10-30 (table/priority.csv, basis deposit). Eight more arrays listed that day reached the table through Bai XunDi's own submission bai-xundi-2026-11-external2. The files are 70 MB to 1 GB, above the 50 MiB limit, so they are named by location.

Construction: Pencil covers of AG(2,q) in the poly2 family (paper A, doi:10.5281/zenodo.23787051), with Reed-Solomon (Bush) base rows; for v < q the base rows are fused on the old columns by Bai's partial fusion (paper A, Lemma 8.1, a variant of the CKRS 2010 fusion, and Theorem 8.2). Elliptic two-block arrays (paper B, Theorem 9.1); Each row's construction field follows its line of paper B, Table 4.

Built from: nothing outside the deposit.

Program: the deposit's code.zip (code/cacheck.py, the exhaustive checker; CERTIFICATES.md and papers A and B describe
the builders). The table checks each file itself with

    python3 tools/external_array.py submissions/bai-xundi-2026-11-deposit-t5t6 --threads 12 --budget-minutes 600

(dry run; add --apply to enter). The run is all or nothing. The budget is set above the default 60 minutes because the time model of check_submission.py runs about ten times high on these arrays and would otherwise send them to a screen (or, at k <= 30, fail them). Measured here: CA(786957; 4, 53, 20) in 733 s on 2 threads.
