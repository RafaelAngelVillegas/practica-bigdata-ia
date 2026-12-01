"""
Descarga Yelp/yelp_review_full de Hugging Face y construye la base DuckDB.

Salida (carpeta data/, que no se sube a GitHub):
    download/          ficheros Parquet originales (train y test)
    reviews.parquet    los dos splits juntos, con review_id, split y stars
    analysis.duckdb    tabla `reviews` y vista `reviews_clean`

Ejemplos:
    uv run scripts/download_data.py                  # dataset completo (700.000 reseñas)
    uv run scripts/download_data.py --sample 20000   # muestra para desarrollar (por split)
    uv run scripts/download_data.py --from-dir ruta  # Parquet ya descargados
"""

import argparse
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (
    CLEAN_VIEW, DATA_DIR, DATABASE_PATH, DATASET, DOWNLOAD_DIR, PARQUET_PATH,
    ROOT, SEED, TABLE, format_int,
)

# El texto original trae los saltos de línea como los DOS caracteres «\» y «n»
# y algunas comillas como «\"». En SQL de DuckDB '\n' es literal (barra + n).
CLEAN_VIEW_SQL = f"""
CREATE OR REPLACE VIEW {CLEAN_VIEW} AS
WITH limpio AS (
    SELECT
        review_id, split, label, stars, text,
        trim(regexp_replace(
            replace(replace(text, '\\n', ' '), '\\"', '"'),
            '\\s+', ' ', 'g')) AS text_clean
    FROM {TABLE}
)
SELECT
    *,
    lower(text_clean) AS text_lower,
    CASE WHEN text_clean = '' THEN 0
         ELSE len(string_split_regex(text_clean, '\\s+')) END AS n_words
FROM limpio
"""


def download_from_hub(destination):
    """Baja los Parquet del dataset (solo la primera vez) y devuelve sus rutas."""
    from huggingface_hub import hf_hub_download, list_repo_files

    files = [f for f in list_repo_files(DATASET, repo_type="dataset") if f.endswith(".parquet")]
    if not files:
        sys.exit(f"No hay ficheros .parquet en {DATASET}")
    paths = []
    for name in files:
        print(f"  Descargando {name} (solo la primera vez)...")
        paths.append(Path(hf_hub_download(DATASET, name, repo_type="dataset", local_dir=destination)))
    return paths


def split_of(path):
    name = path.name.lower()
    for split in ("train", "test"):
        if split in name or split in path.parent.name.lower():
            return split
    sys.exit(f"No sé a qué split pertenece {path}")


def build(sources, sample=None):
    """Escribe reviews.parquet y analysis.duckdb; devuelve filas por split."""
    parts = []
    for path in sources:
        split = split_of(path)
        reader = f"SELECT label, text FROM read_parquet('{path.as_posix()}')"
        if sample:
            # hash(text, semilla): la misma muestra en cualquier ordenador y repartida por
            # todo el fichero (USING SAMPLE salía sesgada hacia las primeras filas).
            reader += f" ORDER BY hash(text, {SEED}) LIMIT {sample}"
        parts.append(f"SELECT '{split}' AS split, * FROM ({reader})")
    union = " UNION ALL ".join(parts)

    PARQUET_PATH.parent.mkdir(parents=True, exist_ok=True)
    duckdb.sql(f"""
        COPY (
            SELECT row_number() OVER (ORDER BY split DESC, label, text) AS review_id,
                   split, label, label + 1 AS stars, text
            FROM ({union})
        ) TO '{PARQUET_PATH.as_posix()}' (FORMAT parquet, COMPRESSION zstd)
    """)

    if DATABASE_PATH.exists():
        DATABASE_PATH.unlink()
    with duckdb.connect(str(DATABASE_PATH)) as con:
        con.sql(f"CREATE TABLE {TABLE} AS SELECT * FROM read_parquet('{PARQUET_PATH.as_posix()}')")
        con.sql(CLEAN_VIEW_SQL)
        return con.sql(f"SELECT split, count(*) FROM {TABLE} GROUP BY split ORDER BY split").fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sample", type=int, help="quedarse con N reseñas al azar de cada split")
    parser.add_argument("--from-dir", help="carpeta con los Parquet ya descargados")
    args = parser.parse_args()

    if args.from_dir:
        sources = sorted(Path(args.from_dir).rglob("*.parquet"))
    else:
        sources = download_from_hub(DOWNLOAD_DIR)
    if not sources:
        sys.exit("No se ha encontrado ningún Parquet.")

    counts = build(sources, args.sample)
    for split, n in counts:
        print(f"  {split}: {format_int(n)} reseñas")
    print(f"  {DATABASE_PATH.relative_to(ROOT).as_posix()}: tabla `{TABLE}` y vista `{CLEAN_VIEW}`")
    if args.sample:
        print("  Aviso: es una MUESTRA. Para el informe final, ejecuta sin --sample.")


if __name__ == "__main__":
    main()
