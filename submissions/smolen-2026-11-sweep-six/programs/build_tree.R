suppressMessages(library(CAs))
a <- commandArgs(TRUE); R <- read.csv(a[1], stringsAsFactors=FALSE); out <- a[2]; tab <- a[3]
topca <- function(D) {
  set.seed(20261112)
  P <- tryCatch(CA_to_PCA(D, tryhard = nrow(D) <= 130 && ncol(D) <= 60), error=function(e) NULL)
  if (is.null(P)) D else P }
ing <- function(s, v) {
  p <- strsplit(s, ":")[[1]]
  if (p[1] == "SCA_Bose") { D <- SCA_Bose(v); return(D - min(D)) }
  if (p[1] == "hit") { D <- as.matrix(read.table(p[2])); return(topca(D - min(D))) }
  if (p[1] == "table") { D <- as.matrix(read.table(file.path(tab, p[2]))); return(topca(D - min(D))) }
  set.seed(20261112)
  D <- eval(parse(text = CAs:::labelToCode(p[2], 2, as.integer(p[3]), v)))
  topca(D - min(D)) }
built <- list()
for (i in seq_len(nrow(R))) {
  v <- R$v[i]
  D <- switch(R$op[i],
              base = ing(R$spec[i], v),
              PCA = productPCA(built[[R$A[i]]], built[[R$B[i]]]),
              DP = productCA(built[[R$A[i]]], built[[R$B[i]]]))
  if (nrow(D) != R$N[i] || ncol(D) < R$k[i])
    stop(sprintf("node %s (%s): got %d x %d, planned %d x %d", R$id[i], R$op[i], nrow(D), ncol(D), R$N[i], R$k[i]))
  cat(sprintf("node %s %s: %d x %d\n", R$id[i], R$op[i], nrow(D), ncol(D)))
  built[[R$id[i]]] <- D
}
D <- unclass(built[[R$id[nrow(R)]]]); D <- D - min(D); k <- R$k[nrow(R)]; D <- D[, 1:k, drop = FALSE]
attributes(D) <- list(dim = dim(D))
write.table(D, out, row.names=FALSE, col.names=FALSE)
