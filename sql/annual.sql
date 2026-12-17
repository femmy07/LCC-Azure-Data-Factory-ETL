-- Aggregate facts independently so joining by year cannot multiply transactions.
WITH years(y) AS (VALUES ('2022'),('2023'),('2024'),('2025'),('2026'))
SELECT y,
 (SELECT COUNT(*) FROM attendance WHERE substr(event_date,1,4)=y),
 (SELECT COUNT(*) FROM visitors WHERE substr(event_date,1,4)=y),
 (SELECT COUNT(*) FROM registrations WHERE substr(event_date,1,4)=y),
 (SELECT COALESCE(SUM(views),0) FROM digital WHERE substr(event_date,1,4)=y),
 (SELECT COALESCE(SUM(amount_pence),0) FROM finance WHERE substr(event_date,1,4)=y AND category IN ('Offering','Donation')),
 (SELECT COALESCE(SUM(amount_pence),0) FROM finance WHERE substr(event_date,1,4)=y AND category IN ('Programme cost','Operating cost'))
FROM years ORDER BY y;
