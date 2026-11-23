-- KapeCheck reference data. Run ONCE on a new database, AFTER the backend has been started
-- at least once (the backend creates the tables on startup).
-- Safe to run again: each insert only happens if its table is still empty.

INSERT INTO bean_types (bean_type_name)
SELECT v FROM (VALUES ('Arabica'), ('Robusta'), ('Liberica')) AS t(v)
WHERE NOT EXISTS (SELECT 1 FROM bean_types);

INSERT INTO defect_categories (defect_name)
SELECT v FROM (VALUES ('Normal'), ('Broken'), ('Discolored'), ('Insect-Damaged')) AS t(v)
WHERE NOT EXISTS (SELECT 1 FROM defect_categories);