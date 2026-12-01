-- 03 Formato del texto: saltos de línea escritos como «\n», comillas «\"»,
-- saltos de línea reales y caracteres no ASCII.
-- Responde: ¿hay que limpiar el texto antes de contar palabras o buscar términos?
SELECT
    split,
    count(*)                                                   AS n_resenas,
    count(*) FILTER (WHERE contains(text, '\n'))               AS n_con_barra_n_literal,
    round(100.0 * count(*) FILTER (WHERE contains(text, '\n')) / count(*), 2) AS pct_con_barra_n_literal,
    count(*) FILTER (WHERE contains(text, '\"'))               AS n_con_comilla_escapada,
    count(*) FILTER (WHERE contains(text, chr(10)))            AS n_con_salto_real,
    count(*) FILTER (WHERE regexp_matches(text, '[^\x00-\x7F]')) AS n_con_no_ascii
FROM reviews
GROUP BY split
ORDER BY split;
