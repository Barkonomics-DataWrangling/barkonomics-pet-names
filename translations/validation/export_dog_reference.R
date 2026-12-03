# Run from the repository root; exports are verification data, not translation inputs.
library(tidyverse)
output_directory <- commandArgs(trailingOnly = TRUE)[1]
dir.create(output_directory, recursive = TRUE, showWarnings = FALSE)
notebook_lines <- readLines("dog-names.qmd")
chunk_starts <- which(notebook_lines == "```{r}")
selected_labels <- c(
  "dog-preparation-setup", "read-license-records", "number-source-records",
  "name-license-columns", "summarize-missingness-by-zip", "exclude-missing-names",
  "exclude-unusable-birth-years", "prepare-cleaning-report-fields", "format-names",
  "remove-repeated-license-records", "compare-consecutive-licenses", "classify-consecutive-licenses",
  "group-consecutive-licenses", "estimate-individual-dogs", "record-license-membership", "select-dog-fields"
)
reference_environment <- new.env()
for (chunk_start in chunk_starts) {
  remaining_lines <- notebook_lines[(chunk_start + 1):length(notebook_lines)]
  chunk_end <- which(remaining_lines == "```")[1]
  chunk_lines <- remaining_lines[seq_len(chunk_end - 1)]
  chunk_label <- sub("#\\| label: ", "", chunk_lines[1])
  if (chunk_label %in% selected_labels) eval(parse(text = chunk_lines), envir = reference_environment)
}
for (table_name in c("dogs_prepared", "license_membership", "license_groups_table", "missing_by_zip")) {
  write_csv(reference_environment[[table_name]], file.path(output_directory, str_glue("r_{table_name}.csv")))
}

connection <- DBI::dbConnect(duckdb::duckdb())
sql_text <- read_file("translations/sql/dog_names.sql")
sql_statements <- str_split(sql_text, ";")[[1]]
for (statement in sql_statements) {
  if (str_trim(statement) != "") DBI::dbExecute(connection, statement)
}
for (table_name in c("dogs_prepared", "license_membership", "license_groups_table", "missing_by_zip")) {
  sql_records <- DBI::dbReadTable(connection, table_name)
  write_csv(sql_records, file.path(output_directory, str_glue("sql_{table_name}.csv")))
}
DBI::dbDisconnect(connection, shutdown = TRUE)
