user_lib <- file.path(Sys.getenv("HOME"), "Library/R/arm64/4.5/library")
if (dir.exists(user_lib)) {
  .libPaths(c(user_lib, .libPaths()))
}

suppressPackageStartupMessages(library(rtrim))
suppressPackageStartupMessages(library(mgcv))

script_file <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE)[1])
script_dir <- dirname(normalizePath(script_file, mustWork = TRUE))
source(file.path(script_dir, "trim_trend_contract.R"), local = TRUE)
source(file.path(script_dir, "meijendel_cache_contract.R"), local = TRUE)
source(file.path(script_dir, "trim_analysis_config.R"), local = TRUE)
source(file.path(script_dir, "write_trim_uncertainty_outputs.R"), local = TRUE)
source(file.path(script_dir, "functionele_vogelgroepen.R"))
functional_config <- functional_group_config(file.path(script_dir, "functionele_vogelgroepen.json"))

historische_kavels <- c(
  "1", "1a", "1b", "2", "3", "4", "4-5", "5", "6", "7", "8", "8/9", "8/11",
  "9", "10", "10-12-76", "11", "12", "12a", "13", "13s", "14", "15", "16",
  "16s", "17", "17a"
)

extract_columns <- function(header) {
  if (!grepl("\\) VALUES", header)) return(character())
  start <- regexpr("\\(", header)[1]
  end <- regexpr("\\) VALUES", header)[1]
  cols <- substring(header, start + 1L, end - 1L)
  cols <- gsub("`", "", cols, fixed = TRUE)
  trimws(strsplit(cols, ",", fixed = TRUE)[[1]])
}

extract_create_table_columns <- function(lines, table) {
  start <- which(grepl(paste0("^CREATE TABLE `", table, "` \\("), lines, useBytes = TRUE))
  if (!length(start)) return(character())
  out <- character()
  pos <- start[[1]] + 1L
  while (pos <= length(lines) && !grepl("^\\) ENGINE=", lines[[pos]], useBytes = TRUE)) {
    match <- regexec("^\\s*`([^`]+)`", lines[[pos]])
    hit <- regmatches(lines[[pos]], match)[[1]]
    if (length(hit) >= 2L) out <- c(out, hit[[2]])
    pos <- pos + 1L
  }
  out
}

split_tuples <- function(values_text) {
  tuples <- character()
  n <- nchar(values_text, type = "bytes")
  in_quote <- FALSE
  escape_next <- FALSE
  depth <- 0L
  start <- NA_integer_

  for (i in seq_len(n)) {
    ch <- substr(values_text, i, i)

    if (escape_next) {
      escape_next <- FALSE
      next
    }

    if (ch == "\\") {
      escape_next <- TRUE
      next
    }

    if (ch == "'") {
      in_quote <- !in_quote
      next
    }

    if (!in_quote) {
      if (ch == "(") {
        if (depth == 0L) start <- i + 1L
        depth <- depth + 1L
      } else if (ch == ")") {
        depth <- depth - 1L
        if (depth == 0L && !is.na(start)) {
          tuples <- c(tuples, substring(values_text, start, i - 1L))
          start <- NA_integer_
        }
      }
    }
  }

  tuples
}

split_fields <- function(tuple_text) {
  fields <- character()
  n <- nchar(tuple_text, type = "bytes")
  in_quote <- FALSE
  escape_next <- FALSE
  start <- 1L

  for (i in seq_len(n)) {
    ch <- substr(tuple_text, i, i)

    if (escape_next) {
      escape_next <- FALSE
      next
    }

    if (ch == "\\") {
      escape_next <- TRUE
      next
    }

    if (ch == "'") {
      in_quote <- !in_quote
      next
    }

    if (!in_quote && ch == ",") {
      fields <- c(fields, substring(tuple_text, start, i - 1L))
      start <- i + 1L
    }
  }

  fields <- c(fields, substring(tuple_text, start, n))
  trimws(fields)
}

decode_sql_value <- function(x) {
  if (identical(x, "NULL")) {
    return(NA_character_)
  }

  if (nchar(x) >= 2L && substr(x, 1L, 1L) == "'" && substr(x, nchar(x), nchar(x)) == "'") {
    x <- substring(x, 2L, nchar(x) - 1L)
    x <- gsub("\\\\'", "'", x)
    x <- gsub("\\\\\\\\", "\\\\", x)
    return(x)
  }

  x
}

read_insert_table <- function(path, table, keep_columns = NULL) {
  lines <- readLines(path, warn = FALSE, encoding = "UTF-8")
  prefix <- paste0("INSERT INTO `", table, "` ")
  starts <- which(startsWith(lines, prefix))
  create_columns <- extract_create_table_columns(lines, table)

  if (!length(starts)) {
    stop(sprintf("Geen INSERT-blokken gevonden voor tabel '%s'.", table))
  }

  out <- list()
  row_counter <- 0L

  for (idx in starts) {
    block_lines <- lines[idx]
    pos <- idx
    while (!grepl(";$", block_lines[length(block_lines)])) {
      pos <- pos + 1L
      block_lines <- c(block_lines, lines[pos])
    }

    block <- paste(block_lines, collapse = "\n")
    header <- sub("\n.*$", "", block)
    columns <- extract_columns(header)
    if (!length(columns)) columns <- create_columns
    values_text <- sub("^.*?VALUES\\s*", "", block)
    values_text <- sub(";\\s*$", "", values_text)
    tuples <- split_tuples(values_text)

    parsed_rows <- vector("list", length(tuples))
    for (i in seq_along(tuples)) {
      fields <- split_fields(tuples[[i]])
      parsed_rows[[i]] <- vapply(fields, decode_sql_value, character(1))
    }

    mat <- do.call(rbind, parsed_rows)
    df <- as.data.frame(mat, stringsAsFactors = FALSE)
    names(df) <- columns

    if (!is.null(keep_columns)) {
      df <- df[keep_columns]
    }

    row_counter <- row_counter + 1L
    out[[row_counter]] <- df
  }

  out <- do.call(rbind, out)
  rownames(out) <- NULL
  out
}

to_integer <- function(x) as.integer(x)
to_numeric <- function(x) as.numeric(x)
normalize_kavel_nummer <- function(x) sub("^M", "", x)

parse_tables <- function(path) {
  plots <- read_insert_table(path, "plots", c("plot_id", "plot_naam", "kavel_nummer"))
  plot_analyse_scope <- read_insert_table(path, "plot_analyse_scope", c("scope_code", "plot_id", "in_scope", "reden", "besluitdatum"))
  soorten <- read_insert_table(path, "soorten", c("id", "euring_code", "soort_naam"))
  pjo <- read_insert_table(path, "plot_jaar_oppervlak", c("plot_id", "jaar", "oppervlakte_km2"))
  pjt <- read_insert_table(path, "plot_jaar_teller", c("plot_id", "jaar"))
  territoria <- read_insert_table(path, "territoria", c("plot_id", "soort_id", "jaar", "territoria", "bron_id"))
  bronnen <- read_insert_table(path, "bronnen", c("id", "code"))
  sovon_plotjaar <- read_insert_table(path, "sovon_bmp_plotjaar", c("plot_id", "jaar", "beoordelingsstatus"))
  evg_groepen <- read_insert_table(path, "evg_vogelgroepen", c("groepsnummer", "landschap_groep"))
  evg_koppeling <- read_insert_table(path, "evg_vogel_landschapgroep", c("groepsnummer", "vogel_id"))
  functionele_groepen <- read_insert_table(
    path,
    "functional_group_definition",
    c("id", "group_code", "group_version", "naam_nl", "minimum_exploratief", "minimum_hoofdindicator", "minimum_robuust", "status")
  )
  functionele_koppeling <- read_insert_table(
    path,
    "functional_group_membership",
    c("functional_group_definition_id", "soort_id", "binary_membership", "membership_weight", "classification")
  )

  plots$plot_id <- to_integer(plots$plot_id)
  plot_analyse_scope$plot_id <- to_integer(plot_analyse_scope$plot_id)
  plot_analyse_scope$in_scope <- to_integer(plot_analyse_scope$in_scope)
  soorten$id <- to_integer(soorten$id)
  soorten$euring_code <- to_integer(soorten$euring_code)
  pjo$plot_id <- to_integer(pjo$plot_id)
  pjo$jaar <- to_integer(pjo$jaar)
  pjo$oppervlakte_km2 <- to_numeric(pjo$oppervlakte_km2)
  pjt$plot_id <- to_integer(pjt$plot_id)
  pjt$jaar <- to_integer(pjt$jaar)
  territoria$plot_id <- to_integer(territoria$plot_id)
  territoria$soort_id <- to_integer(territoria$soort_id)
  territoria$jaar <- to_integer(territoria$jaar)
  territoria$territoria <- to_numeric(territoria$territoria)
  territoria$bron_id <- to_integer(territoria$bron_id)
  bronnen$id <- to_integer(bronnen$id)
  sovon_plotjaar$plot_id <- to_integer(sovon_plotjaar$plot_id)
  sovon_plotjaar$jaar <- to_integer(sovon_plotjaar$jaar)
  evg_groepen$groepsnummer <- to_integer(evg_groepen$groepsnummer)
  evg_koppeling$groepsnummer <- to_integer(evg_koppeling$groepsnummer)
  evg_koppeling$vogel_id <- to_integer(evg_koppeling$vogel_id)
  functionele_groepen$id <- to_integer(functionele_groepen$id)
  functionele_groepen$minimum_exploratief <- to_integer(functionele_groepen$minimum_exploratief)
  functionele_groepen$minimum_hoofdindicator <- to_integer(functionele_groepen$minimum_hoofdindicator)
  functionele_groepen$minimum_robuust <- to_integer(functionele_groepen$minimum_robuust)
  functionele_koppeling$functional_group_definition_id <- to_integer(functionele_koppeling$functional_group_definition_id)
  functionele_koppeling$soort_id <- to_integer(functionele_koppeling$soort_id)
  functionele_koppeling$binary_membership <- to_integer(functionele_koppeling$binary_membership)
  functionele_koppeling$membership_weight <- to_numeric(functionele_koppeling$membership_weight)

  tbls <- list(
    plots = plots,
    plot_analyse_scope = plot_analyse_scope,
    soorten = soorten,
    plot_jaar_oppervlak = pjo,
    plot_jaar_teller = pjt,
    territoria = territoria,
    bronnen = bronnen,
    sovon_bmp_plotjaar = sovon_plotjaar,
    evg_vogelgroepen = evg_groepen,
    evg_vogel_landschapgroep = evg_koppeling,
    functional_group_definition = functionele_groepen,
    functional_group_membership = functionele_koppeling
  )
  tbls <- apply_meijendel_plot_scope(tbls, meijendel_out_of_scope_from_env())
  tbls$plots$kavel_nummer <- normalize_kavel_nummer(tbls$plots$kavel_nummer)
  tbls
}

safe_mean <- function(x) {
  x <- x[is.finite(x)]
  if (!length(x)) return(NA_real_)
  mean(x)
}

calc_pct_trend <- function(slope) {
  if (!is.finite(slope)) return(NA_real_)
  (exp(slope) - 1) * 100
}

duid_trend <- function(pct_per_year, p_value = NA_real_) {
  if (!is.finite(pct_per_year)) {
    return("onvoldoende_data")
  }
  if (is.finite(p_value) && p_value >= 0.05) {
    if (abs(pct_per_year) < 1) {
      return("stabiel")
    }
    return("onzeker")
  }
  abs_pct <- abs(pct_per_year)
  richting <- if (pct_per_year > 0) "toename" else if (pct_per_year < 0) "afname" else "stabiel"
  if (richting == "stabiel") {
    return("stabiel")
  }
  sterkte <- if (abs_pct >= 5) {
    "sterke"
  } else if (abs_pct >= 2) {
    "matige"
  } else {
    "lichte"
  }
  paste(sterkte, richting)
}

run_lm_trend <- function(df, value_col, year_min = NULL, year_max = NULL) {
  if (!is.null(year_min)) df <- df[df$jaar >= year_min, , drop = FALSE]
  if (!is.null(year_max)) df <- df[df$jaar <= year_max, , drop = FALSE]
  df <- df[is.finite(df[[value_col]]) & df[[value_col]] > 0, , drop = FALSE]
  if (nrow(df) < 3L || length(unique(df$jaar)) < 3L) {
    return(list(slope = NA_real_, p = NA_real_, r2 = NA_real_, n = nrow(df)))
  }
  fit <- lm(log(df[[value_col]]) ~ jaar, data = df)
  sm <- summary(fit)
  list(
    slope = unname(coef(fit)[["jaar"]]),
    p = sm$coefficients["jaar", "Pr(>|t|)"],
    r2 = sm$r.squared,
    n = nrow(df)
  )
}

make_group_descriptions <- function(evg_vogelgroepen) {
  groep_100 <- unique((evg_vogelgroepen$groepsnummer %/% 100L) * 100L)
  groep_100 <- groep_100[order(groep_100)]
  label <- character(length(groep_100))

  for (i in seq_along(groep_100)) {
    g <- groep_100[[i]]
    rows <- evg_vogelgroepen[(evg_vogelgroepen$groepsnummer %/% 100L) * 100L == g, , drop = FALSE]
    exact <- rows$landschap_groep[rows$groepsnummer == g]
    if (length(exact) && !is.na(exact[[1]]) && nzchar(exact[[1]])) {
      label[[i]] <- exact[[1]]
    } else {
      label[[i]] <- rows$landschap_groep[[1]]
    }
  }

  data.frame(groep_100 = groep_100, groep_titel = label, stringsAsFactors = FALSE)
}

prepare_analysis_basis <- function(tbls, end_year = 2025L) {
  pjo <- tbls$plot_jaar_oppervlak
  pjo <- merge(pjo, tbls$plots, by = "plot_id", all.x = TRUE)
  pjo <- pjo[pjo$jaar >= 1958 & pjo$jaar <= end_year, ]
  pjo$in_hist_kern <- pjo$kavel_nummer %in% historische_kavels
  pjo$in_analyse <- ifelse(pjo$jaar <= 1972, pjo$in_hist_kern, !is.na(pjo$kavel_nummer))

  surveyed <- unique(rbind(
    tbls$plot_jaar_teller[c("plot_id", "jaar")],
    tbls$territoria[c("plot_id", "jaar")]
  ))
  surveyed$geteld <- TRUE

  basis <- merge(pjo, surveyed, by = c("plot_id", "jaar"), all.x = TRUE)
  basis$geteld[is.na(basis$geteld)] <- FALSE
  basis <- basis[basis$in_analyse, ]

  ref_area <- aggregate(oppervlakte_km2 ~ plot_id, data = basis, FUN = median, na.rm = TRUE)
  names(ref_area)[2] <- "referentie_oppervlakte_km2"
  basis <- merge(basis, ref_area, by = "plot_id", all.x = TRUE)
  basis$oppervlakte_factor <- ifelse(
    is.finite(basis$oppervlakte_km2) &
      basis$oppervlakte_km2 > 0 &
      is.finite(basis$referentie_oppervlakte_km2) &
      basis$referentie_oppervlakte_km2 > 0,
    basis$referentie_oppervlakte_km2 / basis$oppervlakte_km2,
    NA_real_
  )
  basis$analyse_reeks <- ifelse(basis$jaar <= 1972, "historische_kern_1958_1972", paste0("volledig_netwerk_1973_", end_year))
  basis[order(basis$jaar, basis$kavel_nummer, basis$plot_id), ]
}

build_species_matrix <- function(tbls, basis, end_year = 2025L) {
  species <- accepted_positive_species_ids(
    tbls$territoria,
    tbls$bronnen,
    tbls$sovon_bmp_plotjaar,
    plot_year_scope = basis[, c("plot_id", "jaar"), drop = FALSE]
  )
  grid <- expand.grid(
    soort_id = species,
    row_id = seq_len(nrow(basis)),
    KEEP.OUT.ATTRS = FALSE,
    stringsAsFactors = FALSE
  )
  grid <- merge(grid, data.frame(row_id = seq_len(nrow(basis)), basis, stringsAsFactors = FALSE), by = "row_id", all.x = TRUE)
  grid$row_id <- NULL

  counts <- tbls$territoria[tbls$territoria$jaar >= 1958 & tbls$territoria$jaar <= end_year, c("plot_id", "soort_id", "jaar", "territoria", "bron_id")]
  grid <- merge(grid, counts, by = c("plot_id", "soort_id", "jaar"), all.x = TRUE)
  grid <- merge(grid, tbls$soorten[, c("id", "euring_code", "soort_naam")], by.x = "soort_id", by.y = "id", all.x = TRUE)

  grid <- apply_territory_observation_gate(
    grid,
    tbls$bronnen,
    tbls$sovon_bmp_plotjaar,
    territoria_reference = tbls$territoria
  )
  grid$count_adjusted <- ifelse(grid$geteld, grid$count_raw * grid$oppervlakte_factor, NA_real_)
  grid$post84 <- ifelse(grid$jaar >= 1984, "post1984", "pre1984")
  grid[order(grid$soort_id, grid$plot_id, grid$jaar), ]
}


count_derived_year_report_zeros <- function(df, trim_period_only = FALSE) {
  if (trim_period_only) {
    prepared <- prepare_trim_period(df)
    if (!prepared$ok) return(0L)
    df <- prepared$data
  }
  as.integer(sum(df$observatie_status == "afgeleide_jaarverslagnul", na.rm = TRUE))
}

fit_trim_model <- function(df, collect_all_attempts = TRUE) {
  prepared <- prepare_trim_period(df)
  if (!prepared$ok) {
    return(list(model = NULL, config = NA_character_, aic = NA_real_, error = prepared$reason, warnings = NA_character_, attempts = NA_character_, year_map = NULL))
  }

  df_fit <- prepared$data[, c("plot_id", "trim_year", "count_adjusted")]
  names(df_fit) <- c("site", "year", "count")

  configs <- trim_model_configs()

  last_error <- NULL
  last_warnings <- character()
  selected <- NULL
  attempts <- character()

  for (cfg in configs) {
    warning_messages <- character()
    fit <- tryCatch(
      withCallingHandlers(
        trim(
          df_fit,
          model = cfg$model,
          overdisp = cfg$overdisp,
          serialcor = cfg$serialcor,
          autodelete = TRUE,
          conv_crit = 1e-5,
          max_iter = 400
        ),
        warning = function(w) {
          warning_messages <<- c(warning_messages, conditionMessage(w))
          invokeRestart("muffleWarning")
        }
      ),
      error = function(e) e
    )
    if (!inherits(fit, "error")) {
      fit_aic <- tryCatch(AIC(fit), error = function(e) NA_real_)
      attempts <- c(attempts, sprintf("%s:ok:aic=%s", cfg$label, ifelse(is.finite(fit_aic), round(fit_aic, 3), "NA")))
      if (is.null(selected)) {
        selected <- list(
          model = fit,
          config = cfg$label,
          aic = fit_aic,
          error = NA_character_,
          warnings = if (length(warning_messages)) paste(unique(warning_messages), collapse = " | ") else NA_character_,
          year_map = prepared$year_map
        )
      }
      if (!collect_all_attempts) break
      next
    }
    last_error <- conditionMessage(fit)
    last_warnings <- warning_messages
    attempts <- c(attempts, sprintf("%s:fout:%s", cfg$label, last_error))
  }

  if (!is.null(selected)) {
    selected$attempts <- paste(attempts, collapse = " || ")
    return(selected)
  }

  list(
    model = NULL,
    config = NA_character_,
    aic = NA_real_,
    error = last_error,
    warnings = if (length(last_warnings)) paste(unique(last_warnings), collapse = " | ") else NA_character_,
    attempts = paste(attempts, collapse = " || "),
    year_map = prepared$year_map
  )
}

select_all_bmp_counts <- function(tbls, counts) {
  source <- tbls$bronnen$code[match(counts$bron_id, tbls$bronnen$id)]
  counts <- counts[source %in% c("sovon_m", "jrvslg_m"), , drop = FALSE]
  if (!nrow(counts)) return(transform(counts, count_raw = numeric()))
  counts$plotjaar_geteld <- rep(TRUE, nrow(counts))
  counts <- apply_territory_observation_gate(counts, tbls$bronnen, tbls$sovon_bmp_plotjaar)
  pending <- counts$beoordelingsstatus %in% "te_beoordelen"
  kavel <- normalize_meijendel_kavel(tbls$plots$kavel_nummer[match(counts$plot_id, tbls$plots$plot_id)])
  owner_approved <- counts$jaar == 2026L & kavel %in% c("M4-5", "M105")
  counts[counts$geteld & (!pending | owner_approved), , drop = FALSE]
}

build_dashboard_bmp_richness <- function(tbls, groups) {
  tbls <- apply_meijendel_plot_scope(tbls)
  counts <- tbls$territoria
  years <- seq.int(1958L, max(c(1958L, counts$jaar), na.rm = TRUE))
  counts <- select_all_bmp_counts(tbls, counts[counts$jaar %in% years, , drop = FALSE])
  kavel <- normalize_meijendel_kavel(tbls$plots$kavel_nummer)
  core_plots <- tbls$plots$plot_id[kavel %in% normalize_meijendel_kavel(historische_kavels)]
  richness <- lapply(names(groups), function(code) {
    rows <- summarize_bmp_species_counts(counts, years, core_plots, groups[[code]])
    rows$groep_code <- code
    rows
  })
  do.call(rbind, richness)
}

summarize_bmp_species_counts <- function(counts, years, core_plots, species_ids = NULL) {
  species_by_year <- function(selected) {
    by_year <- split(counts[selected, , drop = FALSE], counts$jaar[selected])
    species <- lapply(by_year, function(year) {
      positive <- year$count_raw > 0
      if (!is.null(species_ids)) positive <- positive & year$soort_id %in% species_ids
      as.list(sort(unique(year$soort_id[positive])))
    })
    unname(species[match(as.character(years), names(species))])
  }
  total_species <- species_by_year(counts$jaar >= 1973L)
  historical_species <- species_by_year(counts$plot_id %in% core_plots)
  species_count <- function(species) {
    ifelse(vapply(species, is.null, logical(1)), NA_integer_, lengths(species))
  }
  data.frame(
    jaar = years,
    totaal = species_count(total_species),
    historische_kavels = species_count(historical_species),
    soort_ids_totaal = I(total_species),
    soort_ids_historisch = I(historical_species)
  )
}

dashboard_bmp_group_members <- function(tbls) {
  richtlijnen <- tbls$richtlijnen
  soorten <- tbls$soort_richtlijn
  list_species <- function(ids) unique(soorten$soort_id[soorten$richtlijn_id %in% ids])
  red <- list_species(richtlijnen$id[startsWith(trimws(richtlijnen$naam), "RL:") %in% TRUE])
  orange <- list_species(6L)
  lists <- list(rl = red, ol = orange, rol = union(red, orange), vr = list_species(7L))
  lists <- lists[lengths(lists) > 0L]

  habitats <- tbls$habitattypen
  links <- tbls$soorten_habitattypen
  links <- links[tolower(trimws(links$koppelingsterkte)) %in% c("sterk", "matig", "zwak"), , drop = FALSE]
  habitat_codes <- c("2110", "2120", "2130", "2160", "2180", "2190", "3140", "6430")
  habitat_members <- lapply(habitat_codes, function(code) {
    matched <- startsWith(toupper(habitats$habitat_code), paste0("H", code)) %in% TRUE
    unique(links$soort_id[links$habitattype_id %in% habitats$id[matched]])
  })
  names(habitat_members) <- paste0("hab:", habitat_codes)
  habitat_members <- habitat_members[lengths(habitat_members) > 0L]

  ecology <- tbls$evg_vogelgroepen$groepsnummer
  ecology <- unique(ecology[!is.na(ecology) & ecology %% 100L == 0L])
  ecology_links <- tbls$evg_vogel_landschapgroep
  ecology_members <- lapply(ecology, function(code) {
    unique(ecology_links$vogel_id[which(ecology_links$groepsnummer %/% 100L * 100L == code)])
  })
  names(ecology_members) <- as.character(ecology)

  definitions <- tbls$functional_group_definition
  definitions <- definitions[which(definitions$status == "approved" & definitions$group_version == "v1"), ]
  function_links <- tbls$functional_group_membership
  function_links <- function_links[which(function_links$binary_membership == 1L), ]
  functional <- lapply(unique(definitions$group_code), function(code) {
    ids <- definitions$id[definitions$group_code == code]
    unique(function_links$soort_id[function_links$functional_group_definition_id %in% ids])
  })
  names(functional) <- unique(definitions$group_code)
  c(list(all = NULL), lists, habitat_members, ecology_members, functional)
}

build_dashboard_bmp_group_series <- function(tbls) {
  groups <- dashboard_bmp_group_members(tbls)
  trim_tables <- apply_meijendel_plot_scope(tbls, meijendel_out_of_scope_from_env())
  trim_tables$plots$kavel_nummer <- normalize_kavel_nummer(trim_tables$plots$kavel_nummer)
  end_year <- max(c(1984L, as.integer(trim_tables$territoria$jaar)), na.rm = TRUE)
  periods <- resolve_trim_periods(end_year)
  area <- trim_tables$plot_jaar_oppervlak
  has_area <- any(area$jaar >= 1958L & area$jaar <= end_year &
    is.finite(area$oppervlakte_km2) & area$oppervlakte_km2 > 0, na.rm = TRUE)
  basis <- if (has_area) prepare_analysis_basis(trim_tables, end_year)

  trim <- lapply(names(groups), function(code) {
    totals <- if (!is.null(basis)) build_all_bmp_totals(trim_tables, basis, groups[[code]])
    rows <- fit_dashboard_bmp_trim(totals, periods)
    rows$groep_code <- code
    rows
  })
  list(soorten_groepen = build_dashboard_bmp_richness(tbls, groups),
    trim_groepen = do.call(rbind, trim))
}

build_all_bmp_totals <- function(tbls, basis, species_ids = NULL) {
  key <- function(plot, year) paste(plot, year, sep = ":")
  basis_key <- key(basis$plot_id, basis$jaar)
  counts <- tbls$territoria
  in_basis <- key(counts$plot_id, counts$jaar) %in% basis_key
  if (!is.null(species_ids)) in_basis <- in_basis & counts$soort_id %in% species_ids
  accepted <- select_all_bmp_counts(tbls, counts[in_basis, , drop = FALSE])
  if (anyDuplicated(accepted[, c("plot_id", "jaar", "soort_id")])) {
    stop("BMP-totaal bevat dubbele kavel-jaar-soortregels.", call. = FALSE)
  }
  totals <- tapply(accepted$count_raw, key(accepted$plot_id, accepted$jaar), sum)
  basis$count_adjusted <- rep(NA_real_, nrow(basis))
  if (length(totals)) basis$count_adjusted <- as.numeric(totals[basis_key])
  basis$count_adjusted <- basis$count_adjusted * basis$oppervlakte_factor
  basis$geteld <- is.finite(basis$count_adjusted)
  basis
}

fit_dashboard_bmp_trim <- function(basis, periods) {
  rows <- lapply(periods[c("pre", "post")], function(period) {
    part <- basis[basis$jaar %in% period$years, , drop = FALSE]
    fit <- if (is.null(part)) {
      list(model = NULL, config = NA_character_, error = "geen geldige kaveloppervlakte")
    } else {
      fit_trim_model(part, collect_all_attempts = FALSE)
    }
    out <- data.frame(
      jaar = period$years, periode = period$label, index = NA_real_,
      model = fit$config, status = "Geen schatting voor dit jaar",
      stringsAsFactors = FALSE
    )
    if (is.null(fit$model)) {
      out$status <- paste("Geen TRIM-model:", fit$error)
      return(out)
    }
    estimates <- index(fit$model)
    years <- fit$year_map$jaar[match(estimates$time, fit$year_map$trim_year)]
    values <- estimates$imputed[match(out$jaar, years)]
    out$index <- values
    out$status[is.finite(out$index)] <- "berekend"
    out
  })
  result <- do.call(rbind, rows)
  rownames(result) <- NULL
  fit_all_bmp_gam(bridge_all_bmp_indices(result))
}

fit_all_bmp_gam <- function(rows) {
  rows$gam_fit <- rows$gam_lower <- rows$gam_upper <- rep(NA_real_, nrow(rows))
  valid <- is.finite(rows$index) & rows$index > 0
  if (sum(valid) < 4L) return(rows)

  data <- rows[valid, c("jaar", "index"), drop = FALSE]
  k <- min(8L, nrow(data))
  fit <- mgcv::gam(log(index) ~ s(jaar, k = k), data = data, method = "REML")
  predicted <- stats::predict(fit, newdata = data, se.fit = TRUE, type = "link")
  rows$gam_fit[valid] <- exp(predicted$fit)
  rows$gam_lower[valid] <- exp(predicted$fit - 1.96 * predicted$se.fit)
  rows$gam_upper[valid] <- exp(predicted$fit + 1.96 * predicted$se.fit)
  rows
}

bridge_all_bmp_indices <- function(rows) {
  period_input <- function(selected) {
    part <- rows[selected & is.finite(rows$index), c("jaar", "periode", "index"), drop = FALSE]
    if (!nrow(part) || part$index[1L] <= 0) return(NULL)
    part$index_100 <- 100 * part$index / part$index[1L]
    part
  }
  historical <- rows$jaar < 1984L
  pre <- period_input(historical)
  post <- period_input(!historical)
  incomplete_bridge <- !is.null(pre) && !is.null(post) &&
    (!all(1981:1983 %in% pre$jaar) || !all(1984:1986 %in% post$jaar))
  bridged <- if (incomplete_bridge) {
    result <- bridge_species_indices(pre, NULL)
    result$bridge_method <- "onvolledige_brugjaren"
    result$bridge_factor <- NA_real_
    result
  } else {
    bridge_species_indices(pre, post)
  }
  rows$brugmethode <- bridged$bridge_method
  rows$brugfactor <- bridged$bridge_factor
  rows$index <- rep(NA_real_, nrow(rows))
  if (!is.null(bridged$series)) {
    at_year <- match(rows$jaar, bridged$series$jaar)
    rows$index <- bridged$series$index_gebrugged[at_year]
  }
  if (identical(bridged$bridge_method, "fallback_1")) rows$index[!historical] <- NA_real_
  rows$status[!is.finite(rows$index) & rows$status == "berekend"] <-
    "Geen bruikbare brug naar de gezamenlijke indexschaal"
  rows
}

trim_model_overdisp <- function(model_label) {
  model_label %in% c("model3_overdisp", "model3_overdisp_serialcor")
}

trim_model_serialcor <- function(model_label) {
  identical(model_label, "model3_overdisp_serialcor")
}

trim_model_fallback_reason <- function(model_label) {
  trim_fallback_reason(model_label)
}

collect_period_index <- function(fit_obj, soort_id, soort_naam, euring_code, periode_label) {
  idx <- index(fit_obj$model)
  jaar_lookup <- fit_obj$year_map
  out <- merge(
    data.frame(trim_year = idx$time, trim_index = idx$imputed, trim_se = idx$se_imp, stringsAsFactors = FALSE),
    jaar_lookup,
    by = "trim_year",
    all.x = TRUE
  )
  out <- out[order(out$jaar), ]
  out$soort_id <- soort_id
  out$euring_code <- euring_code
  out$soort_naam <- soort_naam
  out$periode <- periode_label
  out$model_config <- fit_obj$config
  out$model_overdispersion <- trim_model_overdisp(fit_obj$config)
  out$model_serial_correlation <- trim_model_serialcor(fit_obj$config)
  out$model_warnings <- fit_obj$warnings
  out$basisjaar_index_100 <- min(out$jaar, na.rm = TRUE)
  out$basisjaar_toelichting <- "index_100 = eerste analysejaar vanaf eerste positieve jaar binnen deze modelperiode"
  out$trim_year <- NULL
  out <- out[, c("soort_id", "euring_code", "soort_naam", "periode", "jaar", "basisjaar_index_100", "basisjaar_toelichting", "trim_index", "trim_se", "model_config", "model_overdispersion", "model_serial_correlation", "model_warnings")]
  base_value <- out$trim_index[match(min(out$jaar), out$jaar)]
  out$index_100 <- ifelse(is.finite(out$trim_index) & is.finite(base_value) & base_value > 0, 100 * out$trim_index / base_value, NA_real_)
  out
}

classificeer_soort_status <- function(pre_ok, post_ok, pre_years, post_years, pre_active_plots, post_active_plots, observed_positive) {
  if (pre_ok && post_ok) {
    return("brugbare_tijdreeks")
  }
  if (pre_ok && !post_ok) {
    return("alleen_pre_bruikbaar")
  }
  if (!pre_ok && post_ok) {
    return("alleen_post_bruikbaar")
  }
  if (observed_positive <= 2 || max(pre_years, post_years) <= 2) {
    return("te_zeldzaam")
  }
  if (max(pre_active_plots, post_active_plots) < 2) {
    return("lokaal_incidenteel")
  }
  if (pre_years > 0 || post_years > 0) {
    return("te_weinig_data")
  }
  "geen_bruikbare_reeks"
}

maak_status_samenvatting <- function(status_df) {
  out <- aggregate(
    soort_id ~ analyse_categorie,
    data = status_df,
    FUN = length
  )
  names(out)[2] <- "aantal_soorten"
  out <- out[order(out$aantal_soorten, decreasing = TRUE), ]
  rownames(out) <- NULL
  out
}

bridge_species_indices <- function(pre_idx, post_idx) {
  if (is.null(pre_idx) && is.null(post_idx)) {
    return(list(series = NULL, bridge_factor = NA_real_, bridge_method = "geen_model"))
  }
  if (is.null(pre_idx)) {
    post_idx$index_gebrugged <- post_idx$index_100
    post_idx$brugfactor <- 1
    post_idx$brugmethode <- "alleen_post"
    return(list(series = post_idx, bridge_factor = 1, bridge_method = "alleen_post"))
  }
  if (is.null(post_idx)) {
    pre_idx$index_gebrugged <- pre_idx$index_100
    pre_idx$brugfactor <- 1
    pre_idx$brugmethode <- "alleen_pre"
    return(list(series = pre_idx, bridge_factor = 1, bridge_method = "alleen_pre"))
  }

  pre_anchor <- pre_idx$index_100[pre_idx$jaar %in% 1981:1983]
  post_anchor <- post_idx$index_100[post_idx$jaar %in% 1984:1986]

  if (!length(pre_anchor)) pre_anchor <- tail(pre_idx$index_100[is.finite(pre_idx$index_100)], 3L)
  if (!length(post_anchor)) post_anchor <- head(post_idx$index_100[is.finite(post_idx$index_100)], 3L)

  bridge_factor <- safe_mean(pre_anchor) / safe_mean(post_anchor)
  if (!is.finite(bridge_factor) || bridge_factor <= 0) {
    bridge_factor <- 1
    bridge_method <- "fallback_1"
  } else {
    bridge_method <- "1981_1983_naar_1984_1986"
  }

  pre_idx$index_gebrugged <- pre_idx$index_100
  post_idx$index_gebrugged <- post_idx$index_100 * bridge_factor
  pre_idx$brugfactor <- bridge_factor
  post_idx$brugfactor <- bridge_factor
  pre_idx$brugmethode <- bridge_method
  post_idx$brugmethode <- bridge_method

  combined <- rbind(pre_idx, post_idx)
  combined <- combined[order(combined$jaar, combined$periode), ]
  first_value <- combined$index_gebrugged[match(min(combined$jaar), combined$jaar)]
  combined$index_gebrugged <- ifelse(
    is.finite(combined$index_gebrugged) & is.finite(first_value) & first_value > 0,
    100 * combined$index_gebrugged / first_value,
    NA_real_
  )

  list(series = combined, bridge_factor = bridge_factor, bridge_method = bridge_method)
}

analyse_species <- function(species_matrix, periods = resolve_trim_periods(2025L)) {
  split_species <- split(species_matrix, species_matrix$soort_id)
  status_rows <- list()
  index_rows <- list()
  trend_rows <- list()
  bridge_rows <- list()

  counter <- 0L
  for (df in split_species) {
    counter <- counter + 1L
    soort_id <- unique(df$soort_id)[1]
    soort_naam <- unique(df$soort_naam)[1]
    euring_code <- unique(df$euring_code)[1]

    observed_positive <- sum(df$geteld & is.finite(df$count_adjusted) & df$count_adjusted > 0, na.rm = TRUE)
    observed_years <- length(unique(df$jaar[df$geteld & is.finite(df$count_adjusted)]))

    pre_df <- df[df$jaar <= 1983, ]
    post_df <- df[df$jaar >= 1984, ]

    pre_positive_years <- length(unique(pre_df$jaar[pre_df$geteld & is.finite(pre_df$count_adjusted) & pre_df$count_adjusted > 0]))
    post_positive_years <- length(unique(post_df$jaar[post_df$geteld & is.finite(post_df$count_adjusted) & post_df$count_adjusted > 0]))
    pre_active_plots <- length(unique(pre_df$plot_id[pre_df$geteld & is.finite(pre_df$count_adjusted) & pre_df$count_adjusted > 0]))
    post_active_plots <- length(unique(post_df$plot_id[post_df$geteld & is.finite(post_df$count_adjusted) & post_df$count_adjusted > 0]))
    pre_counted_cells <- sum(pre_df$geteld & is.finite(pre_df$count_adjusted), na.rm = TRUE)
    post_counted_cells <- sum(post_df$geteld & is.finite(post_df$count_adjusted), na.rm = TRUE)

    pre_ok <- pre_positive_years >= 3 && pre_active_plots >= 2 && pre_counted_cells >= 3
    post_ok <- post_positive_years >= 3 && post_active_plots >= 2 && post_counted_cells >= 3

    pre_fit <- if (pre_ok) fit_trim_model(pre_df) else list(model = NULL, config = NA_character_, aic = NA_real_, error = "te_weinig_data_pre", warnings = NA_character_, attempts = NA_character_, year_map = NULL)
    post_fit <- if (post_ok) fit_trim_model(post_df) else list(model = NULL, config = NA_character_, aic = NA_real_, error = "te_weinig_data_post", warnings = NA_character_, attempts = NA_character_, year_map = NULL)

    pre_idx <- if (!is.null(pre_fit$model)) collect_period_index(pre_fit, soort_id, soort_naam, euring_code, periods$pre$label) else NULL
    post_idx <- if (!is.null(post_fit$model)) collect_period_index(post_fit, soort_id, soort_naam, euring_code, periods$post$label) else NULL

    bridged <- bridge_species_indices(pre_idx, post_idx)

    analyse_categorie <- classificeer_soort_status(
      pre_ok = !is.null(pre_fit$model),
      post_ok = !is.null(post_fit$model),
      pre_years = pre_positive_years,
      post_years = post_positive_years,
      pre_active_plots = pre_active_plots,
      post_active_plots = post_active_plots,
      observed_positive = observed_positive
    )

    status_rows[[counter]] <- data.frame(
      soort_id = soort_id,
      euring_code = euring_code,
      soort_naam = soort_naam,
      n_getelde_cellen = sum(df$geteld, na.rm = TRUE),
      n_positieve_cellen = observed_positive,
      n_jaren_geteld = observed_years,
      n_afgeleide_jaarverslagnullen = count_derived_year_report_zeros(df),
      pre_afgeleide_jaarverslagnullen = count_derived_year_report_zeros(pre_df),
      post_afgeleide_jaarverslagnullen = count_derived_year_report_zeros(post_df),
      pre_afgeleide_jaarverslagnullen_in_model = count_derived_year_report_zeros(pre_df, trim_period_only = TRUE),
      post_afgeleide_jaarverslagnullen_in_model = count_derived_year_report_zeros(post_df, trim_period_only = TRUE),
      pre_model_gelukt = !is.null(pre_fit$model),
      post_model_gelukt = !is.null(post_fit$model),
      pre_model = pre_fit$config,
      post_model = post_fit$config,
      pre_model_overdispersion = trim_model_overdisp(pre_fit$config),
      post_model_overdispersion = trim_model_overdisp(post_fit$config),
      pre_model_serial_correlation = trim_model_serialcor(pre_fit$config),
      post_model_serial_correlation = trim_model_serialcor(post_fit$config),
      pre_model_aic = pre_fit$aic,
      post_model_aic = post_fit$aic,
      pre_model_fallback_reden = trim_model_fallback_reason(pre_fit$config),
      post_model_fallback_reden = trim_model_fallback_reason(post_fit$config),
      pre_fout = pre_fit$error,
      post_fout = post_fit$error,
      pre_waarschuwingen = pre_fit$warnings,
      post_waarschuwingen = post_fit$warnings,
      pre_modelpogingen = pre_fit$attempts,
      post_modelpogingen = post_fit$attempts,
      pre_positieve_jaren = pre_positive_years,
      post_positieve_jaren = post_positive_years,
      pre_actieve_plots = pre_active_plots,
      post_actieve_plots = post_active_plots,
      n_actieve_plots = length(unique(df$plot_id[df$geteld & is.finite(df$count_adjusted) & df$count_adjusted > 0])),
      modelselectie_methode = "vaste_voorkeurhierarchie_eerste_werkende_model",
      analyse_categorie = analyse_categorie,
      stringsAsFactors = FALSE
    )

    bridge_rows[[counter]] <- data.frame(
      soort_id = soort_id,
      euring_code = euring_code,
      soort_naam = soort_naam,
      brugfactor = bridged$bridge_factor,
      brugmethode = bridged$bridge_method,
      stringsAsFactors = FALSE
    )

    if (!is.null(bridged$series)) {
      series <- bridged$series
      series <- series[!duplicated(series[, c("soort_id", "jaar")]), ]
      index_rows[[counter]] <- series[order(series$jaar), ]

      tr_all <- run_lm_trend(series, "index_gebrugged")
      overall_pct <- calc_pct_trend(tr_all$slope)
      overall_status <- if (identical(bridged$bridge_method, "1981_1983_naar_1984_1986")) {
        "gebrugde_reeks_zonder_bootstrap"
      } else if (identical(bridged$bridge_method, "fallback_1")) {
        "gebrugde_reeks_fallback_zonder_bootstrap"
      } else {
        "onvolledige_langetermijnreeks"
      }
      overall_contract <- trim_descriptive_contract(
        periode = periods$combined$label,
        periode_van = min(series$jaar, na.rm = TRUE),
        periode_tot = max(series$jaar, na.rm = TRUE),
        trend_pct_per_jaar = overall_pct,
        status = overall_status
      )
      overall_contract$n_modeltijdpunten <- nrow(series)
      pre_contract <- trim_overall_contract(
        pre_fit,
        periode = periods$pre$label,
        periode_van = periods$pre$from,
        periode_tot = periods$pre$to
      )
      post_contract <- trim_overall_contract(
        post_fit,
        periode = periods$post$label,
        periode_van = periods$post$from,
        periode_tot = periods$post$to
      )

      trend_rows[[counter]] <- cbind(data.frame(
        soort_id = soort_id,
        euring_code = euring_code,
        soort_naam = soort_naam,
        analyse_categorie = analyse_categorie,
        basisjaar_index_gebrugged = min(series$jaar, na.rm = TRUE),
        basisjaar_toelichting = "index_gebrugged = 100 in het eerste analysejaar vanaf eerste positieve jaar",
        eerste_jaar = min(series$jaar, na.rm = TRUE),
        laatste_jaar = max(series$jaar, na.rm = TRUE),
        n_jaren_index = nrow(series),
        brugfactor = bridged$bridge_factor,
        brugmethode = bridged$bridge_method,
        stringsAsFactors = FALSE
      ), data.frame(
        trend_contract = overall_contract$trend_contract,
        overall_trend_formaliteit = overall_contract$trend_formaliteit,
        overall_periode = overall_contract$periode,
        overall_eerste_jaar = overall_contract$eerste_jaar,
        overall_laatste_jaar = overall_contract$laatste_jaar,
        overall_n_kalenderjaren = overall_contract$n_kalenderjaren,
        overall_n_modeltijdpunten = overall_contract$n_modeltijdpunten,
        overall_trend_pct_per_jaar = overall_contract$trend_pct_per_jaar,
        overall_trend_methode = overall_contract$trend_methode,
        overall_trend_status = overall_contract$trend_status,
        stringsAsFactors = FALSE
      ), trim_prefix_contract(pre_contract, "trend_pre_"), trim_prefix_contract(post_contract, "trend_post_"))
    }
  }

  list(
    status = do.call(rbind, status_rows),
    indices = do.call(rbind, Filter(Negate(is.null), index_rows)),
    trends = do.call(rbind, Filter(Negate(is.null), trend_rows)),
    bridges = do.call(rbind, bridge_rows)
  )
}

build_group_mapping <- function(tbls) {
  mapping <- unique(data.frame(
    soort_id = tbls$evg_vogel_landschapgroep$vogel_id,
    groep_100 = (tbls$evg_vogel_landschapgroep$groepsnummer %/% 100L) * 100L,
    stringsAsFactors = FALSE
  ))
  mapping <- mapping[order(mapping$groep_100, mapping$soort_id), ]
  merge(mapping, make_group_descriptions(tbls$evg_vogelgroepen), by = "groep_100", all.x = TRUE)
}

analyse_groups <- function(species_indices, group_mapping, msi_variant = "volledig", periods = resolve_trim_periods(2025L)) {
  merged <- merge(
    species_indices[!duplicated(species_indices[, c("soort_id", "jaar")]), c("soort_id", "euring_code", "soort_naam", "jaar", "index_gebrugged")],
    group_mapping,
    by = "soort_id",
    all = FALSE
  )

  merged <- merged[is.finite(merged$index_gebrugged) & merged$index_gebrugged > 0, ]
  merged$log_index <- log(merged$index_gebrugged)

  msi <- aggregate(log_index ~ groep_100 + groep_titel + jaar, data = merged, FUN = mean)
  n_species <- aggregate(soort_id ~ groep_100 + jaar, data = merged, FUN = function(x) length(unique(x)))
  names(n_species)[3] <- "n_soorten"
  msi <- merge(msi, n_species, by = c("groep_100", "jaar"), all.x = TRUE)
  msi$msi <- exp(msi$log_index)
  msi$msi_variant <- msi_variant
  msi$periode <- ifelse(msi$jaar <= 1983, periods$pre$label, periods$post$label)
  msi <- msi[order(msi$groep_100, msi$jaar), ]

  trend_rows <- lapply(split(msi, msi$groep_100), function(df) {
    tr_all <- run_lm_trend(df, "msi")
    tr_pre <- run_lm_trend(df, "msi", year_max = 1983)
    tr_post <- run_lm_trend(df, "msi", year_min = 1984)
    overall_pct <- calc_pct_trend(tr_all$slope)
    pre_pct <- calc_pct_trend(tr_pre$slope)
    post_pct <- calc_pct_trend(tr_post$slope)
    min_n_soorten <- min(df$n_soorten, na.rm = TRUE)
    max_n_soorten <- max(df$n_soorten, na.rm = TRUE)
    cv_n_soorten <- stats::sd(df$n_soorten, na.rm = TRUE) / mean(df$n_soorten, na.rm = TRUE)
    samenstelling_waarschuwing <- ifelse(
      is.finite(min_n_soorten) && is.finite(max_n_soorten) && max_n_soorten > 0 && min_n_soorten / max_n_soorten < 0.75,
      "wisselend_soortenaantal",
      "stabiel_soortenaantal"
    )

    data.frame(
      groep_100 = df$groep_100[[1]],
      groep_titel = df$groep_titel[[1]],
      msi_variant = msi_variant,
      basisjaar = min(df$jaar, na.rm = TRUE),
      basisjaar_toelichting = "MSI = 100 in het eerste analysejaar met geldige groepsindex",
      eerste_jaar = min(df$jaar, na.rm = TRUE),
      laatste_jaar = max(df$jaar, na.rm = TRUE),
      gemiddeld_n_soorten = mean(df$n_soorten, na.rm = TRUE),
      min_n_soorten = min_n_soorten,
      max_n_soorten = max_n_soorten,
      cv_n_soorten = cv_n_soorten,
      samenstelling_waarschuwing = samenstelling_waarschuwing,
      trend_contract = TRIM_TREND_CONTRACT_VERSION,
      trend_formaliteit = "beschrijvend",
      trend_status = "groeps_msi_zonder_onzekerheidspropagatie",
      trend_methode = "loglineaire samenvatting van groeps-MSI; geen formele inferentie",
      overall_trend_pct_per_jaar = overall_pct,
      trend_pre_pct_per_jaar = pre_pct,
      trend_post_pct_per_jaar = post_pct,
      trendduiding_type = "beschrijvend_geen_trendklasse",
      stringsAsFactors = FALSE
    )
  })

  composition <- unique(merged[, c("groep_100", "groep_titel", "soort_id", "euring_code", "soort_naam")])
  composition$msi_variant <- msi_variant
  composition <- composition[order(composition$groep_100, composition$soort_naam), ]

  list(
    msi = msi,
    trends = do.call(rbind, trend_rows),
    composition = composition
  )
}

build_functional_group_mapping <- function(tbls) {
  tbls <- functional_group_tables(tbls, functional_config)
  definitions <- tbls$functional_group_definition
  definitions <- definitions[definitions$status == "approved" & definitions$group_version == "v1", , drop = FALSE]
  memberships <- tbls$functional_group_membership
  memberships <- memberships[memberships$binary_membership == 1L, , drop = FALSE]
  mapping <- merge(
    memberships,
    definitions,
    by.x = "functional_group_definition_id",
    by.y = "id",
    all = FALSE
  )
  mapping <- mapping[
    is.finite(mapping$membership_weight) & mapping$membership_weight > 0,
    c(
      "group_code", "group_version", "naam_nl", "soort_id", "binary_membership",
      "membership_weight", "classification", "minimum_exploratief",
      "minimum_hoofdindicator", "minimum_robuust"
    ),
    drop = FALSE
  ]
  mapping[order(mapping$group_code, mapping$soort_id), , drop = FALSE]
}

functional_publication_status <- function(n_species, minimum_exploratief, minimum_hoofdindicator, minimum_robuust) {
  if (!is.finite(n_species) || n_species < minimum_exploratief) return("geen_groepsindicator")
  if (n_species < minimum_hoofdindicator) return("uitsluitend_exploratief")
  if (n_species < minimum_robuust) return("bruikbaar_met_onzekerheidsanalyse")
  "robuuste_hoofdgroep"
}

aggregate_functional_msi <- function(merged) {
  if (!nrow(merged)) return(data.frame())
  parts <- split(merged, interaction(merged$group_code, merged$jaar, drop = TRUE))
  rows <- lapply(parts, function(df) {
    weight_sum <- sum(df$analysegewicht)
    data.frame(
      group_code = df$group_code[[1]],
      groep_titel = df$naam_nl[[1]],
      jaar = df$jaar[[1]],
      log_index = sum(df$log_index * df$analysegewicht) / weight_sum,
      n_soorten = length(unique(df$soort_id)),
      gewicht_som = weight_sum,
      stringsAsFactors = FALSE
    )
  })
  out <- do.call(rbind, rows)
  out$msi <- exp(out$log_index)
  out[order(out$group_code, out$jaar), , drop = FALSE]
}

analyse_functional_groups <- function(species_indices, group_mapping, analysis_mode, msi_variant, periods = resolve_trim_periods(2025L)) {
  merged <- merge(
    species_indices[
      !duplicated(species_indices[, c("soort_id", "jaar")]),
      c("soort_id", "euring_code", "soort_naam", "jaar", "index_gebrugged")
    ],
    group_mapping,
    by = "soort_id",
    all = FALSE
  )
  merged <- merged[is.finite(merged$index_gebrugged) & merged$index_gebrugged > 0, , drop = FALSE]
  merged$analysegewicht <- if (analysis_mode == "gewogen") merged$membership_weight else 1
  merged$log_index <- log(merged$index_gebrugged)

  msi <- aggregate_functional_msi(merged)
  msi$analysis_mode <- analysis_mode
  msi$msi_variant <- msi_variant
  msi$periode <- ifelse(msi$jaar <= 1983, periods$pre$label, periods$post$label)

  trend_rows <- lapply(split(msi, msi$group_code), function(df) {
    meta <- merged[merged$group_code == df$group_code[[1]], , drop = FALSE][1, , drop = FALSE]
    tr_all <- run_lm_trend(df, "msi")
    tr_pre <- run_lm_trend(df, "msi", year_max = 1983)
    tr_post <- run_lm_trend(df, "msi", year_min = 1984)
    n_bruikbare_soorten <- length(unique(merged$soort_id[merged$group_code == df$group_code[[1]]]))
    status <- functional_publication_status(
      n_bruikbare_soorten,
      meta$minimum_exploratief,
      meta$minimum_hoofdindicator,
      meta$minimum_robuust
    )
    min_n <- min(df$n_soorten, na.rm = TRUE)
    max_n <- max(df$n_soorten, na.rm = TRUE)
    data.frame(
      group_code = df$group_code[[1]],
      groep_titel = df$groep_titel[[1]],
      analysis_mode = analysis_mode,
      msi_variant = msi_variant,
      publicatiestatus = status,
      basisjaar = min(df$jaar, na.rm = TRUE),
      basisjaar_toelichting = "MSI = 100 in het eerste analysejaar met geldige functionele groepsindex",
      eerste_jaar = min(df$jaar, na.rm = TRUE),
      laatste_jaar = max(df$jaar, na.rm = TRUE),
      n_bruikbare_soorten = n_bruikbare_soorten,
      gemiddeld_n_soorten = mean(df$n_soorten, na.rm = TRUE),
      min_n_soorten = min_n,
      max_n_soorten = max_n,
      cv_n_soorten = stats::sd(df$n_soorten, na.rm = TRUE) / mean(df$n_soorten, na.rm = TRUE),
      samenstelling_waarschuwing = ifelse(max_n > 0 && min_n / max_n < 0.75, "wisselend_soortenaantal", "stabiel_soortenaantal"),
      trend_contract = TRIM_TREND_CONTRACT_VERSION,
      trend_formaliteit = "beschrijvend",
      trend_status = "groeps_msi_zonder_onzekerheidspropagatie",
      trend_methode = "loglineaire samenvatting van functionele groeps-MSI; geen formele inferentie",
      overall_trend_pct_per_jaar = calc_pct_trend(tr_all$slope),
      trend_pre_pct_per_jaar = calc_pct_trend(tr_pre$slope),
      trend_post_pct_per_jaar = calc_pct_trend(tr_post$slope),
      trendduiding_type = "beschrijvend_geen_trendklasse",
      stringsAsFactors = FALSE
    )
  })

  composition <- unique(merged[, c(
    "group_code", "naam_nl", "soort_id", "euring_code", "soort_naam",
    "classification", "binary_membership", "membership_weight"
  )])
  names(composition)[names(composition) == "naam_nl"] <- "groep_titel"
  composition$analysis_mode <- analysis_mode
  composition$msi_variant <- msi_variant
  composition <- composition[order(composition$group_code, composition$soort_naam), , drop = FALSE]

  loso_rows <- lapply(split(merged, merged$group_code), function(group_df) {
    baseline <- run_lm_trend(aggregate_functional_msi(group_df), "msi")
    species <- unique(group_df[, c("soort_id", "soort_naam")])
    do.call(rbind, lapply(seq_len(nrow(species)), function(i) {
      reduced <- group_df[group_df$soort_id != species$soort_id[[i]], , drop = FALSE]
      reduced_trend <- run_lm_trend(aggregate_functional_msi(reduced), "msi")
      baseline_pct <- calc_pct_trend(baseline$slope)
      reduced_pct <- calc_pct_trend(reduced_trend$slope)
      data.frame(
        group_code = group_df$group_code[[1]],
        groep_titel = group_df$naam_nl[[1]],
        analysis_mode = analysis_mode,
        msi_variant = msi_variant,
        weggelaten_soort_id = species$soort_id[[i]],
        weggelaten_soort = species$soort_naam[[i]],
        baseline_trend_pct_per_jaar = baseline_pct,
        loso_trend_pct_per_jaar = reduced_pct,
        verschil_procentpunt = reduced_pct - baseline_pct,
        richtingsomslag = is.finite(baseline_pct) && is.finite(reduced_pct) && sign(baseline_pct) != sign(reduced_pct),
        stringsAsFactors = FALSE
      )
    }))
  })

  list(
    msi = msi,
    trends = do.call(rbind, trend_rows),
    composition = composition,
    loso = do.call(rbind, loso_rows)
  )
}

fit_gam_msi <- function(msi) {
  gam_predictions <- list()
  gam_summary <- list()

  if (!("msi_variant" %in% names(msi))) {
    msi$msi_variant <- "volledig"
  }
  variants <- sort(unique(msi$msi_variant))
  for (variant in variants) {
  for (g in sort(unique(msi$groep_100))) {
    df <- msi[msi$groep_100 == g & msi$msi_variant == variant, ]
    df <- df[order(df$jaar), ]
    if (nrow(df) < 4L) {
      next
    }
    df$post_break <- factor(ifelse(df$jaar >= 1984, "post", "pre"), levels = c("pre", "post"))
    df$log_msi <- log(df$msi)

    fit <- tryCatch(
      mgcv::gam(
        log_msi ~ post_break + s(jaar, by = post_break, k = 8),
        data = df,
        method = "REML"
      ),
      error = function(e) NULL
    )

    if (is.null(fit)) {
      gam_predictions[[paste(variant, g, sep = "_")]] <- transform(
        df,
        msi_variant = variant,
        gam_fit_log = NA_real_,
        gam_fit_se = NA_real_,
        gam_fit_msi = NA_real_,
        gam_fit_lower = NA_real_,
        gam_fit_upper = NA_real_
      )

      gam_summary[[paste(variant, g, sep = "_")]] <- data.frame(
        groep_100 = g,
        groep_titel = df$groep_titel[[1]],
        msi_variant = variant,
        n_jaren = nrow(df),
        deviance_explained = NA_real_,
        r_sq_adj = NA_real_,
        aic = NA_real_,
        edf_pre = NA_real_,
        p_pre = NA_real_,
        edf_post = NA_real_,
        p_post = NA_real_,
        stringsAsFactors = FALSE
      )
      next
    }

    pred <- predict(fit, newdata = df, se.fit = TRUE, type = "link")
    df$gam_fit_log <- as.numeric(pred$fit)
    df$gam_fit_se <- as.numeric(pred$se.fit)
    df$gam_fit_msi <- exp(df$gam_fit_log)
    df$gam_fit_lower <- exp(df$gam_fit_log - 1.96 * df$gam_fit_se)
    df$gam_fit_upper <- exp(df$gam_fit_log + 1.96 * df$gam_fit_se)

    s_table <- summary(fit)$s.table
    row_pre <- grep("pre", rownames(s_table), fixed = TRUE)
    row_post <- grep("post", rownames(s_table), fixed = TRUE)

    df$msi_variant <- variant
    gam_predictions[[paste(variant, g, sep = "_")]] <- df
    gam_summary[[paste(variant, g, sep = "_")]] <- data.frame(
      groep_100 = g,
      groep_titel = df$groep_titel[[1]],
      msi_variant = variant,
      n_jaren = nrow(df),
      deviance_explained = summary(fit)$dev.expl,
      r_sq_adj = summary(fit)$r.sq,
      aic = AIC(fit),
      edf_pre = if (length(row_pre)) s_table[row_pre[1], "edf"] else NA_real_,
      p_pre = if (length(row_pre)) s_table[row_pre[1], "p-value"] else NA_real_,
      edf_post = if (length(row_post)) s_table[row_post[1], "edf"] else NA_real_,
      p_post = if (length(row_post)) s_table[row_post[1], "p-value"] else NA_real_,
      stringsAsFactors = FALSE
    )
  }
  }

  list(
    predictions = do.call(rbind, gam_predictions),
    summary = do.call(rbind, gam_summary)
  )
}

classify_gam_need <- function(gam_summary) {
  out <- gam_summary
  out$max_edf <- pmax(out$edf_pre, out$edf_post, na.rm = TRUE)
  out$max_edf[!is.finite(out$max_edf)] <- NA_real_
  out$min_p_smooth <- pmin(out$p_pre, out$p_post, na.rm = TRUE)
  out$min_p_smooth[!is.finite(out$min_p_smooth)] <- NA_real_

  out$advies <- ifelse(
    is.na(out$max_edf) | is.na(out$deviance_explained),
    "GAM niet berekend",
    ifelse(
      out$max_edf >= 2 & out$deviance_explained >= 0.7,
      "GAM aanbevolen",
      ifelse(
        out$max_edf > 1.2 & out$deviance_explained >= 0.5,
        "GAM nuttig",
        "Lineair meestal voldoende"
      )
    )
  )

  out$toelichting <- ifelse(
    out$advies == "GAM niet berekend",
    "Voor deze groep kon geen stabiele GAM-fit worden berekend.",
    ifelse(
      out$advies == "GAM aanbevolen",
      "Diagnostische GAM-visualisatie: duidelijke niet-lineariteit; vergelijk dit met de beschrijvende lineaire samenvatting per periode.",
      ifelse(
        out$advies == "GAM nuttig",
        "Diagnostische GAM-visualisatie: enige kromming aanwezig; vooral nuttig voor timing van omslagen.",
        "Diagnostische GAM-visualisatie: de trend is grotendeels lineair; een eenvoudige lijn is meestal voldoende."
      )
    )
  )

  out[order(out$groep_100), ]
}

write_outputs <- function(basis, species_results, group_results, functional_group_results, species_dir, group_dir) {
  status_samenvatting <- maak_status_samenvatting(species_results$status)
  bruikbaar_status <- species_results$status[species_results$status$analyse_categorie == "brugbare_tijdreeks", ]
  bruikbaar_trends <- species_results$trends[species_results$trends$analyse_categorie == "brugbare_tijdreeks", ]
  bruikbaar_ids <- unique(bruikbaar_status$soort_id)
  bruikbaar_indices <- species_results$indices[species_results$indices$soort_id %in% bruikbaar_ids, ]

  write.csv(basis, file.path(species_dir, "analysebasis_plot_jaar.csv"), row.names = FALSE)
  write.csv(species_results$status, file.path(species_dir, "soorten_modelstatus.csv"), row.names = FALSE)
  write.csv(status_samenvatting, file.path(species_dir, "soorten_status_samenvatting.csv"), row.names = FALSE)
  write.csv(bruikbaar_status, file.path(species_dir, "soorten_bruikbare_tijdreeks_selectie.csv"), row.names = FALSE)
  write.csv(species_results$indices, file.path(species_dir, "soortindices_per_jaar.csv"), row.names = FALSE)
  write.csv(bruikbaar_indices, file.path(species_dir, "soortindices_bruikbare_tijdreeks.csv"), row.names = FALSE)
  write.csv(species_results$trends, file.path(species_dir, "soorten_trendoverzicht.csv"), row.names = FALSE)
  write.csv(bruikbaar_trends, file.path(species_dir, "soorten_trendoverzicht_bruikbare_tijdreeks.csv"), row.names = FALSE)
  write.csv(species_results$bridges, file.path(species_dir, "soorten_brugfactoren.csv"), row.names = FALSE)

  write.csv(group_results$composition, file.path(group_dir, "groepssamenstelling_100tal.csv"), row.names = FALSE)
  write.csv(group_results$msi, file.path(group_dir, "msi_per_groep_per_jaar.csv"), row.names = FALSE)
  write.csv(group_results$trends, file.path(group_dir, "trendoverzicht_msi_groepen.csv"), row.names = FALSE)
  write.csv(group_results$gam_predictions, file.path(group_dir, "gam_voorspellingen_msi_groepen.csv"), row.names = FALSE)
  write.csv(group_results$gam_summary, file.path(group_dir, "gam_trendanalyse_msi_groepen.csv"), row.names = FALSE)
  write.csv(group_results$gam_interpretation, file.path(group_dir, "gam_interpretatie_msi_groepen.csv"), row.names = FALSE)
  write.csv(functional_group_results$composition, file.path(group_dir, "functionele_groepssamenstelling.csv"), row.names = FALSE)
  write.csv(functional_group_results$msi, file.path(group_dir, "functionele_msi_per_groep_per_jaar.csv"), row.names = FALSE)
  write.csv(functional_group_results$trends, file.path(group_dir, "functionele_trendoverzicht_msi_groepen.csv"), row.names = FALSE)
  write.csv(functional_group_results$loso, file.path(group_dir, "functionele_loso_trendgevoeligheid.csv"), row.names = FALSE)
}

trim_main <- function(args = commandArgs(trailingOnly = TRUE)) {
  sql_path <- if (length(args) >= 1L) args[[1]] else "/Users/ton/Documents/GitHub/Meijendel/meijendel.sql"
  species_dir <- if (length(args) >= 2L) args[[2]] else "/Users/ton/Documents/GitHub/Meijendel/trim/soorten"
  group_dir <- if (length(args) >= 3L) args[[3]] else "/Users/ton/Documents/GitHub/Meijendel/trim_msi_evg"
  end_year <- if (length(args) >= 4L) as.integer(args[[4L]]) else 2025L
  periods <- resolve_trim_periods(end_year)
  dir.create(species_dir, recursive = TRUE, showWarnings = FALSE)
  dir.create(group_dir, recursive = TRUE, showWarnings = FALSE)

  tbls <- parse_tables(sql_path)
  basis <- prepare_analysis_basis(tbls, end_year = periods$end_year)
  species_matrix <- build_species_matrix(tbls, basis, end_year = periods$end_year)
  species_results <- analyse_species(species_matrix, periods = periods)
  group_mapping <- build_group_mapping(tbls)
  full_group_results <- analyse_groups(species_results$indices, group_mapping, msi_variant = "volledig", periods = periods)
  robust_ids <- species_results$status$soort_id[species_results$status$analyse_categorie == "brugbare_tijdreeks"]
  robust_indices <- species_results$indices[species_results$indices$soort_id %in% robust_ids, , drop = FALSE]
  robust_group_results <- analyse_groups(robust_indices, group_mapping, msi_variant = "robuust", periods = periods)
  group_results <- list(
    msi = rbind(full_group_results$msi, robust_group_results$msi),
    trends = rbind(full_group_results$trends, robust_group_results$trends),
    composition = rbind(full_group_results$composition, robust_group_results$composition)
  )
  gam_parts <- fit_gam_msi(group_results$msi)
  group_results$gam_predictions <- gam_parts$predictions
  group_results$gam_summary <- gam_parts$summary
  group_results$gam_interpretation <- classify_gam_need(gam_parts$summary)
  functional_group_mapping <- build_functional_group_mapping(tbls)
  functional_parts <- list()
  for (analysis_mode in c("binair", "gewogen")) {
    functional_parts[[paste(analysis_mode, "volledig", sep = "_")]] <- analyse_functional_groups(
      species_results$indices, functional_group_mapping, analysis_mode, "volledig", periods
    )
    functional_parts[[paste(analysis_mode, "robuust", sep = "_")]] <- analyse_functional_groups(
      robust_indices, functional_group_mapping, analysis_mode, "robuust", periods
    )
  }
  functional_group_results <- list(
    msi = do.call(rbind, lapply(functional_parts, `[[`, "msi")),
    trends = do.call(rbind, lapply(functional_parts, `[[`, "trends")),
    composition = do.call(rbind, lapply(functional_parts, `[[`, "composition")),
    loso = do.call(rbind, lapply(functional_parts, `[[`, "loso"))
  )
  write_outputs(basis, species_results, group_results, functional_group_results, species_dir, group_dir)

  cat("Klaar.\n")
  cat("Soorten-output:", species_dir, "\n")
  cat("Groeps-output:", group_dir, "\n")
  invisible(list(basis = basis, species = species_results, groups = group_results, functional_groups = functional_group_results))
}

if (sys.nframe() == 0L) {
  trim_main(commandArgs(trailingOnly = TRUE))
}
