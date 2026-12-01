"""
Resume la revisión manual (results/manual_review.csv, columna `correcto` = s/n)
en results/manual_review_resumen.csv: aciertos por tema y por estrellas.

    uv run scripts/summarize_manual_review.py
"""

import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import RESULTS_DIR


def main():
    src = (RESULTS_DIR / "manual_review.csv").as_posix()
    out = (RESULTS_DIR / "manual_review_resumen.csv").as_posix()
    duckdb.sql(f"""
        COPY (
            SELECT tema,
                   CASE WHEN GROUPING(stars) = 1 THEN 'todas' ELSE stars::VARCHAR END AS stars,
                   count(*) AS n_revisados,
                   count(*) FILTER (WHERE correcto = 's') AS n_correctos
            FROM read_csv('{src}', all_varchar = true)
            GROUP BY GROUPING SETS ((tema), (tema, stars))
            ORDER BY tema, stars
        ) TO '{out}' (HEADER, DELIMITER ',')
    """)
    print("  results/manual_review_resumen.csv")


if __name__ == "__main__":
    main()
