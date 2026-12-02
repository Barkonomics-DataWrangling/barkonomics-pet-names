-- Install the official excel extension once if needed before running this file.
LOAD excel;
CREATE OR REPLACE TABLE zip_crosswalk AS
SELECT ZIP_CODE AS zipcode, PO_NAME AS post_office, STATE AS state, nullif(trim(ZCTA), '') AS zcta, ZIP_JOIN_TYPE AS zip_join_type
FROM read_xlsx('data/raw/ZIPCodetoZCTACrosswalk2024UDS.xlsx', sheet='ZiptoZCTA', all_varchar=true);
CREATE OR REPLACE TABLE nyc_prefixes AS
SELECT * FROM (VALUES ('100','Manhattan'),('101','Manhattan'),('102','Manhattan'),
 ('103','Staten Island'),('104','Bronx'),('111','Queens'),('112','Brooklyn'),
 ('113','Queens'),('114','Queens'),('116','Queens')) AS prefixes(zip_prefix, borough);
CREATE OR REPLACE TABLE zip_with_boroughs AS
SELECT crosswalk.*, CASE WHEN zipcode IN ('11004','11005') THEN 'Queens' ELSE borough END AS borough
FROM zip_crosswalk crosswalk LEFT JOIN nyc_prefixes ON substr(zipcode, 1, 3)=zip_prefix;
CREATE OR REPLACE TABLE zip_areas AS
SELECT *, borough IS NOT NULL AS in_nyc FROM zip_with_boroughs;

-- Expand the saved JSON grid. Row zero supplies the column headings.
CREATE OR REPLACE TABLE income_json_rows AS
SELECT CAST(entry.key AS INTEGER) AS row_position, entry.value AS fields
FROM read_json_objects('data/raw/acs5_2024_b19013_zcta.json', format='unstructured') source,
     json_each(source.json) entry;
CREATE OR REPLACE TABLE income_json_headers AS
SELECT CAST(heading.key AS INTEGER) AS column_position, json_extract_string(heading.value, '$') AS column_name
FROM income_json_rows, json_each(fields) heading WHERE row_position=0;
CREATE OR REPLACE TABLE income_json_cells AS
SELECT row_position, headers.column_name, json_extract_string(cell.value, '$') AS field_value
FROM income_json_rows, json_each(fields) cell
JOIN income_json_headers headers ON CAST(cell.key AS INTEGER)=headers.column_position
WHERE row_position>0;
CREATE OR REPLACE TABLE income_fields AS
SELECT row_position,
 max(field_value) FILTER (WHERE column_name='zip code tabulation area') AS zcta,
 max(field_value) FILTER (WHERE column_name='B19013_001E') AS income,
 max(field_value) FILTER (WHERE column_name='B19013_001M') AS income_margin_of_error
FROM income_json_cells GROUP BY row_position;
CREATE OR REPLACE TABLE income_numbers AS
SELECT zcta, CAST(income AS DOUBLE) AS income, CAST(income_margin_of_error AS DOUBLE) AS income_margin_of_error FROM income_fields;
CREATE OR REPLACE TABLE income_with_status AS
SELECT *, CASE WHEN income<0 THEN 'no estimate' WHEN income=250001 THEN '$250,000 or more' ELSE 'estimate' END AS income_status FROM income_numbers;
CREATE OR REPLACE TABLE income_clean AS
SELECT zcta, CASE WHEN income_status='estimate' THEN income END AS income,
 CASE WHEN income_margin_of_error>=0 THEN income_margin_of_error END AS income_margin_of_error, income_status
FROM income_with_status;
CREATE OR REPLACE TABLE income_with_precision AS
SELECT *, (income_margin_of_error / 1.645) / income AS income_cv FROM income_clean;
CREATE OR REPLACE TABLE area_income AS
SELECT *, CASE WHEN income_cv IS NULL THEN 'cannot calculate' WHEN income_cv<0.15 THEN 'reliable'
 WHEN income_cv<0.30 THEN 'use with care' ELSE 'unreliable' END AS income_reliability FROM income_with_precision;
CREATE OR REPLACE TABLE area_income_grouped AS
SELECT *, CASE WHEN income_status='$250,000 or more' THEN '$150,000 or more'
 WHEN income<50000 THEN 'Under $50,000' WHEN income<100000 THEN '$50,000–under $100,000'
 WHEN income<150000 THEN '$100,000–under $150,000' WHEN income>=150000 THEN '$150,000 or more' END AS income_group
FROM area_income;
CREATE OR REPLACE TABLE zip_income AS
SELECT zipcode, zcta, borough, in_nyc, income, income_margin_of_error, income_status, income_group, income_cv, income_reliability
FROM zip_areas LEFT JOIN area_income_grouped USING (zcta);
