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
  plots = unique(basis[, c("plot_id", "kavel_nummer")]),
  territoria = counts,
  bronnen = data.frame(id = 1:2, code = c("sovon_m", "meeuwen_literatuur")),
  sovon_bmp_plotjaar = data.frame(
    plot_id = c(4L, 5L), jaar = 2026L,
    beoordelingsstatus = c("formeel_afgekeurd", "te_beoordelen")
  )
)
group_totals <- trim_env$build_all_bmp_totals(tables, basis)
stopifnot(identical(group_totals$count_adjusted, c(16, 0, NA_real_, NA_real_, 9, NA_real_)))

windows <- data.frame(
  jaar = c(1958L, 1959L, 1981:1988, 2026L),
  periode = rep(c("1958-1983", "1984-2026"), c(5, 6)),
  index = c(100, NA, 115, 120, 125, 150, 100, 50, 80, 90, 200),
  status = "berekend"
)
bridged <- trim_env$bridge_all_bmp_indices(windows)
stopifnot(
  identical(bridged$jaar, windows$jaar),
  identical(bridged$brugmethode, rep("1981_1983_naar_1984_1986", nrow(windows))),
  isTRUE(all.equal(bridged$index, c(100, NA, 115, 120, 125, 180, 120, 60, 96, 108, 240)))
)

windows$index[windows$jaar == 1985L] <- NA_real_
missing_anchor <- trim_env$bridge_all_bmp_indices(windows)
stopifnot(
  all(missing_anchor$brugmethode == "onvolledige_brugjaren"),
  all(is.na(missing_anchor$index[missing_anchor$jaar >= 1984L])),
  missing_anchor$index[1L] == 100
)

gam_input <- data.frame(jaar = 1958:2026, index = 100 + (0:68) + 10 * sin(0:68))
gam_input$index[10L] <- NA_real_
smoothed <- trim_env$fit_all_bmp_gam(gam_input)
stopifnot(
  identical(smoothed$index, gam_input$index),
  is.na(smoothed$gam_fit[10L]),
  all(smoothed$gam_fit[-10L] > 0),
  all(smoothed$gam_lower[-10L] < smoothed$gam_fit[-10L]),
  all(smoothed$gam_upper[-10L] > smoothed$gam_fit[-10L]),
  !isTRUE(all.equal(smoothed$gam_fit, gam_input$index)),
  all(is.na(trim_env$fit_all_bmp_gam(gam_input[1:3, ])$gam_fit))
)

richness_tables <- list(
  plots = data.frame(plot_id = 1:4, kavel_nummer = c("M1a", "M17a", "M22", "M66")),
  plot_analyse_scope = data.frame(scope_code = "meijendel_natura2000",
    plot_id = 1:4, in_scope = c(1L, 1L, 1L, 0L), reden = "test"),
  bronnen = data.frame(id = 1L, code = "sovon_m"),
  sovon_bmp_plotjaar = tables$sovon_bmp_plotjaar[FALSE, ],
  territoria = data.frame(
    plot_id = c(1L, 2L, 1L, 2L, 3L, 3L, 4L, 2L),
    jaar = c(1958L, 1958L, rep(1973L, 5), 1974L),
    soort_id = c(1L, 2L, 1L, 1L, 1L, 2L, 3L, 1L),
    territoria = c(1, 0, 3, 5, 1, 2, 2, 1), bron_id = 1L
  )
)
richness <- trim_env$build_dashboard_bmp_richness(richness_tables, list(all = NULL))
stopifnot(
  identical(richness$jaar, 1958:1974),
  all(is.na(richness$totaal[richness$jaar < 1973L])),
  identical(tail(richness$totaal, 2L), c(2L, 1L)),
  identical(richness$historische_kavels[c(1L, 2L, 16L, 17L)], c(1L, NA_integer_, 1L, 1L))
)

subgroup <- trim_env$build_dashboard_bmp_richness(richness_tables, list(only_two = 2L))
stopifnot(
  identical(tail(subgroup$totaal, 2L), c(1L, 0L)),
  identical(subgroup$historische_kavels[c(1L, 16L, 17L)], rep(0L, 3L))
)

cat("OK: beide TRIM-scripts zijn sourcebaar zonder analyse of bestandswrites.\n")
