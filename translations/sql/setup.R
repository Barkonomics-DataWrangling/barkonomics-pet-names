# Reuse the course connection in the assembled report; create one for a standalone preparation notebook.
if (!exists("con")) {
  con <- DBI::dbConnect(duckdb::duckdb())
}
# The course connection uses a temporary home. Reuse already installed, versioned official extensions when available.
duckdb_extension_cache <- path.expand("~/.duckdb/extensions")
if (dir.exists(duckdb_extension_cache)) {
  quoted_extension_cache <- DBI::dbQuoteString(con, duckdb_extension_cache)
  extension_cache_statement <- stringr::str_glue("SET extension_directory = {quoted_extension_cache}")
  DBI::dbExecute(con, extension_cache_statement)
}
