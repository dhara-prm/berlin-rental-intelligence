-- Berlin Rental Intelligence System
-- SQL Business Analysis Queries
-- Author: Dhara Parmar
-- Dataset: Inside Airbnb — Berlin, Germany (2024/2025)

-- section 1: market overview

--1.1 top-level KPIs
SELECT 
    COUNT(*)                                    AS total_listings,
    COUNT(DISTINCT neighbourhood)               AS total_neighbourhoods,
    ROUND(AVG(price_eur), 2)                    AS avg_price_per_night,
    ROUND(AVG(price_eur) * 30, 0)               AS avg_monthly_estimate,
    ROUND(MIN(price_eur), 2)                    AS min_price,
    ROUND(MAX(price_eur), 2)                    AS max_price,
    ROUND(AVG(review_scores_rating), 2)         AS avg_rating,
    ROUND(AVG(availability_365), 0)             AS avg_availability_days

FROM listings;

-- 1.2 market split by toom type
SELECT
    room_type_clean,
    COUNT(*)                                    AS listings,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS market_share_pct,
    ROUND(AVG(price_eur), 0)                    AS avg_price,
    ROUND(MEDIAN(price_eur), 0)                 AS median_price,
    ROUND(AVG(review_scores_rating), 2)         AS avg_rating
FROM listings
GROUP BY room_type_clean
ORDER BY listings DESC;


-- section 2: neighbourhood price analysis

--2.1 full neighbourhood ranking analysis
SELECT
    neighbourhood,
    COUNT(*)                                    AS total_listings,
    ROUND(AVG(price_eur), 0)                    AS avg_price,
    ROUND(MIN(price_eur), 0)                    AS min_price,
    ROUND(MAX(price_eur), 0)                    AS max_price,
    ROUND(AVG(price_eur) * 30, 0)               AS monthly_estimate,
    ROUND(AVG(review_scores_rating), 2)         AS avg_rating,
    ROUND(AVG(review_scores_location), 2)       AS avg_location_score,
    CASE
        WHEN AVG(price_eur) <= 50  THEN '🟢 Budget Friendly'
        WHEN AVG(price_eur) <= 80  THEN '🟡 Affordable'
        WHEN AVG(price_eur) <= 120 THEN '🟠 Mid-Range'
        ELSE '🔴 Premium'
    END AS price_category
FROM listings
GROUP BY neighbourhood
HAVING COUNT(*) >= 10
ORDER BY avg_price ASC;

-- 2.2 Best value neighbourhoods
-- High rating + lower price = best value

SELECT
    neighbourhood,
    ROUND(AVG(price_eur), 0)                    AS avg_price,
    ROUND(AVG(review_scores_rating), 2)         AS avg_rating,
    ROUND(AVG(review_scores_location), 2)       AS location_score,
    COUNT(*)                                    AS listings,
    ROUND(
        (1.0 - (AVG(price_eur) / MAX(AVG(price_eur)) OVER ())) * 0.4 +
        (AVG(review_scores_rating) / 5.0) * 0.4 +
        (AVG(review_scores_location) / 5.0) * 0.2,
    3) * 100                                    AS value_score
FROM listings
WHERE review_scores_rating IS NOT NULL
GROUP BY neighbourhood
HAVING COUNT(*) >= 20
ORDER BY value_score DESC
LIMIT 15;

--2.3 price per person analysis
SELECT
    neighbourhood,
    room_type_clean,
    ROUND(AVG(price_eur / accommodates), 2)     AS avg_price_per_person,
    ROUND(AVG(price_eur), 0)                    AS avg_total_price,
    ROUND(AVG(accommodates), 1)                 AS avg_capacity,
    COUNT(*)                                    AS listings
FROM listings
WHERE accommodates > 0
GROUP BY neighbourhood, room_type_clean
HAVING COUNT(*) >= 5
ORDER BY avg_price_per_person ASC
LIMIT 20;

-- section 3: affordability analysis
-- student and young professional perspective

-- 3.1 student budget analysis (private rooms under 50 EUR/Night)
SELECT
    neighbourhood,
    COUNT(*)                                    AS affordable_options,
    ROUND(AVG(price_eur), 0)                    AS avg_price,
    ROUND(AVG(price_eur) * 30, 0)               AS monthly_estimate,
    ROUND(AVG(review_scores_rating), 2)         AS avg_rating,
    ROUND(AVG(availability_365), 0)             AS avg_availability
FROM listings
WHERE room_type_clean = 'Private Room'
  AND price_eur <= 50
  AND review_scores_rating >= 4.0
GROUP BY neighbourhood
HAVING COUNT(*) >= 3
ORDER BY monthly_estimate ASC;

-- 3.2 Budget tier distribution
SELECT
    price_tier,
    COUNT(*)                                    AS listings,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS pct_of_market,
    ROUND(AVG(review_scores_rating), 2)         AS avg_rating,
    ROUND(AVG(accommodates), 1)                 AS avg_accommodates
FROM listings
WHERE price_tier IS NOT NULL
GROUP BY price_tier
ORDER BY MIN(price_eur);

-- section 4: host and quality analysis

-- 4.1 superhost vs regualr host comaprison
SELECT
    CASE WHEN host_is_superhost = 1 THEN '⭐ Superhost' ELSE 'Regular Host' END AS host_type,
    COUNT(*)                                    AS listings,
    ROUND(AVG(price_eur), 0)                    AS avg_price,
    ROUND(AVG(review_scores_rating), 2)         AS avg_rating,
    ROUND(AVG(review_scores_cleanliness), 2)    AS avg_cleanliness,
    ROUND(AVG(availability_365), 0)             AS avg_availability,
    ROUND(AVG(reviews_per_month), 2)            AS avg_reviews_per_month
FROM listings
GROUP BY host_is_superhost;

-- 4.2 top rated neighbourhoods by cleanliness
SELECT
    neighbourhood,
    ROUND(AVG(review_scores_cleanliness), 3)    AS avg_cleanliness,
    ROUND(AVG(review_scores_rating), 3)         AS avg_overall_rating,
    COUNT(*)                                    AS listings
FROM listings
WHERE review_scores_cleanliness IS NOT NULL
GROUP BY neighbourhood
HAVING COUNT(*) >= 15
ORDER BY avg_cleanliness DESC
LIMIT 10;

-- section 5: window functions: Advanced Analytics

--5.1 price ranking within each neighbourhood
SELECT
    neighbourhood,
    room_type_clean,
    price_eur,
    RANK() OVER (
        PARTITION BY neighbourhood
        ORDER BY price_eur ASC
    ) AS price_rank_in_neighbourhood,
    ROUND(AVG(price_eur) OVER (PARTITION BY neighbourhood), 0) AS neighbourhood_avg,
    ROUND(price_eur - AVG(price_eur) OVER (PARTITION BY neighbourhood), 0) AS vs_neighbourhood_avg
FROM listings
ORDER BY neighbourhood, price_rank_in_neighbourhood
LIMIT 50;


-- 5.2 Rolling Average Price (Market Trend Proxy)
-- Useful for showing price movement if data has dates
SELECT
    neighbourhood,
    price_eur,
    ROUND(AVG(price_eur) OVER (
        PARTITION BY neighbourhood
        ORDER BY price_eur
        ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
    ), 2) AS rolling_avg_5,
    ROUND(AVG(price_eur) OVER (PARTITION BY neighbourhood), 2) AS overall_neighbourhood_avg,
    NTILE(4) OVER (ORDER BY price_eur) AS price_quartile
FROM listings
WHERE neighbourhood IN (
    SELECT neighbourhood FROM listings
    GROUP BY neighbourhood
    ORDER BY COUNT(*) DESC LIMIT 5
)
ORDER BY neighbourhood, price_eur;


-- 5.3 Neighbourhood Performance vs City Average
SELECT
    neighbourhood,
    ROUND(AVG(price_eur), 0)                    AS avg_price,
    ROUND(AVG(review_scores_rating), 2)         AS avg_rating,
    COUNT(*)                                    AS listings,
    ROUND(AVG(price_eur) - AVG(AVG(price_eur)) OVER (), 0) AS price_vs_city_avg,
    ROUND(AVG(review_scores_rating) - AVG(AVG(review_scores_rating)) OVER (), 3) AS rating_vs_city_avg,
    PERCENT_RANK() OVER (ORDER BY AVG(price_eur)) AS price_percentile
FROM listings
GROUP BY neighbourhood
HAVING COUNT(*) >= 20
ORDER BY price_vs_city_avg DESC;

-- section 6: CTEs: multi step business analysis
-- 6.1 Find "Hidden Gem" Neighbourhoods
-- High rating + affordable + well-reviewed → underpriced value
WITH neighbourhood_stats AS (
    SELECT
        neighbourhood,
        COUNT(*)                                AS total_listings,
        ROUND(AVG(price_eur), 2)                AS avg_price,
        ROUND(AVG(review_scores_rating), 3)     AS avg_rating,
        ROUND(AVG(review_scores_location), 3)   AS avg_location,
        ROUND(AVG(reviews_per_month), 2)        AS avg_reviews_per_month
    FROM listings
    GROUP BY neighbourhood
    HAVING COUNT(*) >= 20
),
city_benchmarks AS (
    SELECT
        AVG(avg_price)          AS city_avg_price,
        AVG(avg_rating)         AS city_avg_rating,
        AVG(avg_reviews_per_month) AS city_avg_reviews
    FROM neighbourhood_stats
)
SELECT
    ns.neighbourhood,
    ns.total_listings,
    ns.avg_price,
    ROUND(ns.avg_price - cb.city_avg_price, 0)     AS price_vs_city,
    ns.avg_rating,
    ROUND(ns.avg_rating - cb.city_avg_rating, 3)   AS rating_vs_city,
    ns.avg_reviews_per_month,
    CASE
        WHEN ns.avg_price < cb.city_avg_price
         AND ns.avg_rating > cb.city_avg_rating
         AND ns.avg_reviews_per_month > cb.city_avg_reviews
        THEN '💎 HIDDEN GEM'
        WHEN ns.avg_price < cb.city_avg_price
         AND ns.avg_rating > cb.city_avg_rating
        THEN '🟢 Good Value'
        WHEN ns.avg_price > cb.city_avg_price
         AND ns.avg_rating > cb.city_avg_rating
        THEN '⭐ Premium Quality'
        ELSE '🟡 Average'
    END AS market_position
FROM neighbourhood_stats ns, city_benchmarks cb
ORDER BY
    CASE WHEN market_position = '💎 HIDDEN GEM' THEN 1
         WHEN market_position = '🟢 Good Value' THEN 2
         ELSE 3 END,
    ns.avg_price ASC;


-- 6.2 Student Budget Optimizer — Best Neighbourhoods by Profile
WITH student_profile AS (
    SELECT
        neighbourhood,
        COUNT(*)                                AS options,
        ROUND(AVG(price_eur), 0)                AS avg_price,
        ROUND(AVG(review_scores_rating), 2)     AS avg_rating,
        ROUND(AVG(review_scores_location), 2)   AS location_score,
        ROUND(AVG(host_is_superhost), 2)        AS superhost_ratio
    FROM listings
    WHERE room_type_clean = 'Private Room'
      AND price_eur BETWEEN 20 AND 60
      AND review_scores_rating >= 3.8
    GROUP BY neighbourhood
    HAVING COUNT(*) >= 5
),
scored AS (
    SELECT *,
        ROUND(
            (1.0 - avg_price / 60.0) * 0.35 +
            (avg_rating / 5.0) * 0.35 +
            (location_score / 5.0) * 0.20 +
            superhost_ratio * 0.10,
        3) * 100 AS student_score
    FROM student_profile
)
SELECT
    neighbourhood,
    options                                     AS affordable_listings,
    avg_price,
    avg_price * 30                              AS monthly_estimate,
    avg_rating,
    location_score,
    ROUND(student_score, 1)                     AS student_suitability_score
FROM scored
ORDER BY student_score DESC
LIMIT 10;


-- section 7: Executive summary query

SELECT 'Total Listings'         AS metric, CAST(COUNT(*) AS TEXT)                              AS value FROM listings
UNION ALL
SELECT 'Avg Price/Night',       '€' || CAST(ROUND(AVG(price_eur), 0) AS TEXT)                  FROM listings
UNION ALL
SELECT 'Avg Monthly Cost',      '€' || CAST(ROUND(AVG(price_eur) * 30, 0) AS TEXT)             FROM listings
UNION ALL
SELECT 'Neighbourhoods',        CAST(COUNT(DISTINCT neighbourhood) AS TEXT)                    FROM listings
UNION ALL
SELECT 'Avg Rating',            CAST(ROUND(AVG(review_scores_rating), 2) AS TEXT)              FROM listings
UNION ALL
SELECT 'Private Rooms Avail',   CAST(SUM(CASE WHEN room_type_clean = 'Private Room' THEN 1 ELSE 0 END) AS TEXT) FROM listings
UNION ALL
SELECT 'Budget Options (≤€40)', CAST(SUM(CASE WHEN price_eur <= 40 THEN 1 ELSE 0 END) AS TEXT) FROM listings
UNION ALL
SELECT 'Superhosts',            CAST(SUM(host_is_superhost) AS TEXT) || ' (' ||
                                CAST(ROUND(AVG(host_is_superhost)*100, 1) AS TEXT) || '%)'     FROM listings;
