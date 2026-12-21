source("scripts/extract_gse209664.R")

counts <- Matrix::sparseMatrix(
  i = c(1, 2, 1), j = 1:3, x = c(4, 9, 3),
  dimnames = list(c("Cdh5", "Epcam"), c("c", "a", "b"))
)
metadata <- data.frame(
  lineage = c("other", NA, "endothelium", "endothelium"),
  row.names = c("a", "b", "c", "d")
)
selected <- endothelial_cells(counts, metadata)
stopifnot(
  identical(dim(selected$counts), c(1L, 1L)),
  identical(rownames(selected$metadata), "c"),
  identical(colnames(selected$counts), rownames(selected$metadata)),
  selected$counts["Cdh5", "c"] == 4
)

for (invalid in list(metadata[-3, ], metadata[, FALSE, drop = FALSE],
                     transform(metadata, lineage = "other"))) {
  result <- try(endothelial_cells(counts, invalid), silent = TRUE)
  stopifnot(inherits(result, "try-error"))
}
