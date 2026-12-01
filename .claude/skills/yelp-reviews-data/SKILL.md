---
name: yelp-reviews-data
description: Conocimiento del dataset Yelp/yelp_review_full (tabla reviews y vista reviews_clean): columnas, cifras de referencia, formato engañoso del texto, balanceo artificial y limitaciones. Úsala siempre que haya que consultar, contar o interpretar estas reseñas.
---

# Dataset de reseñas de Yelp (yelp_review_full)

Una fila = una reseña de un negocio en Yelp, en inglés, con su puntuación. Origen: Hugging Face
`Yelp/yelp_review_full` (subconjunto del Yelp Dataset Challenge 2015 preparado por Zhang et al., 2015,
para clasificación de texto). Se descarga con `uv run scripts/download_data.py`.

## Columnas
| Columna | Dónde | Qué es |
|---|---|---|
| `review_id` | reviews | Identificador creado por nosotros (no existe en el original). Clave única. |
| `split` | reviews | 'train' o 'test', según el fichero de origen. |
| `label` | reviews | Clase original **0-4**. No la uses en el informe. |
| `stars` | reviews | `label + 1`: estrellas de **1 a 5**. Es la que se usa. |
| `text` | reviews | Texto original, **sin limpiar** (ver trampas). |
| `text_clean` | reviews_clean | Texto con «\n» y «\"» sustituidos y espacios normalizados. |
| `text_lower` | reviews_clean | `text_clean` en minúsculas, para buscar términos. |
| `n_words` | reviews_clean | Palabras de `text_clean` (separadas por espacios). 0 si está vacío. |

No hay fecha, negocio, ciudad, categoría ni usuario: **solo texto y estrellas**.

## Cifras de referencia
Según la ficha del dataset, y comprobadas en `results/00_perfil.csv` y `results/01_reparto_estrellas.csv`:

| Dato | Valor |
|---|---|
| Reseñas de train | 650.000 (130.000 por estrella) |
| Reseñas de test | 50.000 (10.000 por estrella) |
| Total | 700.000 |
| Nulos o textos vacíos | 0 |
| Reseñas con «\n» literal | 325.654 de 650.000 en train (50,1 %) |
| Reseñas con `\"` | 116.943 de 650.000 en train |
| Mediana de palabras | de 75 (5 estrellas) a 117 (2 estrellas), en train |

Si un recuento tuyo no cuadra con esta tabla, revisa el cálculo (o si estás en la base de muestra) antes de seguir.

## Trampas conocidas
1. **Etiqueta desplazada.** `label` 0 = 1 estrella, `label` 4 = 5 estrellas. Usa `stars`.
2. **Balanceo artificial.** Cada estrella tiene el mismo número de reseñas. No sirve para decir qué
   proporción de reseñas reales son negativas, ni para medias globales de estrellas. Las cifras
   globales (de todo el dataset sin separar por estrellas) mezclan niveles en proporciones irreales.
3. **Saltos de línea falsos.** El texto trae «\n» como DOS caracteres (barra invertida + n). En DuckDB,
   `'\n'` dentro de un literal SQL también es barra + n (no un salto de línea real), así que
   `contains(text, '\n')` los encuentra. Sin limpiar, «great\nThe» cuenta como una palabra y
   `\bthe\b` no la encuentra. Usa `reviews_clean`.
4. **Comillas escapadas.** Aparece `\"` dentro del texto. `text_clean` las convierte en `"`.
5. **Textos repetidos.** No hay ningún texto idéntico carácter a carácter, pero al normalizar
   (minúsculas, «\n» y espacios) sí aparecen copias casi exactas: ver `results/02_duplicados.csv`.
   Comprueba siempre los dos niveles; «0 duplicados exactos» no significa «0 duplicados».
6. **Todo el texto es ASCII.** Ni una reseña tiene acentos, emojis ni caracteres no ASCII
   (`results/03_formato_texto.csv`, comprobado también con `strlen(text) = length(text)` en las
   700.000). El texto se normalizó al crear el dataset: «café» no aparece como tal. Las palabras con
   acento del original se perdieron o se transformaron; no busques términos con acentos.
7. **Muestra de desarrollo.** Con `--sample N` la base tiene N reseñas por split, no 700.000.
   Comprueba la primera fila de `results/manifest.csv` antes de dar cifras del informe.

## Limitaciones que deben aparecer en el informe
- Sin metadatos: no se puede separar por tipo de negocio (la «comida» solo aplica a restaurantes),
  ciudad ni año.
- Reseñas de hace más de diez años; Yelp y su forma de escribir han cambiado.
- Quien escribe reseñas no representa a todos los clientes.
- Balanceado: las comparaciones son entre niveles de estrellas, no estimaciones del total.
