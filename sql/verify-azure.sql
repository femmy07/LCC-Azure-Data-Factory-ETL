SELECT 'departments' AS dataset, COUNT_BIG(*) AS stored FROM dbo.departments
UNION ALL
SELECT 'members' AS dataset, COUNT_BIG(*) AS stored FROM dbo.members
UNION ALL
SELECT 'attendance' AS dataset, COUNT_BIG(*) AS stored FROM dbo.attendance
UNION ALL
SELECT 'finance' AS dataset, COUNT_BIG(*) AS stored FROM dbo.finance
UNION ALL
SELECT 'visitors' AS dataset, COUNT_BIG(*) AS stored FROM dbo.visitors
UNION ALL
SELECT 'workers' AS dataset, COUNT_BIG(*) AS stored FROM dbo.workers
UNION ALL
SELECT 'digital' AS dataset, COUNT_BIG(*) AS stored FROM dbo.digital
UNION ALL
SELECT 'registrations' AS dataset, COUNT_BIG(*) AS stored FROM dbo.registrations
UNION ALL
SELECT 'assets' AS dataset, COUNT_BIG(*) AS stored FROM dbo.assets;
SELECT YEAR(event_date) AS activity_year,
 SUM(CASE WHEN category IN ('Offering','Donation') THEN amount_pence ELSE 0 END) AS income_pence,
 SUM(CASE WHEN category IN ('Programme cost','Operating cost') THEN amount_pence ELSE 0 END) AS cost_pence
FROM dbo.finance GROUP BY YEAR(event_date) ORDER BY activity_year;
