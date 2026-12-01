-- 08 Validación: las métricas clave de 04-07 calculadas en train y en test por separado.
-- Subpregunta 5: ¿se repiten los patrones en datos que no se usaron para describirlos?
SELECT
    split,
    stars,
    count(*) AS n_resenas,
    median(n_words) AS mediana_palabras,
    round(100.0 * avg(regexp_matches(text_lower, '\b(service|staff|waiter|waitress|waiters|waitresses|server|servers|employee|employees)\b')::INT), 2) AS pct_servicio,
    round(100.0 * avg(regexp_matches(text_lower, '\b(manager|refund|rude)\b')::INT), 2) AS pct_conflicto,
    round(100.0 * avg(contains(text_clean, '!')::INT), 2) AS pct_con_exclamacion,
    round(100.0 * avg(regexp_matches(text_lower, '\b(but|however|although|though)\b')::INT), 2) AS pct_con_contraste
FROM reviews_clean
WHERE n_words > 0
GROUP BY split, stars
ORDER BY split DESC, stars;
