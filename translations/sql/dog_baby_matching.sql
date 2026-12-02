-- Run after the dog and baby preparation SQL files in the same connection.
CREATE OR REPLACE TABLE baby_name_recognition_reference AS
SELECT name, true AS name_appears_in_ssa FROM all_distinct_baby_names;
CREATE OR REPLACE TABLE dogs_with_name_recognition AS
SELECT dogs.*, coalesce(reference.name_appears_in_ssa, false) AS name_appears_in_ssa
FROM dogs_prepared dogs LEFT JOIN baby_name_recognition_reference reference USING (name);
CREATE OR REPLACE TABLE baby_names_top100_decade_lists AS
SELECT name, list(decade ORDER BY decade) AS top100_decades FROM baby_names_top100_by_decade_prepared GROUP BY name;
CREATE OR REPLACE TABLE dogs_with_top100_decades AS
SELECT * FROM dogs_with_name_recognition LEFT JOIN baby_names_top100_decade_lists USING (name);
CREATE OR REPLACE TABLE baby_names_peak_decade_lists AS
SELECT name, list(peak_birth_count_decade ORDER BY peak_birth_count_decade) AS peak_birth_count_decades
FROM baby_names_peak_birth_count_decade GROUP BY name;
CREATE OR REPLACE TABLE dogs_with_peak_decades AS
SELECT * FROM dogs_with_top100_decades LEFT JOIN baby_names_peak_decade_lists USING (name);
CREATE OR REPLACE TABLE baby_names_best_rank_decade_lists AS
SELECT name, list(decade ORDER BY decade) AS best_rank_decades FROM baby_names_best_rank_decade GROUP BY name;
CREATE OR REPLACE TABLE dogs_with_ranked_decades AS
SELECT * FROM dogs_with_peak_decades LEFT JOIN baby_names_best_rank_decade_lists USING (name);
CREATE OR REPLACE TABLE dogs_with_baby_name_measures AS
SELECT dogs.*, reference.average_birth_year AS average_baby_birth_year
FROM dogs_with_ranked_decades dogs LEFT JOIN baby_names_average_birth_year reference USING (name);
