-- 09 Temas como tasa por 1.000 palabras, por estrellas (solo train).
-- Complementa a 05: si un nivel escribe más, su % de reseñas que mencionan un tema sube
-- solo por la longitud. La tasa por 1.000 palabras no depende de la longitud.
WITH ocurrencias AS (
    SELECT
        stars,
        n_words,
        len(regexp_extract_all(text_lower, '\b(service|staff|waiter|waitress|waiters|waitresses|server|servers|employee|employees)\b')) AS o_servicio,
        len(regexp_extract_all(text_lower, '\b(food|taste|tasty|delicious|flavor|flavour|dish|dishes|meal|meals)\b'))                    AS o_comida,
        len(regexp_extract_all(text_lower, '\b(price|prices|priced|expensive|cheap|overpriced|cost|worth)\b'))                           AS o_precio,
        len(regexp_extract_all(
            regexp_replace(text_lower, '\b(can''t|cant|cannot|can not) wait\b', ' ', 'g'),
            '\b(wait|waited|waiting|minutes|hour|hours)\b'))                                                                            AS o_espera,
        len(regexp_extract_all(text_lower, '\b(manager|refund|rude)\b'))                                                                 AS o_conflicto
    FROM reviews_clean
    WHERE split = 'train' AND n_words > 0
)
SELECT
    stars,
    count(*)     AS n_resenas,
    sum(n_words) AS n_palabras,
    round(1000.0 * sum(o_servicio)  / sum(n_words), 2) AS servicio_por_1000,
    round(1000.0 * sum(o_comida)    / sum(n_words), 2) AS comida_por_1000,
    round(1000.0 * sum(o_precio)    / sum(n_words), 2) AS precio_por_1000,
    round(1000.0 * sum(o_espera)    / sum(n_words), 2) AS espera_por_1000,
    round(1000.0 * sum(o_conflicto) / sum(n_words), 2) AS conflicto_por_1000
FROM ocurrencias
GROUP BY stars
ORDER BY stars;
