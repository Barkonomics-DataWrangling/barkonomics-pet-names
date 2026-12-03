-- Preserve physical CSV order when assigning source-row identifiers.
SET preserve_insertion_order = true;
CREATE OR REPLACE TABLE dogs_raw AS
SELECT row_number() OVER () AS source_row_id, *
FROM read_csv('data/raw/nyc-dogs-2024.csv', all_varchar=true, nullstr=['', 'NA']);
CREATE OR REPLACE TABLE licenses_renamed AS
SELECT source_row_id, trim(animalname) AS name, trim(animalgender) AS sex,
       CAST(animalbirth AS INTEGER) AS birth_year, trim(breedname) AS breed,
       trim(zipcode) AS zipcode, CAST(licenseissueddate AS TIMESTAMP) AS license_issue_date,
       CAST(licenseexpireddate AS TIMESTAMP) AS license_expiry_date
FROM dogs_raw;
CREATE OR REPLACE TABLE missing_by_zip AS
SELECT zipcode, count(*) AS source_license_records,
       count(*) FILTER (WHERE name IS NULL OR name IN ('UNKNOWN','NAME NOT PROVIDED','NONE','NA','.','NONAME')) AS missing_name_records,
       missing_name_records::DOUBLE / source_license_records AS missing_name_share
FROM licenses_renamed GROUP BY zipcode;
CREATE OR REPLACE TABLE named_licenses AS
SELECT * FROM licenses_renamed WHERE name IS NOT NULL AND name NOT IN ('UNKNOWN','NAME NOT PROVIDED','NONE','NA','.','NONAME');
CREATE OR REPLACE TABLE licenses_with_age AS
SELECT *, year(license_issue_date) - birth_year AS age_at_issue FROM named_licenses;
CREATE OR REPLACE TABLE usable_licenses AS
SELECT * EXCLUDE (age_at_issue) FROM licenses_with_age WHERE age_at_issue BETWEEN 0 AND 25;
CREATE OR REPLACE TABLE licenses_with_matching_names AS
SELECT * EXCLUDE (name), regexp_replace(upper(name), '[\s-]', '', 'g') AS name FROM usable_licenses;
CREATE OR REPLACE TABLE licenses_numbered_copies AS
SELECT *, row_number() OVER (
  PARTITION BY name, sex, birth_year, breed, zipcode, license_issue_date, license_expiry_date
  ORDER BY source_row_id) AS copy_number FROM licenses_with_matching_names;
CREATE OR REPLACE TABLE licenses_unique AS
SELECT * EXCLUDE (copy_number) FROM licenses_numbered_copies WHERE copy_number = 1;

CREATE OR REPLACE TABLE consecutive_licenses AS
SELECT *, lag(source_row_id) OVER sequence AS previous_source_row_id,
       lag(zipcode) OVER sequence AS previous_zipcode,
       lag(license_issue_date) OVER sequence AS previous_issue_date,
       lag(license_expiry_date) OVER sequence AS previous_expiry_date
FROM licenses_unique
WINDOW sequence AS (PARTITION BY name, sex, birth_year, breed ORDER BY license_issue_date, source_row_id);
CREATE OR REPLACE TABLE license_date_gaps AS
SELECT *, epoch(license_issue_date - previous_issue_date) / 86400 AS days_between_issues,
       epoch(license_issue_date - previous_expiry_date) / 86400 AS days_from_expiry,
       CASE WHEN zipcode IS NULL OR previous_zipcode IS NULL THEN NULL
            WHEN zipcode = previous_zipcode THEN 30 ELSE 7 END AS renewal_window_days
FROM consecutive_licenses;
CREATE OR REPLACE TABLE license_connections AS
SELECT *, CASE
 WHEN days_between_issues > 0 AND days_between_issues <= 14 AND zipcode = previous_zipcode
      AND license_expiry_date != previous_expiry_date THEN 'Closely issued expiry change'
 WHEN days_between_issues > 0 AND license_expiry_date > previous_expiry_date
      AND abs(days_from_expiry) <= renewal_window_days THEN 'Renewal'
 ELSE 'New estimated dog' END AS connection_reason
FROM license_date_gaps;
CREATE OR REPLACE TABLE group_starts AS
SELECT *, CASE WHEN connection_reason = 'New estimated dog' THEN source_row_id END AS starting_group
FROM license_connections;
CREATE OR REPLACE TABLE licenses_grouped AS
SELECT * EXCLUDE (starting_group), last_value(starting_group IGNORE NULLS) OVER (
 PARTITION BY name, sex, birth_year, breed ORDER BY license_issue_date, source_row_id
 ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS license_group
FROM group_starts;
CREATE OR REPLACE TABLE license_groups_table AS
SELECT source_row_id, license_group FROM licenses_grouped;
CREATE OR REPLACE TABLE licenses_in_group_order AS
SELECT *, row_number() OVER (PARTITION BY license_group ORDER BY license_issue_date, source_row_id) AS record_position
FROM licenses_grouped;
CREATE OR REPLACE TABLE dogs_prepared AS
SELECT source_row_id, name, sex, birth_year, breed, zipcode FROM licenses_in_group_order WHERE record_position=1;
CREATE OR REPLACE TABLE license_membership AS
SELECT original.source_row_id, grouped.license_group
FROM licenses_with_matching_names original LEFT JOIN licenses_grouped grouped
ON original.name IS NOT DISTINCT FROM grouped.name
AND original.sex IS NOT DISTINCT FROM grouped.sex
AND original.birth_year IS NOT DISTINCT FROM grouped.birth_year
AND original.breed IS NOT DISTINCT FROM grouped.breed
AND original.zipcode IS NOT DISTINCT FROM grouped.zipcode
AND original.license_issue_date IS NOT DISTINCT FROM grouped.license_issue_date
AND original.license_expiry_date IS NOT DISTINCT FROM grouped.license_expiry_date;
