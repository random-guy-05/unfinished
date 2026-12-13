# Extract endothelial cells (raw counts + metadata) from the GSE209664 Seurat object
# (Xia, ..., Vila Ellis, ..., Sampath. AJP Lung 2023; P14 lungs, 3F + 3M per condition, room air vs hyperoxia)
suppressPackageStartupMessages({library(Seurat); library(Matrix)})
args <- commandArgs(TRUE); W <- args[1]
f <- file.path(W, "data/geo/GSE209664/obj.rds")
out <- file.path(W, "data/geo/GSE209664/ec"); dir.create(out, showWarnings = FALSE)
o <- readRDS(f)
cat("class:", class(o), " cells:", ncol(o), "\n")
md <- o@meta.data
cat("meta columns:", paste(colnames(md), collapse = ", "), "\n")
for (cn in colnames(md)) if (!is.numeric(md[[cn]]) && length(unique(md[[cn]])) < 60) { cat("\n==", cn, "\n"); print(table(md[[cn]])) }
assay <- DefaultAssay(o); cat("assays:", paste(Assays(o), collapse = ","), " default:", assay, "\n")
# raw counts (Seurat v3/v4 slot or v5 layer)
cnt <- tryCatch(GetAssayData(o, assay = "RNA", slot = "counts"), error = function(e) LayerData(o, assay = "RNA", layer = "counts"))
# endothelial cells: by marker expression (independent of authors' labels), keep authors' labels too
ecg <- intersect(c("Cdh5", "Pecam1", "Cldn5"), rownames(cnt))
nonec <- intersect(c("Ptprc", "Epcam", "Col1a1"), rownames(cnt))
ec_score <- Matrix::colSums(cnt[ecg, , drop = FALSE] > 0)
non_score <- Matrix::colSums(cnt[nonec, , drop = FALSE] > 0)
keep <- md$lineage == "endothelium"  # authors' lineage call (marker-only rule kept too few cells: ambient Col1a1/Ptprc)
cat("\nEC cells kept:", sum(keep), "of", ncol(cnt), "\n")
sub <- cnt[, keep]
sub <- sub[Matrix::rowSums(sub) > 0, ]
writeMM(sub, file.path(out, "matrix.mtx"))
write.table(rownames(sub), file.path(out, "genes.tsv"), quote = FALSE, row.names = FALSE, col.names = FALSE)
write.csv(md[keep, , drop = FALSE], file.path(out, "meta.csv"))
cat("written", dim(sub), "\n")
