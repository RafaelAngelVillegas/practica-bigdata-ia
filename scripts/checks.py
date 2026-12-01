"""
Comprobaciones independientes de los resultados. Ejecutar DESPUÉS de run_queries.py.

1. Totales que cuadran entre resultados (00, 01, 04, 05, 06, 07).
2. Recálculo en Python, fila a fila, de los rasgos que calcula el SQL
   (palabras, temas, exclamaciones, contraste) sobre una muestra fija de train
   (5.000 reseñas elegidas con hash(review_id, 42)).
3. Por qué no se usa LIKE: recuento con LIKE '%x%' frente a límites de palabra.
4. Efecto de la limpieza del texto y de excluir «can't wait».

Salida: results/checks.csv y results/check_like_vs_regex.csv

    uv run scripts/checks.py
"""

import csv
import re
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import CLEAN_VIEW, DATABASE_PATH, RESULTS_DIR, SEED, TABLE

SAMPLE_ROWS = 5000

# Los mismos patrones que en queries/05-07, reescritos en Python a mano.
PATTERNS = {
    "servicio": r"\b(service|staff|waiter|waitress|waiters|waitresses|server|servers|employee|employees)\b",
    "comida": r"\b(food|taste|tasty|delicious|flavor|flavour|dish|dishes|meal|meals)\b",
    "precio": r"\b(price|prices|priced|expensive|cheap|overpriced|cost|worth)\b",
    "conflicto": r"\b(manager|refund|rude)\b",
    "contraste": r"\b(but|however|although|though)\b",
}
CANT_WAIT = r"\b(can't|cant|cannot|can not) wait\b"
ESPERA = r"\b(wait|waited|waiting|minutes|hour|hours)\b"


def read_csv(name):
    with (RESULTS_DIR / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def python_clean(text):
    text = text.replace("\\n", " ").replace('\\"', '"')
    return re.sub(r"\s+", " ", text).strip()


def main():
    checks = []

    def check(name, expected, obtained):
        checks.append((name, expected, obtained, "OK" if expected == obtained else "FALLA"))

    # 1. Totales que cuadran
    perfil = {r["split"]: int(r["n_resenas"]) for r in read_csv("00_perfil.csv")}
    reparto = read_csv("01_reparto_estrellas.csv")
    for split, n in perfil.items():
        check(f"01 suma por estrellas = total {split}", n,
              sum(int(r["n_resenas"]) for r in reparto if r["split"] == split))
    longitud = read_csv("04_longitud_por_estrellas.csv")
    for r in reparto:
        match = [x for x in longitud if x["split"] == r["split"] and x["stars"] == r["stars"]]
        check(f"04 n = 01 n ({r['split']}, {r['stars']}*)", int(r["n_resenas"]), int(match[0]["n_resenas"]))
    check("05 suma n = total train", perfil["train"],
          sum(int(r["n_resenas"]) for r in read_csv("05_temas_por_estrellas.csv")))

    with duckdb.connect(str(DATABASE_PATH), read_only=True) as con:
        train_no_vacias = con.sql(
            f"SELECT count(*) FROM {CLEAN_VIEW} WHERE split = 'train' AND n_words > 0").fetchall()[0][0]
        for name in ("06_exclamaciones_mayusculas.csv", "07_contraste.csv"):
            check(f"{name[:2]} suma n = train sin textos vacíos", train_no_vacias,
                  sum(int(r["n_resenas"]) for r in read_csv(name)))

        # 2. Recálculo en Python sobre una muestra fija
        sample = con.sql(f"""
            SELECT review_id, text, text_clean, n_words,
                   length(text_clean) - length(replace(text_clean, '!', '')) AS n_excl,
                   {", ".join(f"regexp_matches(text_lower, '{p}') AS {k}" for k, p in PATTERNS.items())},
                   regexp_matches(regexp_replace(text_lower, '{CANT_WAIT.replace("'", "''")}', ' ', 'g'),
                                  '{ESPERA}') AS espera
            -- No se usa USING SAMPLE: se aplica antes del WHERE y, con las filas ordenadas
            -- por estrellas, la muestra salía sesgada. hash() da una muestra fija y repartida.
            FROM {CLEAN_VIEW}
            WHERE split = 'train'
            ORDER BY hash(review_id, {SEED})
            LIMIT {SAMPLE_ROWS}
        """)
        cols = sample.columns
        rows = [dict(zip(cols, r)) for r in sample.fetchall()]

        mismatches = {k: 0 for k in ["limpieza", "n_words", "n_excl", "espera", *PATTERNS]}
        for r in rows:
            clean = python_clean(r["text"])
            lower = clean.lower()
            mismatches["limpieza"] += clean != r["text_clean"]
            mismatches["n_words"] += (len(clean.split()) if clean else 0) != r["n_words"]
            mismatches["n_excl"] += clean.count("!") != r["n_excl"]
            for k, p in PATTERNS.items():
                mismatches[k] += bool(re.search(p, lower)) != r[k]
            espera = bool(re.search(ESPERA, re.sub(CANT_WAIT, " ", lower)))
            mismatches["espera"] += espera != r["espera"]
        for k, v in mismatches.items():
            check(f"Python = SQL en '{k}' (muestra de {len(rows)} reseñas de train; filas distintas)", 0, v)

        # 3 y 4. LIKE frente a límites de palabra, limpieza y «can't wait» (todo train)
        like_rows = con.sql(f"""
            SELECT
                'wait' AS termino,
                count(*) FILTER (WHERE text_lower LIKE '%wait%')                AS n_con_like,
                count(*) FILTER (WHERE regexp_matches(text_lower, '\\bwait\\b')) AS n_con_limites_palabra,
                count(*) FILTER (WHERE regexp_matches(text_lower, '{CANT_WAIT.replace("'", "''")}')) AS n_cant_wait,
                count(*) AS n_resenas_train
            FROM {CLEAN_VIEW} WHERE split = 'train'
            UNION ALL
            SELECT 'but',
                count(*) FILTER (WHERE text_lower LIKE '%but%'),
                count(*) FILTER (WHERE regexp_matches(text_lower, '\\bbut\\b')),
                NULL, count(*)
            FROM {CLEAN_VIEW} WHERE split = 'train'
            UNION ALL
            SELECT 'service (texto SIN limpiar)',
                count(*) FILTER (WHERE lower(text) LIKE '%service%'),
                count(*) FILTER (WHERE regexp_matches(lower(text), '\\bservice\\b')),
                NULL, count(*)
            FROM {TABLE} WHERE split = 'train'
            UNION ALL
            SELECT 'service (texto limpio)',
                count(*) FILTER (WHERE text_lower LIKE '%service%'),
                count(*) FILTER (WHERE regexp_matches(text_lower, '\\bservice\\b')),
                NULL, count(*)
            FROM {CLEAN_VIEW} WHERE split = 'train'
            ORDER BY termino
        """)
        like_cols, like_data = like_rows.columns, like_rows.fetchall()

        palabras_crudas = con.sql(f"""
            SELECT count(*) FILTER (WHERE regexp_matches(text, '[A-Za-z]\\\\n[A-Za-z]'))
            FROM {TABLE} WHERE split = 'train'
        """).fetchall()[0][0]
        checks.append(("reseñas de train con palabras pegadas por «\\n» (letra\\nletra) en el texto SIN limpiar",
                       "informativo", palabras_crudas, "INFO"))

    RESULTS_DIR.mkdir(exist_ok=True)
    with (RESULTS_DIR / "checks.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["comprobacion", "esperado", "obtenido", "estado"])
        writer.writerows(checks)
    with (RESULTS_DIR / "check_like_vs_regex.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(like_cols)
        writer.writerows(like_data)

    fails = [c for c in checks if c[3] == "FALLA"]
    print(f"  {len(checks)} comprobaciones, {len(fails)} fallos -> results/checks.csv")
    for c in fails:
        print(f"  FALLA: {c[0]} (esperado {c[1]}, obtenido {c[2]})")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
