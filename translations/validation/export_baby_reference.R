# Run from the repository root: Rscript translations/validation/export_baby_reference.R OUTPUT_DIRECTORY
library(tidyverse)
output_directory <- commandArgs(trailingOnly = TRUE)[1]
dir.create(output_directory, recursive = TRUE, showWarnings = FALSE)

# Execute the actual notebook's preparation chunks, excluding explanatory charts.
notebook_lines <- readLines("baby-names.qmd")
chunk_starts <- which(notebook_lines == "```{r}")
selected_labels <- c(
  "baby-preparation-setup", "list-baby-name-files", "read-baby-names",
  "prepare-baby-name-years", "prepare-baby-name-decades", "format-baby-names",
  "count-baby-names", "rank-baby-names", "select-top-100-names",
  "baby-name-peak-count-decade", "baby-name-best-rank-decade",
  "weight-baby-name-years", "total-weighted-baby-name-years",
  "average-baby-name-birth-year", "list-all-ssa-names"
)
reference_environment <- new.env()
for (chunk_start in chunk_starts) {
  remaining_lines <- notebook_lines[(chunk_start + 1):length(notebook_lines)]
  chunk_end <- which(remaining_lines == "```")[1]
  chunk_lines <- remaining_lines[seq_len(chunk_end - 1)]
  chunk_label <- sub("#\\| label: ", "", chunk_lines[1])
  if (chunk_label %in% selected_labels) {
    eval(parse(text = chunk_lines), envir = reference_environment)
  }
}
output_tables <- c(
  "baby_names_yearly_prepared", "baby_names_rank_by_decade_prepared",
  "baby_names_top100_by_decade_prepared", "all_distinct_baby_names",
  "baby_names_peak_birth_count_decade", "baby_names_best_rank_decade",
  "baby_names_average_birth_year"
)
connection <- DBI::dbConnect(duckdb::duckdb())
sql_text <- read_file("translations/sql/baby_names.sql")
sql_statements <- str_split(sql_text, ";")[[1]]
for (statement in sql_statements) {
  if (str_trim(statement) != "") DBI::dbExecute(connection, statement)
}
for (table_name in output_tables) {
  reference_table <- reference_environment[[table_name]]
  write_csv(reference_table, file.path(output_directory, str_glue("r_{table_name}.csv")))
  sql_table <- DBI::dbReadTable(connection, table_name)
  write_csv(sql_table, file.path(output_directory, str_glue("sql_{table_name}.csv")))
}
DBI::dbDisconnect(connection, shutdown = TRUE)
