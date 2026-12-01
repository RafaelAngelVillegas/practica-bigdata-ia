# Informe: qué rasgos del texto separan las reseñas de Yelp de 1 y 5 estrellas

Pregunta y subpreguntas: [question.md](question.md). Cada cifra sale del CSV de `results/` indicado
entre corchetes, generado por la consulta de `queries/` con el mismo número. Salvo que se diga otra
cosa, las cifras son del split **train** (650.000 reseñas, **n = 130.000 por nivel de estrellas**).

## Respuesta corta

- Las reseñas de **1 estrella** son largas, hablan menos de la comida y mucho más de conflictos
  (manager, refund, rude) y de esperas, y tienen más palabras en MAYÚSCULAS.
- Las de **5 estrellas** son las más cortas y las que más exclamaciones usan.
- Las **intermedias (2-4)**, sobre todo las de 3, son las que más matizan con «but» o «however».
- Todos los patrones se repiten en test con diferencias de menos de 1 punto porcentual.
- Dos temas, «espera» y «conflicto», solo acertaron 11 de cada 20 en la revisión manual. Sus cifras
  indican la dirección de la diferencia, no su tamaño.

## Datos y calidad

| Comprobación | train | test | Fuente |
|---|---|---|---|
| Reseñas | 650.000 | 50.000 | [00] |
| Nulos o textos vacíos | 0 | 0 | [00] |
| Reseñas por estrella | 130.000 (20 %) | 10.000 (20 %) | [01] |
| Con «\n» escrito como texto | 325.654 (50,1 %) | 25.130 (50,26 %) | [03] |
| Con comillas escapadas `\"` | 116.943 | 9.047 | [03] |
| Con saltos de línea reales | 0 | 0 | [03] |
| Con algún carácter no ASCII | 0 | 0 | [03] |

- **Balanceado a propósito.** El mismo número de reseñas por estrella: no dice nada de cuántas reseñas
  reales de Yelp son malas. Por eso todo el informe compara niveles entre sí.
- **Formato engañoso.** La mitad de las reseñas tienen el salto de línea escrito como «\» + «n». En
  279.990 reseñas de train eso pega dos palabras («great\nThe») [checks]. Sin limpiar, la búsqueda de
  «service» con límites de palabra encuentra 184.942 reseñas de train; con el texto limpio, 193.357
  [check_like_vs_regex]. Se perderían 8.415 reseñas.
- **Duplicados.** Ningún texto se repite carácter a carácter. Al normalizar (minúsculas, «\n» y
  espacios) hay 137 textos repetidos que afectan a 277 reseñas de 700.000. 24 de esos textos están
  en train y en test a la vez, y 31 aparecen con estrellas distintas [02]. Es demasiado poco para mover
  ningún porcentaje del informe, así que no se han quitado.

## 1. Longitud: escriben más los descontentos, pero no los de 1 estrella

| Estrellas | n | P25 | Mediana | P75 | Fuente |
|---|---|---|---|---|---|
| 1 | 130.000 | 57 | 109 | 198 | [04] |
| 2 | 130.000 | 64 | **117** | 201 | [04] |
| 3 | 130.000 | 59 | 108 | 184 | [04] |
| 4 | 130.000 | 50 | 94 | 165 | [04] |
| 5 | 130.000 | 40 | **75** | 136 | [04] |

La reseña mediana de 2 estrellas tiene 117 palabras y la de 5, 75 (un 36 % menos). La relación no es
lineal: las más largas son las de 2 estrellas, no las de 1. En test las medianas son 110, 116, 110, 95
y 75 [04].

Como las reseñas de 1-3 estrellas son más largas, es más probable que contengan cualquier palabra.
Por eso los temas se dan también por cada 1.000 palabras (tabla siguiente).

## 2. Temas: la comida cae en 1 estrella y los conflictos se disparan

% de reseñas que mencionan el tema [05] y apariciones por cada 1.000 palabras [09]:

| Estrellas | Servicio % | Comida % | Precio % | Espera % | Conflicto % |
|---|---|---|---|---|---|
| 1 | 49,45 | **39,44** | 24,41 | **33,92** | **20,97** |
| 2 | 50,92 | 56,26 | 32,83 | 28,75 | 8,59 |
| 3 | 45,99 | 56,22 | 33,03 | 23,12 | 3,46 |
| 4 | 44,00 | 55,01 | 29,44 | 19,91 | 1,90 |
| 5 | 43,00 | 45,02 | 24,50 | 16,17 | 1,85 |

| Estrellas | Servicio /1000 | Comida /1000 | Precio /1000 | Espera /1000 | Conflicto /1000 |
|---|---|---|---|---|---|
| 1 | 6,55 | **5,99** | 2,39 | 5,19 | 2,18 |
| 2 | 6,46 | 8,83 | 3,31 | 3,99 | 0,78 |
| 3 | 5,43 | 9,22 | 3,51 | 2,92 | 0,32 |
| 4 | 5,06 | 9,65 | 3,28 | 2,48 | 0,18 |
| 5 | 5,65 | 8,87 | 3,06 | 2,23 | 0,20 |

- **Comida.** Es el tema con menos presencia en 1 estrella, tanto en % (39,44 frente a 55-56 en 2-4)
  como por 1.000 palabras (5,99 frente a 8,8-9,7). No es un efecto de la longitud: las de 1 estrella
  son largas y aun así hablan menos de comida.
- **Conflicto.** 20,97 % en 1 estrella frente a 1,85 % en 5 (11 veces más). La revisión manual
  muestra que en 4 y 5 estrellas casi todas las menciones de «manager» no son quejas (1 de 8
  correctas) [manual_review_resumen]. La diferencia real es, por tanto, aún mayor; el tamaño exacto
  no se puede dar.
- **Espera.** Baja de forma continua: de 33,92 % (1 estrella) a 16,17 % (5). Con una precisión de
  11/20 solo es fiable la dirección.
- **Servicio.** Casi igual en todos los niveles (43-51 %): todo el mundo habla del servicio, para bien
  o para mal. El patrón no distingue el tono.
- **Precio.** Aparece más en las intermedias (2-3: ~33 %) que en las extremas (~24 %).

## 3. Intensidad: las de 5 estrellas exclaman, las de 1 gritan en mayúsculas

| Estrellas | n | Con «!» % | «!» por 1.000 palabras | Con palabra en MAYÚSCULAS % | Fuente |
|---|---|---|---|---|---|
| 1 | 130.000 | 43,01 | 10,42 | **28,55** | [06] |
| 2 | 130.000 | 31,50 | 5,18 | 19,56 | [06] |
| 3 | 130.000 | 33,11 | 5,58 | 15,55 | [06] |
| 4 | 130.000 | 49,97 | 10,57 | 15,99 | [06] |
| 5 | 130.000 | **62,08** | **18,39** | 19,34 | [06] |

Las dos medidas tienen forma de U: son más altas en los extremos que en 2-3. Las exclamaciones son
sobre todo cosa de las reseñas de 5 estrellas, y las MAYÚSCULAS, de las de 1.

## 4. Matices: las intermedias contrastan más

| Estrellas | n | Con but/however/although/though % | Por 1.000 palabras | Fuente |
|---|---|---|---|---|
| 1 | 130.000 | 54,67 | 7,33 | [07] |
| 2 | 130.000 | 73,48 | 11,38 | [07] |
| 3 | 130.000 | **77,07** | **13,38** | [07] |
| 4 | 130.000 | 62,21 | 10,59 | [07] |
| 5 | 130.000 | 42,48 | 7,35 | [07] |

Es una U invertida con el máximo en 3 estrellas, también por 1.000 palabras, así que no se debe solo
a la longitud. Encaja con que una reseña intermedia suele contar algo bueno *y* algo malo.

## 5. Validación en test

Las mismas medidas en test (n = 10.000 por estrella) frente a train (n = 130.000) [08]:

| Estrellas | Conflicto % train / test | «!» % train / test | Contraste % train / test | Servicio % train / test |
|---|---|---|---|---|
| 1 | 20,97 / 21,16 | 43,01 / 43,14 | 54,67 / 55,04 | 49,45 / 49,55 |
| 2 | 8,59 / 8,65 | 31,50 / 31,38 | 73,48 / 73,39 | 50,92 / 51,29 |
| 3 | 3,46 / 3,59 | 33,11 / 33,78 | 77,07 / 77,51 | 45,99 / 45,50 |
| 4 | 1,90 / 1,76 | 49,97 / 49,30 | 62,21 / 62,89 | 44,00 / 43,87 |
| 5 | 1,85 / 1,92 | 62,08 / 62,21 | 42,48 / 41,76 | 43,00 / 43,53 |

Ninguna diferencia llega a 1 punto, y todas las formas (U, U invertida, descenso continuo) se repiten.

## Cómo se ha comprobado cada resultado

1. **Totales que cuadran** [checks]: la suma por estrellas da 650.000 y 50.000; el n de 04, 05, 06 y 07
   coincide con 01. 15 comprobaciones, todas correctas.
2. **Recálculo en Python** [checks]: limpieza, número de palabras, exclamaciones, los cinco temas y el
   contraste se recalcularon fila a fila con Python (`re`) sobre 5.000 reseñas de train, sin usar el
   SQL. 0 filas distintas en las 9 medidas.
3. **Revisión manual** [manual_review, manual_review_resumen]: 100 fragmentos, 4 por estrella y tema.
   Precisión: servicio 20/20, comida 18/20, precio 17/20, espera 11/20, conflicto 11/20. Esta
   revisión la hizo Claude (la IA), con un criterio escrito en la columna `nota` para cada fallo.
   Conviene que la repita una persona.
4. **Versión ingenua** [check_like_vs_regex, 10]: con `LIKE '%wait%'` saldrían 138.185 reseñas de train
   frente a 62.386 con límites de palabra (2,2 veces más), por waitress (39.967 apariciones) y waiter
   (31.497). «can't wait» aparece en 6.336 reseñas que se excluyen de «espera».
5. **Reproducibilidad** [reproducibilidad]: el análisis se ejecutó dos veces. La primera en Windows,
   descargando de Hugging Face. La segunda en Linux, rehaciendo la base desde los mismos Parquet. Las
   huellas SHA-256 de 00, 01 y 03-09 son idénticas. La 02 cambió porque se amplió la consulta, y la 10
   se añadió después.

## Errores de la IA y cómo se corrigieron

| # | Error | Cómo se detectó | Qué se cambió |
|---|---|---|---|
| 1 | La skill del dataset afirmaba que había caracteres no ASCII (acentos, emojis). Era una suposición, no un dato. | La consulta 03 dio 0. En lugar de dar la consulta por mala, se comprobó por otras dos vías (`strlen(text) <> length(text)` y `LIKE '%é%'`): también 0 en las 700.000. | Se corrigió la skill: el texto es ASCII puro. |
| 2 | La consulta de duplicados solo buscaba textos idénticos y daba «0 duplicados». | `count(DISTINCT md5(lower(trim(text))))` dio menos que el total. | La consulta 02 añade el nivel normalizado (137 textos repetidos). La skill avisa de que «0 exactos» no es «0 duplicados». |
| 3 | `checks.py` anunciaba «muestra de 5.000 reseñas», pero salían menos. | El número en `results/checks.csv` no coincidía con el pedido. | En DuckDB `USING SAMPLE` se aplica antes del `WHERE`: tomaba 5.000 de train+test y luego filtraba. |
| 4 | La primera muestra para la revisión manual salió casi entera de 1 estrella. | Al leer la columna `stars` de la muestra. | Las filas están ordenadas por estrellas y la muestra de DuckDB no salía repartida. Todas las muestras usan ahora `ORDER BY hash(id, 42)`, estratificadas por estrella. Regla 11 de CLAUDE.md. |
| 5 | Los patrones de «espera» y «conflicto», escritos por la IA, cuentan «happy hour», «after hours», «waited on» o «as a salon manager». | Revisión manual: 11/20 cada uno. | No se han rehecho los patrones. Se ha bajado su peso en las conclusiones (solo dirección) y se ha añadido la regla 12 de CLAUDE.md y la lista de palabras ambiguas en la skill de método. |

## Limitaciones

- **Balanceo artificial**: no se puede decir qué proporción de reseñas reales son negativas, ni dar
  medias globales.
- **Sin metadatos**: no hay tipo de negocio, ciudad, fecha ni usuario. «Comida» mezcla restaurantes con
  otros negocios (peluquerías, hoteles, gimnasios), donde no aplica.
- **Temas por palabras clave**: miden si aparece la palabra, no el tono («great service» y «terrible
  service» cuentan igual) ni el tema expresado con otras palabras (exhaustividad no medida).
- **Mayúsculas**: el patrón cuenta cualquier palabra de 4 letras o más en mayúsculas, así que también
  cuenta siglas y nombres escritos en mayúsculas, no solo «gritos». No se ha medido cuántas son.
- **Revisión manual pequeña y hecha por la IA**: 20 fragmentos por tema, 4 por estrella. Los aciertos
  por estrella (x/4) son orientativos.
- **Asociación, no causa**: que las reseñas de 1 estrella mencionen más al manager no significa que el
  manager cause la mala nota.
- Las reseñas son de hace más de diez años y quien escribe reseñas no representa a todos los clientes.

## Qué no sé / qué conviene verificar

- El tamaño real de la diferencia en «espera» y «conflicto» con patrones mejorados (por ejemplo,
  quitando «happy hour» y «after hours», o exigiendo «rude» o «refund» y no solo «manager»).
- Si los resultados cambian al separar restaurantes del resto. Este dataset no lo permite.
- Una revisión manual hecha por una persona, y más grande, para confirmar las precisiones.
