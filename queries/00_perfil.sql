-- 00 Perfil básico por split: filas, nulos, textos vacíos y rango de label.
-- Responde: ¿están completos los datos y la etiqueta tiene el rango esperado (0-4)?
SELECT
    split,
    count(*)                                   AS n_resenas,
    count(*) FILTER (WHERE text IS NULL)       AS n_text_null,
    count(*) FILTER (WHERE trim(text) = '')    AS n_text_vacio,
    count(*) FILTER (WHERE label IS NULL)      AS n_label_null,
    min(label)                                 AS label_min,
    max(label)                                 AS label_max,
    count(DISTINCT label)                      AS n_labels_distintos
FROM reviews
GROUP BY split
ORDER BY split;
