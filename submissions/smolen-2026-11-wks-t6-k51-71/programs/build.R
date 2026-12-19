# Rebuild every array of this submission: Rscript programs/build.R OUTDIR   (CAs 0.25.2, CRAN)
# The arrays are Wagner, Kampel and Simos's published data in CAs (WKS_CAs); open entries are filled
# with set.seed(20261128), columns 1 to k.
suppressMessages(library(CAs))
out <- commandArgs(TRUE)[1]; dir.create(out, showWarnings = FALSE)
for (k in 51:71) {
  set.seed(20261128)
  A <- as.matrix(eval(parse(text = CAs:::labelToCode("WKS", 6, k, 2))))
  if (any(is.na(A))) A[is.na(A)] <- sample(0:1, sum(is.na(A)), replace = TRUE)
  A <- A[, seq_len(k), drop = FALSE]
  write.table(A, file.path(out, sprintf("CA_%d_6_%d_2.txt", nrow(A), k)), row.names = FALSE, col.names = FALSE, quote = FALSE)
}
