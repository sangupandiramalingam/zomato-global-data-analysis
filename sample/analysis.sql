-- Keep unrated outlets in delivery coverage and exclude them from rating means.
CREATE VIEW listings AS
SELECT outlet_id, country, city, cuisine, NULLIF(rating, 0) AS rating, delivery
FROM outlets;

CREATE VIEW markets AS
SELECT country, COUNT(*) AS outlets, COUNT(rating) AS rated,
       ROUND(AVG(rating), 2) AS mean_rating,
       ROUND(100.0 * AVG(delivery), 1) AS delivery_pct
FROM listings
GROUP BY country;

-- Return all joint leaders. Compare counts within each country.
CREATE VIEW leading_cuisines AS
WITH counts AS (
    SELECT country, cuisine, COUNT(*) AS outlets
    FROM listings GROUP BY country, cuisine
), ranked AS (
    SELECT *, DENSE_RANK() OVER (PARTITION BY country ORDER BY outlets DESC) AS position
    FROM counts
)
SELECT country, cuisine, outlets FROM ranked WHERE position = 1;

-- Pairs under two ratings are too sparse even for this demo.
CREATE VIEW city_ratings AS
SELECT country, city, COUNT(rating) AS rated, ROUND(AVG(rating), 2) AS mean_rating
FROM listings GROUP BY country, city HAVING COUNT(rating) >= 2;
