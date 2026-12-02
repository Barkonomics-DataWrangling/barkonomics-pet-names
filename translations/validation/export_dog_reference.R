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
  "remove-repeated-license-records", "prepare-license-pair-columns", "pair-matching-licenses",
  "order-license-pairs", "subtract-license-dates", "express-license-gaps-in-days",
  "find-likely-license-term-changes", "keep-unambiguous-license-term-changes",
  "use-replacement-licenses-for-renewals", "find-other-expiry-corrections", "find-same-zip-renewals",
  "combine-same-zip-candidates", "count-same-zip-successors", "review-same-zip-competition",
  "find-cross-zip-renewals", "prioritize-same-zip-connections", "count-cross-zip-successors",
  "review-cross-zip-competition", "collect-license-link-decisions", "record-license-group-assignments",
  "preview-scooper-group-assignments", "start-license-groups", "look-up-license-group-updates",
  "apply-one-license-group-round", "keep-updated-license-groups", "repeat-license-group-updates",
  "attach-license-groups", "estimate-individual-dogs", "record-license-membership", "select-dog-fields"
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
for (table_name in c("accepted_term_changes", "same_zip_links", "cross_zip_links", "cross_zip_priority_review", "accepted_license_links")) {
  reference_environment[[table_name]] |>
    select(source_row_id_a, source_row_id_b, any_of(c("link_reason", "link_accepted", "same_zip_connection_takes_priority"))) ->
    link_records
  write_csv(link_records, file.path(output_directory, str_glue("r_{table_name}.csv")))
}

connection <- DBI::dbConnect(duckdb::duckdb())
sql_text <- read_file("translations/sql/dog_names.sql")
sql_statements <- str_split(sql_text, ";")[[1]]
for (statement in sql_statements) {
  if (str_trim(statement) != "") DBI::dbExecute(connection, statement)
}
for (table_name in c("dogs_prepared", "license_membership", "license_groups_table", "missing_by_zip",
                     "accepted_term_changes", "same_zip_links", "cross_zip_links",
                     "cross_zip_priority_review", "accepted_license_links")) {
  sql_records <- DBI::dbReadTable(connection, table_name)
  write_csv(sql_records, file.path(output_directory, str_glue("sql_{table_name}.csv")))
}
DBI::dbDisconnect(connection, shutdown = TRUE)
