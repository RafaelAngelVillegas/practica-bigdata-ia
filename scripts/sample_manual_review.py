"""
Saca una muestra fija de reseñas de train para revisar A MANO si cada tema
de queries/05 está bien detectado (precisión de los patrones).

Para cada tema: 4 reseñas por nivel de estrellas (20 por tema) que el patrón marca,
con la frase donde aparece. La selección usa hash(review_id, semilla): es la misma en
cualquier ordenador y, a diferencia de USING SAMPLE, no depende del orden de las filas.
Rellena la columna `correcto` (s/n) en results/manual_review.csv y resume
el resultado en report.md.

    uv run scripts/sample_manual_review.py
"""

import csv
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import CLEAN_VIEW, DATABASE_PATH, RESULTS_DIR, SEED

PER_STAR = 4
TOPICS = {
    "servicio": r"\b(service|staff|waiter|waitress|waiters|waitresses|server|servers|employee|employees)\b",
    "comida": r"\b(food|taste|tasty|delicious|flavor|flavour|dish|dishes|meal|meals)\b",
    "precio": r"\b(price|prices|priced|expensive|cheap|overpriced|cost|worth)\b",
    "espera": r"\b(wait|waited|waiting|minutes|hour|hours)\b",
    "conflicto": r"\b(manager|refund|rude)\b",
}
CANT_WAIT = r"\b(can''t|cant|cannot|can not) wait\b"


def main():
    out = RESULTS_DIR / "manual_review.csv"
    if out.exists():
        sys.exit("results/manual_review.csv ya existe (puede tener tu revisión). Bórralo a mano para regenerarlo.")
    rows = []
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as con:
        for topic, pattern in TOPICS.items():
            text = f"regexp_replace(text_lower, '{CANT_WAIT}', ' ', 'g')" if topic == "espera" else "text_lower"
            result = con.sql(f"""
                SELECT review_id, stars,
                       regexp_extract({text}, '[^.!?]{{0,120}}{pattern}[^.!?]{{0,120}}') AS fragmento
                FROM (
                    SELECT review_id, stars, {text} AS t, text_lower,
                           row_number() OVER (PARTITION BY stars ORDER BY hash(review_id, {SEED})) AS orden
                    FROM {CLEAN_VIEW}
                    WHERE split = 'train' AND regexp_matches({text}, '{pattern}')
                )
                WHERE orden <= {PER_STAR}
                ORDER BY stars, review_id
            """).fetchall()
            rows += [(topic, rid, stars, frag, "") for rid, stars, frag in result]
    RESULTS_DIR.mkdir(exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["tema", "review_id", "stars", "fragmento", "correcto"])
        writer.writerows(rows)
    print(f"  {len(rows)} fragmentos -> results/manual_review.csv (rellena la columna 'correcto')")


if __name__ == "__main__":
    main()
