# CA(67; 3, 1936, 2) by the Power CT construction of Colbourn and Torres-Jimenez (2010), as built by the R
# package CAs 0.25.2 (CRAN): powerCA(3, 1936, 2, type = "CT"), the catalogue row "Power CT11^4T7T7c"
# (a difference hash family from the Bush array over GF(11) with a Paley CA(12; 3, 11, 2) and a doubled
# CA(8; 3, 4, 2) as ingredients; no stored array of another author is used).
# Rscript programs/build_67.R CA_67_3_1936_2.txt
suppressMessages(library(CAs))
out <- commandArgs(TRUE)[1]
A <- as.matrix(eval(parse(text = CAs:::labelToCode("powerCT", 3, 1936, 2))))
A <- A[, 1:1936]; A <- A - min(A); attributes(A) <- list(dim = dim(A))
write.table(A, out, row.names = FALSE, col.names = FALSE, quote = FALSE)
