# Execute the original preparation and analysis code, then independently run SQL.
library(tidyverse)
output_directory <- commandArgs(trailingOnly = TRUE)[1]
dir.create(output_directory, recursive = TRUE, showWarnings = FALSE)
source("translations/validation/export_dog_reference.R")
dog_reference <- reference_environment
source("translations/validation/export_baby_reference.R")
for (object_name in ls(dog_reference)) {
  reference_environment[[object_name]] <- dog_reference[[object_name]]
}
selected_analysis_labels <- c(
  "attach-income-to-dogs", "describe-dog-geographic-coverage", "summarize-dog-income-coverage",
  "preview-income-comparison-selection", "select-nyc-dogs-for-comparison", "select-dogs-with-income-information",
  "count-income-band-dogs", "expand-dog-top100-decades", "count-dog-top100-decades",
  "calculate-income-decade-shares", "summarize-income-name-recognition", "select-dogs-with-average-name-year",
  "summarize-average-name-year-by-income", "prepare-average-name-year-coverage",
  "select-recognized-dogs-for-peak-comparisons", "count-peak-birth-count-decades-by-income",
  "count-highest-ranked-decades-by-income", "summarize-tied-peak-decades", "count-names-behind-1920s-peak",
  "summarize-name-year-by-zcta", "separate-numeric-and-capped-area-incomes",
  "fit-equal-dog-income-line", "calculate-fitted-area-name-years"
)
for (notebook in c("dog-baby-matching.qmd", "income-areas.qmd", "final-analysis.qmd")) {
  notebook_lines <- readLines(notebook)
  for (chunk_start in which(notebook_lines == "```{r}")) {
    remaining_lines <- notebook_lines[(chunk_start + 1):length(notebook_lines)]
    chunk_end <- which(remaining_lines == "```")[1]
    chunk_lines <- remaining_lines[seq_len(chunk_end - 1)]
    chunk_label <- sub("#\\| label: ", "", chunk_lines[1])
    if (notebook != "final-analysis.qmd" || chunk_label %in% selected_analysis_labels) {
      eval(parse(text = chunk_lines), envir = reference_environment)
    }
  }
}
output_tables <- c(
  "dogs_with_baby_name_measures", "zip_income", "dogs_with_income", "dogs_for_income_comparison",
  "dog_income_coverage", "income_comparison_selection", "income_group_dog_counts",
  "income_group_decade_shares", "income_group_recognition_shares", "income_group_average_years",
  "income_peak_decade_shares", "income_highest_rank_decade_shares", "income_decade_tie_summary",
  "names_behind_1920s_peak", "area_name_years", "areas_with_capped_income", "income_line_values"
)
# JSON preserves the three numeric list-columns. CSV cannot represent them losslessly.
for (table_name in output_tables) {
  jsonlite::write_json(reference_environment[[table_name]], file.path(output_directory, str_glue("r_{table_name}.json")), dataframe = "rows", na = "null", digits = NA)
}
connection <- DBI::dbConnect(duckdb::duckdb())
for (sql_file in c("dog_names", "baby_names", "dog_baby_matching", "income_areas", "final_analysis")) {
  sql_text <- read_file(str_glue("translations/sql/{sql_file}.sql"))
  for (statement in str_split(sql_text, ";")[[1]]) {
    if (str_trim(statement) != "") DBI::dbExecute(connection, statement)
  }
}
for (table_name in output_tables) {
  sql_records <- DBI::dbReadTable(connection, table_name)
  jsonlite::write_json(sql_records, file.path(output_directory, str_glue("sql_{table_name}.json")), dataframe = "rows", na = "null", digits = NA)
}
DBI::dbDisconnect(connection, shutdown = TRUE)
