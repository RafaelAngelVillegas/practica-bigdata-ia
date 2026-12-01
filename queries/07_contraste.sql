-- 07 Conectores de contraste (but, however, although, though) por estrellas (solo train).
-- Subpregunta 4: ¿las reseñas intermedias (2-4) matizan más que las extremas?
SELECT
    stars,
    count(*) AS n_resenas,
    round(100.0 * avg(regexp_matches(text_lower, '\b(but|however|although|though)\b')::INT), 2) AS pct_con_contraste,
    round(1000.0 * sum(len(regexp_extract_all(text_lower, '\b(but|however|although|though)\b')))
          / sum(n_words), 2) AS contraste_por_1000_palabras
FROM reviews_clean
WHERE split = 'train' AND n_words > 0
GROUP BY stars
ORDER BY stars;
