# Export the authors' endothelial lineage from the GSE209664 mouse lung study.
read_counts <- function(object) {
  if (utils::packageVersion("SeuratObject") < "5.0.0") {
    return(SeuratObject::GetAssayData(object, assay = "RNA", slot = "counts"))
  }
  SeuratObject::GetAssayData(object, assay = "RNA", layer = "counts")
}

endothelial_cells <- function(counts, metadata) {
  cells <- colnames(counts)
  if (is.null(cells) || anyNA(cells) || anyDuplicated(cells) ||
      !all(cells %in% rownames(metadata))) {
    stop("RNA columns must have unique cell IDs present in the metadata.")
  }
  if (!"lineage" %in% names(metadata)) {
    stop("Missing lineage labels in the Seurat metadata.")
  }

  # An RNA assay may have fewer cells or a different order than the full object.
  metadata <- metadata[cells, , drop = FALSE]
  keep <- which(metadata$lineage == "endothelium")
  if (!length(keep)) stop("No RNA cells have the endothelium label.")

  counts <- counts[, keep, drop = FALSE]
  expressed <- Matrix::rowSums(counts) > 0
  if (!any(expressed)) stop("Selected cells contain no expressed genes.")
  list(counts = counts[expressed, , drop = FALSE], metadata = metadata[keep, , drop = FALSE])
}

export_endothelium <- function(root) {
  study <- file.path(root, "data", "geo", "GSE209664")
  object <- readRDS(file.path(study, "obj.rds"))
  cells <- endothelial_cells(read_counts(object), object[[]])

  output <- file.path(study, "ec")
  dir.create(output, showWarnings = FALSE)
  Matrix::writeMM(cells$counts, file.path(output, "matrix.mtx"))
  writeLines(rownames(cells$counts), file.path(output, "genes.tsv"))
  write.csv(cells$metadata, file.path(output, "meta.csv"))
  message(nrow(cells$counts), " genes across ", ncol(cells$counts), " endothelial cells")
}

if (sys.nframe() == 0L) {
  args <- commandArgs(trailingOnly = TRUE)
  if (length(args) > 1L) stop("Usage: Rscript scripts/extract_gse209664.R [project_root]")
  export_endothelium(if (length(args)) args[[1L]] else ".")
}
