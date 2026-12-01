# Pregunta de investigación

**¿Qué rasgos del texto de una reseña de Yelp distinguen a las de 1 estrella de las de 5 estrellas, y cómo se sitúan las intermedias (2-4)?**

Dataset: [Yelp/yelp_review_full](https://huggingface.co/datasets/Yelp/yelp_review_full), 650.000 reseñas de train y 50.000 de test, con su puntuación de 1 a 5 estrellas.

Como el dataset está balanceado a propósito (el mismo número de reseñas por estrella), la pregunta **no** es cuántas reseñas negativas hay en Yelp, sino cómo cambia el texto **dentro** de cada nivel de estrellas.

## Subpreguntas

1. **Longitud.** ¿Cambia el número de palabras (mediana y rango intercuartílico) según las estrellas? ¿Escriben más los clientes descontentos?
   → `queries/04_longitud_por_estrellas.sql`
2. **Temas.** ¿Qué porcentaje de reseñas de cada nivel menciona el servicio, la comida, el precio, la espera o un conflicto (manager, refund, rude)?
   → `queries/05_temas_por_estrellas.sql`
3. **Intensidad.** ¿Se usan más exclamaciones y palabras en MAYÚSCULAS en las reseñas extremas (1 y 5) que en las intermedias?
   → `queries/06_exclamaciones_mayusculas.sql`
4. **Matices.** ¿Las reseñas intermedias usan más conectores de contraste (but, however, although, though) que las extremas?
   → `queries/07_contraste.sql`
5. **Validación.** ¿Se repiten los patrones de 1-4 en el split de test, que no se usó para describirlos?
   → `queries/08_validacion_test.sql`

## Antes de responder: calidad de los datos

- Nulos, vacíos y rango de la etiqueta → `queries/00_perfil.sql`
- Reparto por estrellas (¿balanceado?) → `queries/01_reparto_estrellas.sql`
- Textos duplicados y repetidos entre train y test → `queries/02_duplicados.sql`
- Formato del texto («\n» literal, comillas escapadas) → `queries/03_formato_texto.sql`
