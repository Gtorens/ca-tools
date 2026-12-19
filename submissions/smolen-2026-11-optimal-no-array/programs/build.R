## Rebuilds every array file of this submission from published data in R packages.
## Rscript programs/build.R OUTDIR   (CAs 0.25.2)
suppressMessages({library(CAs)})
out <- commandArgs(TRUE)[1]; dir.create(out, showWarnings = FALSE)
put <- function(A, t) {
  A <- as.matrix(A); storage.mode(A) <- "integer"; v <- max(A) + 1
  stopifnot(min(A) == 0)
  f <- file.path(out, sprintf("CA_%d_%d_%d_%d.txt", nrow(A), t, ncol(A), v))
  write.table(A, f, row.names = FALSE, col.names = FALSE, quote = FALSE)
  cat(f, "\n")
}
put(CohenSA$ca37.6.4, 2)
put(CohenSA$ca39.6.5, 2)
put(ca41.6.6, 2)
put(oa1728.12.6, 3)
put(oa3375.15.6, 3)
put(oa9261.21.6, 3)
