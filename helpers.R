preview <- function(records) {
  records |>
    slice_head(n = 6)
}

# A missing lookup result means the dog's name did not match the baby-name reference.
missing_means_false <- function(matches) {
  matches |>
    replace_na(FALSE)
}

# Format display copies only; leave data preparation and row selection in the notebook.
show_table <- function(records) {
  for (column_name in names(records)) {
    if (inherits(records[[column_name]], "POSIXt")) {
      records[[column_name]] <- as.Date(records[[column_name]])
    }
  }
  records
}
