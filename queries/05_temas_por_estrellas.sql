-- 05 % de reseñas que mencionan cada tema, por estrellas (solo train).
-- Subpregunta 2: ¿de qué hablan las reseñas de 1 estrella frente a las de 5?
-- Una reseña cuenta UNA vez aunque repita la palabra. Búsqueda con límites de palabra (\b).
-- «can't wait» (ganas de volver) se quita antes de buscar «wait» (espera).
WITH marcas AS (
    SELECT
        stars,
        regexp_matches(text_lower, '\b(service|staff|waiter|waitress|waiters|waitresses|server|servers|employee|employees)\b') AS t_servicio,
        regexp_matches(text_lower, '\b(food|taste|tasty|delicious|flavor|flavour|dish|dishes|meal|meals)\b')                    AS t_comida,
        regexp_matches(text_lower, '\b(price|prices|priced|expensive|cheap|overpriced|cost|worth)\b')                           AS t_precio,
        regexp_matches(
            regexp_replace(text_lower, '\b(can''t|cant|cannot|can not) wait\b', ' ', 'g'),
            '\b(wait|waited|waiting|minutes|hour|hours)\b')                                                                    AS t_espera,
        regexp_matches(text_lower, '\b(manager|refund|rude)\b')                                                                 AS t_conflicto
    FROM reviews_clean
    WHERE split = 'train'
)
SELECT
    stars,
    count(*) AS n_resenas,
    round(100.0 * avg(t_servicio::INT), 2)  AS pct_servicio,
    round(100.0 * avg(t_comida::INT), 2)    AS pct_comida,
    round(100.0 * avg(t_precio::INT), 2)    AS pct_precio,
    round(100.0 * avg(t_espera::INT), 2)    AS pct_espera,
    round(100.0 * avg(t_conflicto::INT), 2) AS pct_conflicto
FROM marcas
GROUP BY stars
ORDER BY stars;
