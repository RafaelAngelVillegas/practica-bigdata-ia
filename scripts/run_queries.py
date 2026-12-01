"""
Ejecuta en orden todas las consultas de queries/ sobre data/analysis.duckdb
(en solo lectura) y guarda cada resultado en results/<nombre>.csv.

También escribe results/manifest.csv con el número de filas y la huella SHA-256
de cada resultado: si alguien repite el análisis y obtiene la misma huella,
ha obtenido exactamente las mismas cifras.

    uv run scripts/run_queries.py
"""

import csv
import hashlib
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import DATABASE_PATH, QUERIES_DIR, RESULTS_DIR, ROOT, TABLE, format_int


def main():
    if not DATABASE_PATH.exists():
        sys.exit("No existe data/analysis.duckdb. Ejecuta antes: uv run scripts/download_data.py")
    RESULTS_DIR.mkdir(exist_ok=True)
    manifest = []
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as con:
        total = con.sql(f"SELECT count(*) FROM {TABLE}").fetchall()[0][0]
        print(f"  Base: {format_int(total)} reseñas")
        for path in sorted(QUERIES_DIR.glob("*.sql")):
            relation = con.sql(path.read_text(encoding="utf-8"))
            columns = relation.columns
            rows = relation.fetchall()
            out = RESULTS_DIR / f"{path.stem}.csv"
            with out.open("w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f, lineterminator="\n")
                writer.writerow(columns)
                writer.writerows(rows)
            digest = hashlib.sha256(out.read_bytes()).hexdigest()
            manifest.append((path.name, out.relative_to(ROOT).as_posix(), len(rows), digest))
            print(f"  {path.name} -> {out.name} ({len(rows)} filas)")

    with (RESULTS_DIR / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["consulta", "resultado", "filas", "sha256"])
        writer.writerow(["(base)", "data/analysis.duckdb", total, ""])
        writer.writerows(manifest)
    print("  results/manifest.csv actualizado")


if __name__ == "__main__":
    main()
