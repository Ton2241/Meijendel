#!/usr/bin/env Rscript

args <- commandArgs(trailingOnly = TRUE)
repo <- normalizePath(if (length(args)) args[[1L]] else ".", mustWork = TRUE)
root <- tempfile("trim-sourceable-")
dir.create(root)
on.exit(unlink(root, recursive = TRUE, force = TRUE), add = TRUE)

source_without_execution <- function(path, main_name) {
  env <- new.env(parent = globalenv())
  env$commandArgs <- function(trailingOnly = FALSE) {
    if (trailingOnly) {
      return(c(
        file.path(root, "missing.sql"),
        file.path(root, paste0(main_name, "-species")),
        file.path(root, paste0(main_name, "-groups"))
      ))
    }
    paste0("--file=", path)
  }
  before <- list.files(root, all.files = TRUE, recursive = TRUE)
  sys.source(path, envir = env)
  after <- list.files(root, all.files = TRUE, recursive = TRUE)
  stopifnot(exists(main_name, envir = env, mode = "function", inherits = FALSE))
  stopifnot(exists("apply_meijendel_plot_scope", envir = env, mode = "function", inherits = FALSE))
  stopifnot(identical(before, after))
  invisible(TRUE)
}

source_without_execution(file.path(repo, "R", "trim_soorten_en_msi_evg.R"), "trim_main")
source_without_execution(file.path(repo, "R", "trim_sandra_soorten_en_msi_evg.R"), "trim_sandra_main")

trim_env <- new.env()
trim_env$commandArgs <- function(...) paste0("--file=", file.path(repo, "R", "trim_soorten_en_msi_evg.R"))
sys.source(file.path(repo, "R", "trim_soorten_en_msi_evg.R"), envir = trim_env)
basis <- data.frame(
  plot_id = 1:6, jaar = 2026L, kavel_nummer = c("1", "2", "3", "4", "4-5", "6"),
  oppervlakte_factor = c(2, 1, 1, 1, 1, 1)
)
counts <- data.frame(
  plot_id = c(1L, 1L, 2L, 4L, 5L, 6L), jaar = 2026L,
  soort_id = c(1L, 2L, 1L, 1L, 2L, 1L),
  territoria = c(3, 5, 0, 4, 9, 8), bron_id = c(1L, 1L, 1L, 1L, 1L, 2L)
)
tables <- list(
  territoria = counts,
  bronnen = data.frame(id = 1:2, code = c("sovon_m", "meeuwen_literatuur")),
  sovon_bmp_plotjaar = data.frame(
    plot_id = c(4L, 5L), jaar = 2026L,
    beoordelingsstatus = c("formeel_afgekeurd", "te_beoordelen")
  )
)
group_totals <- trim_env$build_all_bmp_totals(tables, basis)
stopifnot(identical(group_totals$count_adjusted, c(16, 0, NA_real_, NA_real_, 9, NA_real_)))

cat("OK: beide TRIM-scripts zijn sourcebaar zonder analyse of bestandswrites.\n")
