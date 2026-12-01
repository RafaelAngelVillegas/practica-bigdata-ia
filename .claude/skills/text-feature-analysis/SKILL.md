---
name: text-feature-analysis
description: Método para medir rasgos de texto libre (longitud, temas por palabras clave, exclamaciones, mayúsculas, conectores) por grupo en cientos de miles de filas con DuckDB, y comprobar que la medida es correcta. Úsala al comparar cómo escriben distintos grupos o al buscar términos en una columna de texto.
---

# Medir rasgos de texto por grupo, y comprobarlos

## Método
1. **Limpia antes de medir.** Mira primero el formato real del texto (`queries/03_formato_texto.sql`):
   escapes literales, saltos de línea, mayúsculas, caracteres no ASCII. Mide siempre sobre la versión
   limpia (`reviews_clean`).
2. **Define cada rasgo como una regla escrita** y guárdala en `queries/`. Un tema = una lista cerrada de
   palabras en una expresión regular:
   ```sql
   regexp_matches(text_lower, '\b(service|staff|waiter|waitress)\b')
   ```
   - `\b` (límite de palabra) evita falsos positivos de subcadenas: `LIKE '%wait%'` cuenta «waiter».
   - En DuckDB 1.5.6 las expresiones son RE2: no hay lookbehind. Para excluir una expresión
     («can't wait»), bórrala antes con `regexp_replace(..., 'g')` y busca después.
   - La comilla simple dentro del SQL se escribe doble: `'can''t'`.
3. **Cuenta reseñas, no menciones.** `avg(regexp_matches(...)::INT)` da el % de reseñas con el rasgo.
   Si quieres intensidad, da además una tasa por 1.000 palabras (`sum(ocurrencias) / sum(n_words)`),
   que no depende de lo larga que sea cada reseña.
4. **Controla la longitud.** Una reseña más larga tiene más probabilidad de contener cualquier palabra.
   Si un grupo escribe más, «% de reseñas que mencionan X» sube solo por eso: compara también la tasa
   por 1.000 palabras antes de concluir.
5. **Longitudes con cuantiles:** `median(n_words)`, `quantile_cont(n_words, 0.25/0.75)`, junto a `count(*)`.
6. **Describe en un subconjunto y valida en otro** (train → test). Si una diferencia no se repite en
   test, no es un resultado.

## Comprobar que la medida es correcta
- **Recalcula en otro lenguaje.** `scripts/checks.py` recalcula en Python, fila a fila, cada rasgo del
  SQL sobre una muestra fija (semilla 42) y cuenta las filas que no coinciden. Debe dar 0.
  Si da más, mira esas filas: suele ser un espacio raro o un carácter no ASCII.
- **Cuadra totales.** La suma de n por grupo tiene que ser el total del split.
- **Revisa a mano la precisión.** `scripts/sample_manual_review.py` saca 20 fragmentos por tema
  (4 por estrella); marca si de verdad hablan de ese tema y resume con
  `scripts/summarize_manual_review.py`. Da el resultado como «x de 20 correctos» en el informe.
  Mira la precisión **por estrella**: si los falsos positivos se concentran en un nivel, la
  diferencia entre niveles queda deformada (p. ej. «manager» en reseñas de 5 estrellas casi
  nunca es una queja).
- **Palabras ambiguas comprobadas en este proyecto:** «hour(s)» (happy hour, after hours),
  «waited on» (= atendido), «cheap» (= mala calidad), «worth» (not worth the annoyance),
  «manager» (puesto de quien escribe). Revísalas antes de usarlas en otro tema.
- **Muestras:** `ORDER BY hash(id, semilla) LIMIT n`, estratificada con
  `row_number() OVER (PARTITION BY grupo ORDER BY hash(...))`. No uses `USING SAMPLE` con `WHERE`:
  DuckDB muestrea antes de filtrar, y con filas ordenadas la muestra puede salir sesgada.
  La revisión mide la precisión, no la exhaustividad: las reseñas que hablan del tema con otras
  palabras («the guy at the counter») no aparecen.
- **Compara con la versión ingenua.** `results/check_like_vs_regex.csv` muestra cuánto cambiaría el
  resultado con `LIKE`: es la prueba de por qué la regla existe.

## Antes de dar una cifra
- ¿Sobre cuántas reseñas (n), de qué split y de qué nivel de estrellas?
- ¿% de reseñas o tasa por 1.000 palabras? Dilo.
- ¿La diferencia se repite en test?
- ¿Podría explicarse solo por la longitud?
