-- 04 Longitud (palabras del texto limpio) por estrellas y split.
-- Subpregunta 1: ¿escriben más los clientes descontentos?
SELECT
    split,
    stars,
    count(*)                              AS n_resenas,
    quantile_cont(n_words, 0.25)          AS p25_palabras,
    median(n_words)                       AS mediana_palabras,
    quantile_cont(n_words, 0.75)          AS p75_palabras,
    round(avg(n_words), 1)                AS media_palabras,
    max(n_words)                          AS max_palabras,
    count(*) FILTER (WHERE n_words < 10)  AS n_menos_10_palabras
FROM reviews_clean
GROUP BY split, stars
ORDER BY split, stars;
