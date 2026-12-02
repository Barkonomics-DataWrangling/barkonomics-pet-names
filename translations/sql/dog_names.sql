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

CREATE OR REPLACE TABLE license_pairs_in_date_order AS
SELECT a.name, a.sex, a.birth_year, a.breed,
       a.source_row_id AS source_row_id_a, b.source_row_id AS source_row_id_b,
       a.zipcode AS zipcode_a, b.zipcode AS zipcode_b,
       a.license_issue_date AS license_issue_date_a, b.license_issue_date AS license_issue_date_b,
       a.license_expiry_date AS license_expiry_date_a, b.license_expiry_date AS license_expiry_date_b
FROM licenses_unique a JOIN licenses_unique b
ON a.name IS NOT DISTINCT FROM b.name AND a.sex IS NOT DISTINCT FROM b.sex
AND a.birth_year IS NOT DISTINCT FROM b.birth_year AND a.breed IS NOT DISTINCT FROM b.breed
WHERE b.license_issue_date > a.license_issue_date;
CREATE OR REPLACE TABLE license_date_gaps AS
SELECT *, epoch(license_issue_date_b - license_expiry_date_a) / 86400 AS days_from_expiry,
          epoch(license_issue_date_b - license_issue_date_a) / 86400 AS days_between_issues
FROM license_pairs_in_date_order;

CREATE OR REPLACE TABLE possible_term_changes AS
SELECT * FROM license_date_gaps
WHERE zipcode_a = zipcode_b AND days_between_issues <= 14
AND month(license_expiry_date_a) = month(license_expiry_date_b)
AND day(license_expiry_date_a) = day(license_expiry_date_b)
AND year(license_expiry_date_b) > year(license_expiry_date_a);
CREATE OR REPLACE TABLE term_change_competition AS
SELECT *, count(*) OVER (PARTITION BY source_row_id_a) AS possible_replacements,
          count(*) OVER (PARTITION BY source_row_id_b) AS possible_originals
FROM possible_term_changes;
CREATE OR REPLACE TABLE accepted_term_changes AS
SELECT * FROM term_change_competition WHERE possible_replacements = 1 AND possible_originals = 1;
CREATE OR REPLACE TABLE license_pairs_after_term_changes AS
SELECT * FROM license_date_gaps
WHERE source_row_id_a NOT IN (SELECT source_row_id_a FROM accepted_term_changes)
  AND source_row_id_b NOT IN (SELECT source_row_id_a FROM accepted_term_changes);

CREATE OR REPLACE TABLE possible_same_zip_renewals AS
SELECT *, 'renewal in same ZIP' AS link_reason FROM license_pairs_after_term_changes
WHERE zipcode_a = zipcode_b AND license_expiry_date_b > license_expiry_date_a AND days_from_expiry BETWEEN -30 AND 30;
CREATE OR REPLACE TABLE possible_expiry_corrections AS
SELECT *, 'possible expiry correction' AS link_reason FROM license_pairs_after_term_changes
WHERE zipcode_a = zipcode_b AND days_between_issues <= 5 AND license_expiry_date_b != license_expiry_date_a;
-- A pair qualifying as both renewal and correction keeps the renewal explanation.
CREATE OR REPLACE TABLE same_zip_candidates AS
SELECT * FROM possible_same_zip_renewals
UNION ALL
SELECT c.* FROM possible_expiry_corrections c
WHERE NOT EXISTS (SELECT 1 FROM possible_same_zip_renewals r WHERE c.source_row_id_a=r.source_row_id_a AND c.source_row_id_b=r.source_row_id_b);
CREATE OR REPLACE TABLE same_zip_competition AS
SELECT *, count(*) OVER (PARTITION BY source_row_id_a) AS possible_successors,
          count(*) OVER (PARTITION BY source_row_id_b) AS possible_predecessors FROM same_zip_candidates;
CREATE OR REPLACE TABLE same_zip_links AS
SELECT *, possible_successors=1 AND possible_predecessors=1 AS link_accepted FROM same_zip_competition;
CREATE OR REPLACE TABLE accepted_same_zip_links AS
SELECT * FROM same_zip_links WHERE link_accepted;

CREATE OR REPLACE TABLE possible_cross_zip_renewals AS
SELECT *, 'renewal across ZIPs' AS link_reason FROM license_pairs_after_term_changes
WHERE zipcode_a != zipcode_b AND license_expiry_date_b > license_expiry_date_a AND days_from_expiry BETWEEN -7 AND 7;
CREATE OR REPLACE TABLE cross_zip_priority_review AS
SELECT *, source_row_id_a IN (SELECT source_row_id_a FROM accepted_same_zip_links)
       OR source_row_id_b IN (SELECT source_row_id_b FROM accepted_same_zip_links) AS same_zip_connection_takes_priority
FROM possible_cross_zip_renewals;
CREATE OR REPLACE TABLE remaining_cross_zip_candidates AS
SELECT * FROM cross_zip_priority_review WHERE NOT same_zip_connection_takes_priority;
CREATE OR REPLACE TABLE cross_zip_competition AS
SELECT *, count(*) OVER (PARTITION BY source_row_id_a) AS possible_successors,
          count(*) OVER (PARTITION BY source_row_id_b) AS possible_predecessors FROM remaining_cross_zip_candidates;
CREATE OR REPLACE TABLE cross_zip_links AS
SELECT *, possible_successors=1 AND possible_predecessors=1 AS link_accepted FROM cross_zip_competition;
CREATE OR REPLACE TABLE accepted_license_links AS
SELECT source_row_id_a, source_row_id_b, link_reason, link_accepted, NULL::BOOLEAN AS same_zip_connection_takes_priority FROM same_zip_links WHERE link_accepted
UNION ALL
SELECT source_row_id_a, source_row_id_b, link_reason, link_accepted, same_zip_connection_takes_priority FROM cross_zip_links WHERE link_accepted;

CREATE OR REPLACE TABLE group_assignments AS
SELECT source_row_id_a AS group_source_row, source_row_id_b AS source_row_id FROM accepted_license_links
UNION ALL
SELECT source_row_id_b AS group_source_row, source_row_id_a AS source_row_id FROM accepted_term_changes;
-- A recursive query repeats a join: start at licenses with no incoming assignment,
-- then pass that root group number to every license that receives an assignment from it.
CREATE OR REPLACE TABLE license_groups_table AS
WITH RECURSIVE group_rounds AS (
  SELECT source_row_id, source_row_id AS license_group FROM licenses_unique
  WHERE source_row_id NOT IN (SELECT source_row_id FROM group_assignments)
  UNION ALL
  SELECT assignment.source_row_id, previous.license_group
  FROM group_rounds previous JOIN group_assignments assignment
  ON assignment.group_source_row = previous.source_row_id
)
SELECT * FROM group_rounds;
CREATE OR REPLACE TABLE licenses_grouped AS
SELECT * FROM licenses_unique LEFT JOIN license_groups_table USING (source_row_id);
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
