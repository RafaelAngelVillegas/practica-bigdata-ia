# Proyecto: qué rasgos del texto separan las reseñas de Yelp de 1 y 5 estrellas

La pregunta y las subpreguntas están en `question.md`. El informe final es `report.md`.

## Contexto
- Datos: `data/analysis.duckdb` (se crea con `uv run scripts/download_data.py`; no se sube a GitHub).
  - Tabla `reviews`: `review_id`, `split` ('train'/'test'), `label` (0-4), `stars` (1-5), `text` (original).
  - Vista `reviews_clean`: lo mismo más `text_clean`, `text_lower` y `n_words`.
- Ejecuta Python siempre con `uv run` desde la raíz del repositorio. No instales paquetes sueltos:
  si hace falta uno, añádelo a `pyproject.toml` con `uv add`.
- Antes de trabajar con el dataset, lee la skill `yelp-reviews-data`. Para medir rasgos de texto,
  sigue la skill `text-feature-analysis`.

## Reglas de trabajo (síguelas siempre)
1. **Usa `stars`, nunca `label`, en cifras y tablas.** Motivo: `label` va de 0 a 4 y «label 4» se lee
   fácilmente como «4 estrellas» cuando son 5.
2. **No estimes cuántas reseñas de Yelp son buenas o malas.** Motivo: el dataset está balanceado a
   propósito (mismo número por estrella, `results/01_reparto_estrellas.csv`); su reparto no es el real.
   Solo se comparan rasgos **entre** niveles de estrellas.
3. **Mide longitud y busca palabras sobre `text_clean`/`text_lower`, nunca sobre `text`.** Motivo: el
   texto trae los saltos de línea como los caracteres «\» + «n», que pegan palabras («great\nThe») y
   rompen el recuento de palabras y la búsqueda: la mitad de las reseñas lo tienen
   (`results/03_formato_texto.csv`) y sin limpiar se pierden reseñas que dicen «service»
   (`results/check_like_vs_regex.csv`).
4. **Busca términos con límites de palabra (`regexp_matches(text_lower, '\b(...)\b')`), nunca con
   `LIKE '%x%'`.** Motivo: `'%wait%'` encuentra waitress y waiter (mezcla espera con personal) y
   `'%but%'` encuentra butter (`results/10_falsos_positivos_like.csv`). Quita «can't wait» antes de
   buscar «wait»: expresa ganas de volver, no una espera.
5. **Cuenta reseñas, no menciones, y da n con cada cifra.** Una reseña que dice «service» tres veces
   cuenta una vez. Cada porcentaje va con su denominador (reseñas de ese nivel y split).
6. **Describe con train y valida con test; no los mezcles.** Motivo: test es una comprobación
   independiente (subpregunta 5). Ten en cuenta los textos repetidos entre splits
   (`results/02_duplicados.csv`).
7. **Longitud con mediana y percentiles 25-75, no con la media.** Motivo: hay reseñas de miles de
   palabras que arrastran la media.
8. **Correlación no es causa.** «Las reseñas de 1 estrella mencionan más al manager» no significa que
   el manager cause la mala nota. No escribas conclusiones causales.
9. **Mientras construyes, trabaja con muestra** (`uv run scripts/download_data.py --sample 20000`).
   El informe final, siempre con el dataset completo: comprueba en `results/manifest.csv` que la base
   tiene 700.000 reseñas.
10. **No inventes resultados.** Toda cifra de `report.md` sale de un CSV de `results/`, generado por una
    consulta de `queries/` con `uv run scripts/run_queries.py`. Si algo no está comprobado, dilo.
11. **Muestras con `ORDER BY hash(review_id, 42) LIMIT n`, no con `USING SAMPLE`.** Motivo: en
    DuckDB `USING SAMPLE` se aplica antes del `WHERE` (pedí 5.000 de train y salieron menos) y, como
    las filas están ordenadas por estrellas, la muestra salió casi entera de 1 estrella.
12. **Un tema no se interpreta sin revisar a mano su precisión** (`results/manual_review_resumen.csv`).
    Motivo: «espera» y «conflicto» acertaron solo 11 de 20 («happy hour», «waited on», «as a salon
    manager»). Si un tema baja de 15/20, sus cifras van al informe solo como dirección, no como tamaño.
13. **Solo lectura.** El MCP de DuckDB y los scripts de análisis abren la base en solo lectura. Solo
    `download_data.py` la escribe.

## Cómo añadir un análisis
1. Escribe la consulta en `queries/NN_nombre.sql` con un comentario de qué subpregunta responde y
   `ORDER BY` completo.
2. `uv run scripts/run_queries.py` → `results/NN_nombre.csv` y `results/manifest.csv`.
3. `uv run scripts/checks.py` tiene que terminar con 0 fallos. Si añades un rasgo nuevo, añade también su
   recálculo en Python a `checks.py`.

## Formato de respuesta
- Primero la respuesta en 2-3 líneas; después la tabla con n; después las limitaciones.
- Termina con «Qué no sé / qué conviene verificar».
