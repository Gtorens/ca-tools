# Rebuild every array of this submission and compare it with the file in the folder.
# Usage (from the submission folder): Rscript programs/build.R claims.csv OUTDIR
# Needs the R package CAs 0.25.2 (CRAN) and digest. Each array is bestCA(t, k, v, seed = 20260829),
# written with symbols 0 to v-1, one row per line, entries separated by a space.
suppressMessages({ library(CAs); library(digest) })
a <- commandArgs(TRUE); claims <- read.csv(a[1], stringsAsFactors = FALSE); out <- a[2]
dir.create(out, showWarnings = FALSE)
canon <- function(x) { if (min(x) == 1) x <- x - 1L
  do.call(paste, c(lapply(seq_len(ncol(x)), function(j) x[, j]), sep = " ")) }
same <- 0
for (i in seq_len(nrow(claims))) {
  r <- claims[i, ]
  A <- as.matrix(suppressWarnings(suppressMessages(bestCA(r$t, r$k, r$v, seed = 20260829, maxN = Inf))))
  storage.mode(A) <- "integer"
  writeLines(canon(A), file.path(out, r$file))
  if (digest(file = file.path(out, r$file), algo = "sha256") == digest(file = r$file, algo = "sha256")) same <- same + 1
}
cat("rebuilt", nrow(claims), "arrays,", same, "identical to the files in this folder\n")
