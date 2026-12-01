-- 01 Reseñas por estrellas y split (stars = label + 1).
-- Responde: ¿está el dataset balanceado? Si lo está, NO refleja el reparto real de Yelp.
SELECT
    split,
    stars,
    count(*) AS n_resenas,
    round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY split), 2) AS pct_del_split
FROM reviews
GROUP BY split, stars
ORDER BY split, stars;
