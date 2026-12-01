-- 10 Palabras que encontraría LIKE '%but%' o LIKE '%wait%' sin ser «but» ni «wait» (solo train).
-- Justifica la regla 4 de CLAUDE.md: n_apariciones cuenta apariciones (no reseñas).
WITH palabras AS (
    SELECT 'but' AS termino, unnest(regexp_extract_all(text_lower, '\b\w*but\w*\b')) AS palabra
    FROM reviews_clean WHERE split = 'train'
    UNION ALL
    SELECT 'wait', unnest(regexp_extract_all(text_lower, '\b\w*wait\w*\b'))
    FROM reviews_clean WHERE split = 'train'
),
conteo AS (
    SELECT termino, palabra, count(*) AS n_apariciones,
           row_number() OVER (PARTITION BY termino ORDER BY count(*) DESC, palabra) AS puesto
    FROM palabras
    WHERE palabra <> termino
    GROUP BY termino, palabra
)
SELECT termino, puesto, palabra, n_apariciones
FROM conteo
WHERE puesto <= 10
ORDER BY termino, puesto;
