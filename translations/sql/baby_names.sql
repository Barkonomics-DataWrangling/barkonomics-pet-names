-- Run with DuckDB from the repository root. Restrict the saved files to complete decades.
CREATE OR REPLACE TABLE ssa_raw AS
SELECT name, sex, births, filename AS source_file
FROM read_csv('data/raw/ssa/yob*.txt', header = false,
              columns = {'name': 'VARCHAR', 'sex': 'VARCHAR', 'births': 'BIGINT'},
              filename = true)
WHERE regexp_extract(filename, 'yob([0-9]{4})', 1) BETWEEN '1880' AND '2019';

CREATE OR REPLACE TABLE ssa_with_year_text AS
SELECT *, regexp_extract(source_file, 'yob([0-9]{4})', 1) AS year_text FROM ssa_raw;
CREATE OR REPLACE TABLE ssa_with_years AS
SELECT name, sex, births, CAST(year_text AS INTEGER) AS year FROM ssa_with_year_text;
CREATE OR REPLACE TABLE ssa_with_decades AS
SELECT name, sex, year, (year // 10) * 10 AS decade, births FROM ssa_with_years;
CREATE OR REPLACE TABLE baby_names_uppercase AS
SELECT upper(name) AS name, sex, year, decade, births FROM ssa_with_decades;
CREATE OR REPLACE TABLE baby_names_yearly_prepared AS
SELECT regexp_replace(name, '[\s-]', '', 'g') AS name, sex, year, decade, births FROM baby_names_uppercase;

CREATE OR REPLACE TABLE ssa_decade_counts AS
SELECT name, decade, SUM(births) AS births
FROM baby_names_yearly_prepared GROUP BY name, decade;
CREATE OR REPLACE TABLE baby_names_rank_by_decade_prepared AS
SELECT *, ROW_NUMBER() OVER (PARTITION BY decade ORDER BY births DESC, name ASC) AS rank
FROM ssa_decade_counts;
CREATE OR REPLACE TABLE baby_names_top100_by_decade_prepared AS
SELECT decade, name FROM baby_names_rank_by_decade_prepared WHERE rank <= 100;
CREATE OR REPLACE TABLE all_distinct_baby_names AS
SELECT DISTINCT name FROM baby_names_yearly_prepared;

-- Join on the maximum/minimum as well as name: all tied decades survive.
CREATE OR REPLACE TABLE baby_name_peak_counts AS
SELECT name, MAX(births) AS births FROM ssa_decade_counts GROUP BY name;
CREATE OR REPLACE TABLE baby_names_peak_birth_count_decade AS
SELECT name, decade AS peak_birth_count_decade, births AS peak_birth_count
FROM ssa_decade_counts JOIN baby_name_peak_counts USING (name, births);
CREATE OR REPLACE TABLE baby_name_highest_ranks AS
SELECT name, MIN(rank) AS rank FROM baby_names_rank_by_decade_prepared GROUP BY name;
CREATE OR REPLACE TABLE baby_names_best_rank_decade AS
SELECT name, decade, rank FROM baby_names_rank_by_decade_prepared
JOIN baby_name_highest_ranks USING (name, rank);

CREATE OR REPLACE TABLE baby_names_weighted_years AS
SELECT *, year * births AS birth_year_total FROM baby_names_yearly_prepared;
CREATE OR REPLACE TABLE baby_names_year_totals AS
SELECT name, SUM(birth_year_total) AS birth_year_total, SUM(births) AS total_births
FROM baby_names_weighted_years GROUP BY name;
CREATE OR REPLACE TABLE baby_names_average_birth_year AS
SELECT name, birth_year_total / total_births AS average_birth_year FROM baby_names_year_totals;
