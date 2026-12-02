CREATE OR REPLACE TABLE dogs_with_income AS
SELECT * FROM dogs_with_baby_name_measures LEFT JOIN zip_income USING (zipcode);
CREATE OR REPLACE TABLE dogs_for_coverage_report AS
SELECT *, CASE WHEN in_nyc IS NULL THEN 'ZIP absent from lookup' WHEN in_nyc THEN 'Selected by NYC rule' ELSE 'Outside NYC rule' END AS geographic_coverage FROM dogs_with_income;
CREATE OR REPLACE TABLE dog_income_coverage AS
SELECT geographic_coverage, income_status, count(*) AS estimated_dogs FROM dogs_for_coverage_report GROUP BY geographic_coverage, income_status;
CREATE OR REPLACE TABLE coverage_treatments AS
SELECT *, CASE WHEN geographic_coverage='ZIP absent from lookup' THEN 'Exclude: unmatched ZIP'
 WHEN geographic_coverage='Outside NYC rule' THEN 'Exclude: outside NYC rule'
 WHEN income_status='estimate' THEN 'Retain: ordinary estimate'
 WHEN income_status='$250,000 or more' THEN 'Retain: capped estimate' ELSE 'Exclude: income unavailable' END AS comparison_treatment
FROM dog_income_coverage;
CREATE OR REPLACE TABLE income_comparison_selection AS
SELECT comparison_treatment, sum(estimated_dogs) AS estimated_dogs FROM coverage_treatments GROUP BY comparison_treatment;
CREATE OR REPLACE TABLE dogs_for_income_comparison AS
SELECT * FROM dogs_with_income WHERE in_nyc AND income_status IN ('estimate','$250,000 or more');
CREATE OR REPLACE TABLE income_group_dog_counts AS
SELECT income_group, count(*) AS dogs_in_income_group FROM dogs_for_income_comparison GROUP BY income_group;
CREATE OR REPLACE TABLE dog_decade_matches AS
SELECT source_row_id, income_group, unnest(top100_decades) AS decade FROM dogs_for_income_comparison;
CREATE OR REPLACE TABLE income_group_decade_counts AS
SELECT income_group, decade, count(*) AS dogs_with_top100_name FROM dog_decade_matches GROUP BY income_group, decade;
CREATE OR REPLACE TABLE income_group_decade_shares AS
SELECT *, dogs_with_top100_name::DOUBLE / dogs_in_income_group AS share_with_top100_name
FROM income_group_decade_counts LEFT JOIN income_group_dog_counts USING (income_group);
CREATE OR REPLACE TABLE income_group_recognition_counts AS
SELECT income_group, count(*) AS dogs_in_income_group, count(*) FILTER (WHERE name_appears_in_ssa) AS dogs_with_ssa_name
FROM dogs_for_income_comparison GROUP BY income_group;
CREATE OR REPLACE TABLE income_group_recognition_shares AS
SELECT *, dogs_with_ssa_name::DOUBLE / dogs_in_income_group AS recognized_name_share FROM income_group_recognition_counts;
CREATE OR REPLACE TABLE dogs_with_average_name_year AS
SELECT source_row_id, name, income_group, average_baby_birth_year FROM dogs_for_income_comparison WHERE average_baby_birth_year IS NOT NULL;
CREATE OR REPLACE TABLE income_group_average_years AS
SELECT income_group, count(*) AS dogs_with_average_year, avg(average_baby_birth_year) AS mean_baby_birth_year,
 quantile_cont(average_baby_birth_year,0.25) AS lower_quartile_year, quantile_cont(average_baby_birth_year,0.75) AS upper_quartile_year
FROM dogs_with_average_name_year GROUP BY income_group;
CREATE OR REPLACE TABLE recognized_dog_counts AS
SELECT income_group, count(*) AS recognized_dogs FROM dogs_for_income_comparison WHERE name_appears_in_ssa GROUP BY income_group;
CREATE OR REPLACE TABLE dog_peak_decade_matches AS
SELECT source_row_id, income_group, unnest(peak_birth_count_decades) AS decade FROM dogs_for_income_comparison WHERE name_appears_in_ssa;
CREATE OR REPLACE TABLE dog_highest_rank_decade_matches AS
SELECT source_row_id, income_group, unnest(best_rank_decades) AS decade FROM dogs_for_income_comparison WHERE name_appears_in_ssa;
CREATE OR REPLACE TABLE income_decade_grid AS
SELECT * FROM recognized_dog_counts CROSS JOIN range(1880,2020,10) AS decades(decade);
CREATE OR REPLACE TABLE peak_counts AS
SELECT income_group, decade, count(*) AS matching_dogs FROM dog_peak_decade_matches GROUP BY income_group, decade;
CREATE OR REPLACE TABLE rank_counts AS
SELECT income_group, decade, count(*) AS matching_dogs FROM dog_highest_rank_decade_matches GROUP BY income_group, decade;
CREATE OR REPLACE TABLE income_peak_decade_shares AS
SELECT grid.*, coalesce(matching_dogs,0) AS matching_dogs, coalesce(matching_dogs,0)::DOUBLE / recognized_dogs AS share_of_recognized_dogs
FROM income_decade_grid grid LEFT JOIN peak_counts USING (income_group, decade);
CREATE OR REPLACE TABLE income_highest_rank_decade_shares AS
SELECT grid.*, coalesce(matching_dogs,0) AS matching_dogs, coalesce(matching_dogs,0)::DOUBLE / recognized_dogs AS share_of_recognized_dogs
FROM income_decade_grid grid LEFT JOIN rank_counts USING (income_group, decade);
CREATE OR REPLACE TABLE matches_per_dog AS
SELECT 'Peak birth-count decade' AS measure, income_group, source_row_id, count(*) AS matching_decades
FROM dog_peak_decade_matches GROUP BY income_group, source_row_id
UNION ALL
SELECT 'Highest-ranked decade' AS measure, income_group, source_row_id, count(*) AS matching_decades
FROM dog_highest_rank_decade_matches GROUP BY income_group, source_row_id;
CREATE OR REPLACE TABLE income_decade_tie_counts AS
SELECT measure, income_group, count(*) AS recognized_dogs, count(*) FILTER (WHERE matching_decades>1) AS dogs_with_ties
FROM matches_per_dog GROUP BY measure, income_group;
CREATE OR REPLACE TABLE income_decade_tie_summary AS
SELECT *, dogs_with_ties::DOUBLE / recognized_dogs AS share_with_ties FROM income_decade_tie_counts;
CREATE OR REPLACE TABLE names_behind_1920s_peak AS
SELECT name, count(*) AS dogs FROM dog_peak_decade_matches JOIN dogs_for_income_comparison USING (source_row_id)
WHERE decade=1920 GROUP BY name;
CREATE OR REPLACE TABLE area_name_years AS
SELECT zcta, income, income_status, income_group, count(*) AS recognized_dogs, avg(average_baby_birth_year) AS mean_baby_birth_year
FROM dogs_for_income_comparison WHERE name_appears_in_ssa GROUP BY zcta, income, income_status, income_group;
CREATE OR REPLACE TABLE areas_with_numeric_income AS
SELECT * FROM area_name_years WHERE income_status='estimate';
CREATE OR REPLACE TABLE areas_with_capped_income AS
SELECT * FROM area_name_years WHERE income_status='$250,000 or more';
CREATE OR REPLACE TABLE areas_for_regression AS
SELECT *, income/50000 AS income_in_50000s FROM areas_with_numeric_income;
-- Fit the equivalent individual-dog line so every recognized dog has equal weight.
CREATE OR REPLACE TABLE income_line_coefficients AS
SELECT regr_intercept(average_baby_birth_year,income/50000) AS intercept,
       regr_slope(average_baby_birth_year,income/50000) AS income_year_change_per_50000
FROM dogs_for_income_comparison WHERE name_appears_in_ssa AND income_status='estimate';
CREATE OR REPLACE TABLE income_line_values AS
SELECT areas.*, intercept + income_year_change_per_50000 * income_in_50000s AS fitted_name_year
FROM areas_for_regression areas CROSS JOIN income_line_coefficients ORDER BY income;
