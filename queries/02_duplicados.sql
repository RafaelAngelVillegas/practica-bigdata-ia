-- 02 Textos repetidos dentro de cada split y entre train y test.
-- Responde: ¿cuántas reseñas tienen el texto igual que otra?
-- Dos niveles: idéntico carácter a carácter, y tras normalizar
-- (minúsculas, «\n» literal y espacios), que detecta copias casi exactas.
WITH textos AS (
    SELECT
        split,
        stars,
        text,
        trim(regexp_replace(lower(replace(text, '\n', ' ')), '\s+', ' ', 'g')) AS text_norm
    FROM reviews
),
exacto AS (
    SELECT
        text,
        count(*) FILTER (WHERE split = 'train') AS n_train,
        count(*) FILTER (WHERE split = 'test')  AS n_test,
        count(DISTINCT stars)                   AS n_estrellas_distintas
    FROM textos
    GROUP BY text
),
normalizado AS (
    SELECT
        text_norm,
        count(*)              AS n,
        count(DISTINCT split) AS n_splits,
        count(DISTINCT stars) AS n_estrellas_distintas
    FROM textos
    GROUP BY text_norm
)
SELECT 'exacto: repetidos dentro de train' AS caso,
       count(*) AS n_textos, coalesce(sum(n_train), 0) AS n_resenas_afectadas
FROM exacto WHERE n_train > 1
UNION ALL
SELECT 'exacto: repetidos dentro de test', count(*), coalesce(sum(n_test), 0)
FROM exacto WHERE n_test > 1
UNION ALL
SELECT 'exacto: presentes en train y en test', count(*), coalesce(sum(n_train + n_test), 0)
FROM exacto WHERE n_train > 0 AND n_test > 0
UNION ALL
SELECT 'normalizado: repetidos (cualquier split)', count(*), coalesce(sum(n), 0)
FROM normalizado WHERE n > 1
UNION ALL
SELECT 'normalizado: presentes en train y en test', count(*), coalesce(sum(n), 0)
FROM normalizado WHERE n > 1 AND n_splits = 2
UNION ALL
SELECT 'normalizado: mismo texto con estrellas distintas', count(*), coalesce(sum(n), 0)
FROM normalizado WHERE n > 1 AND n_estrellas_distintas > 1
ORDER BY caso;
