-- One row per outlet. Convert blanks before aggregating. Preserve true zero votes.
CREATE TABLE outlets (
  Outlet INTEGER PRIMARY KEY, Country TEXT NOT NULL, City TEXT NOT NULL,
  Cuisine TEXT NOT NULL, Rating REAL CHECK (Rating > 0 AND Rating <= 5),
  Delivery INTEGER NOT NULL CHECK (Delivery IN (0,1)),
  Tier INTEGER NOT NULL CHECK (Tier BETWEEN 1 AND 4),
  Cost INTEGER CHECK (Cost > 0), Votes INTEGER NOT NULL CHECK (Votes >= 0)
) STRICT;

INSERT INTO outlets
SELECT DISTINCT Outlet, TRIM(Country), TRIM(City), COALESCE(NULLIF(TRIM(Cuisine),''),'Unknown'),
       NULLIF(Rating,''), Delivery, Tier, NULLIF(Cost,''), Votes
FROM staging;

CREATE VIEW markets AS
SELECT Country, COUNT(*) AS outlets, COUNT(Rating) AS rated,
       ROUND(AVG(Rating),3) AS stars, ROUND(AVG(Delivery)*100,2) AS delivery_pct,
       COUNT(Cost) AS priced, ROUND(AVG(Cost),2) AS mean_local_cost
FROM outlets GROUP BY Country;

CREATE VIEW cities AS
SELECT Country,City,COUNT(*) AS outlets,COUNT(Rating) AS rated,
       ROUND(AVG(Rating),3) AS stars,SUM(Votes) AS votes,
       ROUND(AVG(Delivery)*100,2) AS delivery_pct
FROM outlets GROUP BY Country, City;

CREATE VIEW cuisines AS
WITH totals AS (
 SELECT Country,Cuisine,COUNT(*) AS outlets, SUM(Votes) AS votes
 FROM outlets WHERE Cuisine != 'Unknown' GROUP BY Country,Cuisine
)
SELECT *, DENSE_RANK() OVER(PARTITION BY Country ORDER BY outlets DESC) AS position
FROM totals;

CREATE VIEW prices AS
SELECT Country,Tier,COUNT(*) AS outlets,COUNT(Cost) AS priced,
       MIN(Cost) AS min_local,ROUND(AVG(Cost),2) AS mean_local,MAX(Cost) AS max_local,
       ROUND(AVG(Rating),3) AS stars
FROM outlets GROUP BY Country,Tier;


-- Compact Excel source. Keep sums and denominators to avoid averages of averages.
CREATE VIEW segments AS
SELECT Country,City,Tier,COUNT(*) AS outlets,COUNT(Rating) AS rated,
       ROUND(SUM(COALESCE(Rating,0)),2) AS stars_total,SUM(Delivery) AS delivery,
       COUNT(Cost) AS priced,SUM(COALESCE(Cost,0)) AS local_total,SUM(Votes) AS votes
FROM outlets GROUP BY Country,City,Tier;
