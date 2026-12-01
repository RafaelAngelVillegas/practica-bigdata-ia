-- 06 Intensidad: exclamaciones y palabras en MAYÚSCULAS, por estrellas (solo train).
-- Subpregunta 3: ¿se «grita» más en las reseñas extremas?
-- Mayúsculas = palabra de 4 o más letras todas mayúsculas (incluye siglas: ver limitaciones).
WITH rasgos AS (
    SELECT
        stars,
        n_words,
        length(text_clean) - length(replace(text_clean, '!', '')) AS n_excl,
        regexp_matches(text_clean, '\b[A-Z]{4,}\b')               AS tiene_mayus
    FROM reviews_clean
    WHERE split = 'train' AND n_words > 0
)
SELECT
    stars,
    count(*)                                               AS n_resenas,
    round(100.0 * avg((n_excl > 0)::INT), 2)               AS pct_con_exclamacion,
    round(1000.0 * sum(n_excl) / sum(n_words), 2)          AS excl_por_1000_palabras,
    round(100.0 * avg(tiene_mayus::INT), 2)                AS pct_con_palabra_mayus
FROM rasgos
GROUP BY stars
ORDER BY stars;
